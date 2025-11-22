"""
Enhanced Reflective Memory = Structured + Vector + Self-Reflection + Self-Repair.
Implements true self-reflection by comparing planned vs rules, identifying violations,
and automatically correcting SQL entries and re-planning.
"""
import sqlite3
import random
from typing import List, Dict, Tuple, Any
from .structured import StructuredMemory
from .vector import VectorMemory

class ReflectiveMemory(StructuredMemory):
    """
    Enhanced reflective memory with self-reflection and self-repair capabilities.
    Combines structured and vector memory with automatic error detection and correction.
    """
    
    def __init__(self):
        super().__init__()
        self.vector = VectorMemory()
        self.reflection_history = []
        self.repair_stats = {
            'total_reflections': 0,
            'total_violations_found': 0,
            'total_violations_fixed': 0,
            'repair_attempts': 0,
            'successful_repairs': 0,
            'reflection_cycles': 0
        }
        self.current_plan = []
        self.current_violations = {}
    
    def load(self, catalog, profile, rules):
        """Load data into both structured and vector memory."""
        super().load(catalog, profile, rules)
        self.vector.load(catalog, profile, rules)
        
        # Initialize reflection state
        self.current_plan = []
        self.current_violations = {}
        self.reflection_history = []
    
    def recall_course(self, query, k=15):
        """Fallback to structured recall first; if empty use vector."""
        ids = super().recall_course(query, k)
        return ids if ids else self.vector.recall_course(query, k)
    
    def self_reflect(self, plan_ids: List[str], profile, rules, catalog_by_id: Dict) -> Dict[str, Any]:
        """
        Perform self-reflection on the current plan.
        Compares planned courses against rules and identifies violations.
        
        Args:
            plan_ids: Current planned course IDs
            profile: Student profile
            rules: Degree requirements
            catalog_by_id: Course catalog indexed by ID
            
        Returns:
            Dictionary with reflection results and violations found
        """
        self.repair_stats['total_reflections'] += 1
        self.current_plan = plan_ids.copy()
        
        # Store current plan in SQL for analysis
        self._store_current_plan(plan_ids)
        
        # Analyze violations using SQL queries
        violations = self._analyze_violations_sql(plan_ids, profile, rules, catalog_by_id)
        self.current_violations = violations
        
        reflection_result = {
            'plan_id': len(self.reflection_history),
            'original_plan': plan_ids.copy(),
            'violations_found': violations,
            'violation_count': sum(len(v) for v in violations.values()),
            'reflection_timestamp': self.repair_stats['total_reflections']
        }
        
        self.reflection_history.append(reflection_result)
        
        return reflection_result
    
    def self_repair(self, violations: Dict, profile, rules, catalog_by_id: Dict, 
                   max_repair_cycles: int = 3) -> Tuple[List[str], Dict[str, Any]]:
        """
        Attempt to repair violations through SQL corrections and re-planning.
        
        Args:
            violations: Dictionary of violations found
            profile: Student profile
            rules: Degree requirements
            catalog_by_id: Course catalog
            max_repair_cycles: Maximum number of repair attempts
            
        Returns:
            Tuple of (repaired_plan, repair_report)
        """
        self.repair_stats['repair_attempts'] += 1
        self.repair_stats['total_violations_found'] += sum(len(v) for v in violations.values())
        
        repair_report = {
            'repair_cycle': self.repair_stats['repair_attempts'],
            'violations_before': violations,
            'violations_fixed': {},
            'sql_corrections': [],
            'replanning_attempts': 0,
            'success': False,
            'final_plan': self.current_plan.copy()
        }
        
        repaired_plan = self.current_plan.copy()
        
        # Repair cycle: identify violations, correct SQL, re-plan
        for cycle in range(max_repair_cycles):
            if not any(violations.values()):
                break  # No violations left
            
            self.repair_stats['reflection_cycles'] += 1
            repair_report['replanning_attempts'] += 1
            
            # Apply SQL corrections based on violation types
            sql_corrections = self._apply_sql_corrections(violations, profile, rules)
            repair_report['sql_corrections'].extend(sql_corrections)
            
            # Re-plan using corrected information
            repaired_plan = self._replan_with_corrections(repaired_plan, profile, rules, catalog_by_id)
            
            # Re-analyze for remaining violations
            new_violations = self._analyze_violations_sql(repaired_plan, profile, rules, catalog_by_id)
            
            # Track what was fixed
            for violation_type, fixed_violations in self._compare_violations(violations, new_violations).items():
                if fixed_violations:
                    repair_report['violations_fixed'][violation_type] = fixed_violations
                    self.repair_stats['total_violations_fixed'] += len(fixed_violations)
            
            violations = new_violations
        
        # Check if repair was successful
        repair_report['success'] = not any(violations.values())
        repair_report['final_plan'] = repaired_plan
        repair_report['remaining_violations'] = violations
        
        if repair_report['success']:
            self.repair_stats['successful_repairs'] += 1
        
        return repaired_plan, repair_report
    
    def _store_current_plan(self, plan_ids: List[str]):
        """Store current plan in SQL for analysis."""
        # Clear previous plan entries
        self.conn.execute("DELETE FROM current_plan")
        
        # Insert current plan
        for course_id in plan_ids:
            self.conn.execute("INSERT INTO current_plan (course_id) VALUES (?)", (course_id,))
        
        self.conn.commit()
    
    def _analyze_violations_sql(self, plan_ids: List[str], profile, rules, catalog_by_id: Dict) -> Dict[str, List[str]]:
        """Analyze violations using SQL queries."""
        violations = {
            'prereqs': [],
            'credit': [],
            'time': [],
            'degree': [],
            'duplicates': []
        }
        
        # Check duplicates using SQL
        duplicate_query = """
        SELECT course_id, COUNT(*) as count 
        FROM current_plan 
        GROUP BY course_id 
        HAVING COUNT(*) > 1
        """
        duplicates = self.conn.execute(duplicate_query).fetchall()
        if duplicates:
            violations['duplicates'] = [f"Duplicate course: {row[0]}" for row in duplicates]
        
        # Check credit cap
        credit_query = """
        SELECT SUM(c.credits) as total_credits
        FROM current_plan cp
        JOIN courses c ON cp.course_id = c.id
        """
        credit_result = self.conn.execute(credit_query).fetchone()
        if credit_result and credit_result[0] > profile.credit_cap:
            violations['credit'] = [f"Credit overload: {credit_result[0]} > {profile.credit_cap}"]
        
        # Check prerequisites
        prereq_query = """
        SELECT c.id, p.req_id
        FROM current_plan cp
        JOIN courses c ON cp.course_id = c.id
        JOIN prereqs p ON c.id = p.course_id
        LEFT JOIN taken t ON p.req_id = t.course_id
        WHERE t.course_id IS NULL
        """
        prereq_violations = self.conn.execute(prereq_query).fetchall()
        for course_id, missing_prereq in prereq_violations:
            violations['prereqs'].append(f"{course_id} missing prerequisite: {missing_prereq}")
        
        # Check time conflicts
        time_query = """
        SELECT c1.id, c2.id, c1.timeslot
        FROM current_plan cp1
        JOIN courses c1 ON cp1.course_id = c1.id
        JOIN current_plan cp2 ON cp1.course_id != cp2.course_id
        JOIN courses c2 ON cp2.course_id = c2.id
        WHERE c1.timeslot = c2.timeslot
        """
        time_conflicts = self.conn.execute(time_query).fetchall()
        for course1, course2, timeslot in time_conflicts:
            violations['time'].append(f"Time conflict: {course1} and {course2} at {timeslot}")
        
        # Check degree requirements
        cs_query = """
        SELECT COUNT(*) as cs_count
        FROM current_plan cp
        JOIN courses c ON cp.course_id = c.id
        WHERE c.dept = 'CS'
        """
        math_query = """
        SELECT COUNT(*) as math_count
        FROM current_plan cp
        JOIN courses c ON cp.course_id = c.id
        WHERE c.dept = 'MATH'
        """
        
        cs_count = self.conn.execute(cs_query).fetchone()[0]
        math_count = self.conn.execute(math_query).fetchone()[0]
        
        if cs_count < rules.per_semester_min_cs:
            violations['degree'].append(f"Insufficient CS courses: {cs_count} < {rules.per_semester_min_cs}")
        if math_count < rules.per_semester_min_math:
            violations['degree'].append(f"Insufficient MATH courses: {math_count} < {rules.per_semester_min_math}")
        
        return violations
    
    def _apply_sql_corrections(self, violations: Dict, profile, rules) -> List[str]:
        """Apply corrections to SQL database based on violations."""
        corrections = []
        
        # Fix duplicate courses
        if violations.get('duplicates'):
            duplicate_query = """
            DELETE FROM current_plan 
            WHERE course_id IN (
                SELECT course_id 
                FROM current_plan 
                GROUP BY course_id 
                HAVING COUNT(*) > 1
            )
            """
            self.conn.execute(duplicate_query)
            corrections.append("Removed duplicate courses")
        
        # Fix credit overload
        if violations.get('credit'):
            # Remove highest credit courses until under cap
            overload_query = """
            SELECT c.id, c.credits
            FROM current_plan cp
            JOIN courses c ON cp.course_id = c.id
            ORDER BY c.credits DESC
            """
            courses = self.conn.execute(overload_query).fetchall()
            
            total_credits = sum(c[1] for c in courses)
            for course_id, credits in courses:
                if total_credits <= profile.credit_cap:
                    break
                self.conn.execute("DELETE FROM current_plan WHERE course_id = ?", (course_id,))
                total_credits -= credits
                corrections.append(f"Removed {course_id} to fix credit overload")
        
        # Fix time conflicts
        if violations.get('time'):
            # Remove one course from each conflicting pair
            conflict_query = """
            SELECT DISTINCT c1.id
            FROM current_plan cp1
            JOIN courses c1 ON cp1.course_id = c1.id
            JOIN current_plan cp2 ON cp1.course_id != cp2.course_id
            JOIN courses c2 ON cp2.course_id = c2.id
            WHERE c1.timeslot = c2.timeslot
            LIMIT 1
            """
            conflict_course = self.conn.execute(conflict_query).fetchone()
            if conflict_course:
                self.conn.execute("DELETE FROM current_plan WHERE course_id = ?", (conflict_course[0],))
                corrections.append(f"Removed {conflict_course[0]} to fix time conflict")
        
        # Fix prerequisite violations
        if violations.get('prereqs'):
            # Remove courses with missing prerequisites
            prereq_query = """
            SELECT DISTINCT c.id
            FROM current_plan cp
            JOIN courses c ON cp.course_id = c.id
            JOIN prereqs p ON c.id = p.course_id
            LEFT JOIN taken t ON p.req_id = t.course_id
            WHERE t.course_id IS NULL
            LIMIT 1
            """
            prereq_violation = self.conn.execute(prereq_query).fetchone()
            if prereq_violation:
                self.conn.execute("DELETE FROM current_plan WHERE course_id = ?", (prereq_violation[0],))
                corrections.append(f"Removed {prereq_violation[0]} due to missing prerequisites")
        
        # Fix degree requirement violations
        if violations.get('degree'):
            # Add missing CS or MATH courses if possible
            cs_query = """
            SELECT COUNT(*) as cs_count
            FROM current_plan cp
            JOIN courses c ON cp.course_id = c.id
            WHERE c.dept = 'CS'
            """
            math_query = """
            SELECT COUNT(*) as math_count
            FROM current_plan cp
            JOIN courses c ON cp.course_id = c.id
            WHERE c.dept = 'MATH'
            """
            
            cs_count = self.conn.execute(cs_query).fetchone()[0]
            math_count = self.conn.execute(math_query).fetchone()[0]
            
            # Add missing CS courses
            if cs_count < rules.per_semester_min_cs:
                available_cs = """
                SELECT c.id
                FROM courses c
                LEFT JOIN current_plan cp ON c.id = cp.course_id
                LEFT JOIN taken t ON c.id = t.course_id
                WHERE c.dept = 'CS' 
                AND cp.course_id IS NULL 
                AND t.course_id IS NULL
                AND NOT EXISTS (
                    SELECT 1 FROM prereqs p 
                    WHERE p.course_id = c.id 
                    AND p.req_id NOT IN (SELECT course_id FROM taken)
                )
                LIMIT ?
                """
                needed_cs = rules.per_semester_min_cs - cs_count
                cs_courses = self.conn.execute(available_cs, (needed_cs,)).fetchall()
                for course_id, in cs_courses:
                    self.conn.execute("INSERT INTO current_plan (course_id) VALUES (?)", (course_id,))
                    corrections.append(f"Added CS course: {course_id}")
            
            # Add missing MATH courses
            if math_count < rules.per_semester_min_math:
                available_math = """
                SELECT c.id
                FROM courses c
                LEFT JOIN current_plan cp ON c.id = cp.course_id
                LEFT JOIN taken t ON c.id = t.course_id
                WHERE c.dept = 'MATH' 
                AND cp.course_id IS NULL 
                AND t.course_id IS NULL
                AND NOT EXISTS (
                    SELECT 1 FROM prereqs p 
                    WHERE p.course_id = c.id 
                    AND p.req_id NOT IN (SELECT course_id FROM taken)
                )
                LIMIT ?
                """
                needed_math = rules.per_semester_min_math - math_count
                math_courses = self.conn.execute(available_math, (needed_math,)).fetchall()
                for course_id, in math_courses:
                    self.conn.execute("INSERT INTO current_plan (course_id) VALUES (?)", (course_id,))
                    corrections.append(f"Added MATH course: {course_id}")
        
        self.conn.commit()
        return corrections
    
    def _replan_with_corrections(self, current_plan: List[str], profile, rules, catalog_by_id: Dict) -> List[str]:
        """Re-plan using corrected information from SQL."""
        # Get current plan from SQL
        current_query = "SELECT course_id FROM current_plan"
        corrected_plan = [row[0] for row in self.conn.execute(current_query).fetchall()]
        
        # If plan is too empty, try to fill it up with valid courses
        if len(corrected_plan) < 3:  # Minimum courses for a valid plan
            corrected_plan = self._fill_plan_with_valid_courses(corrected_plan, profile, rules)
        
        return corrected_plan
    
    def _fill_plan_with_valid_courses(self, current_plan: List[str], profile, rules) -> List[str]:
        """Fill plan with additional valid courses."""
        # Find valid courses that can be added
        valid_courses_query = """
        SELECT c.id
        FROM courses c
        LEFT JOIN current_plan cp ON c.id = cp.course_id
        LEFT JOIN taken t ON c.id = t.course_id
        WHERE cp.course_id IS NULL 
        AND t.course_id IS NULL
        AND NOT EXISTS (
            SELECT 1 FROM prereqs p 
            WHERE p.course_id = c.id 
            AND p.req_id NOT IN (SELECT course_id FROM taken)
        )
        ORDER BY RANDOM()
        LIMIT 5
        """
        
        available_courses = [row[0] for row in self.conn.execute(valid_courses_query).fetchall()]
        
        # Add courses up to credit limit
        plan_credits = 0
        for course_id in available_courses:
            course_credits = self.conn.execute("SELECT credits FROM courses WHERE id = ?", (course_id,)).fetchone()[0]
            if plan_credits + course_credits <= profile.credit_cap:
                self.conn.execute("INSERT INTO current_plan (course_id) VALUES (?)", (course_id,))
                plan_credits += course_credits
                if plan_credits >= profile.credit_cap - 2:  # Leave some room
                    break
        
        self.conn.commit()
        
        # Return updated plan
        return [row[0] for row in self.conn.execute("SELECT course_id FROM current_plan").fetchall()]
    
    def _compare_violations(self, old_violations: Dict, new_violations: Dict) -> Dict[str, List[str]]:
        """Compare old and new violations to identify what was fixed."""
        fixed_violations = {}
        
        for violation_type in old_violations:
            old_set = set(old_violations[violation_type])
            new_set = set(new_violations.get(violation_type, []))
            fixed = old_set - new_set
            if fixed:
                fixed_violations[violation_type] = list(fixed)
        
        return fixed_violations
    
    def get_reflection_stats(self) -> Dict[str, Any]:
        """Get comprehensive reflection and repair statistics."""
        return {
            'total_reflections': self.repair_stats['total_reflections'],
            'total_violations_found': self.repair_stats['total_violations_found'],
            'total_violations_fixed': self.repair_stats['total_violations_fixed'],
            'repair_attempts': self.repair_stats['repair_attempts'],
            'successful_repairs': self.repair_stats['successful_repairs'],
            'repair_success_rate': self.repair_stats['successful_repairs'] / max(1, self.repair_stats['repair_attempts']),
            'reflection_cycles': self.repair_stats['reflection_cycles'],
            'average_violations_per_reflection': self.repair_stats['total_violations_found'] / max(1, self.repair_stats['total_reflections']),
            'average_fixes_per_repair': self.repair_stats['total_violations_fixed'] / max(1, self.repair_stats['repair_attempts'])
        }
