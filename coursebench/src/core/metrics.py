def compute_metrics(v: dict) -> dict:
    valid = int(v["valid"])
    total = v["total_credits"]
    cap = v["profile"]["credit_cap"]
    wasted = max(0, cap - total)
    errs = v["errors"]
    return dict(
        valid=valid,
        total_credits=total,
        wasted_slots=wasted,
        e_prereq=len(errs["prereqs"]),
        e_credit=len(errs["credit"]),
        e_dup=len(errs["dup"]),
        e_time=len(errs["time"]),
        e_degree=len(errs["degree"]),
    )
