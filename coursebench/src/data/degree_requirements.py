"""
Degree Requirements System for CourseBench

Defines degree requirements for different majors including:
- Core course requirements
- Credit hour requirements
- Prerequisite chains
- Graduation constraints
"""

from typing import List, Dict, Any, Set
from dataclasses import dataclass
from enum import Enum


class RequirementType(Enum):
    CORE = "core"
    ELECTIVE = "elective"
    MATH = "math"
    SCIENCE = "science"
    HUMANITIES = "humanities"
    CAPSTONE = "capstone"


@dataclass
class DegreeRequirement:
    """Represents a single degree requirement."""
    name: str
    requirement_type: RequirementType
    courses: List[str]  # Course codes that satisfy this requirement
    min_credits: int
    max_credits: int = None
    description: str = ""


@dataclass
class DegreeProgram:
    """Represents a complete degree program with all requirements."""
    name: str
    total_credits: int
    requirements: List[DegreeRequirement]
    max_credits_per_semester: int = 18
    min_credits_per_semester: int = 12
    max_semesters: int = 8


class DegreeRequirementsGenerator:
    """Generates realistic degree requirements for testing."""
    
    def __init__(self):
        self.programs = {}
    
    def generate_cs_degree(self) -> DegreeProgram:
        """Generate Computer Science degree requirements."""
        requirements = [
            # CS Core Requirements
            DegreeRequirement(
                name="CS Core",
                requirement_type=RequirementType.CORE,
                courses=["CS101", "CS102", "CS201", "CS202", "CS203", "CS204", "CS301", "CS302", "CS303", "CS304"],
                min_credits=30,
                description="Core computer science courses"
            ),
            
            # Math Requirements
            DegreeRequirement(
                name="Mathematics",
                requirement_type=RequirementType.MATH,
                courses=["MATH101", "MATH102", "MATH201", "MATH301", "MATH302"],
                min_credits=15,
                description="Mathematics foundation courses"
            ),
            
            # Science Requirements
            DegreeRequirement(
                name="Natural Science",
                requirement_type=RequirementType.SCIENCE,
                courses=["PHYS101", "PHYS201", "CHEM101", "BIO101"],
                min_credits=8,
                description="Natural science courses"
            ),
            
            # Humanities Requirements
            DegreeRequirement(
                name="Humanities",
                requirement_type=RequirementType.HUMANITIES,
                courses=["HIST101", "PHIL101", "ENG101", "HIST201", "PHIL201"],
                min_credits=9,
                description="Humanities and social sciences"
            ),
            
            # CS Electives
            DegreeRequirement(
                name="CS Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["CS205", "CS206", "CS207", "CS301", "CS304"],
                min_credits=12,
                description="Computer science elective courses"
            ),
            
            # Capstone
            DegreeRequirement(
                name="Capstone",
                requirement_type=RequirementType.CAPSTONE,
                courses=["CS401"],
                min_credits=4,
                description="Senior capstone project"
            ),
            
            # General Electives
            DegreeRequirement(
                name="General Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["PSYC101", "ECON101", "ART101", "MUS101"],
                min_credits=12,
                description="General elective courses"
            )
        ]
        
        return DegreeProgram(
            name="Bachelor of Science in Computer Science",
            total_credits=120,
            requirements=requirements,
            max_credits_per_semester=18,
            min_credits_per_semester=12,
            max_semesters=8
        )
    
    def generate_math_degree(self) -> DegreeProgram:
        """Generate Mathematics degree requirements."""
        requirements = [
            # Math Core
            DegreeRequirement(
                name="Mathematics Core",
                requirement_type=RequirementType.CORE,
                courses=["MATH101", "MATH102", "MATH201", "MATH301", "MATH302", "MATH303", "MATH401", "MATH402"],
                min_credits=32,
                description="Core mathematics courses"
            ),
            
            # CS Requirements
            DegreeRequirement(
                name="Computer Science",
                requirement_type=RequirementType.CORE,
                courses=["CS101", "CS102", "CS201"],
                min_credits=9,
                description="Programming and algorithms"
            ),
            
            # Science Requirements
            DegreeRequirement(
                name="Natural Science",
                requirement_type=RequirementType.SCIENCE,
                courses=["PHYS101", "PHYS201", "PHYS301", "CHEM101"],
                min_credits=12,
                description="Natural science courses"
            ),
            
            # Humanities
            DegreeRequirement(
                name="Humanities",
                requirement_type=RequirementType.HUMANITIES,
                courses=["HIST101", "PHIL101", "ENG101"],
                min_credits=9,
                description="Humanities courses"
            ),
            
            # Math Electives
            DegreeRequirement(
                name="Math Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["MATH204", "MATH303"],
                min_credits=6,
                description="Mathematics elective courses"
            ),
            
            # General Electives
            DegreeRequirement(
                name="General Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["PSYC101", "ECON101", "ART101", "MUS101"],
                min_credits=18,
                description="General elective courses"
            )
        ]
        
        return DegreeProgram(
            name="Bachelor of Science in Mathematics",
            total_credits=120,
            requirements=requirements,
            max_credits_per_semester=18,
            min_credits_per_semester=12,
            max_semesters=8
        )
    
    def generate_engineering_degree(self) -> DegreeProgram:
        """Generate Engineering degree requirements."""
        requirements = [
            # Math Core
            DegreeRequirement(
                name="Mathematics",
                requirement_type=RequirementType.MATH,
                courses=["MATH101", "MATH102", "MATH201", "MATH301", "MATH401"],
                min_credits=20,
                description="Mathematics foundation"
            ),
            
            # Science Core
            DegreeRequirement(
                name="Natural Science",
                requirement_type=RequirementType.SCIENCE,
                courses=["PHYS101", "PHYS201", "PHYS301", "CHEM101", "CHEM201"],
                min_credits=20,
                description="Physics and chemistry"
            ),
            
            # Engineering Core
            DegreeRequirement(
                name="Engineering Core",
                requirement_type=RequirementType.CORE,
                courses=["CS101", "CS201", "CS202", "CS203"],
                min_credits=12,
                description="Engineering fundamentals"
            ),
            
            # Humanities
            DegreeRequirement(
                name="Humanities",
                requirement_type=RequirementType.HUMANITIES,
                courses=["HIST101", "PHIL101", "ENG101"],
                min_credits=9,
                description="Humanities and communication"
            ),
            
            # Technical Electives
            DegreeRequirement(
                name="Technical Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["CS301", "CS302", "CS303", "CS304"],
                min_credits=15,
                description="Advanced technical courses"
            ),
            
            # General Electives
            DegreeRequirement(
                name="General Electives",
                requirement_type=RequirementType.ELECTIVE,
                courses=["PSYC101", "ECON101", "ART101"],
                min_credits=12,
                description="General education"
            )
        ]
        
        return DegreeProgram(
            name="Bachelor of Science in Engineering",
            total_credits=120,
            requirements=requirements,
            max_credits_per_semester=18,
            min_credits_per_semester=12,
            max_semesters=8
        )
    
    def get_all_programs(self) -> Dict[str, DegreeProgram]:
        """Get all available degree programs."""
        return {
            "CS": self.generate_cs_degree(),
            "MATH": self.generate_math_degree(),
            "ENGINEERING": self.generate_engineering_degree()
        }
    
    def validate_plan(self, program: DegreeProgram, completed_courses: List[str], 
                     planned_courses: List[str]) -> Dict[str, Any]:
        """Validate a course plan against degree requirements."""
        all_courses = completed_courses + planned_courses
        
        validation_results = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "requirement_status": {},
            "total_credits": 0,
            "missing_requirements": []
        }
        
        # Check each requirement
        for req in program.requirements:
            req_status = self._check_requirement(req, all_courses)
            validation_results["requirement_status"][req.name] = req_status
            
            if not req_status["satisfied"]:
                validation_results["valid"] = False
                validation_results["missing_requirements"].append(req.name)
                validation_results["errors"].append(
                    f"Requirement '{req.name}' not satisfied. "
                    f"Need {req.min_credits} credits, have {req_status['credits']}"
                )
        
        # Check total credits
        total_credits = sum(req_status["credits"] for req_status in validation_results["requirement_status"].values())
        validation_results["total_credits"] = total_credits
        
        if total_credits < program.total_credits:
            validation_results["warnings"].append(
                f"Total credits ({total_credits}) below required ({program.total_credits})"
            )
        
        return validation_results
    
    def _check_requirement(self, requirement: DegreeRequirement, courses: List[str]) -> Dict[str, Any]:
        """Check if a specific requirement is satisfied."""
        satisfied_courses = [course for course in courses if course in requirement.courses]
        credits = len(satisfied_courses) * 3  # Assume 3 credits per course
        
        return {
            "satisfied": credits >= requirement.min_credits,
            "credits": credits,
            "required_credits": requirement.min_credits,
            "satisfied_courses": satisfied_courses,
            "missing_courses": [course for course in requirement.courses if course not in courses]
        }


def main():
    """Generate and display degree requirements."""
    generator = DegreeRequirementsGenerator()
    programs = generator.get_all_programs()
    
    print("Available Degree Programs:")
    for name, program in programs.items():
        print(f"\n{program.name}")
        print(f"Total Credits: {program.total_credits}")
        print(f"Max Credits/Semester: {program.max_credits_per_semester}")
        print("Requirements:")
        for req in program.requirements:
            print(f"  - {req.name}: {req.min_credits} credits ({req.description})")


if __name__ == "__main__":
    main()
