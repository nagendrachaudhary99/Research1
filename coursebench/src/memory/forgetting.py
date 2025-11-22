"""
Forgetting mechanisms for simulating memory degradation over time.
This module implements forgetting for non-structured memory backends.
"""
import random
from typing import List, Dict, Set, Any
from .base import MemoryBackend

class ForgettingWrapper:
    """
    Wrapper that adds forgetting behavior to any memory backend.
    Simulates memory degradation by randomly deleting stored facts.
    """
    
    def __init__(self, backend: MemoryBackend, forgetting_rate: float = 0.0):
        """
        Initialize forgetting wrapper.
        
        Args:
            backend: The underlying memory backend
            forgetting_rate: Fraction of facts to forget per semester (0.0-1.0)
        """
        self.backend = backend
        self.forgetting_rate = forgetting_rate
        self.stored_facts = set()
        self.forgotten_facts = set()
        self.repair_attempts = 0
        self.repair_successes = 0
    
    def load(self, catalog: List[dict], profile: dict, rules: dict) -> None:
        """Load data and initialize stored facts."""
        self.backend.load(catalog, profile, rules)
        
        # Initialize stored facts for forgetting tracking
        self.stored_facts = set()
        for course in catalog:
            # Handle both dict and Course object formats
            if hasattr(course, 'id'):
                course_id = course.id
                prereqs = course.prereqs if hasattr(course, 'prereqs') else []
            else:
                course_id = course['id']
                prereqs = course.get('prereqs', [])
            
            self.stored_facts.add(f"course:{course_id}")
            for prereq in prereqs:
                self.stored_facts.add(f"prereq:{course_id}:{prereq}")
        
        # Handle both dict and StudentProfile object formats
        if hasattr(profile, 'taken'):
            taken_courses = profile.taken
        else:
            taken_courses = profile.get('taken', [])
        
        for taken_course in taken_courses:
            self.stored_facts.add(f"taken:{taken_course}")
    
    def recall_course(self, query: str, k: int = 15) -> List[str]:
        """Recall courses with potential forgetting effects."""
        result = self.backend.recall_course(query, k)
        
        # Apply forgetting to recalled results
        if self.forgetting_rate > 0.0:
            result = self._apply_forgetting_to_recall(result)
        
        return result
    
    def get_prereqs(self, course_id: str) -> List[str]:
        """Get prerequisites with potential forgetting effects."""
        prereqs = self.backend.get_prereqs(course_id)
        
        # Apply forgetting to prerequisites
        if self.forgetting_rate > 0.0:
            prereqs = self._apply_forgetting_to_prereqs(course_id, prereqs)
        
        return prereqs
    
    def has_taken(self, course_id: str) -> bool:
        """Check if course was taken with potential forgetting effects."""
        result = self.backend.has_taken(course_id)
        
        # Apply forgetting to taken courses
        if self.forgetting_rate > 0.0:
            result = self._apply_forgetting_to_taken(course_id, result)
        
        return result
    
    def query_degree_counters(self, chosen_ids: List[str]) -> Dict[str, int]:
        """Query degree counters (not affected by forgetting)."""
        return self.backend.query_degree_counters(chosen_ids)
    
    def apply_forgetting(self, seed: int = None) -> Dict[str, Any]:
        """
        Apply forgetting to stored facts.
        
        Args:
            seed: Random seed for reproducible forgetting
            
        Returns:
            Dictionary with forgetting statistics
        """
        if seed is not None:
            random.seed(seed)
        
        if self.forgetting_rate <= 0.0:
            return {
                'facts_forgotten': 0,
                'forgetting_rate': 0.0,
                'remaining_facts': len(self.stored_facts)
            }
        
        # Calculate how many facts to forget
        num_to_forget = int(len(self.stored_facts) * self.forgetting_rate)
        
        # Randomly select facts to forget
        facts_to_forget = random.sample(list(self.stored_facts), 
                                      min(num_to_forget, len(self.stored_facts)))
        
        # Move facts from stored to forgotten
        for fact in facts_to_forget:
            self.stored_facts.discard(fact)
            self.forgotten_facts.add(fact)
        
        return {
            'facts_forgotten': len(facts_to_forget),
            'forgetting_rate': self.forgetting_rate,
            'remaining_facts': len(self.stored_facts),
            'total_forgotten': len(self.forgotten_facts)
        }
    
    def attempt_repair(self, failed_constraints: List[str]) -> Dict[str, Any]:
        """
        Attempt to repair failed constraints by recovering forgotten facts.
        
        Args:
            failed_constraints: List of constraint violations
            
        Returns:
            Dictionary with repair attempt results
        """
        self.repair_attempts += 1
        repaired_constraints = []
        
        for constraint in failed_constraints:
            # Try to recover relevant forgotten facts
            if "missing prereq" in constraint.lower():
                # Attempt to recover prerequisite information
                if self._repair_prereq_constraint(constraint):
                    repaired_constraints.append(constraint)
        
        if repaired_constraints:
            self.repair_successes += 1
        
        return {
            'attempted_repairs': len(failed_constraints),
            'successful_repairs': len(repaired_constraints),
            'repair_success_rate': self.repair_successes / self.repair_attempts if self.repair_attempts > 0 else 0.0,
            'total_attempts': self.repair_attempts,
            'total_successes': self.repair_successes
        }
    
    def _apply_forgetting_to_recall(self, recalled_courses: List[str]) -> List[str]:
        """Apply forgetting to recalled courses."""
        forgotten_courses = []
        for course_id in recalled_courses:
            fact_key = f"course:{course_id}"
            if fact_key not in self.forgotten_facts:
                forgotten_courses.append(course_id)
        return forgotten_courses
    
    def _apply_forgetting_to_prereqs(self, course_id: str, prereqs: List[str]) -> List[str]:
        """Apply forgetting to prerequisites."""
        forgotten_prereqs = []
        for prereq in prereqs:
            fact_key = f"prereq:{course_id}:{prereq}"
            if fact_key not in self.forgotten_facts:
                forgotten_prereqs.append(prereq)
        return forgotten_prereqs
    
    def _apply_forgetting_to_taken(self, course_id: str, was_taken: bool) -> bool:
        """Apply forgetting to taken course information."""
        fact_key = f"taken:{course_id}"
        if fact_key in self.forgotten_facts:
            return False  # Forgot that the course was taken
        return was_taken
    
    def _repair_prereq_constraint(self, constraint: str) -> bool:
        """Attempt to repair a prerequisite constraint violation."""
        # Simple repair: move some forgotten prereq facts back to stored
        prereq_facts = [fact for fact in self.forgotten_facts if fact.startswith("prereq:")]
        if prereq_facts:
            # Recover one random prerequisite fact
            recovered_fact = random.choice(prereq_facts)
            self.forgotten_facts.discard(recovered_fact)
            self.stored_facts.add(recovered_fact)
            return True
        return False
    
    def get_forgetting_stats(self) -> Dict[str, Any]:
        """Get comprehensive forgetting statistics."""
        return {
            'forgetting_rate': self.forgetting_rate,
            'stored_facts': len(self.stored_facts),
            'forgotten_facts': len(self.forgotten_facts),
            'repair_attempts': self.repair_attempts,
            'repair_successes': self.repair_successes,
            'repair_success_rate': self.repair_successes / self.repair_attempts if self.repair_attempts > 0 else 0.0
        }
