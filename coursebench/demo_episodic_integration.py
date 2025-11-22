#!/usr/bin/env python3
"""
Episodic Memory Integration Demo
Shows how to integrate episodic memory with existing CourseBench memory systems
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.memory.episodic import EpisodicMemory, create_episode
from src.memory.none import NoneMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.agents.scheduler_agent import propose_schedule
import random


def demo_episodic_enhanced_planning():
    """Demonstrate how episodic memory enhances course planning"""
    print("🎯 Episodic Memory Enhanced Course Planning")
    print("="*60)
    
    # Initialize systems
    catalog = generate_catalog(n=30, seed=42)
    rules = degree_requirements()
    
    # Initialize memories
    episodic_memory = EpisodicMemory("planning_episodic_memory.json")
    none_memory = NoneMemory()
    
    print(f"\n1️⃣ Generated {len(catalog)} courses for planning")
    
    # Simulate multiple students with different outcomes
    students = []
    for i in range(5):
        student_id = f"planning_student_{i+1}"
        profile = sample_student_profile(catalog, seed=i+10)
        
        # Load memory with student data
        none_memory.load(catalog, profile, rules)
        
        # Simulate past semesters
        past_semesters = ["Fall2023", "Spring2024"]
        for semester in past_semesters:
            # Simulate course selection (3-4 courses)
            available_courses = [c.id for c in catalog if c.id not in profile.taken]
            semester_courses = random.sample(available_courses, min(4, len(available_courses)))
            
            # Simulate outcomes based on course difficulty
            base_gpa = random.uniform(2.8, 3.8)
            workload = random.randint(2, 5)
            satisfaction = random.randint(2, 5)
            
            # Create episode
            episode = create_episode(
                student_id=student_id,
                semester=semester,
                courses=semester_courses,
                gpa_outcome=base_gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context={
                    'major': 'CS',
                    'year': 'Junior',
                    'course_count': len(semester_courses)
                }
            )
            
            episodic_memory.store_episode(episode)
            
            # Update profile with "taken" courses
            profile.taken.extend(semester_courses)
        
        students.append((student_id, profile))
    
    print(f"✅ Created episodic history for {len(students)} students")
    
    # Now demonstrate enhanced planning
    print(f"\n2️⃣ Enhanced Course Planning with Episodic Memory")
    
    target_student = students[0]
    student_id, profile = target_student
    
    # Get student's episodic history
    history = episodic_memory.get_student_history(student_id)
    trends = episodic_memory.analyze_student_trends(student_id)
    
    print(f"\n📊 Student Analysis: {student_id}")
    print(f"   Past Episodes: {len(history)}")
    print(f"   Average GPA: {trends['avg_gpa']:.2f}")
    print(f"   GPA Trend: {trends['gpa_trend']}")
    print(f"   Success Rate: {trends['success_rate']:.1%}")
    
    # Find similar successful students
    similar_students = episodic_memory.find_similar_students(student_id, top_k=3)
    print(f"\n👥 Similar Students:")
    for sim_student, similarity in similar_students:
        sim_trends = episodic_memory.analyze_student_trends(sim_student)
        print(f"   {sim_student}: {similarity:.2f} similarity, {sim_trends['avg_gpa']:.2f} GPA")
    
    # Get successful episodes for course recommendations
    successful_episodes = episodic_memory.get_successful_episodes(min_gpa=3.5)
    successful_courses = {}
    for episode in successful_episodes:
        for course in episode.courses:
            if course not in successful_courses:
                successful_courses[course] = []
            successful_courses[course].append(episode.gpa_outcome)
    
    # Calculate success rates for courses
    course_success_rates = {}
    for course, gpas in successful_courses.items():
        course_success_rates[course] = sum(gpas) / len(gpas)
    
    # Sort by success rate
    recommended_courses = sorted(course_success_rates.items(), 
                               key=lambda x: x[1], reverse=True)[:5]
    
    print(f"\n📚 Recommended Courses (based on successful episodes):")
    for course, avg_gpa in recommended_courses:
        print(f"   {course}: {avg_gpa:.2f} average GPA in successful episodes")
    
    # Generate schedule using traditional method
    none_memory.load(catalog, profile, rules)
    by_id = {c.id: c for c in catalog}
    traditional_schedule = propose_schedule(none_memory, profile, rules, by_id)
    
    print(f"\n📅 Traditional Schedule: {traditional_schedule}")
    
    # Enhanced recommendations based on episodic memory
    print(f"\n🎯 Episodic Memory Insights:")
    
    # Workload analysis
    if trends['avg_workload_rating']:
        if trends['avg_workload_rating'] >= 4:
            print("   ⚠️  High historical workload - consider lighter semester")
        else:
            print("   ✅ Manageable historical workload")
    
    # Course combination analysis
    high_performing_combinations = []
    for episode in successful_episodes:
        if len(episode.courses) >= 3:  # Focus on substantial course loads
            high_performing_combinations.append(episode.courses)
    
    if high_performing_combinations:
        print(f"   📈 Found {len(high_performing_combinations)} successful course combinations")
        
        # Find common courses in successful combinations
        course_frequency = {}
        for combination in high_performing_combinations:
            for course in combination:
                course_frequency[course] = course_frequency.get(course, 0) + 1
        
        popular_successful_courses = sorted(course_frequency.items(), 
                                          key=lambda x: x[1], reverse=True)[:3]
        
        print("   🌟 Most frequent courses in successful episodes:")
        for course, frequency in popular_successful_courses:
            print(f"      {course}: appears in {frequency} successful episodes")
    
    return episodic_memory


def demo_episodic_memory_as_backend():
    """Show how episodic memory can work as a memory backend"""
    print(f"\n" + "="*60)
    print("🎯 Episodic Memory as Course Planning Backend")
    print("="*60)
    
    # Create episodic memory with rich data
    episodic_memory = EpisodicMemory("backend_episodic_memory.json")
    catalog = generate_catalog(n=25, seed=123)
    
    # Populate with diverse episodes
    students_data = [
        ("high_performer", 3.8, 2, 5),  # High GPA, low workload, high satisfaction
        ("struggling_student", 2.9, 5, 2),  # Low GPA, high workload, low satisfaction
        ("balanced_student", 3.4, 3, 4),  # Balanced performance
    ]
    
    for student_type, base_gpa, base_workload, base_satisfaction in students_data:
        for semester_num in range(3):
            semester = f"Semester_{semester_num + 1}"
            
            # Select courses based on student type
            if student_type == "high_performer":
                courses = random.sample([c.id for c in catalog if c.dept in ['CS', 'MATH']], 4)
            elif student_type == "struggling_student":
                courses = random.sample([c.id for c in catalog], 5)  # Overloaded
            else:
                courses = random.sample([c.id for c in catalog], 3)  # Balanced
            
            # Add some variation
            gpa = base_gpa + random.uniform(-0.2, 0.2)
            workload = max(1, min(5, base_workload + random.randint(-1, 1)))
            satisfaction = max(1, min(5, base_satisfaction + random.randint(-1, 1)))
            
            episode = create_episode(
                student_id=student_type,
                semester=semester,
                courses=courses,
                gpa_outcome=gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context={'student_type': student_type}
            )
            
            episodic_memory.store_episode(episode)
    
    print(f"✅ Created episodic data for different student types")
    
    # Demonstrate querying capabilities
    print(f"\n📊 Episodic Memory Query Capabilities:")
    
    # Query 1: Find all high-performing episodes
    successful = episodic_memory.get_successful_episodes(min_gpa=3.6)
    print(f"   High-performing episodes (GPA ≥ 3.6): {len(successful)}")
    
    # Query 2: Analyze course success patterns
    course_analyses = {}
    unique_courses = set()
    for episode in episodic_memory.episodes:
        unique_courses.update(episode.courses)
    
    for course in list(unique_courses)[:5]:  # Analyze first 5 courses
        analysis = episodic_memory.get_course_success_rate(course)
        if analysis['total_episodes'] > 0:
            course_analyses[course] = analysis
    
    print(f"   Course success analysis:")
    for course, analysis in course_analyses.items():
        print(f"      {course}: {analysis['success_rate']:.1%} success, "
              f"{analysis['avg_gpa']:.2f} avg GPA")
    
    # Query 3: Student type comparison
    print(f"\n👥 Student Type Analysis:")
    for student_type, _, _, _ in students_data:
        trends = episodic_memory.analyze_student_trends(student_type)
        if trends:
            print(f"   {student_type}:")
            print(f"      Average GPA: {trends['avg_gpa']:.2f}")
            print(f"      Success Rate: {trends['success_rate']:.1%}")
            print(f"      Total Courses: {trends['total_courses_taken']}")
    
    # Demonstrate recommendation generation
    print(f"\n🎯 Personalized Recommendations:")
    
    # For a struggling student, recommend based on successful similar patterns
    struggling_similar = episodic_memory.find_similar_students("struggling_student")
    if struggling_similar:
        print(f"   For struggling students, found {len(struggling_similar)} similar patterns")
    
    # Generate report
    report = episodic_memory.export_student_report("high_performer")
    if report:
        print(f"   Generated comprehensive report with {len(report['recommendations'])} recommendations")
    
    return episodic_memory


def main():
    """Run episodic memory integration demos"""
    print("🚀 Episodic Memory Integration with CourseBench")
    print("="*60)
    
    # Demo 1: Enhanced planning
    episodic_memory1 = demo_episodic_enhanced_planning()
    
    # Demo 2: As backend system
    episodic_memory2 = demo_episodic_memory_as_backend()
    
    # Final summary
    print(f"\n" + "="*60)
    print("📊 INTEGRATION SUMMARY")
    print("="*60)
    
    stats1 = episodic_memory1.get_stats()
    stats2 = episodic_memory2.get_stats()
    
    print(f"Planning Memory: {stats1['total_episodes']} episodes, "
          f"{stats1['success_rate']:.1%} success rate")
    print(f"Backend Memory: {stats2['total_episodes']} episodes, "
          f"{stats2['success_rate']:.1%} success rate")
    
    print(f"\n🎯 Integration Benefits:")
    print("   ✅ Historical performance tracking")
    print("   ✅ Personalized course recommendations")
    print("   ✅ Success pattern recognition")
    print("   ✅ Workload and satisfaction prediction")
    print("   ✅ Similar student matching")
    print("   ✅ Course combination analysis")
    print("   ✅ Trend-based planning adjustments")
    
    print(f"\n💾 Data Files Created:")
    print("   • planning_episodic_memory.json")
    print("   • backend_episodic_memory.json")
    
    print(f"\n🚀 Episodic Memory Successfully Integrated!")


if __name__ == "__main__":
    main()
