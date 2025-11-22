from src.data.catalog_generator import generate_catalog
def test_no_cycles_by_construction():
    cat = generate_catalog(100, seed=3)
    # prereqs always from lower-numbered courses in same dept, so no cycles
    ok = True
    for c in cat:
        for p in c.prereqs:
            pc = next(x for x in cat if x.id==p)
            assert pc.dept == c.dept and pc.number < c.number
    assert ok
