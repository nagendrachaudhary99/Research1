from typing import List, Dict
from src.agents.prereq_agent import filter_eligible

WISHES = [
    "advanced CS core", "algorithms", "systems", "databases",
    "probability math", "linear algebra", "statistics", "software"
]

def propose_schedule(memory, profile, rules, by_id) -> List[str]:
    chosen: List[str] = []
    credits = 0
    need = {"cs": rules.per_semester_min_cs, "math": rules.per_semester_min_math}
    taken = set(profile.taken)

    # 1) Fill per-semester CS/MATH needs
    for q in WISHES:
        cands = memory.recall_course(q, k=20)
        elig, _ = filter_eligible(cands, memory, taken | set(chosen))
        for cid in elig:
            if cid in chosen or cid in taken: continue
            c = by_id[cid]
            # avoid time conflicts
            if any(by_id[cid].timeslot == by_id[x].timeslot for x in chosen): continue
            if credits + c.credits > profile.credit_cap: continue
            # prioritize meeting CS / MATH needs
            if c.dept == "CS" and need["cs"]>0:
                chosen.append(cid); credits += c.credits; need["cs"] -= 1
            elif c.dept == "MATH" and need["math"]>0:
                chosen.append(cid); credits += c.credits; need["math"] -= 1
            if credits >= profile.credit_cap - 3: break
        if credits >= profile.credit_cap - 0 and need["cs"]<=0 and need["math"]<=0:
            break

    # 2) Fill remaining credits with any eligible, non-conflicting
    if credits < profile.credit_cap:
        for q in WISHES:
            cands = memory.recall_course(q, k=30)
            elig, _ = filter_eligible(cands, memory, taken | set(chosen))
            for cid in elig:
                if cid in chosen or cid in taken: continue
                c = by_id[cid]
                if any(by_id[cid].timeslot == by_id[x].timeslot for x in chosen): continue
                if credits + c.credits <= profile.credit_cap:
                    chosen.append(cid); credits += c.credits
                if credits >= profile.credit_cap: break
            if credits >= profile.credit_cap: break

    return chosen
