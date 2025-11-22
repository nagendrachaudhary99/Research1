"""
Course Catalog Generator for CourseBench

Generates a synthetic course catalog with ~100 classes including:
- Course codes, names, descriptions
- Credit hours (1-4 credits)
- Prerequisites (realistic chains)
- Time slots (semester availability)
- Difficulty levels
"""

import random
import json
from typing import List, Dict, Any, Set
from dataclasses import dataclass
from enum import Enum


class Semester(Enum):
    FALL = "Fall"
    SPRING = "Spring"
    SUMMER = "Summer"


class Difficulty(Enum):
    INTRODUCTORY = "Introductory"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    GRADUATE = "Graduate"


@dataclass
class Course:
    code: str
    name: str
    description: str
    credits: int
    prerequisites: List[str]
    time_slots: List[Semester]
    difficulty: Difficulty
    department: str
    category: str  # Core, Elective, Math, Science, etc.


class CourseGenerator:
    """Generates a realistic course catalog for testing memory in AI agents."""
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
        self.courses: List[Course] = []
        self.departments = [
            "CS", "MATH", "PHYS", "CHEM", "BIO", "ENG", "HIST", "PHIL", 
            "PSYC", "ECON", "BUS", "ART", "MUS", "LANG"
        ]
        
        # Define course categories and their requirements
        self.categories = {
            "CS_CORE": ["CS101", "CS102", "CS201", "CS301", "CS401"],
            "MATH_CORE": ["MATH101", "MATH102", "MATH201", "MATH301"],
            "SCIENCE_CORE": ["PHYS101", "CHEM101", "BIO101"],
            "HUMANITIES": ["HIST101", "PHIL101", "ENG101"],
            "ELECTIVES": []  # Will be populated
        }
        
    def generate_course_catalog(self, num_courses: int = 100) -> List[Course]:
        """Generate a complete course catalog."""
        print(f"Generating {num_courses} courses...")
        
        # Generate foundational courses first (no prerequisites)
        self._generate_foundational_courses()
        
        # Generate intermediate courses with prerequisites
        self._generate_intermediate_courses()
        
        # Generate advanced courses
        self._generate_advanced_courses()
        
        # Generate electives
        self._generate_electives()
        
        # Ensure we have enough courses
        while len(self.courses) < num_courses:
            self._generate_random_course()
            
        return self.courses[:num_courses]
    
    def _generate_foundational_courses(self):
        """Generate 100-level courses with no prerequisites."""
        foundational_courses = [
            # CS Foundation
            ("CS101", "Introduction to Programming", "Basic programming concepts", 3, "CS"),
            ("CS102", "Data Structures", "Arrays, linked lists, trees", 3, "CS"),
            
            # Math Foundation
            ("MATH101", "Calculus I", "Limits, derivatives, integrals", 4, "MATH"),
            ("MATH102", "Calculus II", "Integration techniques, series", 4, "MATH"),
            ("MATH201", "Linear Algebra", "Vectors, matrices, systems", 3, "MATH"),
            
            # Science Foundation
            ("PHYS101", "Physics I", "Mechanics, thermodynamics", 4, "PHYS"),
            ("CHEM101", "General Chemistry", "Atomic theory, bonding", 4, "CHEM"),
            ("BIO101", "General Biology", "Cell biology, genetics", 4, "BIO"),
            
            # Humanities Foundation
            ("HIST101", "World History", "Ancient to modern history", 3, "HIST"),
            ("PHIL101", "Introduction to Philosophy", "Logic, ethics, metaphysics", 3, "PHIL"),
            ("ENG101", "Composition", "Academic writing", 3, "ENG"),
            
            # Other Foundation
            ("PSYC101", "Introduction to Psychology", "Behavior, cognition, development", 3, "PSYC"),
            ("ECON101", "Microeconomics", "Supply, demand, markets", 3, "ECON"),
        ]
        
        for code, name, desc, credits, dept in foundational_courses:
            course = Course(
                code=code,
                name=name,
                description=desc,
                credits=credits,
                prerequisites=[],
                time_slots=[Semester.FALL, Semester.SPRING],
                difficulty=Difficulty.INTRODUCTORY,
                department=dept,
                category="Foundation"
            )
            self.courses.append(course)
    
    def _generate_intermediate_courses(self):
        """Generate 200-300 level courses with prerequisites."""
        intermediate_courses = [
            # CS Intermediate
            ("CS201", "Algorithms", "Sorting, searching, complexity", 3, ["CS101", "CS102"], "CS"),
            ("CS202", "Computer Organization", "CPU, memory, assembly", 3, ["CS101"], "CS"),
            ("CS203", "Software Engineering", "Design patterns, testing", 3, ["CS101", "CS102"], "CS"),
            ("CS204", "Database Systems", "SQL, normalization, transactions", 3, ["CS101"], "CS"),
            
            # Math Intermediate
            ("MATH301", "Discrete Mathematics", "Logic, proofs, combinatorics", 3, ["MATH101"], "MATH"),
            ("MATH302", "Probability", "Random variables, distributions", 3, ["MATH102"], "MATH"),
            ("MATH303", "Statistics", "Descriptive, inferential stats", 3, ["MATH102"], "MATH"),
            
            # Science Intermediate
            ("PHYS201", "Physics II", "Electricity, magnetism, waves", 4, ["PHYS101"], "PHYS"),
            ("CHEM201", "Organic Chemistry", "Carbon compounds, reactions", 4, ["CHEM101"], "CHEM"),
            ("BIO201", "Cell Biology", "Molecular biology, genetics", 4, ["BIO101"], "BIO"),
        ]
        
        for code, name, desc, credits, prereqs, dept in intermediate_courses:
            course = Course(
                code=code,
                name=name,
                description=desc,
                credits=credits,
                prerequisites=prereqs,
                time_slots=[Semester.FALL, Semester.SPRING],
                difficulty=Difficulty.INTERMEDIATE,
                department=dept,
                category="Intermediate"
            )
            self.courses.append(course)
    
    def _generate_advanced_courses(self):
        """Generate 300-400 level courses with multiple prerequisites."""
        advanced_courses = [
            # CS Advanced
            ("CS301", "Machine Learning", "Algorithms, neural networks", 3, ["CS201", "MATH301"], "CS"),
            ("CS302", "Computer Networks", "Protocols, security, distributed systems", 3, ["CS201"], "CS"),
            ("CS303", "Operating Systems", "Processes, memory, file systems", 3, ["CS201", "CS202"], "CS"),
            ("CS304", "Artificial Intelligence", "Search, planning, knowledge representation", 3, ["CS201"], "CS"),
            ("CS401", "Senior Capstone", "Final project, research", 4, ["CS301", "CS302"], "CS"),
            
            # Math Advanced
            ("MATH401", "Advanced Calculus", "Multivariable, differential equations", 4, ["MATH102", "MATH201"], "MATH"),
            ("MATH402", "Number Theory", "Primes, modular arithmetic", 3, ["MATH301"], "MATH"),
            
            # Science Advanced
            ("PHYS301", "Quantum Mechanics", "Wave functions, uncertainty", 4, ["PHYS201", "MATH201"], "PHYS"),
            ("CHEM301", "Physical Chemistry", "Thermodynamics, kinetics", 4, ["CHEM201", "PHYS201"], "CHEM"),
        ]
        
        for code, name, desc, credits, prereqs, dept in advanced_courses:
            course = Course(
                code=code,
                name=name,
                description=desc,
                credits=credits,
                prerequisites=prereqs,
                time_slots=[Semester.FALL, Semester.SPRING],
                difficulty=Difficulty.ADVANCED,
                department=dept,
                category="Advanced"
            )
            self.courses.append(course)
    
    def _generate_electives(self):
        """Generate elective courses across departments."""
        elective_topics = [
            ("CS205", "Web Development", "HTML, CSS, JavaScript", 3, ["CS101"], "CS"),
            ("CS206", "Mobile App Development", "iOS, Android development", 3, ["CS101"], "CS"),
            ("CS207", "Game Development", "Graphics, physics, AI", 3, ["CS101"], "CS"),
            ("MATH204", "Statistics for Engineers", "Applied statistics", 3, ["MATH102"], "MATH"),
            ("HIST201", "American History", "Colonial to modern", 3, ["HIST101"], "HIST"),
            ("PHIL201", "Ethics", "Moral philosophy", 3, ["PHIL101"], "PHIL"),
            ("PSYC201", "Cognitive Psychology", "Memory, perception, thinking", 3, ["PSYC101"], "PSYC"),
            ("ECON201", "Macroeconomics", "National economy, policy", 3, ["ECON101"], "ECON"),
            ("ART101", "Drawing I", "Basic drawing techniques", 3, [], "ART"),
            ("MUS101", "Music Theory", "Scales, chords, composition", 3, [], "MUS"),
        ]
        
        for code, name, desc, credits, prereqs, dept in elective_topics:
            course = Course(
                code=code,
                name=name,
                description=desc,
                credits=credits,
                prerequisites=prereqs,
                time_slots=[Semester.FALL, Semester.SPRING, Semester.SUMMER],
                difficulty=Difficulty.INTERMEDIATE,
                department=dept,
                category="Elective"
            )
            self.courses.append(course)
    
    def _generate_random_course(self):
        """Generate a random course to fill the catalog."""
        dept = random.choice(self.departments)
        level = random.choice([100, 200, 300, 400])
        code = f"{dept}{level:03d}"
        
        # Random prerequisites based on level
        prereqs = []
        if level >= 200:
            # Need at least one 100-level course
            available_100 = [c for c in self.courses if c.code.endswith("101") or c.code.endswith("102")]
            if available_100:
                prereqs.append(random.choice(available_100).code)
        
        if level >= 300:
            # Need at least one 200-level course
            available_200 = [c for c in self.courses if c.code.endswith("201") or c.code.endswith("202")]
            if available_200:
                prereqs.append(random.choice(available_200).code)
        
        course = Course(
            code=code,
            name=f"Advanced {dept} Topic",
            description=f"Specialized study in {dept}",
            credits=random.choice([1, 2, 3, 4]),
            prerequisites=prereqs,
            time_slots=random.sample(list(Semester), random.randint(1, 3)),
            difficulty=random.choice(list(Difficulty)),
            department=dept,
            category="Elective"
        )
        self.courses.append(course)
    
    def save_catalog(self, filename: str = "course_catalog.json"):
        """Save the course catalog to a JSON file."""
        catalog_data = []
        for course in self.courses:
            catalog_data.append({
                "code": course.code,
                "name": course.name,
                "description": course.description,
                "credits": course.credits,
                "prerequisites": course.prerequisites,
                "time_slots": [slot.value for slot in course.time_slots],
                "difficulty": course.difficulty.value,
                "department": course.department,
                "category": course.category
            })
        
        with open(filename, 'w') as f:
            json.dump(catalog_data, f, indent=2)
        
        print(f"Course catalog saved to {filename}")
        return catalog_data
    
    def get_prerequisite_chain(self, course_code: str) -> Set[str]:
        """Get all prerequisites for a course (including prerequisites of prerequisites)."""
        course = next((c for c in self.courses if c.code == course_code), None)
        if not course:
            return set()
        
        all_prereqs = set(course.prerequisites)
        for prereq in course.prerequisites:
            all_prereqs.update(self.get_prerequisite_chain(prereq))
        
        return all_prereqs


def main():
    """Generate and save the course catalog."""
    generator = CourseGenerator()
    catalog = generator.generate_course_catalog(100)
    generator.save_catalog("data/course_catalog.json")
    
    print(f"\nGenerated {len(catalog)} courses")
    print(f"Departments: {set(course['department'] for course in catalog)}")
    print(f"Difficulty levels: {set(course['difficulty'] for course in catalog)}")
    
    # Show some example courses
    print("\nExample courses:")
    for course in catalog[:5]:
        print(f"- {course['code']}: {course['name']} ({course['credits']} credits)")


if __name__ == "__main__":
    main()
