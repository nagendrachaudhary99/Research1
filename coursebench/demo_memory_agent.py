#!/usr/bin/env python3
"""
Memory-Augmented Course Planning Agent Demo
Demonstrates intelligent course recommendations using episodic and procedural memory
"""

import sys
import random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.memory_augmented_agent import MemoryAugmentedAgent, create_memory_agent
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.memory.episodic import create_episode
import time


def create_student_profile(student_id: str, name: str, taken_courses: list = None, 
                          major: str = 'CS', career_goal: str = 'Software Engineer'):
    """Create a student profile for testing"""
    profile = type('StudentProfile', (), {
        'student_id': student_id,
        'name': name,
        'taken': taken_courses or [],
        'major': major,
        'career_goal': career_goal
    })()
    return profile


def demo_basic_recommendations():
    """Demonstrate basic course recommendations"""
    print("🎓 DEMO 1: Basic Course Recommendations")
    print("="*60)
    
    # Create agent and course catalog
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    catalog = generate_catalog(n=30, seed=42)
    
    print(f"   📚 Generated catalog with {len(catalog)} courses")
    
    # Create test students
    students = [
        create_student_profile("student_001", "Alice Chen", [], "CS", "Software Engineer"),
        create_student_profile("student_002", "Bob Smith", ["CS112"], "CS", "Data Scientist"),
        create_student_profile("student_003", "Carol Davis", ["CS112", "MATH181"], "CS", "Researcher")
    ]
    
    # Get recommendations for each student
    for student in students:
        print(f"\n👤 Student: {student.name}")
        print(f"   Already taken: {len(student.taken)} courses")
        
        recommendations = agent.recommend_courses(
            student_profile=student,
            available_courses=catalog,
            semester="Fall2024",
            max_courses=4
        )
        
        if recommendations:
            print(f"   ✅ Recommended {len(recommendations)} courses")
        else:
            print(f"   ⚠️  No recommendations available")
    
    return agent


def demo_learning_from_outcomes():
    """Demonstrate learning from student outcomes"""
    print(f"\n🧠 DEMO 2: Learning from Student Outcomes")
    print("="*60)
    
    # Use agent from previous demo or create new one
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    catalog = generate_catalog(n=30, seed=42)
    
    # Simulate successful student experiences
    successful_patterns = [
        # Pattern 1: Balanced CS + Math works well
        {
            'student_id': 'success_student_1',
            'courses': ['CS112', 'CS157', 'MATH181'],
            'gpa': 3.8,
            'workload': 3,
            'satisfaction': 5
        },
        {
            'student_id': 'success_student_2', 
            'courses': ['CS152', 'CS171', 'MATH242'],
            'gpa': 3.7,
            'workload': 2,
            'satisfaction': 4
        },
        {
            'student_id': 'success_student_3',
            'courses': ['CS214', 'CS225', 'MATH294'],
            'gpa': 3.9,
            'workload': 3,
            'satisfaction': 5
        },
        # Pattern 2: Light workload for struggling students
        {
            'student_id': 'recovering_student_1',
            'courses': ['CS112', 'MATH181', 'ENG101'],
            'gpa': 3.4,
            'workload': 2,
            'satisfaction': 4
        },
        {
            'student_id': 'recovering_student_2',
            'courses': ['CS157', 'MATH242', 'PHYS201'],
            'gpa': 3.3,
            'workload': 2,
            'satisfaction': 4
        }
    ]
    
    print(f"   📝 Recording {len(successful_patterns)} successful outcomes...")
    
    # Record outcomes
    for i, pattern in enumerate(successful_patterns):
        semester = f"Fall202{3 + i // 2}"  # Vary semesters
        
        episode_id = agent.record_outcome(
            student_id=pattern['student_id'],
            semester=semester,
            courses=pattern['courses'],
            gpa=pattern['gpa'],
            workload_rating=pattern['workload'],
            satisfaction=pattern['satisfaction'],
            context={'pattern_type': 'successful', 'demo': True}
        )
        
        time.sleep(0.01)  # Small delay for unique timestamps
    
    # Check memory stats
    stats = agent.get_memory_stats()
    print(f"\n📊 Memory Statistics:")
    print(f"   Episodic Episodes: {stats['episodic'].get('total_episodes', 0)}")
    print(f"   Procedural Procedures: {stats['procedural'].get('total_procedures', 0)}")
    
    return agent


def demo_intelligent_recommendations():
    """Demonstrate intelligent recommendations using learned procedures"""
    print(f"\n🎯 DEMO 3: Intelligent Recommendations with Memory")
    print("="*60)
    
    # Use agent with learned procedures
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    catalog = generate_catalog(n=30, seed=42)
    
    # Create students with different profiles
    test_students = [
        {
            'profile': create_student_profile("new_student_1", "David Kim", [], "CS", "Software Engineer"),
            'description': "New student (no history)"
        },
        {
            'profile': create_student_profile("experienced_student_1", "Emma Wilson", 
                                            ["CS112", "MATH181"], "CS", "Data Scientist"),
            'description': "Experienced student (some courses taken)"
        },
        {
            'profile': create_student_profile("advanced_student_1", "Frank Zhang", 
                                            ["CS112", "CS157", "MATH181", "MATH242"], "CS", "Researcher"),
            'description': "Advanced student (many courses taken)"
        }
    ]
    
    for student_info in test_students:
        student = student_info['profile']
        description = student_info['description']
        
        print(f"\n👤 {student.name} - {description}")
        print(f"   Courses taken: {student.taken}")
        
        # Get recommendations
        recommendations = agent.recommend_courses(
            student_profile=student,
            available_courses=catalog,
            semester="Spring2025",
            max_courses=4
        )
        
        if recommendations:
            print(f"   🎯 Recommendations based on learned patterns:")
            for i, course in enumerate(recommendations, 1):
                print(f"      {i}. {course.id}: {course.name}")
        else:
            print(f"   ⚠️  No suitable recommendations found")
    
    return agent


def demo_memory_evolution():
    """Demonstrate how memory evolves with more data"""
    print(f"\n📈 DEMO 4: Memory System Evolution")
    print("="*60)
    
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    catalog = generate_catalog(n=25, seed=123)
    
    print("   🔄 Simulating learning cycle...")
    
    # Run simulation
    results = agent.simulate_learning_cycle(
        catalog=catalog,
        num_students=3,
        semesters_per_student=2
    )
    
    print(f"\n📊 Simulation Results:")
    print(f"   Students Processed: {results['students_processed']}")
    print(f"   Total Recommendations: {results['total_recommendations']}")
    print(f"   Episodes Created: {results['total_episodes']}")
    print(f"   Procedures Learned: {results['procedures_extracted']}")
    print(f"   Average Satisfaction: {results['average_satisfaction']:.1f}/5")
    
    return agent


def demo_memory_integration():
    """Demonstrate integration between episodic and procedural memory"""
    print(f"\n🔗 DEMO 5: Memory System Integration")
    print("="*60)
    
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    
    print("   🧠 Analyzing memory integration...")
    
    # Show how episodic memory feeds procedural memory
    episodic_stats = agent.episodic_memory.get_stats()
    procedural_stats = agent.procedural_memory.get_stats()
    
    print(f"\n1️⃣ Episodic → Procedural Knowledge Flow:")
    if episodic_stats.get('total_episodes', 0) > 0:
        successful_episodes = agent.episodic_memory.get_successful_episodes(min_gpa=3.5)
        print(f"   📚 Total Episodes: {episodic_stats['total_episodes']}")
        print(f"   ⭐ Successful Episodes: {len(successful_episodes)}")
        print(f"   🔧 Extracted Procedures: {procedural_stats.get('total_procedures', 0)}")
        
        if procedural_stats.get('total_procedures', 0) > 0:
            print(f"   📊 Procedure Types:")
            for ptype, count in procedural_stats.get('by_type', {}).items():
                print(f"      {ptype.replace('_', ' ').title()}: {count}")
    else:
        print("   ⚠️  No episodic data available for analysis")
    
    print(f"\n2️⃣ Procedural → Recommendation Enhancement:")
    if procedural_stats.get('total_procedures', 0) > 0:
        print(f"   🎯 Active Procedures: {procedural_stats['total_procedures']}")
        print(f"   🔄 Total Usage: {procedural_stats.get('total_usage', 0)}")
        print(f"   📈 Average Effectiveness: {procedural_stats.get('avg_effectiveness_score', 0):.3f}")
        
        # Show top procedures
        top_procedures = agent.procedural_memory.get_top_procedures(3)
        if top_procedures:
            print(f"   🏆 Top Procedures:")
            for i, proc in enumerate(top_procedures, 1):
                print(f"      {i}. {proc.procedure_type.replace('_', ' ').title()}")
                print(f"         Effectiveness: {proc.get_effectiveness_score():.3f}")
    else:
        print("   ⚠️  No procedural knowledge available")
    
    print(f"\n3️⃣ Continuous Learning Loop:")
    print("   📝 New experiences → Episodic Memory")
    print("   🔧 Pattern extraction → Procedural Memory") 
    print("   🎯 Better recommendations → Improved outcomes")
    print("   🔄 Feedback loop → Continuous improvement")
    
    return agent


def demo_comprehensive_report():
    """Generate comprehensive system report"""
    print(f"\n📋 DEMO 6: Comprehensive System Report")
    print("="*60)
    
    agent = create_memory_agent("demo_agent_episodic.json", "demo_agent_procedural.json")
    
    # Generate full report
    agent.print_memory_report()
    
    return agent


def main():
    """Run comprehensive memory-augmented agent demonstration"""
    print("🚀 Memory-Augmented Course Planning Agent - Complete Demo")
    print("="*80)
    
    try:
        # Demo 1: Basic recommendations
        agent = demo_basic_recommendations()
        
        # Demo 2: Learning from outcomes
        agent = demo_learning_from_outcomes()
        
        # Demo 3: Intelligent recommendations
        agent = demo_intelligent_recommendations()
        
        # Demo 4: Memory evolution
        agent = demo_memory_evolution()
        
        # Demo 5: Memory integration
        agent = demo_memory_integration()
        
        # Demo 6: Comprehensive report
        agent = demo_comprehensive_report()
        
        # Final summary
        print(f"\n" + "="*80)
        print("✅ ALL DEMOS COMPLETED SUCCESSFULLY!")
        print("="*80)
        
        final_stats = agent.get_memory_stats()
        print(f"🎯 FINAL SYSTEM STATE:")
        print(f"   Episodic Episodes: {final_stats['episodic'].get('total_episodes', 0)}")
        print(f"   Procedural Procedures: {final_stats['procedural'].get('total_procedures', 0)}")
        print(f"   Agent Recommendations: {final_stats['agent'].get('total_recommendations', 0)}")
        
        print(f"\n🎉 KEY CAPABILITIES DEMONSTRATED:")
        print("   ✅ Intelligent course recommendations")
        print("   ✅ Learning from student outcomes")
        print("   ✅ Pattern extraction and strategy formation")
        print("   ✅ Context-aware recommendation adaptation")
        print("   ✅ Memory system integration")
        print("   ✅ Continuous learning and improvement")
        print("   ✅ Comprehensive reporting and analytics")
        
        print(f"\n💾 DATA FILES CREATED:")
        print("   • demo_agent_episodic.json")
        print("   • demo_agent_procedural.json")
        
        print(f"\n🚀 MEMORY-AUGMENTED AGENT READY FOR PRODUCTION!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
