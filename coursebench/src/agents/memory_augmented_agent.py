"""
Memory-Augmented Course Planning Agent for CourseBench
Combines episodic and procedural memory to make intelligent course recommendations
"""

import sys
import random
import logging
import time
from pathlib import Path
from collections import defaultdict, Counter
from typing import List, Dict, Any, Optional, Tuple

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from memory.episodic import EpisodicMemory, Episode, create_episode
from memory.procedural import ProceduralMemory
from data.catalog_generator import sample_student_profile
from data.schema import Course

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MemoryAugmentedAgent:
    """
    Intelligent course planning agent with episodic and procedural memory
    
    This agent learns from past student experiences (episodic memory) and
    extracts reusable strategies (procedural memory) to make better course
    recommendations for future students.
    """
    
    def __init__(self, episodic_storage_path: str = "agent_episodic_memory.json",
                 procedural_storage_path: str = "agent_procedural_memory.json"):
        """
        Initialize the memory-augmented agent
        
        Args:
            episodic_storage_path: Path to episodic memory storage
            procedural_storage_path: Path to procedural memory storage
        """
        print("🧠 Initializing Memory-Augmented Course Planning Agent...")
        
        # Initialize memory systems
        self.episodic_memory = EpisodicMemory(storage_path=episodic_storage_path)
        self.procedural_memory = ProceduralMemory(
            episodic_memory=self.episodic_memory,
            storage_path=procedural_storage_path
        )
        
        # Track recommendations for learning
        self.recommendation_history = []
        
        print(f"   📚 Episodic Memory: {len(self.episodic_memory.episodes)} episodes")
        print(f"   🔧 Procedural Memory: {len(self.procedural_memory.procedures)} procedures")
        print("   ✅ Agent initialized successfully!")
    
    def recommend_courses(self, student_profile, available_courses: List[Course], 
                         semester: str, max_courses: int = 4) -> List[Course]:
        """
        Generate intelligent course recommendations using memory systems
        
        Args:
            student_profile: Student profile with taken courses and preferences
            available_courses: List of available courses to choose from
            semester: Current semester (e.g., "Fall2024")
            max_courses: Maximum number of courses to recommend
            
        Returns:
            List of recommended courses
        """
        print(f"\n🎓 Generating Course Recommendations")
        print(f"   Student: {getattr(student_profile, 'name', 'Unknown')}")
        print(f"   Semester: {semester}")
        print(f"   Available Courses: {len(available_courses)}")
        
        # Step 1: Retrieve student's episodic history
        student_id = getattr(student_profile, 'student_id', 'unknown_student')
        history = self.episodic_memory.get_student_history(student_id)
        print(f"   📚 Student History: {len(history)} past episodes")
        
        # Step 2: Analyze student's past performance
        student_context = self._analyze_student_context(student_profile, history, semester)
        print(f"   🔍 Student Analysis: {student_context.get('performance_level', 'new')}")
        
        # Step 3: Retrieve relevant procedures from memory
        procedures = self._retrieve_relevant_procedures(student_context)
        print(f"   🔧 Retrieved Procedures: {len(procedures)}")
        
        # Step 4: Filter available courses
        candidate_courses = self._filter_available_courses(student_profile, available_courses)
        print(f"   🎯 Candidate Courses: {len(candidate_courses)}")
        
        if not candidate_courses:
            print("   ⚠️  No courses available (all taken or prerequisites not met)")
            return []
        
        # Step 5: Apply procedural memory to generate recommendations
        recommendations = self._apply_memory_strategies(
            student_profile=student_profile,
            candidate_courses=candidate_courses,
            procedures=procedures,
            student_context=student_context,
            max_courses=max_courses
        )
        
        # Step 6: Rank and finalize recommendations
        final_recommendations = self._rank_and_finalize(
            recommendations, student_context, max_courses
        )
        
        print(f"   ✅ Final Recommendations ({len(final_recommendations)}):")
        for i, course in enumerate(final_recommendations, 1):
            dept = getattr(course, 'dept', 'UNK')
            number = getattr(course, 'number', '000')
            name = getattr(course, 'name', 'Unknown Course')
            print(f"      {i}. {dept}{number}: {name}")
        
        # Store recommendation for future learning
        self._record_recommendation(student_id, semester, final_recommendations, student_context)
        
        return final_recommendations
    
    def _analyze_student_context(self, student_profile, history: List[Episode], 
                                semester: str) -> Dict[str, Any]:
        """Analyze student context from profile and history"""
        context = {
            'student_id': getattr(student_profile, 'student_id', 'unknown'),
            'semester': semester,
            'semester_type': 'Fall' if 'Fall' in semester else 'Spring' if 'Spring' in semester else 'Other',
            'total_taken': len(getattr(student_profile, 'taken', [])),
            'performance_level': 'new',
            'preferred_workload': 3,  # Default moderate
            'strong_departments': [],
            'weak_departments': [],
            'career_goal': getattr(student_profile, 'career_goal', 'Unknown'),
            'major': getattr(student_profile, 'major', 'CS')
        }
        
        if history:
            # Analyze past performance
            gpas = [ep.gpa_outcome for ep in history if ep.gpa_outcome is not None]
            workloads = [ep.workload_rating for ep in history if ep.workload_rating is not None]
            satisfactions = [ep.satisfaction for ep in history if ep.satisfaction is not None]
            
            if gpas:
                avg_gpa = sum(gpas) / len(gpas)
                context['avg_gpa'] = avg_gpa
                context['performance_level'] = (
                    'high' if avg_gpa >= 3.5 else 
                    'moderate' if avg_gpa >= 3.0 else 'struggling'
                )
            
            if workloads:
                context['preferred_workload'] = sum(workloads) / len(workloads)
            
            if satisfactions:
                context['avg_satisfaction'] = sum(satisfactions) / len(satisfactions)
            
            # Analyze department performance
            dept_performance = defaultdict(list)
            for ep in history:
                for course_id in ep.courses:
                    dept = ''.join(filter(str.isalpha, course_id))
                    if ep.gpa_outcome:
                        dept_performance[dept].append(ep.gpa_outcome)
            
            # Identify strong/weak departments
            for dept, gpas in dept_performance.items():
                avg_dept_gpa = sum(gpas) / len(gpas)
                if avg_dept_gpa >= 3.5:
                    context['strong_departments'].append(dept)
                elif avg_dept_gpa < 3.0:
                    context['weak_departments'].append(dept)
        
        return context
    
    def _retrieve_relevant_procedures(self, student_context: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve relevant procedures from procedural memory"""
        procedures = {}
        
        # Get department balance procedure
        dept_proc = self.procedural_memory.retrieve_procedure(
            procedure_type="department_balance",
            context=student_context
        )
        if dept_proc:
            procedures['department_balance'] = dept_proc
        
        # Get workload management procedure
        workload_proc = self.procedural_memory.retrieve_procedure(
            procedure_type="workload_management",
            context=student_context
        )
        if workload_proc:
            procedures['workload_management'] = workload_proc
        
        # Get course combination procedures
        combo_procs = self.procedural_memory.get_procedures_by_type("course_combination")
        high_synergy_combos = [p for p in combo_procs if p.pattern.get('synergy_level') == 'high']
        if high_synergy_combos:
            procedures['course_combinations'] = high_synergy_combos[:3]  # Top 3
        
        # Get semester timing procedure
        timing_proc = self.procedural_memory.retrieve_procedure(
            procedure_type="semester_timing",
            context=student_context
        )
        if timing_proc:
            procedures['semester_timing'] = timing_proc
        
        return procedures
    
    def _filter_available_courses(self, student_profile, available_courses: List[Course]) -> List[Course]:
        """Filter courses based on prerequisites and already taken"""
        taken_ids = set(getattr(student_profile, 'taken', []))
        
        candidate_courses = []
        for course in available_courses:
            # Skip if already taken
            if course.id in taken_ids:
                continue
            
            # Check prerequisites (simplified - assume all prereqs are met for demo)
            # In production, you'd check: all(prereq in taken_ids for prereq in course.prereqs)
            candidate_courses.append(course)
        
        return candidate_courses
    
    def _apply_memory_strategies(self, student_profile, candidate_courses: List[Course],
                               procedures: Dict[str, Any], student_context: Dict[str, Any],
                               max_courses: int) -> List[Course]:
        """Apply procedural memory strategies to select courses"""
        recommendations = []
        
        # Strategy 1: Apply department balance if available
        if 'department_balance' in procedures:
            recommendations = self._apply_department_balance_strategy(
                candidate_courses, procedures['department_balance'], max_courses
            )
            print(f"   📊 Department Balance Strategy: {len(recommendations)} courses")
        
        # Strategy 2: Apply workload management
        if 'workload_management' in procedures and recommendations:
            recommendations = self._apply_workload_strategy(
                recommendations, procedures['workload_management'], student_context
            )
            print(f"   ⚖️  Workload Management: {len(recommendations)} courses")
        
        # Strategy 3: Enhance with course combinations
        if 'course_combinations' in procedures and recommendations:
            recommendations = self._enhance_with_combinations(
                recommendations, candidate_courses, procedures['course_combinations']
            )
            print(f"   🔗 Course Combinations: {len(recommendations)} courses")
        
        # Fallback: If no procedures or insufficient recommendations
        if len(recommendations) < max_courses:
            print(f"   🔄 Fallback Strategy: Adding {max_courses - len(recommendations)} more courses")
            recommendations = self._fallback_selection(
                recommendations, candidate_courses, student_context, max_courses
            )
        
        return recommendations[:max_courses]
    
    def _apply_department_balance_strategy(self, candidate_courses: List[Course], 
                                         dept_proc, max_courses: int) -> List[Course]:
        """Apply department balance strategy from procedural memory"""
        target_distribution = dept_proc.pattern.get('department_distribution', {})
        max_per_dept = dept_proc.pattern.get('max_per_dept', 2)
        
        # Group courses by department
        courses_by_dept = defaultdict(list)
        for course in candidate_courses:
            dept = getattr(course, 'dept', 'UNK')
            courses_by_dept[dept].append(course)
        
        recommendations = []
        dept_counts = defaultdict(int)
        
        # First, try to match target distribution
        for dept, target_count in target_distribution.items():
            if dept in courses_by_dept:
                available = courses_by_dept[dept]
                to_take = min(target_count, len(available), max_per_dept)
                recommendations.extend(available[:to_take])
                dept_counts[dept] = to_take
        
        # Fill remaining slots while respecting max_per_dept
        remaining_slots = max_courses - len(recommendations)
        for course in candidate_courses:
            if len(recommendations) >= max_courses:
                break
            if course in recommendations:
                continue
            
            dept = getattr(course, 'dept', 'UNK')
            if dept_counts[dept] < max_per_dept:
                recommendations.append(course)
                dept_counts[dept] += 1
        
        return recommendations
    
    def _apply_workload_strategy(self, current_recommendations: List[Course],
                               workload_proc, student_context: Dict[str, Any]) -> List[Course]:
        """Apply workload management strategy"""
        recommended_count = workload_proc.pattern.get('num_courses', 4)
        is_manageable = workload_proc.pattern.get('is_manageable', True)
        
        # Adjust based on student's performance level
        performance_level = student_context.get('performance_level', 'moderate')
        
        if performance_level == 'struggling' and not is_manageable:
            # Reduce course load for struggling students
            recommended_count = max(3, recommended_count - 1)
        elif performance_level == 'high' and is_manageable:
            # High performers can handle more
            recommended_count = min(5, recommended_count + 1)
        
        return current_recommendations[:recommended_count]
    
    def _enhance_with_combinations(self, current_recommendations: List[Course],
                                 candidate_courses: List[Course], 
                                 combo_procedures: List) -> List[Course]:
        """Enhance recommendations with high-synergy course combinations"""
        current_ids = {course.id for course in current_recommendations}
        
        for combo_proc in combo_procedures:
            course_pair = combo_proc.pattern.get('course_pair', [])
            if len(course_pair) == 2:
                course1_id, course2_id = course_pair
                
                # Check if we can add this combination
                course1_in = course1_id in current_ids
                course2_in = course2_id in current_ids
                
                if course1_in and not course2_in:
                    # Add course2 if available
                    for course in candidate_courses:
                        if course.id == course2_id and course not in current_recommendations:
                            current_recommendations.append(course)
                            break
                elif course2_in and not course1_in:
                    # Add course1 if available
                    for course in candidate_courses:
                        if course.id == course1_id and course not in current_recommendations:
                            current_recommendations.append(course)
                            break
        
        return current_recommendations
    
    def _fallback_selection(self, current_recommendations: List[Course],
                          candidate_courses: List[Course], student_context: Dict[str, Any],
                          max_courses: int) -> List[Course]:
        """Fallback course selection strategy"""
        current_ids = {course.id for course in current_recommendations}
        remaining_courses = [c for c in candidate_courses if c.id not in current_ids]
        
        # Prioritize based on student context
        performance_level = student_context.get('performance_level', 'moderate')
        strong_depts = student_context.get('strong_departments', [])
        
        # Sort remaining courses by preference
        def course_priority(course):
            dept = getattr(course, 'dept', 'UNK')
            number = getattr(course, 'number', '999')
            
            priority = 0
            
            # Prefer strong departments
            if dept in strong_depts:
                priority += 10
            
            # For struggling students, prefer lower-numbered courses
            if performance_level == 'struggling':
                try:
                    course_num = int(''.join(filter(str.isdigit, number)))
                    if course_num < 200:
                        priority += 5
                except:
                    pass
            
            # For high performers, prefer higher-numbered courses
            elif performance_level == 'high':
                try:
                    course_num = int(''.join(filter(str.isdigit, number)))
                    if course_num >= 300:
                        priority += 5
                except:
                    pass
            
            return priority
        
        remaining_courses.sort(key=course_priority, reverse=True)
        
        # Add courses until we reach max_courses
        final_recommendations = current_recommendations[:]
        for course in remaining_courses:
            if len(final_recommendations) >= max_courses:
                break
            final_recommendations.append(course)
        
        return final_recommendations
    
    def _rank_and_finalize(self, recommendations: List[Course], 
                          student_context: Dict[str, Any], max_courses: int) -> List[Course]:
        """Final ranking and selection of recommendations"""
        if len(recommendations) <= max_courses:
            return recommendations
        
        # Score each course based on multiple factors
        def course_score(course):
            score = 0
            dept = getattr(course, 'dept', 'UNK')
            
            # Prefer strong departments
            if dept in student_context.get('strong_departments', []):
                score += 3
            
            # Avoid weak departments for struggling students
            if (student_context.get('performance_level') == 'struggling' and
                dept in student_context.get('weak_departments', [])):
                score -= 2
            
            # Random factor to add variety
            score += random.uniform(0, 1)
            
            return score
        
        # Sort by score and return top courses
        recommendations.sort(key=course_score, reverse=True)
        return recommendations[:max_courses]
    
    def _record_recommendation(self, student_id: str, semester: str, 
                             recommendations: List[Course], context: Dict[str, Any]):
        """Record recommendation for future learning"""
        recommendation_record = {
            'student_id': student_id,
            'semester': semester,
            'recommended_courses': [course.id for course in recommendations],
            'context': context,
            'timestamp': time.time()
        }
        self.recommendation_history.append(recommendation_record)
    
    def record_outcome(self, student_id: str, semester: str, courses: List,
                      gpa: float, workload_rating: Optional[int] = None,
                      satisfaction: Optional[int] = None, 
                      context: Optional[Dict[str, Any]] = None) -> str:
        """
        Record the outcome of a semester for learning
        
        Args:
            student_id: Student identifier
            semester: Semester name
            courses: List of courses taken (Course objects or IDs)
            gpa: GPA achieved
            workload_rating: Workload rating 1-5
            satisfaction: Satisfaction rating 1-5
            context: Additional context information
            
        Returns:
            Episode ID
        """
        print(f"\n💾 Recording Semester Outcome")
        print(f"   Student: {student_id}")
        print(f"   Semester: {semester}")
        print(f"   Courses: {len(courses)}")
        print(f"   GPA: {gpa}")
        
        # Convert courses to IDs if needed
        course_ids = []
        for course in courses:
            if hasattr(course, 'id'):
                course_ids.append(course.id)
            else:
                course_ids.append(str(course))
        
        # Create episode
        episode = create_episode(
            student_id=student_id,
            semester=semester,
            courses=course_ids,
            gpa_outcome=gpa,
            workload_rating=workload_rating,
            satisfaction=satisfaction,
            context=context or {}
        )
        
        # Store in episodic memory
        episode_id = self.episodic_memory.store_episode(episode)
        print(f"   ✅ Stored episode: {episode_id}")
        
        # Re-extract procedures periodically
        total_episodes = len(self.episodic_memory.episodes)
        if total_episodes % 5 == 0 and total_episodes > 0:
            print(f"   🔄 Re-extracting procedures ({total_episodes} episodes)...")
            try:
                new_procedures = self.procedural_memory.extract_procedures(
                    min_episodes=2,
                    min_success_rate=0.3
                )
                print(f"   🔧 Extracted {len(new_procedures)} new procedures")
            except Exception as e:
                logger.warning(f"Failed to extract procedures: {e}")
        
        return episode_id
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get comprehensive memory system statistics"""
        try:
            episodic_stats = self.episodic_memory.get_stats()
            procedural_stats = self.procedural_memory.get_stats()
            
            return {
                'episodic': episodic_stats,
                'procedural': procedural_stats,
                'agent': {
                    'total_recommendations': len(self.recommendation_history),
                    'memory_integration': 'active',
                    'learning_enabled': True
                }
            }
        except Exception as e:
            logger.error(f"Failed to get memory stats: {e}")
            return {'error': str(e)}
    
    def print_memory_report(self):
        """Print comprehensive memory system report"""
        try:
            print("\n" + "="*80)
            print("🧠 MEMORY-AUGMENTED AGENT - SYSTEM REPORT")
            print("="*80)
            
            # Agent statistics
            stats = self.get_memory_stats()
            agent_stats = stats.get('agent', {})
            
            print(f"🤖 AGENT STATISTICS:")
            print(f"   Total Recommendations Made: {agent_stats.get('total_recommendations', 0)}")
            print(f"   Memory Integration: {agent_stats.get('memory_integration', 'unknown')}")
            print(f"   Learning Enabled: {agent_stats.get('learning_enabled', False)}")
            
            # Episodic memory report
            print(f"\n📚 EPISODIC MEMORY:")
            episodic_stats = stats.get('episodic', {})
            if episodic_stats.get('total_episodes', 0) > 0:
                print(f"   Total Episodes: {episodic_stats['total_episodes']:,}")
                print(f"   Unique Students: {episodic_stats.get('unique_students', 0)}")
                print(f"   Average GPA: {episodic_stats.get('average_gpa', 0):.2f}")
                print(f"   Success Rate: {episodic_stats.get('success_rate', 0):.1%}")
            else:
                print("   No episodes stored yet")
            
            # Procedural memory report
            print(f"\n🔧 PROCEDURAL MEMORY:")
            procedural_stats = stats.get('procedural', {})
            if procedural_stats.get('total_procedures', 0) > 0:
                print(f"   Total Procedures: {procedural_stats['total_procedures']}")
                print(f"   Total Usage: {procedural_stats.get('total_usage', 0)}")
                print(f"   Average Effectiveness: {procedural_stats.get('avg_effectiveness_score', 0):.3f}")
                
                by_type = procedural_stats.get('by_type', {})
                if by_type:
                    print(f"   Procedures by Type:")
                    for ptype, count in by_type.items():
                        print(f"      {ptype.replace('_', ' ').title()}: {count}")
            else:
                print("   No procedures extracted yet")
            
            # Learning recommendations
            print(f"\n💡 LEARNING RECOMMENDATIONS:")
            total_episodes = episodic_stats.get('total_episodes', 0)
            total_procedures = procedural_stats.get('total_procedures', 0)
            
            if total_episodes < 10:
                print("   📈 Collect more student episodes to improve recommendations")
            
            if total_procedures == 0:
                print("   🔧 Extract procedures from existing episodes")
            elif total_procedures < 5:
                print("   🔧 More procedures needed for better strategy diversity")
            
            if agent_stats.get('total_recommendations', 0) < 5:
                print("   🎯 Make more recommendations to test system effectiveness")
            
            print("="*80)
            
        except Exception as e:
            logger.error(f"Failed to print memory report: {e}")
            print(f"❌ Error generating report: {e}")
    
    def simulate_learning_cycle(self, catalog: List[Course], num_students: int = 5,
                              semesters_per_student: int = 3) -> Dict[str, Any]:
        """
        Simulate a complete learning cycle for demonstration
        
        Args:
            catalog: Available course catalog
            num_students: Number of students to simulate
            semesters_per_student: Number of semesters per student
            
        Returns:
            Simulation results
        """
        print(f"\n🎮 SIMULATING LEARNING CYCLE")
        print(f"   Students: {num_students}")
        print(f"   Semesters per Student: {semesters_per_student}")
        print(f"   Available Courses: {len(catalog)}")
        
        simulation_results = {
            'students_processed': 0,
            'total_recommendations': 0,
            'total_episodes': 0,
            'procedures_extracted': 0,
            'average_satisfaction': 0
        }
        
        semesters = ['Fall2023', 'Spring2024', 'Fall2024', 'Spring2025']
        satisfactions = []
        
        for student_num in range(num_students):
            student_id = f"sim_student_{student_num:03d}"
            
            # Create a mock student profile
            student_profile = type('StudentProfile', (), {
                'student_id': student_id,
                'name': f"Student {student_num}",
                'taken': [],
                'major': 'CS',
                'career_goal': random.choice(['Software Engineer', 'Data Scientist', 'Researcher'])
            })()
            
            print(f"\n   👤 Processing {student_profile.name}...")
            
            for semester_idx in range(semesters_per_student):
                semester = semesters[semester_idx % len(semesters)]
                
                # Get recommendations
                recommendations = self.recommend_courses(
                    student_profile=student_profile,
                    available_courses=catalog,
                    semester=semester,
                    max_courses=4
                )
                
                simulation_results['total_recommendations'] += len(recommendations)
                
                # Simulate taking the courses and outcomes
                if recommendations:
                    # Add courses to student's taken list
                    student_profile.taken.extend([course.id for course in recommendations])
                    
                    # Simulate outcomes (with some randomness)
                    base_gpa = random.uniform(3.0, 4.0)
                    workload = random.randint(2, 4)
                    satisfaction = random.randint(3, 5)
                    
                    # Record the outcome
                    episode_id = self.record_outcome(
                        student_id=student_id,
                        semester=semester,
                        courses=recommendations,
                        gpa=base_gpa,
                        workload_rating=workload,
                        satisfaction=satisfaction,
                        context={'simulation': True, 'student_type': 'simulated'}
                    )
                    
                    simulation_results['total_episodes'] += 1
                    satisfactions.append(satisfaction)
            
            simulation_results['students_processed'] += 1
        
        # Final statistics
        if satisfactions:
            simulation_results['average_satisfaction'] = sum(satisfactions) / len(satisfactions)
        
        simulation_results['procedures_extracted'] = len(self.procedural_memory.procedures)
        
        print(f"\n✅ SIMULATION COMPLETE")
        print(f"   Students Processed: {simulation_results['students_processed']}")
        print(f"   Total Recommendations: {simulation_results['total_recommendations']}")
        print(f"   Total Episodes: {simulation_results['total_episodes']}")
        print(f"   Procedures Extracted: {simulation_results['procedures_extracted']}")
        print(f"   Average Satisfaction: {simulation_results['average_satisfaction']:.1f}/5")
        
        return simulation_results


# Convenience functions for easy usage
def create_memory_agent(episodic_path: str = "agent_episodic.json",
                       procedural_path: str = "agent_procedural.json") -> MemoryAugmentedAgent:
    """Convenience function to create a memory-augmented agent"""
    return MemoryAugmentedAgent(
        episodic_storage_path=episodic_path,
        procedural_storage_path=procedural_path
    )


def load_agent_with_data(episodic_path: str, procedural_path: str) -> MemoryAugmentedAgent:
    """Load agent with existing memory data"""
    agent = MemoryAugmentedAgent(
        episodic_storage_path=episodic_path,
        procedural_storage_path=procedural_path
    )
    
    # Extract procedures if episodic memory has data but procedural doesn't
    if (len(agent.episodic_memory.episodes) > 0 and 
        len(agent.procedural_memory.procedures) == 0):
        print("🔄 Extracting initial procedures from existing episodic data...")
        agent.procedural_memory.extract_procedures(min_episodes=2, min_success_rate=0.3)
    
    return agent
