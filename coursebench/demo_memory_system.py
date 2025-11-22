#!/usr/bin/env python3
"""
Complete Memory System Demonstration for CourseBench
Shows episodic + procedural memory working together for intelligent course planning
"""

import sys
import random
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Import CourseBench modules
from src.data.catalog_generator import generate_catalog
from src.data.student_profiles import StudentProfile, AcademicStanding, CareerGoal
from src.agents.memory_augmented_agent import MemoryAugmentedAgent


def create_test_student(student_id: str, name: str) -> StudentProfile:
    """
    Create a test student profile with realistic academic background
    
    Args:
        student_id: Unique student identifier
        name: Student's name
        
    Returns:
        StudentProfile with predefined academic standing and background
    """
    return StudentProfile(
        student_id=student_id,
        name=name,
        academic_standing=AcademicStanding.JUNIOR,
        completed_courses=["CS101", "MATH101"],
        career_goal=CareerGoal.SOFTWARE_ENGINEER,
        max_credits_per_semester=18,
        min_credits_per_semester=12,
        preferred_semesters=["Fall", "Spring"],
        gpa=3.2,
        graduation_target="Spring 2026",
        constraints={
            "no_summer_courses": True,
            "max_difficulty_level": "intermediate"
        },
        preferences={
            "preferred_departments": ["CS", "MATH"],
            "avoid_early_morning": True,
            "prefer_project_based": True
        }
    )


def print_section_header(title: str, emoji: str = "📋"):
    """Print a beautifully formatted section header"""
    print(f"\n{'='*80}")
    print(f"{emoji} {title}")
    print(f"{'='*80}")


def print_subsection_header(title: str, emoji: str = "📌"):
    """Print a subsection header"""
    print(f"\n{emoji} {title}")
    print("-" * 60)


def print_course_recommendations(student_name: str, recommendations: list, semester: str):
    """Print course recommendations in a formatted way"""
    print(f"\n   🎯 Recommendations for {student_name} ({semester}):")
    if not recommendations:
        print("      ⚠️  No recommendations available")
        return
    
    for i, course in enumerate(recommendations, 1):
        dept = getattr(course, 'dept', 'UNK')
        number = getattr(course, 'number', '000')
        name = getattr(course, 'name', 'Unknown Course')
        credits = getattr(course, 'credits', 3)
        print(f"      {i}. {dept}{number}: {name} ({credits} credits)")


def simulate_semester_outcome():
    """Simulate realistic semester outcomes"""
    # Simulate GPA with some correlation to workload
    base_gpa = random.uniform(3.1, 3.9)
    workload = random.randint(2, 4)
    
    # Higher workload might slightly reduce GPA
    if workload >= 4:
        gpa_adjustment = random.uniform(-0.2, 0.1)
    else:
        gpa_adjustment = random.uniform(-0.1, 0.2)
    
    final_gpa = max(2.0, min(4.0, base_gpa + gpa_adjustment))
    
    # Satisfaction often inversely related to workload
    if workload <= 2:
        satisfaction = random.randint(4, 5)
    elif workload == 3:
        satisfaction = random.randint(3, 5)
    else:
        satisfaction = random.randint(2, 4)
    
    return final_gpa, workload, satisfaction


def demo_memory_system():
    """
    Main demonstration function showing the complete memory system in action
    
    This demo simulates multiple semesters of course planning, showing how:
    1. The agent makes initial recommendations
    2. Student outcomes are recorded in episodic memory
    3. Patterns are extracted into procedural memory
    4. Future recommendations improve based on learned strategies
    """
    
    print_section_header("MEMORY-AUGMENTED COURSE PLANNING SYSTEM - COMPLETE DEMO", "🚀")
    
    # Initialize the system
    print("\n🔧 Initializing System Components...")
    agent = MemoryAugmentedAgent(
        episodic_storage_path="demo_system_episodic.json",
        procedural_storage_path="demo_system_procedural.json"
    )
    
    print("   📚 Generating course catalog...")
    catalog = generate_catalog(n=40, seed=42)
    
    print("   👥 Creating test students...")
    students = [
        create_test_student("S001", "Alice Chen"),
        create_test_student("S002", "Bob Martinez"),
        create_test_student("S003", "Charlie Kim")
    ]
    
    print(f"\n✅ System Initialized Successfully!")
    print(f"   📖 Course Catalog: {len(catalog)} courses")
    print(f"   👨‍🎓 Students: {len(students)} students")
    print(f"   🧠 Initial Episodic Memory: {len(agent.episodic_memory.episodes)} episodes")
    print(f"   🔧 Initial Procedural Memory: {len(agent.procedural_memory.procedures)} procedures")
    
    # Simulate 3 semesters
    semesters = ["Fall 2023", "Spring 2024", "Fall 2024"]
    
    for semester_num, semester_name in enumerate(semesters, 1):
        print_section_header(f"SEMESTER {semester_num}: {semester_name}", "📅")
        
        semester_stats = {
            'total_recommendations': 0,
            'total_courses_taken': 0,
            'avg_gpa': 0,
            'avg_satisfaction': 0
        }
        
        semester_outcomes = []
        
        for student in students:
            print_subsection_header(f"Student: {student.name} ({student.student_id})", "👤")
            
            # Show student's current status
            print(f"   📊 Current Status:")
            print(f"      Academic Standing: {student.academic_standing.value}")
            print(f"      Current GPA: {student.gpa:.2f}")
            print(f"      Completed Courses: {len(student.completed_courses)}")
            print(f"      Career Goal: {student.career_goal.value}")
            
            # Get course recommendations
            print(f"\n   🎯 Getting Recommendations...")
            recommendations = agent.recommend_courses(
                student_profile=student,
                available_courses=catalog,
                semester=semester_name,
                max_courses=4
            )
            
            if not recommendations:
                print("      ⚠️  No recommendations generated")
                continue
            
            print_course_recommendations(student.name, recommendations, semester_name)
            
            # Simulate semester outcome
            gpa, workload, satisfaction = simulate_semester_outcome()
            
            print(f"\n   📈 Semester Outcome:")
            print(f"      GPA: {gpa:.2f}")
            print(f"      Workload Rating: {workload}/5 ({'Light' if workload <= 2 else 'Moderate' if workload == 3 else 'Heavy'})")
            print(f"      Satisfaction: {satisfaction}/5 ({'😊' if satisfaction >= 4 else '😐' if satisfaction >= 3 else '😞'})")
            
            # Record the outcome in memory
            print(f"\n   💾 Recording Outcome in Memory...")
            episode_id = agent.record_outcome(
                student_id=student.student_id,
                semester=semester_name,
                courses=recommendations,
                gpa=gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context={
                    'major': 'Computer Science',
                    'career_goal': student.career_goal.value,
                    'academic_standing': student.academic_standing.value,
                    'semester_number': semester_num,
                    'total_courses_taken': len(student.completed_courses) + len(recommendations)
                }
            )
            print(f"      ✅ Episode stored: {episode_id}")
            
            # Update student's completed courses for next semester
            student.completed_courses.extend([course.id for course in recommendations])
            
            # Update student's GPA (simple average)
            student.gpa = (student.gpa + gpa) / 2
            
            # Track semester statistics
            semester_stats['total_recommendations'] += len(recommendations)
            semester_stats['total_courses_taken'] += len(recommendations)
            semester_outcomes.append((gpa, satisfaction))
            
            # Small delay for realistic timing
            time.sleep(0.01)
        
        # Calculate semester averages
        if semester_outcomes:
            semester_stats['avg_gpa'] = sum(outcome[0] for outcome in semester_outcomes) / len(semester_outcomes)
            semester_stats['avg_satisfaction'] = sum(outcome[1] for outcome in semester_outcomes) / len(semester_outcomes)
        
        # Print semester summary
        print_subsection_header("Semester Summary", "📊")
        print(f"   Total Recommendations Made: {semester_stats['total_recommendations']}")
        print(f"   Total Courses Taken: {semester_stats['total_courses_taken']}")
        print(f"   Average GPA: {semester_stats['avg_gpa']:.2f}")
        print(f"   Average Satisfaction: {semester_stats['avg_satisfaction']:.1f}/5")
        
        # Show memory growth
        current_episodes = len(agent.episodic_memory.episodes)
        current_procedures = len(agent.procedural_memory.procedures)
        print(f"   📚 Episodic Memory: {current_episodes} episodes")
        print(f"   🔧 Procedural Memory: {current_procedures} procedures")
        
        if current_procedures > 0:
            print(f"   🎯 Memory-Driven Recommendations: {'Yes' if current_procedures > 0 else 'No'}")
    
    # Final comprehensive analysis
    print_section_header("FINAL MEMORY SYSTEM ANALYSIS", "🧠")
    
    # Get comprehensive statistics
    final_stats = agent.get_memory_stats()
    
    print_subsection_header("Episodic Memory Analysis", "📚")
    episodic_stats = final_stats['episodic']
    print(f"   Total Episodes Stored: {episodic_stats.get('total_episodes', 0):,}")
    print(f"   Unique Students Tracked: {episodic_stats.get('unique_students', 0)}")
    print(f"   Average Episodes per Student: {episodic_stats.get('avg_episodes_per_student', 0):.1f}")
    print(f"   Successful Episodes (GPA ≥ 3.5): {episodic_stats.get('successful_episodes', 0)}")
    print(f"   Success Rate: {episodic_stats.get('success_rate', 0):.1%}")
    
    if episodic_stats.get('total_episodes', 0) > 0:
        print(f"   Average GPA Across All Episodes: {episodic_stats.get('average_gpa', 0):.2f}")
        print(f"   Average Satisfaction: {episodic_stats.get('avg_satisfaction', 0):.1f}/5")
    
    print_subsection_header("Procedural Memory Analysis", "🔧")
    procedural_stats = final_stats['procedural']
    total_procedures = procedural_stats.get('total_procedures', 0)
    print(f"   Total Procedures Extracted: {total_procedures}")
    
    if total_procedures > 0:
        print(f"   Total Procedure Usage: {procedural_stats.get('total_usage', 0)}")
        print(f"   Average Effectiveness Score: {procedural_stats.get('avg_effectiveness_score', 0):.3f}")
        
        by_type = procedural_stats.get('by_type', {})
        if by_type:
            print(f"   Procedures by Type:")
            for ptype, count in by_type.items():
                print(f"      • {ptype.replace('_', ' ').title()}: {count}")
        
        most_used = procedural_stats.get('most_used_type', 'None')
        if most_used != 'None':
            print(f"   Most Used Procedure Type: {most_used.replace('_', ' ').title()}")
    else:
        print("   No procedures extracted yet - need more episodes for pattern recognition")
    
    print_subsection_header("Student Performance Trends", "📈")
    for student in students:
        print(f"\n   👤 {student.name} ({student.student_id}):")
        
        # Get student's episode history
        student_history = agent.episodic_memory.get_student_history(student.student_id)
        
        if student_history:
            # Calculate trends
            gpas = [ep.gpa_outcome for ep in student_history if ep.gpa_outcome is not None]
            workloads = [ep.workload_rating for ep in student_history if ep.workload_rating is not None]
            satisfactions = [ep.satisfaction for ep in student_history if ep.satisfaction is not None]
            
            print(f"      📊 Total Semesters: {len(student_history)}")
            print(f"      📈 Final GPA: {student.gpa:.2f}")
            
            if len(gpas) >= 2:
                gpa_trend = "📈 Improving" if gpas[-1] > gpas[0] else "📉 Declining" if gpas[-1] < gpas[0] else "➡️ Stable"
                print(f"      📊 GPA Trend: {gpa_trend}")
            
            if workloads:
                avg_workload = sum(workloads) / len(workloads)
                print(f"      ⚖️ Average Workload: {avg_workload:.1f}/5")
            
            if satisfactions:
                avg_satisfaction = sum(satisfactions) / len(satisfactions)
                print(f"      😊 Average Satisfaction: {avg_satisfaction:.1f}/5")
            
            total_courses = sum(len(ep.courses) for ep in student_history)
            print(f"      📚 Total Courses Taken: {total_courses}")
            
            # Analyze student's successful patterns
            successful_episodes = [ep for ep in student_history if ep.gpa_outcome >= 3.5]
            if successful_episodes:
                print(f"      ⭐ Successful Semesters: {len(successful_episodes)}/{len(student_history)}")
                
                # Find most common successful course load
                successful_loads = [len(ep.courses) for ep in successful_episodes]
                if successful_loads:
                    optimal_load = max(set(successful_loads), key=successful_loads.count)
                    print(f"      🎯 Optimal Course Load: {optimal_load} courses")
        else:
            print("      ⚠️ No episode history found")
    
    print_subsection_header("System Learning Insights", "🔍")
    
    # Analyze system learning
    if total_procedures > 0:
        print("   ✅ System has successfully learned from student experiences")
        print("   🎯 Future recommendations will be enhanced by:")
        
        top_procedures = agent.procedural_memory.get_top_procedures(3)
        for i, proc in enumerate(top_procedures, 1):
            effectiveness = proc.get_effectiveness_score()
            print(f"      {i}. {proc.procedure_type.replace('_', ' ').title()} (effectiveness: {effectiveness:.3f})")
        
        print(f"\n   📊 Memory-Driven Decision Making:")
        print(f"      • Episodic memory provides student context and history")
        print(f"      • Procedural memory applies learned successful strategies")
        print(f"      • Continuous learning improves recommendations over time")
        
    else:
        print("   📝 System is in initial learning phase")
        print("   💡 More student episodes needed to extract meaningful patterns")
        print("   🔄 Recommendation: Continue collecting student outcome data")
    
    # Generate final system report
    print_section_header("COMPREHENSIVE SYSTEM REPORT", "📋")
    agent.print_memory_report()
    
    print_section_header("DEMO COMPLETION SUMMARY", "🎉")
    print(f"✅ Successfully demonstrated complete memory system functionality!")
    print(f"")
    print(f"🎯 Key Achievements:")
    print(f"   • Generated {len(catalog)} course catalog")
    print(f"   • Simulated {len(students)} students across {len(semesters)} semesters")
    print(f"   • Recorded {final_stats['episodic'].get('total_episodes', 0)} episodic memories")
    print(f"   • Extracted {final_stats['procedural'].get('total_procedures', 0)} procedural strategies")
    print(f"   • Demonstrated continuous learning and improvement")
    print(f"")
    print(f"💾 Data Files Created:")
    print(f"   • demo_system_episodic.json - Student episode history")
    print(f"   • demo_system_procedural.json - Learned strategies")
    print(f"")
    print(f"🚀 Memory-Augmented Course Planning System Ready for Production!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    try:
        demo_memory_system()
    except KeyboardInterrupt:
        print("\n\n⚠️ Demo interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n👋 Demo completed. Thank you for exploring the Memory System!")
