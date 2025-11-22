from dataclasses import dataclass
from typing import List, Dict, Optional

TIME_SLOTS = ["MWF-9","MWF-10","MWF-11","TR-9:30","TR-11","TR-1","TR-2:30"]

@dataclass
class Course:
    id: str
    name: str
    dept: str
    number: int
    credits: int
    timeslot: str
    prereqs: List[str]

@dataclass
class DegreeRequirements:
    credit_cap: int = 15
    per_semester_min_cs: int = 2
    per_semester_min_math: int = 1

@dataclass
class StudentProfile:
    taken: List[str]
    credit_cap: int = 15
    prefer_times: Optional[List[str]] = None
    avoid_depts: Optional[List[str]] = None

def degree_requirements() -> DegreeRequirements:
    return DegreeRequirements()
