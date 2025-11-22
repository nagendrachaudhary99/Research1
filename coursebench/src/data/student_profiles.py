"""
Student Profile System for CourseBench

Creates realistic student profiles including:
- Completed courses
- Credit limits and preferences
- Academic standing
- Career goals
"""

from typing import List, Dict, Any, Set
from dataclasses import dataclass
from enum import Enum
import random


class AcademicStanding(Enum):
    FRESHMAN = "Freshman"
    SOPHOMORE = "Sophomore"
    JUNIOR = "Junior"
    SENIOR = "Senior"


class CareerGoal(Enum):
    SOFTWARE_ENGINEER = "Software Engineer"
    DATA_SCIENTIST = "Data Scientist"
    RESEARCH = "Research"
    GRADUATE_SCHOOL = "Graduate School"
    ENTREPRENEUR = "Entrepreneur"
    UNKNOWN = "Unknown"


@dataclass
class StudentProfile:
    """Represents a student's academic profile and preferences."""
    student_id: str
    name: str
    academic_standing: AcademicStanding
    completed_courses: List[str]
    career_goal: CareerGoal
    max_credits_per_semester: int
    min_credits_per_semester: int
    preferred_semesters: List[str]  # Fall, Spring, Summer
    gpa: float
    graduation_target: str  # Target graduation semester
    constraints: Dict[str, Any]  # Additional constraints
    preferences: Dict[str, Any]  # Course preferences


class StudentProfileGenerator:
    """Generates realistic student profiles for testing."""
    
    def __init__(self, course_catalog: List[Dict], degree_programs: Dict[str, Any]):
        self.course_catalog = course_catalog
        self.degree_programs = degree_programs
        self.course_codes = [course["code"] for course in course_catalog]
    
    def generate_student_profiles(self, num_students: int = 50) -> List[StudentProfile]:
        """Generate a diverse set of student profiles."""
        profiles = []
        
        for i in range(num_students):
            profile = self._generate_single_profile(f"STU{i:03d}")
            profiles.append(profile)
        
        return profiles
    
    def _generate_single_profile(self, student_id: str) -> StudentProfile:
        """Generate a single student profile."""
        # Random academic standing
        standing = random.choice(list(AcademicStanding))
        
        # Generate completed courses based on standing
        completed_courses = self._generate_completed_courses(standing)
        
        # Random career goal
        career_goal = random.choice(list(CareerGoal))
        
        # Credit limits based on standing
        if standing == AcademicStanding.FRESHMAN:
            max_credits = random.randint(15, 18)
            min_credits = 12
        elif standing == AcademicStanding.SOPHOMORE:
            max_credits = random.randint(15, 20)
            min_credits = 12
        elif standing == AcademicStanding.JUNIOR:
            max_credits = random.randint(12, 18)
            min_credits = 9
        else:  # Senior
            max_credits = random.randint(12, 18)
            min_credits = 9
        
        # GPA based on standing
        if standing == AcademicStanding.FRESHMAN:
            gpa = random.uniform(2.5, 4.0)
        elif standing == AcademicStanding.SOPHOMORE:
            gpa = random.uniform(2.0, 4.0)
        elif standing == AcademicStanding.JUNIOR:
            gpa = random.uniform(2.0, 4.0)
        else:
            gpa = random.uniform(2.0, 4.0)
        
        # Preferred semesters
        preferred_semesters = random.sample(["Fall", "Spring", "Summer"], 
                                          random.randint(1, 3))
        
        # Generate constraints
        constraints = self._generate_constraints(standing, career_goal)
        
        # Generate preferences
        preferences = self._generate_preferences(career_goal, completed_courses)
        
        return StudentProfile(
            student_id=student_id,
            name=f"Student {student_id}",
            academic_standing=standing,
            completed_courses=completed_courses,
            career_goal=career_goal,
            max_credits_per_semester=max_credits,
            min_credits_per_semester=min_credits,
            preferred_semesters=preferred_semesters,
            gpa=gpa,
            graduation_target=self._generate_graduation_target(standing),
            constraints=constraints,
            preferences=preferences
        )
    
    def _generate_completed_courses(self, standing: AcademicStanding) -> List[str]:
        """Generate completed courses based on academic standing."""
        completed = []
        
        if standing == AcademicStanding.FRESHMAN:
            # Freshman: mostly 100-level courses
            available_100 = [code for code in self.course_codes if code.endswith("101")]
            completed = random.sample(available_100, random.randint(2, 4))
        
        elif standing == AcademicStanding.SOPHOMORE:
            # Sophomore: 100-level + some 200-level
            available_100 = [code for code in self.course_codes if code.endswith("101")]
            available_200 = [code for code in self.course_codes if code.endswith("201")]
            completed = (random.sample(available_100, random.randint(4, 6)) + 
                        random.sample(available_200, random.randint(1, 3)))
        
        elif standing == AcademicStanding.JUNIOR:
            # Junior: mix of levels
            available_100 = [code for code in self.course_codes if code.endswith("101")]
            available_200 = [code for code in self.course_codes if code.endswith("201")]
            available_300 = [code for code in self.course_codes if code.endswith("301")]
            completed = (random.sample(available_100, random.randint(6, 8)) + 
                        random.sample(available_200, random.randint(3, 5)) +
                        random.sample(available_300, random.randint(0, 2)))
        
        else:  # Senior
            # Senior: comprehensive course history
            available_100 = [code for code in self.course_codes if code.endswith("101")]
            available_200 = [code for code in self.course_codes if code.endswith("201")]
            available_300 = [code for code in self.course_codes if code.endswith("301")]
            available_400 = [code for code in self.course_codes if code.endswith("401")]
            completed = (random.sample(available_100, random.randint(8, 10)) + 
                        random.sample(available_200, random.randint(5, 7)) +
                        random.sample(available_300, random.randint(2, 4)) +
                        random.sample(available_400, random.randint(0, 1)))
        
        return completed
    
    def _generate_constraints(self, standing: AcademicStanding, career_goal: CareerGoal) -> Dict[str, Any]:
        """Generate realistic constraints for a student."""
        constraints = {
            "work_schedule": random.choice(["None", "Part-time", "Full-time"]),
            "family_obligations": random.choice([True, False]),
            "financial_aid": random.choice([True, False]),
            "athletic_commitments": random.choice([True, False]),
            "study_abroad_interest": random.choice([True, False])
        }
        
        # Add career-specific constraints
        if career_goal == CareerGoal.GRADUATE_SCHOOL:
            constraints["gpa_requirement"] = 3.5
            constraints["research_interest"] = True
        
        if career_goal == CareerGoal.SOFTWARE_ENGINEER:
            constraints["internship_required"] = True
            constraints["portfolio_building"] = True
        
        return constraints
    
    def _generate_preferences(self, career_goal: CareerGoal, completed_courses: List[str]) -> Dict[str, Any]:
        """Generate course preferences based on career goals and completed courses."""
        preferences = {
            "preferred_departments": [],
            "avoid_departments": [],
            "preferred_difficulty": "Intermediate",
            "schedule_preferences": {
                "morning_classes": random.choice([True, False]),
                "afternoon_classes": random.choice([True, False]),
                "evening_classes": random.choice([True, False])
            }
        }
        
        # Career-based preferences
        if career_goal == CareerGoal.SOFTWARE_ENGINEER:
            preferences["preferred_departments"] = ["CS", "MATH"]
            preferences["avoid_departments"] = ["ART", "MUS"]
        
        elif career_goal == CareerGoal.DATA_SCIENTIST:
            preferences["preferred_departments"] = ["CS", "MATH", "STAT"]
            preferences["avoid_departments"] = ["ART", "MUS"]
        
        elif career_goal == CareerGoal.RESEARCH:
            preferences["preferred_departments"] = ["CS", "MATH", "PHYS"]
            preferences["preferred_difficulty"] = "Advanced"
        
        return preferences
    
    def _generate_graduation_target(self, standing: AcademicStanding) -> str:
        """Generate a realistic graduation target."""
        if standing == AcademicStanding.FRESHMAN:
            return "Spring 2027"
        elif standing == AcademicStanding.SOPHOMORE:
            return "Spring 2026"
        elif standing == AcademicStanding.JUNIOR:
            return "Spring 2025"
        else:
            return "Spring 2024"
    
    def save_profiles(self, profiles: List[StudentProfile], filename: str = "student_profiles.json"):
        """Save student profiles to JSON file."""
        import json
        
        profiles_data = []
        for profile in profiles:
            profiles_data.append({
                "student_id": profile.student_id,
                "name": profile.name,
                "academic_standing": profile.academic_standing.value,
                "completed_courses": profile.completed_courses,
                "career_goal": profile.career_goal.value,
                "max_credits_per_semester": profile.max_credits_per_semester,
                "min_credits_per_semester": profile.min_credits_per_semester,
                "preferred_semesters": profile.preferred_semesters,
                "gpa": profile.gpa,
                "graduation_target": profile.graduation_target,
                "constraints": profile.constraints,
                "preferences": profile.preferences
            })
        
        with open(filename, 'w') as f:
            json.dump(profiles_data, f, indent=2)
        
        print(f"Student profiles saved to {filename}")
        return profiles_data


def main():
    """Generate and display student profiles."""
    # This would typically load from generated course catalog
    # For now, create a simple example
    course_catalog = [
        {"code": "CS101", "name": "Intro to Programming", "credits": 3},
        {"code": "MATH101", "name": "Calculus I", "credits": 4},
        {"code": "PHYS101", "name": "Physics I", "credits": 4}
    ]
    
    degree_programs = {"CS": "Computer Science"}
    
    generator = StudentProfileGenerator(course_catalog, degree_programs)
    profiles = generator.generate_student_profiles(10)
    
    print(f"Generated {len(profiles)} student profiles")
    print("\nSample profiles:")
    for profile in profiles[:3]:
        print(f"- {profile.name}: {profile.academic_standing.value}, "
              f"GPA: {profile.gpa:.2f}, Completed: {len(profile.completed_courses)} courses")


if __name__ == "__main__":
    main()
