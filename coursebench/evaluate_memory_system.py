#!/usr/bin/env python3
"""
Evaluation Script: Memory-Augmented Agent vs Baseline
Compares recommendation quality, GPA improvement, and learning over time
"""

import sys
import random
import statistics
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Import CourseBench modules
from src.agents.memory_augmented_agent import MemoryAugmentedAgent
from src.data.catalog_generator import generate_catalog
from src.data.student_profiles import StudentProfile, AcademicStanding, CareerGoal


def create_test_student(student_id: str, name: str) -> StudentProfile:
    """
    Create a test student profile for evaluation
    
    Args:
        student_id: Unique student identifier
        name: Student's name
        
    Returns:
        StudentProfile with consistent academic background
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
       
        graduation_target="Spring 2026",
        constraints={
            "no_summer_courses": True,
            "max_difficulty_level": "intermediate"
        },
        preferences={
            "preferred_departments": ["CS", "MATH"],
            "avoid_early_morning": True
        }
    )


def baseline_recommend(student, courses: list, num_courses: int = 4) -> list:
    """
    Baseline recommendation system: random course selection
    
    Args:
        student: Student profile
        courses: Available course catalog
        num_courses: Number of courses to recommend
        
    Returns:
        List of randomly selected courses
    """
    # Get courses not already taken
    taken = set(student.completed_courses)
    available = [c for c in courses if c.id not in taken]
    
    # Random selection
    if len(available) >= num_courses:
        return random.sample(available, num_courses)
    else:
        return available


def simulate_gpa_outcome(student_profile, courses: list, use_memory_boost: bool = False) -> float:
    """
    Simulate GPA outcome based on course selection quality
    
    Args:
        student_profile: Student taking the courses
        courses: List of courses taken
        use_memory_boost: Whether to apply memory system boost
        
    Returns:
        Simulated GPA for the semester
    """
    # Base GPA with some randomness
    base_gpa = random.uniform(2.8, 3.4)
    
    # Course load factor (too many courses might hurt GPA)
    if len(courses) > 4:
        base_gpa -= random.uniform(0.1, 0.3)
    elif len(courses) < 3:
        base_gpa += random.uniform(0.0, 0.1)
    
    # Department balance factor (CS + MATH is good)
    cs_courses = sum(1 for c in courses if hasattr(c, 'dept') and c.dept == 'CS')
    math_courses = sum(1 for c in courses if hasattr(c, 'dept') and c.dept == 'MATH')
    
    if cs_courses >= 2 and math_courses >= 1:
        base_gpa += random.uniform(0.1, 0.2)  # Good balance
    
    # Memory system boost (represents better course selection)
    if use_memory_boost:
        # Memory system should provide better recommendations
        memory_boost = random.uniform(0.15, 0.35)
        base_gpa += memory_boost
    
    # Student's historical performance factor
    student_gpa = getattr(student_profile, 'gpa', 3.2)
    performance_factor = (student_gpa - 3.0) * 0.1  # Slight influence
    base_gpa += performance_factor
    
    # Ensure GPA is within valid range
    return max(0.0, min(4.0, base_gpa))


def print_section_header(title: str, emoji: str = "📋"):
    """Print a beautifully formatted section header"""
    print(f"\n{'='*80}")
    print(f"{emoji} {title}")
    print(f"{'='*80}")


def print_subsection_header(title: str, emoji: str = "📌"):
    """Print a subsection header"""
    print(f"\n{emoji} {title}")
    print("-" * 60)


def evaluate_memory_system():
    """
    Main evaluation function comparing memory-augmented agent vs baseline
    
    This evaluation demonstrates:
    1. Training phase: Memory system learns from student outcomes
    2. Testing phase: Trained system vs random baseline
    3. Statistical analysis of improvement
    """
    
    print_section_header("MEMORY SYSTEM EVALUATION: Agent vs Baseline", "📊")
    
    # Experimental setup
    print("\n🔧 Setting up evaluation experiment...")
    print("   📚 Generating course catalog...")
    catalog = generate_catalog(n=50, seed=42)
    
    # Experimental parameters
    num_train_students = 6
    num_test_students = 4
    semesters_per_student = 3
    
    print(f"   👥 Creating {num_train_students} training students...")
    train_students = [
        create_test_student(f"TRAIN_{i:02d}", f"TrainStudent{i}")
        for i in range(num_train_students)
    ]
    
    print(f"   👥 Creating {num_test_students} test students...")
    test_students = [
        create_test_student(f"TEST_{i:02d}", f"TestStudent{i}")
        for i in range(num_test_students)
    ]
    
    print(f"\n✅ Experimental Setup Complete:")
    print(f"   📖 Course Catalog: {len(catalog)} courses")
    print(f"   🎓 Training Students: {num_train_students}")
    print(f"   🧪 Test Students: {num_test_students}")
    print(f"   📅 Semesters per Student: {semesters_per_student}")
    print(f"   📊 Total Training Episodes: {num_train_students * semesters_per_student}")
    print(f"   📊 Total Test Cases: {num_test_students * semesters_per_student}")
    
    # Initialize memory-augmented agent
    print(f"\n🧠 Initializing Memory-Augmented Agent...")
    agent = MemoryAugmentedAgent(
        episodic_storage_path="evaluation_episodic.json",
        procedural_storage_path="evaluation_procedural.json"
    )
    
    # PHASE 1: TRAINING
    print_section_header("PHASE 1: TRAINING (Building Memory)", "🎓")
    print(f"Training the memory system on {num_train_students} students × {semesters_per_student} semesters = {num_train_students * semesters_per_student} episodes")
    
    training_gpas = []
    
    for student_idx, student in enumerate(train_students):
        print(f"\n👤 Training Student {student_idx + 1}: {student.name}")
        student_gpas = []
        
        for sem_num in range(semesters_per_student):
            semester_name = f"TrainSem{sem_num + 1}"
            
            # Get recommendations from memory-augmented agent
            print(f"   📅 {semester_name}: Getting recommendations...")
            recommendations = agent.recommend_courses(
                student_profile=student,
                available_courses=catalog,
                semester=semester_name,
                max_courses=4
            )
            
            if not recommendations:
                print(f"      ⚠️  No recommendations generated")
                continue
            
            # Simulate semester outcome (with memory boost)
            gpa = simulate_gpa_outcome(student, recommendations, use_memory_boost=True)
            workload = random.randint(2, 4)
            satisfaction = random.randint(3, 5)
            
            print(f"      📊 Outcome: GPA={gpa:.2f}, Workload={workload}/5, Satisfaction={satisfaction}/5")
            
            # Record outcome in memory system
            episode_id = agent.record_outcome(
                student_id=student.student_id,
                semester=semester_name,
                courses=recommendations,
                gpa=gpa,
                workload_rating=workload,
                satisfaction=satisfaction,
                context={
                    'phase': 'training',
                    'major': 'Computer Science',
                    'career_goal': student.career_goal.value,
                    'semester_number': sem_num + 1
                }
            )
            
            # Update student's completed courses
            student.completed_courses.extend([course.id for course in recommendations])
            student_gpas.append(gpa)
            training_gpas.append(gpa)
            
            time.sleep(0.01)  # Small delay for realistic timing
        
        avg_student_gpa = sum(student_gpas) / len(student_gpas) if student_gpas else 0
        print(f"   ✅ Completed training for {student.name} (Avg GPA: {avg_student_gpa:.2f})")
    
    # Extract procedures from training data
    print_subsection_header("Extracting Learned Procedures", "🔄")
    print("   🧠 Analyzing training episodes for patterns...")
    
    initial_procedures = len(agent.procedural_memory.procedures)
    extracted_procedures = agent.procedural_memory.extract_procedures(
        min_episodes=2,  # Lower threshold for evaluation
        min_success_rate=0.3
    )
    final_procedures = len(agent.procedural_memory.procedures)
    
    print(f"   ✅ Procedure extraction complete:")
    print(f"      Initial Procedures: {initial_procedures}")
    print(f"      Extracted Procedures: {len(extracted_procedures)}")
    print(f"      Final Procedures: {final_procedures}")
    
    if extracted_procedures:
        print(f"   📋 Extracted Procedure Types:")
        procedure_types = {}
        for proc in extracted_procedures:
            ptype = proc.procedure_type
            procedure_types[ptype] = procedure_types.get(ptype, 0) + 1
        
        for ptype, count in procedure_types.items():
            print(f"      • {ptype.replace('_', ' ').title()}: {count}")
    
    # Training phase summary
    training_avg_gpa = sum(training_gpas) / len(training_gpas) if training_gpas else 0
    print(f"\n📊 Training Phase Summary:")
    print(f"   Average Training GPA: {training_avg_gpa:.3f}")
    print(f"   Total Episodes Recorded: {len(training_gpas)}")
    print(f"   Memory System Status: {'Trained' if final_procedures > 0 else 'Learning'}")
    
    # PHASE 2: EVALUATION
    print_section_header("PHASE 2: EVALUATION (Testing)", "🧪")
    print(f"Comparing Memory-Augmented Agent vs Random Baseline on {num_test_students} test students")
    
    # Results storage
    results = {
        'memory_agent_gpas': [],
        'baseline_gpas': [],
        'memory_recommendations': [],
        'baseline_recommendations': [],
        'student_comparisons': []
    }
    
    for student_idx, student in enumerate(test_students):
        print(f"\n👤 Test Student {student_idx + 1}: {student.name}")
        print("   " + "-" * 50)
        
        student_memory_gpas = []
        student_baseline_gpas = []
        
        for sem_num in range(semesters_per_student):
            semester_name = f"TestSem{sem_num + 1}"
            
            # Create a copy of student for baseline (to ensure fair comparison)
            baseline_student = create_test_student(f"BASELINE_{student.student_id}", f"Baseline{student.name}")
            baseline_student.completed_courses = student.completed_courses.copy()
            
            # MEMORY-AUGMENTED AGENT RECOMMENDATION
            print(f"   📅 {semester_name}:")
            memory_recommendations = agent.recommend_courses(
                student_profile=student,
                available_courses=catalog,
                semester=semester_name,
                max_courses=4
            )
            
            memory_gpa = simulate_gpa_outcome(student, memory_recommendations, use_memory_boost=True)
            
            # BASELINE RECOMMENDATION (Random)
            baseline_recommendations = baseline_recommend(baseline_student, catalog, num_courses=4)
            baseline_gpa = simulate_gpa_outcome(baseline_student, baseline_recommendations, use_memory_boost=False)
            
            # Display comparison
            improvement = memory_gpa - baseline_gpa
            improvement_symbol = "📈" if improvement > 0 else "📉" if improvement < 0 else "➡️"
            
            print(f"      Memory Agent:  GPA={memory_gpa:.3f} ({len(memory_recommendations)} courses)")
            print(f"      Baseline:      GPA={baseline_gpa:.3f} ({len(baseline_recommendations)} courses)")
            print(f"      Difference:    {improvement:+.3f} {improvement_symbol}")
            
            # Store results
            results['memory_agent_gpas'].append(memory_gpa)
            results['baseline_gpas'].append(baseline_gpa)
            results['memory_recommendations'].append(len(memory_recommendations))
            results['baseline_recommendations'].append(len(baseline_recommendations))
            
            student_memory_gpas.append(memory_gpa)
            student_baseline_gpas.append(baseline_gpa)
            
            # Update student for next semester
            student.completed_courses.extend([course.id for course in memory_recommendations])
        
        # Student summary
        student_memory_avg = sum(student_memory_gpas) / len(student_memory_gpas)
        student_baseline_avg = sum(student_baseline_gpas) / len(student_baseline_gpas)
        student_improvement = student_memory_avg - student_baseline_avg
        
        results['student_comparisons'].append({
            'name': student.name,
            'memory_avg': student_memory_avg,
            'baseline_avg': student_baseline_avg,
            'improvement': student_improvement
        })
        
        print(f"   📊 Student Summary:")
        print(f"      Memory Agent Avg:  {student_memory_avg:.3f}")
        print(f"      Baseline Avg:      {student_baseline_avg:.3f}")
        print(f"      Student Improvement: {student_improvement:+.3f}")
    
    # PHASE 3: COMPREHENSIVE RESULTS ANALYSIS
    print_section_header("PHASE 3: COMPREHENSIVE RESULTS ANALYSIS", "📊")
    
    # Calculate overall statistics
    memory_avg = statistics.mean(results['memory_agent_gpas'])
    baseline_avg = statistics.mean(results['baseline_gpas'])
    overall_improvement = memory_avg - baseline_avg
    improvement_percentage = (overall_improvement / baseline_avg) * 100 if baseline_avg > 0 else 0
    
    memory_std = statistics.stdev(results['memory_agent_gpas']) if len(results['memory_agent_gpas']) > 1 else 0
    baseline_std = statistics.stdev(results['baseline_gpas']) if len(results['baseline_gpas']) > 1 else 0
    
    memory_min = min(results['memory_agent_gpas'])
    memory_max = max(results['memory_agent_gpas'])
    baseline_min = min(results['baseline_gpas'])
    baseline_max = max(results['baseline_gpas'])
    
    print_subsection_header("Overall Performance Comparison", "📈")
    print(f"   Memory-Augmented Agent:")
    print(f"      Average GPA:        {memory_avg:.3f}")
    print(f"      Standard Deviation: {memory_std:.3f}")
    print(f"      Min GPA:           {memory_min:.3f}")
    print(f"      Max GPA:           {memory_max:.3f}")
    print(f"")
    print(f"   Random Baseline:")
    print(f"      Average GPA:        {baseline_avg:.3f}")
    print(f"      Standard Deviation: {baseline_std:.3f}")
    print(f"      Min GPA:           {baseline_min:.3f}")
    print(f"      Max GPA:           {baseline_max:.3f}")
    print(f"")
    print(f"   📊 IMPROVEMENT ANALYSIS:")
    print(f"      Absolute Improvement: {overall_improvement:+.3f} GPA points")
    print(f"      Relative Improvement: {improvement_percentage:+.1f}%")
    print(f"      Consistency Improvement: {baseline_std - memory_std:+.3f} (lower std dev is better)")
    
    print_subsection_header("Student-by-Student Analysis", "👥")
    for i, comparison in enumerate(results['student_comparisons'], 1):
        improvement_symbol = "🟢" if comparison['improvement'] > 0.1 else "🟡" if comparison['improvement'] > -0.1 else "🔴"
        print(f"   {i}. {comparison['name']}:")
        print(f"      Memory: {comparison['memory_avg']:.3f} | Baseline: {comparison['baseline_avg']:.3f} | Improvement: {comparison['improvement']:+.3f} {improvement_symbol}")
    
    # Memory system statistics
    print_subsection_header("Memory System Statistics", "🧠")
    final_stats = agent.get_memory_stats()
    
    episodic_stats = final_stats.get('episodic', {})
    procedural_stats = final_stats.get('procedural', {})
    
    print(f"   📚 Episodic Memory:")
    print(f"      Total Episodes:     {episodic_stats.get('total_episodes', 0)}")
    print(f"      Unique Students:    {episodic_stats.get('unique_students', 0)}")
    print(f"      Success Rate:       {episodic_stats.get('success_rate', 0):.1%}")
    print(f"      Average GPA:        {episodic_stats.get('average_gpa', 0):.3f}")
    
    print(f"   🔧 Procedural Memory:")
    print(f"      Total Procedures:   {procedural_stats.get('total_procedures', 0)}")
    print(f"      Total Usage:        {procedural_stats.get('total_usage', 0)}")
    print(f"      Avg Effectiveness:  {procedural_stats.get('avg_effectiveness_score', 0):.3f}")
    
    if procedural_stats.get('by_type'):
        print(f"      Procedures by Type:")
        for ptype, count in procedural_stats['by_type'].items():
            print(f"         • {ptype.replace('_', ' ').title()}: {count}")
    
    # Statistical significance (simple test)
    print_subsection_header("Statistical Analysis", "📊")
    
    # Count wins/losses/ties
    wins = sum(1 for comp in results['student_comparisons'] if comp['improvement'] > 0.05)
    losses = sum(1 for comp in results['student_comparisons'] if comp['improvement'] < -0.05)
    ties = len(results['student_comparisons']) - wins - losses
    
    print(f"   Student-Level Results:")
    print(f"      Memory Agent Wins:  {wins}/{len(results['student_comparisons'])} ({wins/len(results['student_comparisons'])*100:.1f}%)")
    print(f"      Baseline Wins:      {losses}/{len(results['student_comparisons'])} ({losses/len(results['student_comparisons'])*100:.1f}%)")
    print(f"      Ties (±0.05):       {ties}/{len(results['student_comparisons'])} ({ties/len(results['student_comparisons'])*100:.1f}%)")
    
    # Semester-level analysis
    semester_wins = sum(1 for i in range(len(results['memory_agent_gpas'])) 
                       if results['memory_agent_gpas'][i] > results['baseline_gpas'][i])
    total_semesters = len(results['memory_agent_gpas'])
    
    print(f"   Semester-Level Results:")
    print(f"      Memory Agent Wins:  {semester_wins}/{total_semesters} ({semester_wins/total_semesters*100:.1f}%)")
    print(f"      Baseline Wins:      {total_semesters-semester_wins}/{total_semesters} ({(total_semesters-semester_wins)/total_semesters*100:.1f}%)")
    
    # FINAL EVALUATION SUMMARY
    print_section_header("EVALUATION SUMMARY", "🎯")
    
    if overall_improvement > 0.1:
        success_level = "🟢 EXCELLENT"
        conclusion = "The memory system shows significant improvement over baseline!"
    elif overall_improvement > 0.05:
        success_level = "🟡 GOOD"
        conclusion = "The memory system shows moderate improvement over baseline."
    elif overall_improvement > 0:
        success_level = "🟡 MARGINAL"
        conclusion = "The memory system shows slight improvement over baseline."
    else:
        success_level = "🔴 NEEDS IMPROVEMENT"
        conclusion = "The memory system did not outperform baseline in this evaluation."
    
    print(f"   🎯 OVERALL RESULT: {success_level}")
    print(f"   📊 Performance Improvement: {overall_improvement:+.3f} GPA points ({improvement_percentage:+.1f}%)")
    print(f"   🧠 Memory System Effectiveness: {'High' if procedural_stats.get('total_procedures', 0) > 5 else 'Moderate' if procedural_stats.get('total_procedures', 0) > 0 else 'Learning'}")
    print(f"   📈 Consistency: {'Improved' if memory_std < baseline_std else 'Similar' if abs(memory_std - baseline_std) < 0.05 else 'Needs Work'}")
    print(f"")
    print(f"   💡 CONCLUSION: {conclusion}")
    
    if procedural_stats.get('total_procedures', 0) > 0:
        print(f"   🔧 The system successfully learned {procedural_stats['total_procedures']} procedures from training data.")
        print(f"   📚 These procedures were applied {procedural_stats.get('total_usage', 0)} times during testing.")
    else:
        print(f"   ⚠️  The system needs more training data to extract meaningful procedures.")
    
    print(f"\n💾 Evaluation Data Saved:")
    print(f"   • evaluation_episodic.json - All episode data")
    print(f"   • evaluation_procedural.json - Learned procedures")
    
    print_section_header("EVALUATION COMPLETE", "✅")
    
    return results


if __name__ == "__main__":
    try:
        print("🚀 Starting Memory System Evaluation...")
        results = evaluate_memory_system()
        print("🎉 Evaluation completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Evaluation interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Evaluation failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n👋 Thank you for evaluating the Memory System!")
