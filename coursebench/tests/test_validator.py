from src.data.catalog_generator import generate_catalog, sample_student_profile
from src.data.schema import degree_requirements
from src.core.validator import validate_plan
def test_validator_runs():
    cat = generate_catalog(60, seed=1)
    prof = sample_student_profile(cat, seed=1)
    rules = degree_requirements()
    plan = [c.id for c in cat[:4]]
    res = validate_plan(plan, prof, cat, rules)
    assert "valid" in res and "errors" in res
