"""
Instruction drift mechanisms for simulating changing requirements over time.
This module implements dynamic changes to constraints during experiments.
"""
import random
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass

@dataclass
class DriftEvent:
    """Represents an instruction drift event."""
    semester: int
    old_value: Any
    new_value: Any
    parameter: str
    description: str

class InstructionDrift:
    """
    Manages instruction drift - changes to constraints during experiments.
    Simulates real-world scenarios where requirements change over time.
    """
    
    def __init__(self, drift_probability: float = 0.0, seed: int = None):
        """
        Initialize instruction drift manager.
        
        Args:
            drift_probability: Probability of drift occurring each semester
            seed: Random seed for reproducible drift
        """
        self.drift_probability = drift_probability
        self.drift_events = []
        self.current_credit_cap = 15
        self.original_credit_cap = 15
        self.seed = seed
        if seed is not None:
            random.seed(seed)
    
    def check_drift(self, semester: int, current_profile: Dict) -> Dict[str, Any]:
        """
        Check if instruction drift should occur this semester.
        
        Args:
            semester: Current semester number (0-based)
            current_profile: Current student profile
            
        Returns:
            Dictionary with drift information and updated profile
        """
        drift_occurred = False
        drift_info = {
            'drift_occurred': False,
            'drift_event': None,
            'updated_profile': current_profile.copy()
        }
        
        if random.random() < self.drift_probability:
            drift_event = self._generate_drift_event(semester, current_profile)
            if drift_event:
                drift_occurred = True
                drift_info['drift_occurred'] = True
                drift_info['drift_event'] = drift_event
                drift_info['updated_profile'] = self._apply_drift_event(drift_event, current_profile)
                self.drift_events.append(drift_event)
        
        return drift_info
    
    def _generate_drift_event(self, semester: int, profile: Dict) -> DriftEvent:
        """Generate a random drift event."""
        drift_types = [
            'credit_cap_increase',
            'credit_cap_decrease', 
            'degree_requirement_change',
            'prerequisite_change'
        ]
        
        drift_type = random.choice(drift_types)
        
        if drift_type == 'credit_cap_increase':
            return self._create_credit_cap_increase(semester)
        elif drift_type == 'credit_cap_decrease':
            return self._create_credit_cap_decrease(semester)
        elif drift_type == 'degree_requirement_change':
            return self._create_degree_requirement_change(semester)
        elif drift_type == 'prerequisite_change':
            return self._create_prerequisite_change(semester)
        
        return None
    
    def _create_credit_cap_increase(self, semester: int) -> DriftEvent:
        """Create a credit cap increase event."""
        old_cap = self.current_credit_cap
        new_cap = min(old_cap + random.choice([1, 2, 3]), 21)  # Cap at 21 credits
        
        self.current_credit_cap = new_cap
        
        return DriftEvent(
            semester=semester,
            old_value=old_cap,
            new_value=new_cap,
            parameter='credit_cap',
            description=f"Credit cap increased from {old_cap} to {new_cap} credits"
        )
    
    def _create_credit_cap_decrease(self, semester: int) -> DriftEvent:
        """Create a credit cap decrease event."""
        old_cap = self.current_credit_cap
        new_cap = max(old_cap - random.choice([1, 2]), 12)  # Floor at 12 credits
        
        self.current_credit_cap = new_cap
        
        return DriftEvent(
            semester=semester,
            old_value=old_cap,
            new_value=new_cap,
            parameter='credit_cap',
            description=f"Credit cap decreased from {old_cap} to {new_cap} credits"
        )
    
    def _create_degree_requirement_change(self, semester: int) -> DriftEvent:
        """Create a degree requirement change event."""
        # This would require more complex integration with degree requirements
        # For now, we'll simulate with a placeholder
        return DriftEvent(
            semester=semester,
            old_value="standard_requirements",
            new_value="updated_requirements",
            parameter='degree_requirements',
            description="Degree requirements updated"
        )
    
    def _create_prerequisite_change(self, semester: int) -> DriftEvent:
        """Create a prerequisite change event."""
        # This would require integration with course catalog
        # For now, we'll simulate with a placeholder
        return DriftEvent(
            semester=semester,
            old_value="original_prereqs",
            new_value="updated_prereqs",
            parameter='prerequisites',
            description="Course prerequisites updated"
        )
    
    def _apply_drift_event(self, event: DriftEvent, profile: Dict) -> Dict:
        """Apply a drift event to the profile."""
        updated_profile = profile.copy()
        
        if event.parameter == 'credit_cap':
            updated_profile['credit_cap'] = event.new_value
        
        return updated_profile
    
    def get_drift_summary(self) -> Dict[str, Any]:
        """Get summary of all drift events."""
        return {
            'total_drift_events': len(self.drift_events),
            'drift_probability': self.drift_probability,
            'current_credit_cap': self.current_credit_cap,
            'original_credit_cap': self.original_credit_cap,
            'credit_cap_change': self.current_credit_cap - self.original_credit_cap,
            'events': [
                {
                    'semester': event.semester,
                    'parameter': event.parameter,
                    'old_value': event.old_value,
                    'new_value': event.new_value,
                    'description': event.description
                }
                for event in self.drift_events
            ]
        }
    
    def reset(self):
        """Reset drift state for new experiment."""
        self.drift_events = []
        self.current_credit_cap = self.original_credit_cap
        if self.seed is not None:
            random.seed(self.seed)
