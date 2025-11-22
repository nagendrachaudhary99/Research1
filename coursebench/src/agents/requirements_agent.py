from src.data.schema import DegreeRequirements, StudentProfile, Course
from typing import Dict, List

def expand_rules(profile: StudentProfile, rules: DegreeRequirements, catalog_by_id: Dict[str, Course]) -> Dict:
    """Compute how many CS/MATH we still need this semester given rules."""
    need = {"cs": rules.per_semester_min_cs, "math": rules.per_semester_min_math}
    # We don't reduce needs by 'taken' because these are per-semester requirements.
    return need
