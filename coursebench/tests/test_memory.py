from src.data.catalog_generator import generate_catalog, sample_student_profile
from src.memory.vector import VectorMemory
from src.memory.structured import StructuredMemory

def test_vector_recall():
    cat = generate_catalog(40, seed=2)
    prof = sample_student_profile(cat, seed=2)
    m = VectorMemory(); m.load(cat, prof, {})
    out = m.recall_course("CS", k=5)
    assert len(out) > 0

def test_structured_prereqs_consistent():
    cat = generate_catalog(40, seed=5)
    prof = sample_student_profile(cat, seed=5)
    m = StructuredMemory(); m.load(cat, prof, {})
    any_id = cat[-1].id
    _ = m.get_prereqs(any_id)  # just ensure it runs
