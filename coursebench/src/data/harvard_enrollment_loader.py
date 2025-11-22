"""
Harvard Course Enrollment Data Loader

Loads and processes Harvard course enrollment data from Fall 2015 CSV file.
Converts Harvard course data to CourseBench Course objects.
"""

import csv
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from .schema import Course, TIME_SLOTS
import random


@dataclass
class HarvardCourse:
    """Harvard course data structure from enrollment CSV"""
    course_name: str
    department: str
    course_id: float
    class_number: float
    total_enrollment: int
    gsas: int  # Graduate School of Arts and Sciences
    hcol: int  # Harvard College
    nondgr: int  # Non-degree
    vus: int  # Visiting Undergraduate Students
    xreg: int  # Cross-registration


class HarvardEnrollmentLoader:
    """Loads Harvard course enrollment data and converts to CourseBench format"""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.courses_data: List[HarvardCourse] = []
        self.department_mapping = self._create_department_mapping()
        
    def _create_department_mapping(self) -> Dict[str, str]:
        """Map Harvard department codes to standard abbreviations"""
        return {
            'GENED': 'GEN',  # General Education
            'AAAS': 'AFAM',  # African and African American Studies
            'ANTHRO': 'ANTH',  # Anthropology
            'ASTRON': 'ASTR',  # Astronomy
            'BIOENG': 'BENG',  # Bioengineering
            'CELTIC': 'CELT',  # Celtic Languages and Literatures
            'CHEMENG': 'CHBE',  # Chemical Engineering
            'COMPLIT': 'COMP',  # Comparative Literature
            'COMPSCI': 'CS',   # Computer Science
            'EARTHSCI': 'EPS',  # Earth and Planetary Sciences
            'EASTASIAN': 'EAS',  # East Asian Languages and Civilizations
            'ECONOMICS': 'ECON',  # Economics
            'ENGLISH': 'ENGL',  # English
            'ENVENG': 'ESE',   # Environmental Science and Engineering
            'FOLKLORE': 'FOLK',  # Folklore and Mythology
            'GOVRNMNT': 'GOV',  # Government
            'HISTSCI': 'HSTM',  # History of Science
            'LIFESCI': 'LIFESCI',  # Life Sciences
            'LINGUSTIC': 'LING',  # Linguistics
            'MECHENG': 'ME',    # Mechanical Engineering
            'MOLCELLB': 'MCB',  # Molecular and Cellular Biology
            'NEAREAST': 'NES',  # Near Eastern Languages and Civilizations
            'NEUROSC': 'NEURO',  # Neuroscience
            'PHILOSOP': 'PHIL',  # Philosophy
            'PHYSICS': 'PHYS',   # Physics
            'PSYCHOL': 'PSYC',   # Psychology
            'RELIGION': 'REL',   # Religion
            'ROMANCE': 'ROML',   # Romance Languages and Literatures
            'SANSKRIT': 'SANS',  # Sanskrit and Indian Studies
            'SLAVIC': 'SLAV',    # Slavic Languages and Literatures
            'SOCSTUD': 'SOCS',   # Social Studies
            'SOCIOL': 'SOC',     # Sociology
            'STATIST': 'STAT',   # Statistics
            'VISUAL': 'VES',     # Visual and Environmental Studies
        }
    
    def load_data(self) -> List[HarvardCourse]:
        """Load Harvard enrollment data from CSV"""
        print(f"Loading Harvard enrollment data from {self.csv_path}")
        
        try:
            courses = []
            
            with open(self.csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    # Helper function to safely convert values
                    def safe_float(value, default=0.0):
                        try:
                            return float(value) if value and value.strip() else default
                        except (ValueError, AttributeError):
                            return default
                    
                    def safe_int(value, default=0):
                        try:
                            return int(float(value)) if value and value.strip() else default
                        except (ValueError, AttributeError):
                            return default
                    
                    course = HarvardCourse(
                        course_name=str(row.get('COURSE', '')).strip(),
                        department=str(row.get('DEPARTMENT', '')).strip(),
                        course_id=safe_float(row.get('COURSEID')),
                        class_number=safe_float(row.get('CLASSNBR')),
                        total_enrollment=safe_int(row.get('TOTALENROLLMENT')),
                        gsas=safe_int(row.get('GSAS')),
                        hcol=safe_int(row.get('HCOL')),
                        nondgr=safe_int(row.get('NONDGR')),
                        vus=safe_int(row.get('VUS')),
                        xreg=safe_int(row.get('XREG'))
                    )
                    courses.append(course)
            
            self.courses_data = courses
            print(f"Loaded {len(courses)} Harvard courses")
            return courses
            
        except Exception as e:
            print(f"Error loading Harvard data: {e}")
            return []
    
    def _parse_course_number(self, course_name: str) -> Tuple[str, int]:
        """Extract course prefix and number from Harvard course name"""
        # Handle various Harvard course name formats
        # Examples: "AESTHINT   13", "AFRAMER   90R", "COMPSCI   50"
        
        # Clean up extra spaces
        course_name = re.sub(r'\s+', ' ', course_name.strip())
        
        # Try to split into prefix and number
        parts = course_name.split()
        if len(parts) >= 2:
            prefix = parts[0]
            number_str = parts[1]
            
            # Extract numeric part
            number_match = re.search(r'(\d+)', number_str)
            if number_match:
                number = int(number_match.group(1))
                return prefix, number
        
        # Fallback: use first 6 chars as prefix, generate random number
        prefix = course_name[:6].upper()
        number = random.randint(100, 499)
        return prefix, number
    
    def _map_department(self, harvard_dept: str) -> str:
        """Map Harvard department to standard abbreviation"""
        return self.department_mapping.get(harvard_dept, harvard_dept[:4].upper())
    
    def _estimate_credits(self, enrollment: int, course_name: str) -> int:
        """Estimate credits based on enrollment and course type"""
        # Heuristics for credit estimation
        if enrollment > 200:
            return 4  # Large lecture courses often 4 credits
        elif enrollment > 100:
            return 3  # Medium courses often 3 credits
        elif enrollment < 20:
            return 1  # Small seminars/labs often 1-2 credits
        else:
            return 3  # Default to 3 credits
    
    def _generate_prerequisites(self, course_number: int, department: str, 
                              all_courses: List[Course]) -> List[str]:
        """Generate realistic prerequisites based on course number and department"""
        prereqs = []
        
        # Higher numbered courses may have prerequisites
        if course_number >= 200:
            # Look for lower-numbered courses in same department
            dept_courses = [c for c in all_courses 
                          if c.dept == department and c.number < course_number]
            
            if dept_courses:
                # Randomly select 0-2 prerequisites
                num_prereqs = random.choices([0, 1, 2], weights=[0.6, 0.3, 0.1])[0]
                if num_prereqs > 0:
                    prereqs = random.sample([c.id for c in dept_courses], 
                                          min(num_prereqs, len(dept_courses)))
        
        return prereqs
    
    def convert_to_coursebench_format(self, seed: int = 42) -> List[Course]:
        """Convert Harvard courses to CourseBench Course objects"""
        if not self.courses_data:
            self.load_data()
        
        random.seed(seed)
        coursebench_courses = []
        
        print(f"Converting {len(self.courses_data)} Harvard courses to CourseBench format...")
        
        for harvard_course in self.courses_data:
            # Parse course information
            prefix, number = self._parse_course_number(harvard_course.course_name)
            dept = self._map_department(harvard_course.department)
            
            # Create course ID
            course_id = f"{dept}{number}"
            
            # Estimate credits
            credits = self._estimate_credits(harvard_course.total_enrollment, 
                                           harvard_course.course_name)
            
            # Assign random time slot
            timeslot = random.choice(TIME_SLOTS)
            
            # Create course name (use original Harvard name or generate)
            if len(harvard_course.course_name.split()) > 1:
                name = harvard_course.course_name
            else:
                name = f"{dept} Course {number}"
            
            course = Course(
                id=course_id,
                name=name,
                dept=dept,
                number=number,
                credits=credits,
                timeslot=timeslot,
                prereqs=[]  # Will be filled in second pass
            )
            
            coursebench_courses.append(course)
        
        # Second pass: generate prerequisites
        for course in coursebench_courses:
            course.prereqs = self._generate_prerequisites(
                course.number, course.dept, coursebench_courses
            )
        
        print(f"Converted to {len(coursebench_courses)} CourseBench courses")
        return coursebench_courses
    
    def get_enrollment_stats(self) -> Dict[str, any]:
        """Get statistics about the Harvard enrollment data"""
        if not self.courses_data:
            self.load_data()
        
        total_courses = len(self.courses_data)
        total_enrollment = sum(c.total_enrollment for c in self.courses_data)
        
        # Department statistics
        dept_counts = {}
        dept_enrollments = {}
        
        for course in self.courses_data:
            dept = course.department
            dept_counts[dept] = dept_counts.get(dept, 0) + 1
            dept_enrollments[dept] = dept_enrollments.get(dept, 0) + course.total_enrollment
        
        # Enrollment distribution
        enrollments = [c.total_enrollment for c in self.courses_data]
        avg_enrollment = sum(enrollments) / len(enrollments) if enrollments else 0
        
        return {
            'total_courses': total_courses,
            'total_enrollment': total_enrollment,
            'average_enrollment': avg_enrollment,
            'departments': len(dept_counts),
            'department_counts': dept_counts,
            'department_enrollments': dept_enrollments,
            'enrollment_range': (min(enrollments), max(enrollments)) if enrollments else (0, 0)
        }


def load_harvard_catalog(csv_path: str = None, seed: int = 42) -> List[Course]:
    """
    Convenience function to load Harvard course catalog
    
    Args:
        csv_path: Path to Harvard enrollment CSV (uses default if None)
        seed: Random seed for reproducibility
        
    Returns:
        List of Course objects in CourseBench format
    """
    if csv_path is None:
        # Use default path relative to this file
        import os
        current_dir = os.path.dirname(__file__)
        csv_path = os.path.join(current_dir, 'harvard-course-enrollment-fall-2015.csv')
    
    loader = HarvardEnrollmentLoader(csv_path)
    return loader.convert_to_coursebench_format(seed=seed)


def main():
    """Demo usage of Harvard enrollment loader"""
    import os
    
    # Get path to Harvard CSV
    current_dir = os.path.dirname(__file__)
    csv_path = os.path.join(current_dir, 'harvard-course-enrollment-fall-2015.csv')
    
    # Load and convert data
    loader = HarvardEnrollmentLoader(csv_path)
    
    # Show statistics
    stats = loader.get_enrollment_stats()
    print("\n=== Harvard Enrollment Statistics ===")
    print(f"Total courses: {stats['total_courses']}")
    print(f"Total enrollment: {stats['total_enrollment']:,}")
    print(f"Average enrollment: {stats['average_enrollment']:.1f}")
    print(f"Departments: {stats['departments']}")
    print(f"Enrollment range: {stats['enrollment_range'][0]} - {stats['enrollment_range'][1]}")
    
    print(f"\nTop 10 departments by course count:")
    sorted_depts = sorted(stats['department_counts'].items(), 
                         key=lambda x: x[1], reverse=True)
    for dept, count in sorted_depts[:10]:
        print(f"  {dept}: {count} courses")
    
    # Convert to CourseBench format
    courses = loader.convert_to_coursebench_format(seed=42)
    
    print(f"\n=== CourseBench Conversion ===")
    print(f"Converted {len(courses)} courses")
    
    # Show sample courses
    print(f"\nSample courses:")
    for course in courses[:5]:
        prereq_str = ', '.join(course.prereqs) if course.prereqs else 'None'
        print(f"  {course.id}: {course.name}")
        print(f"    Dept: {course.dept}, Credits: {course.credits}, Time: {course.timeslot}")
        print(f"    Prerequisites: {prereq_str}")


if __name__ == "__main__":
    main()
