"""
Solver Memory Backend: CP-SAT based optimal planning.
This backend uses OR-Tools CP-SAT solver to find optimal course schedules.
It serves as a 100% accuracy baseline for comparison with AI-based backends.
"""
import time
from typing import List, Dict
from baselines.solver_baseline import solve_semester_with_validation

class SolverMemory:
    """
    CP-SAT solver backend that provides optimal solutions.
    This is a non-LLM baseline with 100% accuracy.
    """
    
    def load(self, catalog, profile, rules):
        """Load catalog, profile, and rules for the solver."""
        self.catalog = catalog
        self.profile = profile
        self.rules = rules
        self.by_id = {c.id: c for c in catalog}
        self.taken = set(profile.taken)
    
    def recall_course(self, query: str, k: int = 15) -> List[str]:
        """
        For solver backend, we don't use semantic recall.
        Instead, we return all available courses that match basic criteria.
        """
        # Simple keyword matching for consistency with other backends
        query_lower = query.lower()
        matches = []
        
        for course in self.catalog:
            if (query_lower in course.id.lower() or 
                query_lower in course.name.lower() or 
                query_lower in course.dept.lower()):
                matches.append(course.id)
        
        return matches[:k] if matches else [c.id for c in self.catalog[:k]]
    
    def get_prereqs(self, course_id: str) -> List[str]:
        """Get prerequisites for a course."""
        return self.by_id[course_id].prereqs
    
    def has_taken(self, course_id: str) -> bool:
        """Check if a course has been taken."""
        return course_id in self.taken
    
    def query_degree_counters(self, chosen_ids: List[str]) -> Dict[str, int]:
        """Count courses by department."""
        counts = {"cs": 0, "math": 0}
        for course_id in chosen_ids:
            if course_id in self.by_id:
                dept = self.by_id[course_id].dept
                if dept == "CS":
                    counts["cs"] += 1
                elif dept == "MATH":
                    counts["math"] += 1
        return counts
    
    def solve_optimal_plan(self) -> Dict:
        """
        Solve for optimal course plan using CP-SAT.
        This is the core method that provides 100% accuracy.
        """
        result = solve_semester_with_validation(self.catalog, self.profile, self.rules)
        
        # Convert to experiment format
        return {
            'chosen': result['chosen'],
            'total_credits': result['total_credits'],
            'wasted_slots': result['wasted_slots'],
            'runtime': result['runtime'],
            'valid': result['valid'],
            'cs_count': result['cs_count'],
            'math_count': result['math_count'],
            'credit_ok': result['credit_ok'],
            'cs_ok': result['cs_ok'],
            'math_ok': result['math_ok'],
            'time_conflicts': result['time_conflicts'],
            'prereq_violations': result['prereq_violations'],
            'solver_status': result['solver_status']
        }
