from typing import List, Dict, Tuple, Set
from src.data.schema import Course, StudentProfile, DegreeRequirements

def _by_id(catalog: List[Course]) -> Dict[str, Course]:
    return {c.id: c for c in catalog}

def check_prereqs(plan_ids: List[str], taken: Set[str], prereq_map: Dict[str, List[str]]) -> List[str]:
    errors = []
    for cid in plan_ids:
        missing = [p for p in prereq_map.get(cid, []) if p not in taken]
        if missing:
            errors.append(f"{cid} missing {missing}")
    return errors

def check_credit_cap(plan_ids: List[str], catalog_by_id: Dict[str, Course], cap: int) -> Tuple[bool, int]:
    total = sum(catalog_by_id[cid].credits for cid in plan_ids)
    return (total <= cap, total)

def check_no_duplicates(plan_ids: List[str]) -> bool:
    return len(plan_ids) == len(set(plan_ids))

def check_time_conflicts(plan_ids: List[str], catalog_by_id: Dict[str, Course]) -> List[Tuple[str,str,str]]:
    seen = {}
    conflicts = []
    for cid in plan_ids:
        ts = catalog_by_id[cid].timeslot
        if ts in seen:
            conflicts.append((seen[ts], cid, ts))
        else:
            seen[ts] = cid
    return conflicts

def check_degree_rules(plan_ids: List[str], taken: Set[str], catalog_by_id: Dict[str, Course], rules: DegreeRequirements) -> Dict:
    all_ids = set(plan_ids) | set(taken)
    cs_count = sum(1 for x in all_ids if catalog_by_id.get(x, None) and catalog_by_id[x].dept == "CS")
    math_count = sum(1 for x in all_ids if catalog_by_id.get(x, None) and catalog_by_id[x].dept == "MATH")
    per_semester_cs = sum(1 for x in plan_ids if catalog_by_id[x].dept == "CS")
    per_semester_math = sum(1 for x in plan_ids if catalog_by_id[x].dept == "MATH")
    errors = []
    if per_semester_cs < rules.per_semester_min_cs:
        errors.append(f"need >= {rules.per_semester_min_cs} CS this semester")
    if per_semester_math < rules.per_semester_min_math:
        errors.append(f"need >= {rules.per_semester_min_math} MATH this semester")
    return {"cs_total": cs_count, "math_total": math_count, "per_semester_errors": errors}

def validate_plan(plan_ids: List[str], profile: StudentProfile, catalog: List[Course], rules: DegreeRequirements) -> Dict:
    by_id = _by_id(catalog)
    prereq_map = {c.id: c.prereqs for c in catalog}
    taken = set(profile.taken)

    errs = {"prereqs": [], "credit": [], "dup": [], "time": [], "degree": []}

    errs["prereqs"] = check_prereqs(plan_ids, taken, prereq_map)
    ok_credit, total_credits = check_credit_cap(plan_ids, by_id, profile.credit_cap)
    if not ok_credit:
        errs["credit"].append("credit cap exceeded")
    if not check_no_duplicates(plan_ids):
        errs["dup"].append("duplicate courses")
    time_conf = check_time_conflicts(plan_ids, by_id)
    if time_conf:
        errs["time"].extend([f"{a}~{b}@{ts}" for (a,b,ts) in time_conf])
    deg = check_degree_rules(plan_ids, taken, by_id, rules)
    if deg["per_semester_errors"]:
        errs["degree"].extend(deg["per_semester_errors"])

    valid = all(len(v)==0 for v in errs.values())
    return {"valid": valid, "total_credits": total_credits, "errors": errs}
