#!/usr/bin/env python3
"""
Episodic Memory System Demo for CourseBench
Demonstrates comprehensive episodic memory functionality
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.memory.episodic import Episode, EpisodicMemory, create_episode, load_episodic_memory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
import random
import time


def generate_sample_episodes(memory: EpisodicMemory, num_students: int = 10, episodes_per_student: int = 4):
    """Generate realistic sample episodes for demonstration"""
    
    print(f"🎓 Generating {num_students * episodes_per_student} sample episodes...")
    
    # Generate course catalog for realistic course IDs
    catalog = generate_catalog(n=50, seed=42)
    course_ids = [course.id for course in catalog]
    
    semesters = ["Fall2022", "Spring2023", "Fall2023", "Spring2024", "Fall2024"]
    
    for student_num in range(1, num_students + 1):
        student_id = f"student_{student_num:03d}"
        
        # Simulate student progression over semesters
        cumulative_gpa = random.uniform(2.5, 3.8)
        
        for semester_idx in range(episodes_per_student):
            semester = semesters[semester_idx % len(semesters)]
            
            # Simulate course selection (3-5 courses per semester)
            num_courses = random.randint(3, 5)
            courses = random.sample(course_ids, num_courses)
            
            # Simulate GPA with some trend (some students improve, others decline)
            gpa_trend = random.choice([-0.1, 0.0, 0.1, 0.2])  # Slight bias toward improvement
            semester_gpa = max(0.0, min(4.0, cumulative_gpa + random.uniform(-0.3, 0.3) + gpa_trend))
            cumulative_gpa = (cumulative_gpa + semester_gpa) / 2  # Running average
            
            # Simulate workload and satisfaction
            workload = random.randint(1, 5)
            satisfaction = random.randint(1, 5)
            
            # Higher course loads tend to have higher workload ratings
            if num_courses >= 5:
                workload = min(5, workload + 1)
            
            # Satisfaction correlates with GPA
            if semester_gpa >= 3.5:
                satisfaction = min(5, satisfaction + 1)
            elif semester_gpa < 2.5:
                satisfaction = max(1, satisfaction - 1)
            
            # Create context with additional information
            context = {
                'major': random.choice(['CS', 'Math', 'Engineering', 'Physics']),
                'year': random.choice(['Freshman', 'Sophomore', 'Junior', 'Senior']),
                'part_time_job': random.choice([True, False]),
                'study_group': random.choice([True, False]),
                'difficulty_level': random.choice(['Easy', 'Medium', 'Hard'])
            }
            
            # Create and store episode
            episode = create_episode(
                student_id=student_id,
                semester=semester,
                courses=courses,
                gpa_outcome=semester_gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context=context
            )
            
            memory.store_episode(episode)
            
            # Small delay to ensure unique timestamps
            time.sleep(0.001)
    
    print(f"✅ Generated episodes for {num_students} students")


def demo_basic_usage():
    """Demonstrate basic episodic memory usage"""
    print("\n" + "="*80)
    print("🎯 DEMO 1: Basic Episodic Memory Usage")
    print("="*80)
    
    # Initialize memory system
    memory = EpisodicMemory(storage_path="demo_episodic_memory.json")
    
    # Create sample episodes
    print("\n1️⃣ Creating sample episodes...")
    
    # Episode 1: Successful semester
    episode1 = create_episode(
        student_id="alice_001",
        semester="Fall2024",
        courses=["CS112", "MATH181", "ENG101"],
        gpa_outcome=3.7,
        workload_rating=3,
        satisfaction=4,
        context={"major": "CS", "year": "Sophomore", "study_group": True}
    )
    
    # Episode 2: Challenging semester
    episode2 = create_episode(
        student_id="alice_001",
        semester="Spring2024",
        courses=["CS157", "CS171", "MATH242", "PHYS201"],
        gpa_outcome=3.2,
        workload_rating=5,
        satisfaction=2,
        context={"major": "CS", "year": "Sophomore", "part_time_job": True}
    )
    
    # Store episodes
    id1 = memory.store_episode(episode1)
    id2 = memory.store_episode(episode2)
    
    print(f"   ✅ Stored episode 1: {id1}")
    print(f"   ✅ Stored episode 2: {id2}")
    
    # Retrieve student history
    print("\n2️⃣ Retrieving student history...")
    history = memory.get_student_history("alice_001")
    print(f"   Found {len(history)} episodes for alice_001:")
    for ep in history:
        print(f"      {ep.semester}: {len(ep.courses)} courses, GPA {ep.gpa_outcome:.2f}")
    
    # Get successful episodes
    print("\n3️⃣ Finding successful episodes...")
    successful = memory.get_successful_episodes(min_gpa=3.5)
    print(f"   Found {len(successful)} successful episodes (GPA ≥ 3.5)")
    
    # Analyze trends
    print("\n4️⃣ Analyzing student trends...")
    trends = memory.analyze_student_trends("alice_001")
    if trends:
        print(f"   Average GPA: {trends['avg_gpa']:.2f}")
        print(f"   GPA Trend: {trends['gpa_trend']}")
        print(f"   Success Rate: {trends['success_rate']:.1%}")
    
    return memory


def demo_advanced_features(memory: EpisodicMemory):
    """Demonstrate advanced episodic memory features"""
    print("\n" + "="*80)
    print("🎯 DEMO 2: Advanced Features")
    print("="*80)
    
    # Generate more sample data
    generate_sample_episodes(memory, num_students=8, episodes_per_student=3)
    
    print("\n1️⃣ System Statistics...")
    stats = memory.get_stats()
    print(f"   Total Episodes: {stats['total_episodes']}")
    print(f"   Unique Students: {stats['unique_students']}")
    print(f"   Success Rate: {stats['success_rate']:.1%}")
    print(f"   Average GPA: {stats['avg_gpa']:.2f}")
    
    print("\n2️⃣ Finding Similar Students...")
    similar = memory.find_similar_students("student_001", top_k=3)
    print(f"   Students similar to student_001:")
    for student_id, similarity in similar:
        print(f"      {student_id}: {similarity:.2f} similarity")
    
    print("\n3️⃣ Course Success Analysis...")
    # Analyze a specific course
    course_analysis = memory.get_course_success_rate("CS112")
    if course_analysis['total_episodes'] > 0:
        print(f"   CS112 Analysis:")
        print(f"      Total Episodes: {course_analysis['total_episodes']}")
        print(f"      Success Rate: {course_analysis['success_rate']:.1%}")
        print(f"      Average GPA: {course_analysis['avg_gpa']:.2f}")
    
    print("\n4️⃣ Student Report Generation...")
    report = memory.export_student_report("student_001")
    if report:
        print(f"   Generated comprehensive report for student_001")
        print(f"   Episodes: {len(report['episode_history'])}")
        print(f"   Similar Students: {len(report['similar_students'])}")
        print(f"   Recommendations: {len(report['recommendations'])}")


def demo_error_handling():
    """Demonstrate error handling and validation"""
    print("\n" + "="*80)
    print("🎯 DEMO 3: Error Handling & Validation")
    print("="*80)
    
    memory = EpisodicMemory(storage_path="test_episodic_memory.json")
    
    print("\n1️⃣ Testing input validation...")
    
    # Test invalid GPA
    try:
        invalid_episode = create_episode(
            student_id="test_student",
            semester="Fall2024",
            courses=["CS112"],
            gpa_outcome=5.0  # Invalid GPA > 4.0
        )
        print("   ❌ Should have failed with invalid GPA")
    except ValueError as e:
        print(f"   ✅ Caught invalid GPA: {e}")
    
    # Test empty courses
    try:
        invalid_episode = create_episode(
            student_id="test_student",
            semester="Fall2024",
            courses=[],  # Empty courses list
            gpa_outcome=3.5
        )
        print("   ❌ Should have failed with empty courses")
    except ValueError as e:
        print(f"   ✅ Caught empty courses: {e}")
    
    # Test invalid workload rating
    try:
        invalid_episode = create_episode(
            student_id="test_student",
            semester="Fall2024",
            courses=["CS112"],
            gpa_outcome=3.5,
            workload_rating=6  # Invalid rating > 5
        )
        print("   ❌ Should have failed with invalid workload rating")
    except ValueError as e:
        print(f"   ✅ Caught invalid workload rating: {e}")
    
    print("\n2️⃣ Testing duplicate detection...")
    
    # Create identical episodes
    episode1 = create_episode(
        student_id="duplicate_test",
        semester="Fall2024",
        courses=["CS112", "MATH181"],
        gpa_outcome=3.5
    )
    
    episode2 = create_episode(
        student_id="duplicate_test",
        semester="Fall2024",
        courses=["CS112", "MATH181"],  # Same courses
        gpa_outcome=3.6  # Different GPA but same student/semester/courses
    )
    
    id1 = memory.store_episode(episode1)
    id2 = memory.store_episode(episode2)
    
    if id1 == id2:
        print("   ✅ Duplicate detection working - returned same ID")
    else:
        print("   ⚠️  Duplicate detection may need tuning")
    
    print("\n3️⃣ Testing graceful error recovery...")
    
    # Test with non-existent student
    history = memory.get_student_history("non_existent_student")
    print(f"   ✅ Non-existent student query returned {len(history)} episodes")
    
    trends = memory.analyze_student_trends("non_existent_student")
    if trends is None:
        print("   ✅ Trend analysis gracefully handled missing student")


def demo_integration_with_coursebench():
    """Demonstrate integration with CourseBench components"""
    print("\n" + "="*80)
    print("🎯 DEMO 4: CourseBench Integration")
    print("="*80)
    
    # Generate realistic course catalog
    print("\n1️⃣ Generating CourseBench course catalog...")
    catalog = generate_catalog(n=30, seed=42)
    print(f"   Generated {len(catalog)} courses")
    
    # Create episodic memory
    memory = EpisodicMemory(storage_path="coursebench_episodic_memory.json")
    
    print("\n2️⃣ Simulating student course-taking episodes...")
    
    # Simulate realistic student progression
    for student_num in range(1, 6):  # 5 students
        student_id = f"coursebench_student_{student_num}"
        
        # Generate student profile
        profile = sample_student_profile(catalog, seed=student_num)
        taken_courses = profile.taken
        
        # Create episodes for courses already taken
        semesters = ["Fall2022", "Spring2023", "Fall2023", "Spring2024"]
        courses_per_semester = len(taken_courses) // len(semesters) + 1
        
        for i, semester in enumerate(semesters):
            start_idx = i * courses_per_semester
            end_idx = min((i + 1) * courses_per_semester, len(taken_courses))
            semester_courses = taken_courses[start_idx:end_idx]
            
            if not semester_courses:
                continue
            
            # Simulate realistic outcomes
            gpa = random.uniform(2.8, 3.9)
            workload = random.randint(2, 5)
            satisfaction = random.randint(2, 5)
            
            # Create context based on course types
            cs_courses = [c for c in semester_courses if c.startswith('CS')]
            math_courses = [c for c in semester_courses if c.startswith('MATH')]
            
            context = {
                'cs_courses': len(cs_courses),
                'math_courses': len(math_courses),
                'total_courses': len(semester_courses),
                'semester_type': 'Fall' if 'Fall' in semester else 'Spring'
            }
            
            episode = create_episode(
                student_id=student_id,
                semester=semester,
                courses=semester_courses,
                gpa_outcome=gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context=context
            )
            
            memory.store_episode(episode)
    
    print(f"   ✅ Created episodes for 5 CourseBench students")
    
    print("\n3️⃣ Analyzing CourseBench integration...")
    
    # Show system statistics
    stats = memory.get_stats()
    print(f"   Total Episodes: {stats['total_episodes']}")
    print(f"   Average Course Load: {stats['avg_course_load']:.1f}")
    
    # Analyze specific courses from CourseBench
    sample_courses = ["CS112", "MATH181", "CS157"]
    for course_id in sample_courses:
        analysis = memory.get_course_success_rate(course_id)
        if analysis['total_episodes'] > 0:
            print(f"   {course_id}: {analysis['total_episodes']} episodes, "
                  f"{analysis['success_rate']:.1%} success rate")
    
    return memory


def main():
    """Run comprehensive episodic memory demonstration"""
    print("🚀 CourseBench Episodic Memory System - Complete Demo")
    print("="*80)
    
    try:
        # Demo 1: Basic usage
        memory = demo_basic_usage()
        
        # Demo 2: Advanced features
        demo_advanced_features(memory)
        
        # Demo 3: Error handling
        demo_error_handling()
        
        # Demo 4: CourseBench integration
        coursebench_memory = demo_integration_with_coursebench()
        
        # Final summary
        print("\n" + "="*80)
        print("📊 FINAL SYSTEM SUMMARY")
        print("="*80)
        
        coursebench_memory.print_summary()
        
        print("\n✅ All demos completed successfully!")
        print("\n🎯 Key Features Demonstrated:")
        print("   ✅ Episode creation and storage")
        print("   ✅ Student history tracking")
        print("   ✅ Success pattern analysis")
        print("   ✅ Trend analysis and recommendations")
        print("   ✅ Similar student matching")
        print("   ✅ Course success rate analysis")
        print("   ✅ Comprehensive error handling")
        print("   ✅ CourseBench integration")
        print("   ✅ Persistent JSON storage")
        print("   ✅ Production-ready validation")
        
        print(f"\n💾 Data Files Created:")
        print("   • demo_episodic_memory.json")
        print("   • test_episodic_memory.json") 
        print("   • coursebench_episodic_memory.json")
        
        print(f"\n🚀 Ready for Production Use!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        raise


if __name__ == "__main__":
    main()
