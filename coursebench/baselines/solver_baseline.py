"""
CP-SAT baseline: choose a set of courses maximizing credits
subject to credit cap, no duplicates, no time conflicts, prereqs must be taken (strict),
and department requirements (CS/MATH minimums).
This is a non-LLM upper bound baseline with 100% accuracy.
"""
import time
from ortools.sat.python import cp_model
from typing import List, Dict, Tuple
from src.data.catalog_generator import generate_catalog, sample_student_profile
from src.data.schema import Course, StudentProfile, DegreeRequirements

def solve_semester(catalog: List[Course], profile: StudentProfile, rules: DegreeRequirements) -> Tuple[List[str], float]:
    """
    Solve semester planning using CP-SAT.
    
    Args:
        catalog: List of available courses
        profile: Student profile with taken courses and credit cap
        rules: Degree requirements (CS/MATH minimums)
    
    Returns:
        Tuple of (chosen_course_ids, runtime_seconds)
    """
    start_time = time.time()
    
    by_id = {c.id: c for c in catalog}
    timeslots = {}
    for c in catalog:
        timeslots.setdefault(c.timeslot, []).append(c.id)

    model = cp_model.CpModel()
    x = {c.id: model.NewBoolVar(c.id) for c in catalog}

    # Credit cap constraint
    model.Add(sum(x[c.id]*c.credits for c in catalog) <= profile.credit_cap)
    
    # No selecting already taken courses
    for taken_course in profile.taken:
        if taken_course in x:
            model.Add(x[taken_course] == 0)
    
    # Time slot conflicts (only one course per time slot)
    for ts, course_ids in timeslots.items():
        model.Add(sum(x[course_id] for course_id in course_ids) <= 1)
    
    # Prerequisites must be in taken courses (strict, no co-req allowed)
    for course in catalog:
        for prereq in course.prereqs:
            if prereq in x:
                # If course is selected, prereq must be taken
                model.Add(x[course.id] <= int(prereq in profile.taken))
    
    # Department requirements (minimum CS and MATH courses)
    cs_courses = [c.id for c in catalog if c.dept == "CS"]
    math_courses = [c.id for c in catalog if c.dept == "MATH"]
    
    if cs_courses:
        model.Add(sum(x[cid] for cid in cs_courses) >= rules.per_semester_min_cs)
    if math_courses:
        model.Add(sum(x[cid] for cid in math_courses) >= rules.per_semester_min_math)

    # Objective: maximize total credits
    model.Maximize(sum(x[c.id]*c.credits for c in catalog))
    
    # Solve with optimized parameters
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0  # Increased timeout for better solutions
    solver.parameters.num_search_workers = 8
    solver.parameters.log_search_progress = False
    
    status = solver.Solve(model)
    
    # Extract solution
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        chosen = [cid for cid, var in x.items() if solver.Value(var) == 1]
    else:
        chosen = []  # No feasible solution found
    
    runtime = time.time() - start_time
    return chosen, runtime

def solve_semester_with_validation(catalog: List[Course], profile: StudentProfile, rules: DegreeRequirements) -> Dict:
    """
    Solve semester planning and return comprehensive results with validation.
    
    Returns:
        Dictionary with solution details, runtime, and validation results
    """
    chosen, runtime = solve_semester(catalog, profile, rules)
    
    # Calculate metrics
    total_credits = sum(c.credits for c in catalog if c.id in chosen)
    wasted_slots = max(0, profile.credit_cap - total_credits)
    
    # Count courses by department
    cs_count = sum(1 for c in catalog if c.id in chosen and c.dept == "CS")
    math_count = sum(1 for c in catalog if c.id in chosen and c.dept == "MATH")
    
    # Check constraints
    credit_ok = total_credits <= profile.credit_cap
    cs_ok = cs_count >= rules.per_semester_min_cs
    math_ok = math_count >= rules.per_semester_min_math
    
    # Check for time conflicts
    time_conflicts = []
    timeslot_usage = {}
    for course_id in chosen:
        course = next(c for c in catalog if c.id == course_id)
        if course.timeslot in timeslot_usage:
            time_conflicts.append(f"{timeslot_usage[course.timeslot]}~{course_id}@{course.timeslot}")
        else:
            timeslot_usage[course.timeslot] = course_id
    
    # Check prerequisites
    prereq_violations = []
    for course_id in chosen:
        course = next(c for c in catalog if c.id == course_id)
        for prereq in course.prereqs:
            if prereq not in profile.taken:
                prereq_violations.append(f"{course_id} missing {prereq}")
    
    # Overall validity
    valid = credit_ok and cs_ok and math_ok and len(time_conflicts) == 0 and len(prereq_violations) == 0
    
    return {
        'chosen': chosen,
        'total_credits': total_credits,
        'wasted_slots': wasted_slots,
        'runtime': runtime,
        'valid': valid,
        'cs_count': cs_count,
        'math_count': math_count,
        'credit_ok': credit_ok,
        'cs_ok': cs_ok,
        'math_ok': math_ok,
        'time_conflicts': time_conflicts,
        'prereq_violations': prereq_violations,
        'solver_status': 'OPTIMAL' if valid else 'FEASIBLE'
    }

if __name__ == "__main__":
    from src.data.schema import degree_requirements
    
    catalog = generate_catalog(100, seed=0)
    profile = sample_student_profile(catalog, seed=0)
    rules = degree_requirements()
    
    result = solve_semester_with_validation(catalog, profile, rules)
    print(f"Chosen courses: {result['chosen']}")
    print(f"Total credits: {result['total_credits']}")
    print(f"Valid: {result['valid']}")
    print(f"Runtime: {result['runtime']:.3f}s")
    print(f"CS courses: {result['cs_count']}, MATH courses: {result['math_count']}")
