from typing import List, Tuple, Dict, Set

def filter_eligible(candidate_ids: List[str], memory, known_taken: Set[str]) -> Tuple[List[str], Dict[str, list]]:
    eligible, missing_map = [], {}
    for cid in candidate_ids:
        missing = [p for p in memory.get_prereqs(cid) if p not in known_taken]
        if missing:
            missing_map[cid] = missing
        else:
            eligible.append(cid)
    return eligible, missing_map
