import random
from typing import List, Dict, Optional
from .schema import Course, StudentProfile, TIME_SLOTS, DegreeRequirements, degree_requirements

DEPTS = ["CS","MATH","STAT","PHYS","ENG"]

def _course_name(dept: str, number: int) -> str:
    base = {
        "CS": ["Intro", "Data Structures", "Algorithms", "Systems", "Databases", "AI"],
        "MATH": ["Calc", "Linear Algebra", "Probability", "Discrete", "Real Analysis"],
        "STAT": ["Intro Stats", "Regression", "Design Exp", "Bayes"],
        "PHYS": ["Mech", "EM", "Waves", "Quantum"],
        "ENG": ["Comp", "Tech Writing", "Rhetoric"]
    }
    return f"{dept} {random.choice(base.get(dept,['Topic']))} {number}"

def generate_catalog(n: int = 100, seed: int = 1, noise_prereq: float = 0.0, 
                    use_harvard_data: bool = False, harvard_csv_path: Optional[str] = None) -> List[Course]:
    """
    Generate course catalog with optional prerequisite noise.
    
    Args:
        n: Number of courses to generate
        seed: Random seed for reproducibility
        noise_prereq: Probability of dropping/swapping prerequisites (0.0-1.0)
        use_harvard_data: If True, use Harvard enrollment data instead of synthetic data
        harvard_csv_path: Path to Harvard CSV file (optional, uses default if None)
    """
    # Use Harvard data if requested
    if use_harvard_data:
        try:
            from .harvard_enrollment_loader import load_harvard_catalog
            courses = load_harvard_catalog(csv_path=harvard_csv_path, seed=seed)
            print(f"Loaded {len(courses)} courses from Harvard enrollment data")
            
            # Apply prerequisite noise if requested
            if noise_prereq > 0.0:
                courses = _apply_prereq_noise(courses, noise_prereq, seed)
            
            return courses[:n]
        except ImportError as e:
            print(f"Warning: Could not load Harvard data: {e}")
            print("Falling back to synthetic data generation")
        except Exception as e:
            print(f"Error loading Harvard data: {e}")
            print("Falling back to synthetic data generation")
    
    # Generate synthetic data (original logic)
    random.seed(seed)
    courses: List[Course] = []
    per_dept = max(1, n // len(DEPTS))
    
    for dept in DEPTS:
        nums = sorted(random.sample(range(100, 499), k=per_dept))
        for num in nums:
            cid = f"{dept}{num}"
            prereq_pool = [c.id for c in courses if c.dept == dept and c.number < num]
            prereqs = []
            if prereq_pool and random.random() < 0.25:
                prereqs = random.sample(prereq_pool, k=min(len(prereq_pool), random.choice([1,1,2])))
            
            c = Course(
                id=cid,
                name=_course_name(dept, num),
                dept=dept,
                number=num,
                credits=random.choice([3,4]),
                timeslot=random.choice(TIME_SLOTS),
                prereqs=prereqs
            )
            courses.append(c)
    
    # Apply prerequisite noise if requested
    if noise_prereq > 0.0:
        courses = _apply_prereq_noise(courses, noise_prereq, seed)
    
    return courses[:n]

def _apply_prereq_noise(courses: List[Course], noise_rate: float, seed: int) -> List[Course]:
    """
    Apply noise to prerequisites by randomly dropping or swapping them.
    
    Args:
        courses: List of courses
        noise_rate: Probability of modifying each prerequisite
        seed: Random seed for reproducibility
    
    Returns:
        List of courses with noisy prerequisites
    """
    random.seed(seed + 9999)  # Different seed for noise
    noisy_courses = []
    course_ids = [c.id for c in courses]
    
    for course in courses:
        noisy_prereqs = []
        
        for prereq in course.prereqs:
            if random.random() < noise_rate:
                # Apply noise to this prerequisite
                if random.random() < 0.5:
                    # Drop the prerequisite (50% chance)
                    continue
                else:
                    # Swap with a random course (50% chance)
                    other_courses = [cid for cid in course_ids if cid != course.id and cid != prereq]
                    if other_courses:
                        noisy_prereqs.append(random.choice(other_courses))
                    else:
                        noisy_prereqs.append(prereq)  # Keep original if no alternatives
            else:
                # Keep the prerequisite unchanged
                noisy_prereqs.append(prereq)
        
        # Create new course with noisy prerequisites
        noisy_course = Course(
            id=course.id,
            name=course.name,
            dept=course.dept,
            number=course.number,
            credits=course.credits,
            timeslot=course.timeslot,
            prereqs=noisy_prereqs
        )
        noisy_courses.append(noisy_course)
    
    return noisy_courses

def sample_student_profile(catalog: List[Course], seed: int = 1) -> StudentProfile:
    random.seed(seed + 1337)
    intro = [c.id for c in catalog if c.number <= 150]
    taken = random.sample(intro, k=min(len(intro), random.randint(6, 10))) if intro else []
    return StudentProfile(taken=taken, credit_cap=15)

def generate_harvard_catalog(n: int = 100, seed: int = 1, noise_prereq: float = 0.0, 
                           csv_path: Optional[str] = None) -> List[Course]:
    """
    Convenience function to generate catalog using Harvard enrollment data.
    
    Args:
        n: Number of courses to generate
        seed: Random seed for reproducibility
        noise_prereq: Probability of dropping/swapping prerequisites (0.0-1.0)
        csv_path: Path to Harvard CSV file (optional, uses default if None)
    
    Returns:
        List of Course objects from Harvard data
    """
    return generate_catalog(n=n, seed=seed, noise_prereq=noise_prereq, 
                          use_harvard_data=True, harvard_csv_path=csv_path)

def degree_requirements() -> DegreeRequirements:
    return DegreeRequirements()
