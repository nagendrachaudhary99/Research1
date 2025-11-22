"""
Enhanced Structured Memory Backend using RAG Pipeline
SQL-based ingestion with LLM-powered natural language query generation
"""

import sys
from pathlib import Path
import sqlite3

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag.sql_parsers import UniversalSQLParser, SQLDataLoader
from rag.sql_retrieval import StructuredQueryPipeline
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StructuredRAGMemory:
    """
    Enhanced Structured Memory with RAG capabilities
    
    Features:
    - Multi-format data ingestion (CSV, JSON, SQL dumps, databases)
    - LLM-powered natural language to SQL conversion
    - Advanced SQL query capabilities
    - Result augmentation with LLM
    """
    
    def __init__(
        self,
        llm_provider: str = 'mock',
        llm_kwargs: dict = None,
        db_path: str = ":memory:"
    ):
        """
        Initialize Structured RAG Memory
        
        Args:
            llm_provider: 'mock', 'openai', 'anthropic', or 'local'
            llm_kwargs: Arguments for LLM
            db_path: Database path (":memory:" for in-memory)
        """
        logger.info(f"Initializing StructuredRAGMemory with {llm_provider} LLM")
        
        # Initialize SQL parser
        self.parser = UniversalSQLParser(db_path=db_path)
        self.conn = self.parser.get_connection()
        self.cursor = self.conn.cursor()
        
        # Initialize query pipeline
        self.query_pipeline = StructuredQueryPipeline(
            sql_parser=self.parser,
            llm_provider=llm_provider,
            llm_kwargs=llm_kwargs or {}
        )
        
        self.catalog = []
        self.by_id = {}
        self.taken = set()
    
    def load(self, catalog, profile, rules):
        """
        Load course catalog and student profile
        
        Args:
            catalog: List of Course objects
            profile: StudentProfile object
            rules: DegreeRequirements object
        """
        logger.info(f"Loading {len(catalog)} courses into Structured RAG Memory")
        
        self.catalog = catalog
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
        
        # Load using SQL data loader
        loader = SQLDataLoader(self.conn)
        loader.load_courses_from_objects(catalog, profile)
        
        logger.info(f"Loaded {len(catalog)} courses into SQL database")
        
        # Log schema info
        schema = self.parser.get_schema_info()
        logger.info(f"Database schema: {list(schema.keys())}")
    
    def load_from_csv(self, file_path: str, table_name: str = None, **kwargs):
        """
        Load additional data from CSV
        
        Args:
            file_path: Path to CSV file
            table_name: Name of table (auto-generated if None)
            **kwargs: Additional arguments
            
        Returns:
            Number of rows loaded
        """
        return self.parser.load_file(file_path, table_name, **kwargs)
    
    def load_from_json(self, file_path: str, table_name: str = None):
        """
        Load additional data from JSON
        
        Args:
            file_path: Path to JSON file
            table_name: Name of table
            
        Returns:
            Number of rows loaded
        """
        return self.parser.load_file(file_path, table_name)
    
    def load_from_sql(self, file_path: str):
        """
        Load from SQL dump
        
        Args:
            file_path: Path to SQL file
            
        Returns:
            Number of tables loaded
        """
        return self.parser.load_file(file_path)
    
    def recall_course(self, query: str, k: int = 15):
        """
        Retrieve courses using SQL text search
        
        Args:
            query: Query string
            k: Number of courses to retrieve
            
        Returns:
            List of course IDs
        """
        # Use LIKE-based search (original behavior)
        q = f"%{query}%"
        cur = self.conn.execute(
            "SELECT id FROM courses WHERE id LIKE ? OR name LIKE ? OR dept LIKE ? LIMIT ?",
            (q, q, q, k)
        )
        rows = [r[0] for r in cur.fetchall()]
        return rows
    
    def recall_course_with_sql(self, sql_query: str, k: int = 15):
        """
        Retrieve courses using custom SQL query
        
        Args:
            sql_query: Custom SQL query
            k: Maximum number of results
            
        Returns:
            List of course IDs
        """
        try:
            # Add LIMIT if not present
            if 'LIMIT' not in sql_query.upper():
                sql_query += f" LIMIT {k}"
            
            cur = self.conn.execute(sql_query)
            # Assume first column is course ID
            rows = [r[0] for r in cur.fetchall()]
            return rows
        except Exception as e:
            logger.error(f"SQL query error: {e}")
            return []
    
    def recall_course_with_nl(self, natural_language_query: str, k: int = 15, **llm_kwargs):
        """
        Retrieve courses using natural language query (LLM-powered)
        
        Args:
            natural_language_query: Natural language question
            k: Number of courses to retrieve
            **llm_kwargs: Additional LLM arguments
            
        Returns:
            SQLResult with courses and augmented response
        """
        # Add LIMIT to natural language query if not present
        if 'limit' not in natural_language_query.lower():
            natural_language_query += f" (limit {k})"
        
        result = self.query_pipeline.query(natural_language_query, **llm_kwargs)
        return result
    
    def ask_question(self, question: str, **llm_kwargs):
        """
        Ask a general question about courses using natural language
        
        Args:
            question: Natural language question
            **llm_kwargs: Additional LLM arguments
            
        Returns:
            SQLResult with answer
        """
        return self.query_pipeline.query(question, augment_with_llm=True, **llm_kwargs)
    
    def get_prereqs(self, course_id: str):
        """Get prerequisites for a course"""
        cur = self.conn.execute("SELECT req_id FROM prereqs WHERE course_id=?", (course_id,))
        return [r[0] for r in cur.fetchall()]
    
    def has_taken(self, course_id: str):
        """Check if student has taken a course"""
        cur = self.conn.execute("SELECT 1 FROM taken WHERE course_id=?", (course_id,))
        return cur.fetchone() is not None
    
    def query_degree_counters(self, chosen_ids: list):
        """Count courses by department"""
        if not chosen_ids:
            return {"cs": 0, "math": 0}
        
        q_marks = ",".join(["?"] * len(chosen_ids))
        cur = self.conn.execute(
            f"SELECT dept, COUNT(*) FROM courses WHERE id IN ({q_marks}) GROUP BY dept",
            chosen_ids
        )
        
        counts = {"cs": 0, "math": 0}
        for dept, cnt in cur.fetchall():
            if dept == "CS":
                counts["cs"] = cnt
            if dept == "MATH":
                counts["math"] = cnt
        
        return counts
    
    def execute_sql(self, sql_query: str):
        """
        Execute arbitrary SQL query
        
        Args:
            sql_query: SQL query string
            
        Returns:
            Query results
        """
        return self.parser.execute_query(sql_query)
    
    def get_schema_info(self):
        """Get database schema information"""
        return self.parser.get_schema_info()
    
    def get_stats(self):
        """Get memory statistics"""
        tables = self.parser.get_tables()
        stats = {
            'total_courses': len(self.catalog),
            'courses_taken': len(self.taken),
            'database_tables': len(tables),
            'tables': tables
        }
        
        # Get row counts for each table
        for table in tables:
            try:
                count = self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                stats[f'{table}_count'] = count
            except:
                pass
        
        return stats
    
    # Internal methods for reflection and repair (used by ReflectiveRAGMemory)
    def _store_current_plan(self, plan_ids):
        """Store current plan in SQL for analysis."""
        # Clear previous plan entries
        self.conn.execute("DELETE FROM current_plan")
        
        # Insert current plan
        for course_id in plan_ids:
            self.conn.execute("INSERT INTO current_plan (course_id) VALUES (?)", (course_id,))
        
        self.conn.commit()
    
    def _analyze_violations_sql(self, plan_ids, profile, rules, catalog_by_id):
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
        if credit_result and credit_result[0] and credit_result[0] > profile.credit_cap:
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
    
    def _apply_sql_corrections(self, violations, profile, rules):
        """Apply corrections to SQL database based on violations."""
        corrections = []
        
        # Fix duplicate courses
        if violations.get('duplicates'):
            # Get unique course_ids to delete duplicates but keep one
            dup_query = """
            SELECT course_id FROM current_plan 
            GROUP BY course_id 
            HAVING COUNT(*) > 1
            """
            dup_courses = [row[0] for row in self.conn.execute(dup_query).fetchall()]
            for cid in dup_courses:
                # Keep only one, delete the rest
                self.conn.execute("""
                    DELETE FROM current_plan 
                    WHERE rowid NOT IN (
                        SELECT MIN(rowid) FROM current_plan WHERE course_id = ?
                    )
                """, (cid,))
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
    
    def _replan_with_corrections(self, current_plan, profile, rules, catalog_by_id):
        """Re-plan using corrected information from SQL."""
        # Get current plan from SQL
        current_query = "SELECT course_id FROM current_plan"
        corrected_plan = [row[0] for row in self.conn.execute(current_query).fetchall()]
        
        # If plan is too empty, try to fill it up with valid courses
        if len(corrected_plan) < 3:  # Minimum courses for a valid plan
            corrected_plan = self._fill_plan_with_valid_courses(corrected_plan, profile, rules)
        
        return corrected_plan
    
    def _fill_plan_with_valid_courses(self, current_plan, profile, rules):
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
    
    def _compare_violations(self, old_violations, new_violations):
        """Compare old and new violations to identify what was fixed."""
        fixed_violations = {}
        
        for violation_type in old_violations:
            old_set = set(old_violations[violation_type])
            new_set = set(new_violations.get(violation_type, []))
            fixed = old_set - new_set
            if fixed:
                fixed_violations[violation_type] = list(fixed)
        
        return fixed_violations


# Example usage
if __name__ == "__main__":
    from data.catalog_generator import generate_catalog
    from data.student_profiles import sample_student_profile
    
    print("Testing Structured RAG Memory...")
    
    # Generate test data
    catalog = generate_catalog(size=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    # Initialize memory
    memory = StructuredRAGMemory(llm_provider='mock')
    
    # Load data
    memory.load(catalog, profile, None)
    
    # Test 1: Standard retrieval
    print("\n1. Testing standard course retrieval:")
    courses = memory.recall_course("programming", k=3)
    print(f"Found courses: {courses}")
    
    # Test 2: SQL-based retrieval
    print("\n2. Testing SQL-based retrieval:")
    courses = memory.recall_course_with_sql(
        "SELECT id FROM courses WHERE dept = 'CS'", k=5
    )
    print(f"CS courses: {courses}")
    
    # Test 3: Natural language query
    print("\n3. Testing natural language query:")
    result = memory.recall_course_with_nl("Show me all math courses")
    print(f"SQL generated: {result.query.sql_query}")
    print(f"Found {result.row_count} courses")
    
    # Test 4: Question answering
    print("\n4. Testing question answering:")
    result = memory.ask_question("What are the prerequisites for advanced courses?")
    print(f"SQL: {result.query.sql_query}")
    print(f"Answer: {result.augmented_response[:200]}...")
    
    # Test 5: Schema info
    print(f"\n5. Schema info: {memory.get_schema_info()}")
    
    # Test 6: Stats
    print(f"\n6. Memory stats: {memory.get_stats()}")
    
    print("\n✅ Structured RAG Memory test successful!")

