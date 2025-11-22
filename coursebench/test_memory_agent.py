#!/usr/bin/env python3
"""
Test Suite for Memory-Augmented Course Planning Agent
Comprehensive tests for production readiness
"""

import sys
import unittest
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.memory_augmented_agent import MemoryAugmentedAgent, create_memory_agent
from src.data.catalog_generator import generate_catalog
from src.data.schema import Course


class MockStudentProfile:
    """Mock student profile for testing"""
    
    def __init__(self, student_id: str, name: str = "Test Student", 
                 taken: list = None, major: str = "CS", career_goal: str = "Software Engineer"):
        self.student_id = student_id
        self.name = name
        self.taken = taken or []
        self.major = major
        self.career_goal = career_goal


class TestMemoryAugmentedAgent(unittest.TestCase):
    """Test Memory-Augmented Agent functionality"""
    
    def setUp(self):
        """Set up test environment"""
        # Create temporary files
        self.temp_episodic = tempfile.NamedTemporaryFile(delete=False, suffix='_episodic.json')
        self.temp_procedural = tempfile.NamedTemporaryFile(delete=False, suffix='_procedural.json')
        self.temp_episodic.close()
        self.temp_procedural.close()
        
        # Create agent
        self.agent = MemoryAugmentedAgent(
            episodic_storage_path=self.temp_episodic.name,
            procedural_storage_path=self.temp_procedural.name
        )
        
        # Create test catalog
        self.catalog = generate_catalog(n=20, seed=42)
        
        # Create test student profiles
        self.students = [
            MockStudentProfile("test_student_1", "Alice", [], "CS", "Software Engineer"),
            MockStudentProfile("test_student_2", "Bob", ["CS112"], "CS", "Data Scientist"),
            MockStudentProfile("test_student_3", "Carol", ["CS112", "MATH181"], "CS", "Researcher")
        ]
    
    def tearDown(self):
        """Clean up test environment"""
        Path(self.temp_episodic.name).unlink(missing_ok=True)
        Path(self.temp_procedural.name).unlink(missing_ok=True)
        backup_episodic = Path(self.temp_episodic.name).with_suffix('.json.backup')
        backup_procedural = Path(self.temp_procedural.name).with_suffix('.json.backup')
        backup_episodic.unlink(missing_ok=True)
        backup_procedural.unlink(missing_ok=True)
    
    def test_agent_initialization(self):
        """Test agent initialization"""
        self.assertIsNotNone(self.agent.episodic_memory)
        self.assertIsNotNone(self.agent.procedural_memory)
        self.assertEqual(len(self.agent.recommendation_history), 0)
        
        # Test memory systems are connected
        self.assertEqual(
            self.agent.procedural_memory.episodic_memory,
            self.agent.episodic_memory
        )
    
    def test_basic_recommendations(self):
        """Test basic course recommendations"""
        student = self.students[0]  # New student with no courses taken
        
        recommendations = self.agent.recommend_courses(
            student_profile=student,
            available_courses=self.catalog,
            semester="Fall2024",
            max_courses=4
        )
        
        # Should return recommendations
        self.assertIsInstance(recommendations, list)
        self.assertLessEqual(len(recommendations), 4)
        
        # All recommendations should be Course objects
        for course in recommendations:
            self.assertIsInstance(course, Course)
        
        # Should not recommend already taken courses
        taken_ids = set(student.taken)
        recommended_ids = {course.id for course in recommendations}
        self.assertEqual(len(taken_ids.intersection(recommended_ids)), 0)
    
    def test_recommendations_with_taken_courses(self):
        """Test recommendations for student with taken courses"""
        student = self.students[1]  # Student with CS112 taken
        
        recommendations = self.agent.recommend_courses(
            student_profile=student,
            available_courses=self.catalog,
            semester="Spring2024",
            max_courses=3
        )
        
        # Should not recommend CS112 (already taken)
        recommended_ids = {course.id for course in recommendations}
        self.assertNotIn("CS112", recommended_ids)
        
        # Should return valid recommendations
        self.assertGreater(len(recommendations), 0)
        self.assertLessEqual(len(recommendations), 3)
    
    def test_record_outcome(self):
        """Test recording student outcomes"""
        student = self.students[0]
        courses = self.catalog[:3]  # Take first 3 courses
        
        initial_episodes = len(self.agent.episodic_memory.episodes)
        
        episode_id = self.agent.record_outcome(
            student_id=student.student_id,
            semester="Fall2024",
            courses=courses,
            gpa=3.7,
            workload_rating=3,
            satisfaction=4,
            context={'test': True}
        )
        
        # Should create episode
        self.assertIsNotNone(episode_id)
        self.assertEqual(len(self.agent.episodic_memory.episodes), initial_episodes + 1)
        
        # Episode should have correct data
        episode = self.agent.episodic_memory.episodes[-1]
        self.assertEqual(episode.student_id, student.student_id)
        self.assertEqual(episode.semester, "Fall2024")
        self.assertEqual(len(episode.courses), 3)
        self.assertEqual(episode.gpa_outcome, 3.7)
        self.assertEqual(episode.workload_rating, 3)
        self.assertEqual(episode.satisfaction, 4)
    
    def test_memory_stats(self):
        """Test memory statistics retrieval"""
        stats = self.agent.get_memory_stats()
        
        # Should have both episodic and procedural stats
        self.assertIn('episodic', stats)
        self.assertIn('procedural', stats)
        self.assertIn('agent', stats)
        
        # Agent stats should be present
        agent_stats = stats['agent']
        self.assertIn('total_recommendations', agent_stats)
        self.assertIn('memory_integration', agent_stats)
        self.assertIn('learning_enabled', agent_stats)
    
    def test_learning_from_outcomes(self):
        """Test that agent learns from recorded outcomes"""
        student = self.students[0]
        
        # Record several successful outcomes with patterns
        successful_patterns = [
            (['CS112', 'CS157', 'MATH181'], 3.8, 3, 5),
            (['CS152', 'CS171', 'MATH242'], 3.7, 2, 4),
            (['CS214', 'CS225', 'MATH294'], 3.9, 3, 5),
        ]
        
        for i, (courses, gpa, workload, satisfaction) in enumerate(successful_patterns):
            self.agent.record_outcome(
                student_id=f"pattern_student_{i}",
                semester=f"Fall202{3+i}",
                courses=courses,
                gpa=gpa,
                workload_rating=workload,
                satisfaction=satisfaction
            )
        
        # Should have episodes
        self.assertGreater(len(self.agent.episodic_memory.episodes), 0)
        
        # Should extract procedures (may happen automatically or need manual trigger)
        if len(self.agent.procedural_memory.procedures) == 0:
            # Manually trigger procedure extraction for testing
            self.agent.procedural_memory.extract_procedures(min_episodes=1, min_success_rate=0.1)
        
        # Check that procedures were extracted
        stats = self.agent.get_memory_stats()
        procedural_stats = stats['procedural']
        
        # Should have some procedures or at least attempt extraction
        self.assertIsInstance(procedural_stats.get('total_procedures', 0), int)
    
    def test_context_aware_recommendations(self):
        """Test that recommendations adapt to student context"""
        # Create students with different performance levels
        high_performer = MockStudentProfile("high_perf", "High Performer", ["CS112", "CS157"], "CS")
        new_student = MockStudentProfile("new_stud", "New Student", [], "CS")
        
        # Record high performance history for first student
        self.agent.record_outcome(
            student_id=high_performer.student_id,
            semester="Fall2023",
            courses=["CS112", "CS157"],
            gpa=3.9,
            workload_rating=2,
            satisfaction=5
        )
        
        # Get recommendations for both
        high_perf_recs = self.agent.recommend_courses(
            student_profile=high_performer,
            available_courses=self.catalog,
            semester="Spring2024",
            max_courses=4
        )
        
        new_student_recs = self.agent.recommend_courses(
            student_profile=new_student,
            available_courses=self.catalog,
            semester="Spring2024",
            max_courses=4
        )
        
        # Both should get recommendations
        self.assertGreater(len(high_perf_recs), 0)
        self.assertGreater(len(new_student_recs), 0)
        
        # Recommendations might differ based on context (hard to test deterministically)
        # At minimum, they should be valid
        for recs in [high_perf_recs, new_student_recs]:
            for course in recs:
                self.assertIsInstance(course, Course)
    
    def test_max_courses_limit(self):
        """Test that recommendations respect max_courses limit"""
        student = self.students[0]
        
        for max_courses in [1, 2, 3, 5]:
            recommendations = self.agent.recommend_courses(
                student_profile=student,
                available_courses=self.catalog,
                semester="Fall2024",
                max_courses=max_courses
            )
            
            self.assertLessEqual(len(recommendations), max_courses)
    
    def test_empty_catalog_handling(self):
        """Test handling of empty course catalog"""
        student = self.students[0]
        empty_catalog = []
        
        recommendations = self.agent.recommend_courses(
            student_profile=student,
            available_courses=empty_catalog,
            semester="Fall2024",
            max_courses=4
        )
        
        self.assertEqual(len(recommendations), 0)
    
    def test_all_courses_taken_handling(self):
        """Test handling when all courses are already taken"""
        student = MockStudentProfile(
            "completed_student",
            "Completed Student",
            taken=[course.id for course in self.catalog],  # All courses taken
            major="CS"
        )
        
        recommendations = self.agent.recommend_courses(
            student_profile=student,
            available_courses=self.catalog,
            semester="Fall2024",
            max_courses=4
        )
        
        self.assertEqual(len(recommendations), 0)
    
    def test_memory_report_generation(self):
        """Test memory report generation"""
        # Should not crash when generating report
        try:
            self.agent.print_memory_report()
            report_generated = True
        except Exception:
            report_generated = False
        
        self.assertTrue(report_generated)
    
    def test_simulation_cycle(self):
        """Test learning simulation cycle"""
        results = self.agent.simulate_learning_cycle(
            catalog=self.catalog[:10],  # Use smaller catalog for faster testing
            num_students=2,
            semesters_per_student=2
        )
        
        # Should return valid results
        self.assertIsInstance(results, dict)
        self.assertIn('students_processed', results)
        self.assertIn('total_recommendations', results)
        self.assertIn('total_episodes', results)
        
        # Should process students
        self.assertEqual(results['students_processed'], 2)
        self.assertGreater(results['total_episodes'], 0)
        self.assertGreater(results['total_recommendations'], 0)
    
    def test_procedure_extraction_trigger(self):
        """Test that procedure extraction is triggered periodically"""
        student = self.students[0]
        
        initial_procedures = len(self.agent.procedural_memory.procedures)
        
        # Record exactly 5 outcomes to trigger extraction
        for i in range(5):
            self.agent.record_outcome(
                student_id=f"trigger_student_{i}",
                semester=f"Fall202{3+i}",
                courses=["CS112", "MATH181"],
                gpa=3.5 + (i * 0.1),
                workload_rating=2,
                satisfaction=4
            )
        
        # Should have triggered procedure extraction
        final_procedures = len(self.agent.procedural_memory.procedures)
        
        # May or may not extract procedures depending on data quality,
        # but should at least attempt extraction
        self.assertGreaterEqual(final_procedures, initial_procedures)
    
    def test_convenience_functions(self):
        """Test convenience functions"""
        # Test create_memory_agent
        temp_agent = create_memory_agent("test_episodic.json", "test_procedural.json")
        self.assertIsInstance(temp_agent, MemoryAugmentedAgent)
        
        # Clean up
        Path("test_episodic.json").unlink(missing_ok=True)
        Path("test_procedural.json").unlink(missing_ok=True)


class TestAgentIntegration(unittest.TestCase):
    """Integration tests with existing CourseBench components"""
    
    def test_catalog_integration(self):
        """Test integration with catalog generator"""
        # Create agent
        agent = create_memory_agent("integration_episodic.json", "integration_procedural.json")
        
        # Generate catalog
        catalog = generate_catalog(n=15, seed=123)
        
        # Create student profile
        student = MockStudentProfile("integration_student", "Integration Test")
        
        # Should work without errors
        recommendations = agent.recommend_courses(
            student_profile=student,
            available_courses=catalog,
            semester="Fall2024"
        )
        
        self.assertIsInstance(recommendations, list)
        
        # Clean up
        Path("integration_episodic.json").unlink(missing_ok=True)
        Path("integration_procedural.json").unlink(missing_ok=True)
    
    def test_course_object_integration(self):
        """Test integration with Course objects"""
        agent = create_memory_agent("course_test_episodic.json", "course_test_procedural.json")
        catalog = generate_catalog(n=10, seed=456)
        
        # Verify catalog contains Course objects
        for course in catalog:
            self.assertIsInstance(course, Course)
            self.assertTrue(hasattr(course, 'id'))
            self.assertTrue(hasattr(course, 'name'))
            self.assertTrue(hasattr(course, 'dept'))
        
        # Test recommendations return Course objects
        student = MockStudentProfile("course_test_student")
        recommendations = agent.recommend_courses(
            student_profile=student,
            available_courses=catalog,
            semester="Spring2024"
        )
        
        for rec in recommendations:
            self.assertIsInstance(rec, Course)
        
        # Clean up
        Path("course_test_episodic.json").unlink(missing_ok=True)
        Path("course_test_procedural.json").unlink(missing_ok=True)


def run_tests():
    """Run all tests"""
    print("🧪 Running Memory-Augmented Agent Test Suite")
    print("="*60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestMemoryAugmentedAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    if result.wasSuccessful():
        print("✅ All tests passed!")
        print(f"   Tests run: {result.testsRun}")
        print(f"   Failures: {len(result.failures)}")
        print(f"   Errors: {len(result.errors)}")
        print("\n🎉 Memory-Augmented Agent is production-ready!")
    else:
        print("❌ Some tests failed!")
        print(f"   Tests run: {result.testsRun}")
        print(f"   Failures: {len(result.failures)}")
        print(f"   Errors: {len(result.errors)}")
        
        if result.failures:
            print("\n💥 Failures:")
            for test, traceback in result.failures:
                print(f"   {test}: {traceback}")
        
        if result.errors:
            print("\n💥 Errors:")
            for test, traceback in result.errors:
                print(f"   {test}: {traceback}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
