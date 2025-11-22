"""
Enhanced Reflective Memory RAG Pipeline
Combines Vector RAG + Structured RAG + LLM-powered Self-Reflection + Self-Repair
"""

import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from memory.vector_rag import VectorRAGMemory
from memory.structured_rag import StructuredRAGMemory
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReflectiveRAGMemory:
    """
    Most Advanced Memory System - Combines All Capabilities:
    
    1. Vector RAG: Semantic search, multi-format ingestion, embeddings
    2. Structured RAG: SQL database, natural language to SQL, complex queries
    3. LLM-Powered Reflection: Intelligent violation detection and explanation
    4. LLM-Powered Repair: Smart plan corrections and suggestions
    """
    
    def __init__(
        self,
        embedder_type: str = 'tfidf',
        vector_store_type: str = 'inmemory',
        llm_provider: str = 'mock',
        embedder_kwargs: dict = None,
        vector_store_kwargs: dict = None,
        llm_kwargs: dict = None,
        db_path: str = ":memory:",
        top_k: int = 15
    ):
        """
        Initialize Reflective RAG Memory
        
        Args:
            embedder_type: Type of embedder for vector memory
            vector_store_type: Type of vector store
            llm_provider: LLM provider for reflection and repair
            embedder_kwargs: Embedder arguments
            vector_store_kwargs: Vector store arguments
            llm_kwargs: LLM arguments
            db_path: Database path for structured memory
            top_k: Number of results to retrieve
        """
        logger.info("Initializing ReflectiveRAGMemory - Most advanced memory system")
        
        # Initialize Vector Memory
        logger.info("  → Initializing Vector RAG Memory...")
        self.vector_memory = VectorRAGMemory(
            embedder_type=embedder_type,
            vector_store_type=vector_store_type,
            llm_provider=llm_provider,
            embedder_kwargs=embedder_kwargs,
            vector_store_kwargs=vector_store_kwargs,
            llm_kwargs=llm_kwargs,
            top_k=top_k
        )
        
        # Initialize Structured Memory
        logger.info("  → Initializing Structured RAG Memory...")
        self.structured_memory = StructuredRAGMemory(
            llm_provider=llm_provider,
            llm_kwargs=llm_kwargs,
            db_path=db_path
        )
        
        # Reflection and repair tracking
        self.reflection_history = []
        self.repair_stats = {
            'total_reflections': 0,
            'total_violations_found': 0,
            'total_violations_fixed': 0,
            'repair_attempts': 0,
            'successful_repairs': 0,
            'reflection_cycles': 0,
            'llm_reflections': 0,
            'llm_repairs': 0
        }
        
        self.current_plan = []
        self.current_violations = {}
        
        # Store LLM provider for reflection/repair
        self.llm_provider = llm_provider
        self.llm = self.vector_memory.retrieval.llm  # Reuse LLM from vector memory
        
        logger.info("✅ ReflectiveRAGMemory initialized successfully!")
    
    def load(self, catalog, profile, rules):
        """Load data into both vector and structured memory"""
        logger.info(f"Loading {len(catalog)} courses into Reflective RAG Memory")
        
        # Load into vector memory
        self.vector_memory.load(catalog, profile, rules)
        
        # Load into structured memory
        self.structured_memory.load(catalog, profile, rules)
        
        # Store references
        self.catalog = catalog
        self.profile = profile
        self.rules = rules
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
        
        logger.info("✅ Data loaded into both vector and structured memory")
    
    def recall_course(self, query: str, k: int = 15, mode: str = 'hybrid'):
        """
        Retrieve courses using hybrid approach
        
        Args:
            query: Query string
            k: Number of courses to retrieve
            mode: 'vector', 'structured', or 'hybrid' (default)
            
        Returns:
            List of course IDs
        """
        if mode == 'vector':
            return self.vector_memory.recall_course(query, k)
        elif mode == 'structured':
            return self.structured_memory.recall_course(query, k)
        else:  # hybrid
            # Try structured first (exact matching)
            structured_results = self.structured_memory.recall_course(query, k)
            
            # If empty, fall back to vector (semantic search)
            if not structured_results:
                return self.vector_memory.recall_course(query, k)
            
            return structured_results
    
    def recall_course_with_llm(self, query: str, k: int = 15, **llm_kwargs):
        """
        Retrieve courses with LLM augmentation
        Uses both vector and structured memory for richer context
        """
        # Get results from both memories
        vector_result = self.vector_memory.recall_course_with_llm(query, k, **llm_kwargs)
        
        # Also get SQL-based result for structured data
        try:
            sql_result = self.structured_memory.recall_course_with_nl(query, k, **llm_kwargs)
        except:
            sql_result = None
        
        # Combine and return best result
        return {
            'vector_result': vector_result,
            'sql_result': sql_result,
            'combined_courses': self._merge_results(vector_result, sql_result, k)
        }
    
    def _merge_results(self, vector_result, sql_result, k: int) -> List[str]:
        """Merge results from vector and SQL queries"""
        courses = []
        
        # Get courses from vector context
        if hasattr(vector_result, 'context') and vector_result.context:
            for meta in vector_result.context.metadata:
                course_id = meta.get('course_id')
                if course_id and course_id not in courses:
                    courses.append(course_id)
        
        # Get courses from SQL results
        if sql_result and sql_result.results:
            for row in sql_result.results:
                if row and row[0] not in courses:
                    courses.append(row[0])
        
        return courses[:k]
    
    def self_reflect(
        self,
        plan_ids: List[str],
        use_llm: bool = True,
        **llm_kwargs
    ) -> Dict[str, Any]:
        """
        Perform intelligent self-reflection using both SQL analysis and LLM
        
        Args:
            plan_ids: Current planned course IDs
            use_llm: Whether to use LLM for additional reflection
            **llm_kwargs: LLM arguments
            
        Returns:
            Comprehensive reflection report with violations and insights
        """
        self.repair_stats['total_reflections'] += 1
        self.current_plan = plan_ids.copy()
        
        logger.info(f"🔍 Self-reflecting on plan with {len(plan_ids)} courses...")
        
        # Store plan in SQL
        self.structured_memory._store_current_plan(plan_ids)
        
        # SQL-based violation detection (precise, rule-based)
        violations = self.structured_memory._analyze_violations_sql(
            plan_ids, self.profile, self.rules, self.by_id
        )
        self.current_violations = violations
        
        # Count total violations
        total_violations = sum(len(v) for v in violations.values())
        self.repair_stats['total_violations_found'] += total_violations
        
        reflection_result = {
            'plan_id': len(self.reflection_history),
            'original_plan': plan_ids.copy(),
            'violations_sql': violations,
            'violation_count': total_violations,
            'reflection_timestamp': self.repair_stats['total_reflections']
        }
        
        # LLM-powered reflection (adds context and explanation)
        if use_llm and total_violations > 0:
            self.repair_stats['llm_reflections'] += 1
            llm_reflection = self._llm_reflect(plan_ids, violations, **llm_kwargs)
            reflection_result['llm_analysis'] = llm_reflection
        
        self.reflection_history.append(reflection_result)
        
        logger.info(f"✅ Reflection complete: {total_violations} violations found")
        
        return reflection_result
    
    def _llm_reflect(
        self,
        plan_ids: List[str],
        violations: Dict[str, List[str]],
        **llm_kwargs
    ) -> Dict[str, Any]:
        """Use LLM to provide additional reflection and insights"""
        # Build context about the plan
        plan_str = self._format_plan_for_llm(plan_ids)
        violations_str = self._format_violations_for_llm(violations)
        
        prompt = f"""You are an academic advisor reviewing a student's course plan.

Current Course Plan:
{plan_str}

Detected Violations:
{violations_str}

Student Credit Cap: {self.profile.credit_cap}
Required CS Courses: {self.rules.per_semester_min_cs}
Required MATH Courses: {self.rules.per_semester_min_math}

Analyze this plan and provide:
1. Summary of the main issues
2. Prioritization of which violations to fix first
3. Suggestions for improvement
4. Any potential consequences if not fixed

Keep your response concise and actionable."""
        
        response, tokens = self.llm.generate(prompt, temperature=0.3, **llm_kwargs)
        
        return {
            'analysis': response.strip(),
            'tokens_used': tokens,
            'prompt': prompt
        }
    
    def self_repair(
        self,
        violations: Optional[Dict] = None,
        use_llm: bool = True,
        max_repair_cycles: int = 3,
        **llm_kwargs
    ) -> Tuple[List[str], Dict[str, Any]]:
        """
        Intelligent self-repair using SQL corrections and LLM suggestions
        
        Args:
            violations: Violations to repair (uses current if None)
            use_llm: Whether to use LLM for repair suggestions
            max_repair_cycles: Maximum repair attempts
            **llm_kwargs: LLM arguments
            
        Returns:
            Tuple of (repaired_plan, repair_report)
        """
        if violations is None:
            violations = self.current_violations
        
        self.repair_stats['repair_attempts'] += 1
        
        logger.info(f"🔧 Starting self-repair for {sum(len(v) for v in violations.values())} violations...")
        
        repair_report = {
            'repair_cycle': self.repair_stats['repair_attempts'],
            'violations_before': violations.copy(),
            'violations_fixed': {},
            'sql_corrections': [],
            'llm_suggestions': [],
            'replanning_attempts': 0,
            'success': False,
            'final_plan': self.current_plan.copy()
        }
        
        # Get LLM suggestions before repair (if enabled)
        if use_llm:
            self.repair_stats['llm_repairs'] += 1
            llm_suggestions = self._llm_repair_suggestions(violations, **llm_kwargs)
            repair_report['llm_suggestions'] = llm_suggestions
        
        # Repair cycle: SQL corrections + re-planning
        repaired_plan = self.current_plan.copy()
        
        for cycle in range(max_repair_cycles):
            if not any(violations.values()):
                break  # No violations left
            
            self.repair_stats['reflection_cycles'] += 1
            repair_report['replanning_attempts'] += 1
            
            # Apply SQL-based corrections
            sql_corrections = self.structured_memory._apply_sql_corrections(
                violations, self.profile, self.rules
            )
            repair_report['sql_corrections'].extend(sql_corrections)
            
            # Re-plan with corrections
            repaired_plan = self.structured_memory._replan_with_corrections(
                repaired_plan, self.profile, self.rules, self.by_id
            )
            
            # Re-analyze violations
            new_violations = self.structured_memory._analyze_violations_sql(
                repaired_plan, self.profile, self.rules, self.by_id
            )
            
            # Track fixes
            for violation_type in violations:
                old_set = set(violations.get(violation_type, []))
                new_set = set(new_violations.get(violation_type, []))
                fixed = old_set - new_set
                if fixed:
                    if violation_type not in repair_report['violations_fixed']:
                        repair_report['violations_fixed'][violation_type] = []
                    repair_report['violations_fixed'][violation_type].extend(fixed)
                    self.repair_stats['total_violations_fixed'] += len(fixed)
            
            violations = new_violations
        
        # Check success
        repair_report['success'] = not any(violations.values())
        repair_report['final_plan'] = repaired_plan
        repair_report['remaining_violations'] = violations
        
        if repair_report['success']:
            self.repair_stats['successful_repairs'] += 1
            logger.info("✅ Self-repair successful!")
        else:
            logger.warning(f"⚠️  Self-repair incomplete: {sum(len(v) for v in violations.values())} violations remain")
        
        return repaired_plan, repair_report
    
    def _llm_repair_suggestions(
        self,
        violations: Dict[str, List[str]],
        **llm_kwargs
    ) -> Dict[str, Any]:
        """Get LLM suggestions for repairing violations"""
        violations_str = self._format_violations_for_llm(violations)
        
        # Get available courses for context
        available_query = """
        SELECT c.id, c.name, c.dept, c.credits
        FROM courses c
        LEFT JOIN taken t ON c.id = t.course_id
        WHERE t.course_id IS NULL
        LIMIT 20
        """
        available_courses = self.structured_memory.execute_sql(available_query)
        available_str = "\n".join([f"  - {row[0]}: {row[1]} ({row[2]}, {row[3]} credits)" 
                                   for row in available_courses])
        
        prompt = f"""You are an academic advisor helping fix a student's course plan.

Detected Violations:
{violations_str}

Some Available Courses:
{available_str}

Credit Cap: {self.profile.credit_cap}
Requirements: {self.rules.per_semester_min_cs} CS, {self.rules.per_semester_min_math} MATH

Suggest specific actions to fix these violations. For each issue, provide:
1. The problem
2. Specific course(s) to add or remove
3. Reasoning

Be concrete and actionable."""
        
        response, tokens = self.llm.generate(prompt, temperature=0.5, **llm_kwargs)
        
        return {
            'suggestions': response.strip(),
            'tokens_used': tokens
        }
    
    def _format_plan_for_llm(self, plan_ids: List[str]) -> str:
        """Format plan for LLM consumption"""
        plan_lines = []
        for course_id in plan_ids:
            if course_id in self.by_id:
                course = self.by_id[course_id]
                plan_lines.append(
                    f"  - {course.id}: {course.name} ({course.dept}, {course.credits} credits, {course.timeslot})"
                )
        return "\n".join(plan_lines) if plan_lines else "  (empty plan)"
    
    def _format_violations_for_llm(self, violations: Dict[str, List[str]]) -> str:
        """Format violations for LLM consumption"""
        if not any(violations.values()):
            return "  No violations found."
        
        lines = []
        for v_type, v_list in violations.items():
            if v_list:
                lines.append(f"{v_type.upper()} ({len(v_list)}):")
                for v in v_list:
                    lines.append(f"  - {v}")
        
        return "\n".join(lines)
    
    def ask_question(self, question: str, mode: str = 'best', **llm_kwargs):
        """
        Ask questions using the best available method
        
        Args:
            question: Natural language question
            mode: 'vector', 'sql', or 'best' (tries both)
            **llm_kwargs: LLM arguments
        """
        if mode == 'vector':
            return self.vector_memory.ask_question(question, **llm_kwargs)
        elif mode == 'sql':
            return self.structured_memory.ask_question(question, **llm_kwargs)
        else:  # best
            # Try both and return the better one
            try:
                vector_answer = self.vector_memory.ask_question(question, **llm_kwargs)
            except:
                vector_answer = None
            
            try:
                sql_answer = self.structured_memory.ask_question(question, **llm_kwargs)
            except:
                sql_answer = None
            
            return {
                'vector_answer': vector_answer,
                'sql_answer': sql_answer
            }
    
    def get_prereqs(self, course_id: str):
        """Get prerequisites"""
        return self.structured_memory.get_prereqs(course_id)
    
    def has_taken(self, course_id: str):
        """Check if course taken"""
        return self.structured_memory.has_taken(course_id)
    
    def query_degree_counters(self, chosen_ids: list):
        """Count courses by department"""
        return self.structured_memory.query_degree_counters(chosen_ids)
    
    def get_stats(self):
        """Get comprehensive statistics"""
        vector_stats = self.vector_memory.get_stats()
        structured_stats = self.structured_memory.get_stats()
        
        return {
            **vector_stats,
            **structured_stats,
            **self.repair_stats,
            'memory_type': 'ReflectiveRAG',
            'has_vector': True,
            'has_structured': True,
            'has_reflection': True,
            'has_repair': True
        }
    
    def get_reflection_stats(self) -> Dict[str, Any]:
        """Get reflection and repair statistics"""
        return {
            **self.repair_stats,
            'repair_success_rate': self.repair_stats['successful_repairs'] / max(1, self.repair_stats['repair_attempts']),
            'average_violations_per_reflection': self.repair_stats['total_violations_found'] / max(1, self.repair_stats['total_reflections']),
            'average_fixes_per_repair': self.repair_stats['total_violations_fixed'] / max(1, self.repair_stats['repair_attempts']),
            'llm_usage_rate': self.repair_stats['llm_reflections'] / max(1, self.repair_stats['total_reflections'])
        }


# Example usage
if __name__ == "__main__":
    from data.catalog_generator import generate_catalog
    from data.student_profiles import sample_student_profile
    from data.degree_requirements import degree_requirements
    
    print("Testing Reflective RAG Memory...")
    
    # Generate test data
    catalog = generate_catalog(size=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    # Initialize memory
    memory = ReflectiveRAGMemory(
        embedder_type='tfidf',
        vector_store_type='inmemory',
        llm_provider='mock'
    )
    
    # Load data
    memory.load(catalog, profile, rules)
    
    # Test hybrid recall
    print("\n1. Testing hybrid course recall:")
    courses = memory.recall_course("programming courses", k=3, mode='hybrid')
    print(f"Found courses: {courses}")
    
    # Test reflection
    print("\n2. Testing self-reflection:")
    test_plan = courses + ["CS999", "CS999"]  # Add invalid and duplicate
    reflection = memory.self_reflect(test_plan, use_llm=False)
    print(f"Violations: {reflection['violation_count']}")
    
    # Test repair
    print("\n3. Testing self-repair:")
    repaired, report = memory.self_repair(use_llm=False)
    print(f"Repair success: {report['success']}")
    print(f"Final plan: {repaired}")
    
    # Test question answering
    print("\n4. Testing question answering:")
    answer = memory.ask_question("What CS courses are available?", mode='best')
    print(f"Answer keys: {answer.keys()}")
    
    # Get stats
    print(f"\n5. Memory stats:")
    stats = memory.get_stats()
    print(f"  Total reflections: {stats['total_reflections']}")
    print(f"  Violations found/fixed: {stats['total_violations_found']}/{stats['total_violations_fixed']}")
    
    print("\n✅ Reflective RAG Memory test successful!")

