"""
Repair agent for fixing failed course plans.
This agent attempts to repair constraint violations by suggesting alternative courses.
"""
from typing import List, Dict, Tuple, Set, Any
from src.data.schema import Course, StudentProfile, DegreeRequirements

class RepairAgent:
    """
    Agent that attempts to repair failed course plans.
    Analyzes constraint violations and suggests fixes.
    """
    
    def __init__(self):
        self.repair_attempts = 0
        self.repair_successes = 0
        self.repair_history = []
    
    def analyze_violations(self, plan_ids: List[str], violations: Dict, 
                         profile: StudentProfile, catalog_by_id: Dict[str, Course],
                         rules: DegreeRequirements) -> Dict[str, List[str]]:
        """
        Analyze constraint violations and suggest repairs.
        
        Args:
            plan_ids: Current plan course IDs
            violations: Dictionary of constraint violations
            profile: Student profile
            catalog_by_id: Course catalog indexed by ID
            rules: Degree requirements
            
        Returns:
            Dictionary of repair suggestions by violation type
        """
        repair_suggestions = {
            'prereq_fixes': [],
            'credit_fixes': [],
            'time_fixes': [],
            'degree_fixes': []
        }
        
        # Analyze prerequisite violations
        if violations.get('prereqs'):
            repair_suggestions['prereq_fixes'] = self._suggest_prereq_repairs(
                plan_ids, violations['prereqs'], profile, catalog_by_id
            )
        
        # Analyze credit violations
        if violations.get('credit'):
            repair_suggestions['credit_fixes'] = self._suggest_credit_repairs(
                plan_ids, profile, catalog_by_id
            )
        
        # Analyze time violations
        if violations.get('time'):
            repair_suggestions['time_fixes'] = self._suggest_time_repairs(
                plan_ids, violations['time'], catalog_by_id
            )
        
        # Analyze degree violations
        if violations.get('degree'):
            repair_suggestions['degree_fixes'] = self._suggest_degree_repairs(
                plan_ids, violations['degree'], profile, catalog_by_id, rules
            )
        
        return repair_suggestions
    
    def attempt_repair(self, plan_ids: List[str], violations: Dict,
                      profile: StudentProfile, catalog_by_id: Dict[str, Course],
                      rules: DegreeRequirements) -> Tuple[List[str], Dict[str, Any]]:
        """
        Attempt to repair a failed plan.
        
        Args:
            plan_ids: Current plan course IDs
            violations: Constraint violations
            profile: Student profile
            catalog_by_id: Course catalog
            rules: Degree requirements
            
        Returns:
            Tuple of (repaired_plan_ids, repair_report)
        """
        self.repair_attempts += 1
        
        repair_report = {
            'attempted': True,
            'original_plan': plan_ids.copy(),
            'repairs_applied': [],
            'success': False,
            'final_plan': plan_ids.copy()
        }
        
        # Get repair suggestions
        suggestions = self.analyze_violations(plan_ids, violations, profile, catalog_by_id, rules)
        
        repaired_plan = plan_ids.copy()
        
        # Apply prerequisite repairs
        if suggestions['prereq_fixes']:
            repaired_plan, prereq_repairs = self._apply_prereq_repairs(
                repaired_plan, suggestions['prereq_fixes'], profile, catalog_by_id
            )
            repair_report['repairs_applied'].extend(prereq_repairs)
        
        # Apply credit repairs
        if suggestions['credit_fixes']:
            repaired_plan, credit_repairs = self._apply_credit_repairs(
                repaired_plan, suggestions['credit_fixes'], profile, catalog_by_id
            )
            repair_report['repairs_applied'].extend(credit_repairs)
        
        # Apply time repairs
        if suggestions['time_fixes']:
            repaired_plan, time_repairs = self._apply_time_repairs(
                repaired_plan, suggestions['time_fixes'], catalog_by_id
            )
            repair_report['repairs_applied'].extend(time_repairs)
        
        # Apply degree repairs
        if suggestions['degree_fixes']:
            repaired_plan, degree_repairs = self._apply_degree_repairs(
                repaired_plan, suggestions['degree_fixes'], profile, catalog_by_id, rules
            )
            repair_report['repairs_applied'].extend(degree_repairs)
        
        repair_report['final_plan'] = repaired_plan
        
        # Check if repair was successful (no violations remain)
        from src.core.validator import validate_plan
        validation = validate_plan(repaired_plan, profile, list(catalog_by_id.values()), rules)
        repair_report['success'] = validation['valid']
        
        if repair_report['success']:
            self.repair_successes += 1
        
        self.repair_history.append(repair_report)
        
        return repaired_plan, repair_report
    
    def _suggest_prereq_repairs(self, plan_ids: List[str], prereq_violations: List[str],
                               profile: StudentProfile, catalog_by_id: Dict[str, Course]) -> List[str]:
        """Suggest repairs for prerequisite violations."""
        suggestions = []
        
        for violation in prereq_violations:
            # Parse violation to get course and missing prerequisite
            if "missing" in violation:
                parts = violation.split()
                course_id = parts[0]
                missing_prereq = parts[-1].strip('[]')
                
                # Suggest replacing with a course that has no missing prerequisites
                alternatives = self._find_alternatives_without_prereqs(
                    course_id, catalog_by_id, profile.taken
                )
                suggestions.extend(alternatives)
        
        return suggestions
    
    def _suggest_credit_repairs(self, plan_ids: List[str], profile: StudentProfile,
                              catalog_by_id: Dict[str, Course]) -> List[str]:
        """Suggest repairs for credit violations."""
        suggestions = []
        
        # Find courses to remove to meet credit cap
        current_credits = sum(catalog_by_id[cid].credits for cid in plan_ids if cid in catalog_by_id)
        excess_credits = current_credits - profile.credit_cap
        
        if excess_credits > 0:
            # Find courses that can be removed
            removable_courses = []
            for course_id in plan_ids:
                if course_id in catalog_by_id:
                    course_credits = catalog_by_id[course_id].credits
                    if course_credits <= excess_credits:
                        removable_courses.append((course_id, course_credits))
            
            # Sort by credits (remove highest credit courses first)
            removable_courses.sort(key=lambda x: x[1], reverse=True)
            
            for course_id, credits in removable_courses:
                if excess_credits <= 0:
                    break
                suggestions.append(f"remove:{course_id}")
                excess_credits -= credits
        
        return suggestions
    
    def _suggest_time_repairs(self, plan_ids: List[str], time_violations: List[str],
                            catalog_by_id: Dict[str, Course]) -> List[str]:
        """Suggest repairs for time violations."""
        suggestions = []
        
        for violation in time_violations:
            # Parse time conflict (e.g., "CS101~CS102@MWF-9")
            if "~" in violation and "@" in violation:
                conflict_part = violation.split("@")[0]
                courses = conflict_part.split("~")
                if len(courses) == 2:
                    course1, course2 = courses
                    # Suggest keeping one and removing the other
                    suggestions.append(f"remove:{course1}")
                    suggestions.append(f"remove:{course2}")
        
        return suggestions
    
    def _suggest_degree_repairs(self, plan_ids: List[str], degree_violations: List[str],
                              profile: StudentProfile, catalog_by_id: Dict[str, Course],
                              rules: DegreeRequirements) -> List[str]:
        """Suggest repairs for degree violations."""
        suggestions = []
        
        for violation in degree_violations:
            if "CS" in violation and "need" in violation:
                # Need more CS courses
                cs_alternatives = self._find_cs_alternatives(plan_ids, catalog_by_id, profile.taken)
                suggestions.extend(cs_alternatives)
            elif "MATH" in violation and "need" in violation:
                # Need more MATH courses
                math_alternatives = self._find_math_alternatives(plan_ids, catalog_by_id, profile.taken)
                suggestions.extend(math_alternatives)
        
        return suggestions
    
    def _find_alternatives_without_prereqs(self, course_id: str, catalog_by_id: Dict[str, Course],
                                         taken_courses: List[str]) -> List[str]:
        """Find alternative courses without missing prerequisites."""
        alternatives = []
        taken_set = set(taken_courses)
        
        for alt_course_id, course in catalog_by_id.items():
            if alt_course_id != course_id and alt_course_id not in taken_courses:
                # Check if all prerequisites are satisfied
                missing_prereqs = [p for p in course.prereqs if p not in taken_set]
                if not missing_prereqs:
                    alternatives.append(f"replace:{course_id}:{alt_course_id}")
        
        return alternatives[:3]  # Limit to 3 suggestions
    
    def _find_cs_alternatives(self, plan_ids: List[str], catalog_by_id: Dict[str, Course],
                            taken_courses: List[str]) -> List[str]:
        """Find CS course alternatives."""
        cs_alternatives = []
        taken_set = set(taken_courses + plan_ids)
        
        for course_id, course in catalog_by_id.items():
            if course.dept == "CS" and course_id not in taken_set:
                missing_prereqs = [p for p in course.prereqs if p not in taken_set]
                if not missing_prereqs:
                    cs_alternatives.append(f"add:{course_id}")
        
        return cs_alternatives[:2]  # Limit to 2 suggestions
    
    def _find_math_alternatives(self, plan_ids: List[str], catalog_by_id: Dict[str, Course],
                              taken_courses: List[str]) -> List[str]:
        """Find MATH course alternatives."""
        math_alternatives = []
        taken_set = set(taken_courses + plan_ids)
        
        for course_id, course in catalog_by_id.items():
            if course.dept == "MATH" and course_id not in taken_set:
                missing_prereqs = [p for p in course.prereqs if p not in taken_set]
                if not missing_prereqs:
                    math_alternatives.append(f"add:{course_id}")
        
        return math_alternatives[:2]  # Limit to 2 suggestions
    
    def _apply_prereq_repairs(self, plan_ids: List[str], repairs: List[str],
                            profile: StudentProfile, catalog_by_id: Dict[str, Course]) -> Tuple[List[str], List[str]]:
        """Apply prerequisite repairs to the plan."""
        applied_repairs = []
        
        for repair in repairs[:2]:  # Limit repairs
            if repair.startswith("replace:"):
                parts = repair.split(":")
                if len(parts) == 3:
                    old_course, new_course = parts[1], parts[2]
                    if old_course in plan_ids and new_course not in plan_ids:
                        plan_ids[plan_ids.index(old_course)] = new_course
                        applied_repairs.append(repair)
        
        return plan_ids, applied_repairs
    
    def _apply_credit_repairs(self, plan_ids: List[str], repairs: List[str],
                            profile: StudentProfile, catalog_by_id: Dict[str, Course]) -> Tuple[List[str], List[str]]:
        """Apply credit repairs to the plan."""
        applied_repairs = []
        
        for repair in repairs:
            if repair.startswith("remove:"):
                course_to_remove = repair.split(":")[1]
                if course_to_remove in plan_ids:
                    plan_ids.remove(course_to_remove)
                    applied_repairs.append(repair)
        
        return plan_ids, applied_repairs
    
    def _apply_time_repairs(self, plan_ids: List[str], repairs: List[str],
                          catalog_by_id: Dict[str, Course]) -> Tuple[List[str], List[str]]:
        """Apply time conflict repairs to the plan."""
        applied_repairs = []
        
        for repair in repairs:
            if repair.startswith("remove:"):
                course_to_remove = repair.split(":")[1]
                if course_to_remove in plan_ids:
                    plan_ids.remove(course_to_remove)
                    applied_repairs.append(repair)
        
        return plan_ids, applied_repairs
    
    def _apply_degree_repairs(self, plan_ids: List[str], repairs: List[str],
                            profile: StudentProfile, catalog_by_id: Dict[str, Course],
                            rules: DegreeRequirements) -> Tuple[List[str], List[str]]:
        """Apply degree requirement repairs to the plan."""
        applied_repairs = []
        
        for repair in repairs:
            if repair.startswith("add:"):
                course_to_add = repair.split(":")[1]
                if course_to_add not in plan_ids:
                    # Check if adding this course would exceed credit cap
                    current_credits = sum(catalog_by_id[cid].credits for cid in plan_ids if cid in catalog_by_id)
                    if course_to_add in catalog_by_id:
                        course_credits = catalog_by_id[course_to_add].credits
                        if current_credits + course_credits <= profile.credit_cap:
                            plan_ids.append(course_to_add)
                            applied_repairs.append(repair)
        
        return plan_ids, applied_repairs
    
    def get_repair_stats(self) -> Dict[str, Any]:
        """Get repair statistics."""
        return {
            'repair_attempts': self.repair_attempts,
            'repair_successes': self.repair_successes,
            'repair_success_rate': self.repair_successes / self.repair_attempts if self.repair_attempts > 0 else 0.0,
            'total_repairs_applied': sum(len(r['repairs_applied']) for r in self.repair_history),
            'average_repairs_per_attempt': sum(len(r['repairs_applied']) for r in self.repair_history) / len(self.repair_history) if self.repair_history else 0.0
        }
