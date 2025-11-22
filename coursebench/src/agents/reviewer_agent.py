from src.core.validator import validate_plan

def review(plan_ids, profile, by_id, rules):
    catalog = list(by_id.values())
    res = validate_plan(plan_ids, profile, catalog, rules)
    res["profile"] = {"credit_cap": profile.credit_cap, "taken": profile.taken}
    return res
