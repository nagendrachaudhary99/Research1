#!/usr/bin/env python3
"""
Test Suite for Episodic Memory System
Comprehensive tests for production readiness
"""

import sys
import unittest
import tempfile
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.memory.episodic import Episode, EpisodicMemory, create_episode


class TestEpisode(unittest.TestCase):
    """Test Episode class functionality"""
    
    def test_episode_creation(self):
        """Test basic episode creation"""
        episode = create_episode(
            student_id="test_001",
            semester="Fall2024",
            courses=["CS112", "MATH181"],
            gpa_outcome=3.5,
            workload_rating=3,
            satisfaction=4
        )
        
        self.assertEqual(episode.student_id, "test_001")
        self.assertEqual(episode.semester, "Fall2024")
        self.assertEqual(episode.courses, ["CS112", "MATH181"])
        self.assertEqual(episode.gpa_outcome, 3.5)
        self.assertEqual(episode.workload_rating, 3)
        self.assertEqual(episode.satisfaction, 4)
        self.assertIsNotNone(episode.episode_id)
        self.assertIsNotNone(episode.timestamp)
    
    def test_episode_validation(self):
        """Test episode input validation"""
        
        # Test invalid GPA
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", ["CS112"], 5.0)  # GPA > 4.0
        
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", ["CS112"], -1.0)  # GPA < 0.0
        
        # Test invalid workload rating
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", ["CS112"], 3.5, workload_rating=6)
        
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", ["CS112"], 3.5, workload_rating=0)
        
        # Test invalid satisfaction
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", ["CS112"], 3.5, satisfaction=6)
        
        # Test empty courses
        with self.assertRaises(ValueError):
            create_episode("test", "Fall2024", [], 3.5)
        
        # Test empty student_id
        with self.assertRaises(ValueError):
            create_episode("", "Fall2024", ["CS112"], 3.5)
    
    def test_episode_serialization(self):
        """Test episode to/from dict conversion"""
        episode = create_episode(
            student_id="test_001",
            semester="Fall2024",
            courses=["CS112", "MATH181"],
            gpa_outcome=3.5,
            context={"major": "CS"}
        )
        
        # Test to_dict
        episode_dict = episode.to_dict()
        self.assertIsInstance(episode_dict, dict)
        self.assertEqual(episode_dict['student_id'], "test_001")
        self.assertEqual(episode_dict['courses'], ["CS112", "MATH181"])
        
        # Test from_dict
        restored_episode = Episode.from_dict(episode_dict)
        self.assertEqual(restored_episode.student_id, episode.student_id)
        self.assertEqual(restored_episode.courses, episode.courses)
        self.assertEqual(restored_episode.gpa_outcome, episode.gpa_outcome)
    
    def test_episode_methods(self):
        """Test episode utility methods"""
        episode = create_episode(
            student_id="test_001",
            semester="Fall2024",
            courses=["CS112", "MATH181", "ENG101"],
            gpa_outcome=3.7
        )
        
        self.assertEqual(episode.get_course_count(), 3)
        self.assertTrue(episode.is_successful(min_gpa=3.5))
        self.assertFalse(episode.is_successful(min_gpa=3.8))
        self.assertIsInstance(episode.get_formatted_date(), str)


class TestEpisodicMemory(unittest.TestCase):
    """Test EpisodicMemory class functionality"""
    
    def setUp(self):
        """Set up test environment"""
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        self.temp_file.close()
        self.memory = EpisodicMemory(storage_path=self.temp_file.name, max_episodes=100)
    
    def tearDown(self):
        """Clean up test environment"""
        Path(self.temp_file.name).unlink(missing_ok=True)
        backup_path = Path(self.temp_file.name).with_suffix('.json.backup')
        backup_path.unlink(missing_ok=True)
    
    def test_store_and_retrieve_episode(self):
        """Test basic episode storage and retrieval"""
        episode = create_episode(
            student_id="test_001",
            semester="Fall2024",
            courses=["CS112", "MATH181"],
            gpa_outcome=3.5
        )
        
        # Store episode
        episode_id = self.memory.store_episode(episode)
        self.assertIsNotNone(episode_id)
        
        # Retrieve student history
        history = self.memory.get_student_history("test_001")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].student_id, "test_001")
        self.assertEqual(history[0].gpa_outcome, 3.5)
    
    def test_multiple_episodes_same_student(self):
        """Test storing multiple episodes for same student"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.2),
            create_episode("student_001", "Spring2024", ["CS157"], 3.6),
            create_episode("student_001", "Fall2024", ["CS171"], 3.8)
        ]
        
        # Store all episodes
        for episode in episodes:
            self.memory.store_episode(episode)
        
        # Retrieve history
        history = self.memory.get_student_history("student_001")
        self.assertEqual(len(history), 3)
        
        # Check chronological order
        self.assertTrue(history[0].timestamp <= history[1].timestamp <= history[2].timestamp)
    
    def test_successful_episodes_filter(self):
        """Test filtering successful episodes"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.2),  # Not successful
            create_episode("student_002", "Fall2023", ["CS157"], 3.6),  # Successful
            create_episode("student_003", "Fall2023", ["CS171"], 3.8),  # Successful
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        successful = self.memory.get_successful_episodes(min_gpa=3.5)
        self.assertEqual(len(successful), 2)
        
        for episode in successful:
            self.assertGreaterEqual(episode.gpa_outcome, 3.5)
    
    def test_student_trends_analysis(self):
        """Test student trend analysis"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.0),
            create_episode("student_001", "Spring2024", ["CS157"], 3.3),
            create_episode("student_001", "Fall2024", ["CS171"], 3.6)
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        trends = self.memory.analyze_student_trends("student_001")
        self.assertIsNotNone(trends)
        self.assertEqual(trends['total_semesters'], 3)
        self.assertAlmostEqual(trends['avg_gpa'], 3.3, places=1)
        self.assertEqual(trends['gpa_trend'], 'improving')
        self.assertGreater(trends['success_rate'], 0)
    
    def test_similar_students(self):
        """Test finding similar students"""
        # Create students with overlapping courses
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112", "MATH181"], 3.5),
            create_episode("student_002", "Fall2023", ["CS112", "MATH181", "ENG101"], 3.6),
            create_episode("student_003", "Fall2023", ["PHYS201", "CHEM101"], 3.4),
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        similar = self.memory.find_similar_students("student_001", top_k=2)
        self.assertGreater(len(similar), 0)
        
        # student_002 should be more similar (shares 2/3 courses)
        most_similar_id, similarity = similar[0]
        self.assertEqual(most_similar_id, "student_002")
        self.assertGreater(similarity, 0.5)
    
    def test_course_success_analysis(self):
        """Test course success rate analysis"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.2),
            create_episode("student_002", "Fall2023", ["CS112"], 3.7),
            create_episode("student_003", "Fall2023", ["CS112"], 3.9),
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        analysis = self.memory.get_course_success_rate("CS112")
        self.assertEqual(analysis['total_episodes'], 3)
        self.assertEqual(analysis['unique_students'], 3)
        self.assertAlmostEqual(analysis['avg_gpa'], 3.6, places=1)
        self.assertAlmostEqual(analysis['success_rate'], 2/3, places=1)  # 2 out of 3 >= 3.5
    
    def test_duplicate_detection(self):
        """Test duplicate episode detection"""
        episode1 = create_episode("student_001", "Fall2023", ["CS112", "MATH181"], 3.5)
        episode2 = create_episode("student_001", "Fall2023", ["CS112", "MATH181"], 3.6)  # Same student/semester/courses
        
        id1 = self.memory.store_episode(episode1)
        id2 = self.memory.store_episode(episode2)
        
        # Should return same ID for duplicate
        self.assertEqual(id1, id2)
        
        # Should only have one episode stored
        history = self.memory.get_student_history("student_001")
        self.assertEqual(len(history), 1)
    
    def test_max_episodes_limit(self):
        """Test maximum episodes limit and trimming"""
        # Create memory with small limit
        small_memory = EpisodicMemory(storage_path=self.temp_file.name + "_small", max_episodes=3)
        
        # Add more episodes than the limit
        for i in range(5):
            episode = create_episode(f"student_{i}", "Fall2023", ["CS112"], 3.5)
            small_memory.store_episode(episode)
        
        # Should only keep the maximum number
        self.assertEqual(len(small_memory.episodes), 3)
        
        # Should keep the most recent episodes
        student_ids = [ep.student_id for ep in small_memory.episodes]
        self.assertIn("student_4", student_ids)  # Most recent
        self.assertNotIn("student_0", student_ids)  # Oldest should be removed
        
        # Clean up
        Path(self.temp_file.name + "_small").unlink(missing_ok=True)
    
    def test_persistence(self):
        """Test data persistence to/from JSON"""
        # Store some episodes
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.5),
            create_episode("student_002", "Spring2024", ["CS157"], 3.7)
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        # Create new memory instance with same file
        new_memory = EpisodicMemory(storage_path=self.temp_file.name)
        
        # Should load existing data
        self.assertEqual(len(new_memory.episodes), 2)
        
        history_001 = new_memory.get_student_history("student_001")
        history_002 = new_memory.get_student_history("student_002")
        
        self.assertEqual(len(history_001), 1)
        self.assertEqual(len(history_002), 1)
        self.assertEqual(history_001[0].gpa_outcome, 3.5)
        self.assertEqual(history_002[0].gpa_outcome, 3.7)
    
    def test_stats_generation(self):
        """Test statistics generation"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.2, workload_rating=3, satisfaction=4),
            create_episode("student_002", "Fall2023", ["CS157"], 3.7, workload_rating=4, satisfaction=5),
            create_episode("student_003", "Fall2023", ["CS171"], 3.9, workload_rating=2, satisfaction=4),
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        stats = self.memory.get_stats()
        
        self.assertEqual(stats['total_episodes'], 3)
        self.assertEqual(stats['unique_students'], 3)
        self.assertEqual(stats['unique_courses'], 3)
        self.assertAlmostEqual(stats['avg_gpa'], 3.6, places=1)
        self.assertEqual(stats['successful_episodes'], 2)  # 2 episodes >= 3.5 GPA
        self.assertAlmostEqual(stats['success_rate'], 2/3, places=1)
        self.assertAlmostEqual(stats['avg_workload_rating'], 3.0, places=1)
        self.assertAlmostEqual(stats['avg_satisfaction'], 4.33, places=1)
    
    def test_export_student_report(self):
        """Test comprehensive student report generation"""
        episodes = [
            create_episode("student_001", "Fall2023", ["CS112"], 3.2),
            create_episode("student_001", "Spring2024", ["CS157"], 3.6),
            create_episode("student_002", "Fall2023", ["CS112"], 3.5),  # Similar student
        ]
        
        for episode in episodes:
            self.memory.store_episode(episode)
        
        report = self.memory.export_student_report("student_001")
        
        self.assertIsNotNone(report)
        self.assertEqual(report['student_id'], "student_001")
        self.assertEqual(len(report['episode_history']), 2)
        self.assertIsNotNone(report['trend_analysis'])
        self.assertIsInstance(report['similar_students'], list)
        self.assertIsInstance(report['recommendations'], list)
    
    def test_error_handling(self):
        """Test error handling for edge cases"""
        # Test with non-existent student
        history = self.memory.get_student_history("non_existent")
        self.assertEqual(len(history), 0)
        
        trends = self.memory.analyze_student_trends("non_existent")
        self.assertIsNone(trends)
        
        similar = self.memory.find_similar_students("non_existent")
        self.assertEqual(len(similar), 0)
        
        report = self.memory.export_student_report("non_existent")
        self.assertIsNone(report)
        
        # Test course analysis with non-existent course
        analysis = self.memory.get_course_success_rate("NON_EXISTENT")
        self.assertEqual(analysis['total_episodes'], 0)


class TestIntegration(unittest.TestCase):
    """Integration tests with CourseBench components"""
    
    def test_coursebench_integration(self):
        """Test integration with CourseBench course catalog"""
        from src.data.catalog_generator import generate_catalog
        
        # Generate realistic course catalog
        catalog = generate_catalog(n=20, seed=42)
        course_ids = [course.id for course in catalog]
        
        # Create episodic memory
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
        temp_file.close()
        
        try:
            memory = EpisodicMemory(storage_path=temp_file.name)
            
            # Create episodes using real course IDs
            episode = create_episode(
                student_id="coursebench_student",
                semester="Fall2024",
                courses=course_ids[:3],  # Use first 3 courses
                gpa_outcome=3.6
            )
            
            episode_id = memory.store_episode(episode)
            self.assertIsNotNone(episode_id)
            
            # Verify storage and retrieval
            history = memory.get_student_history("coursebench_student")
            self.assertEqual(len(history), 1)
            self.assertEqual(len(history[0].courses), 3)
            
            # Test course analysis with real course IDs
            analysis = memory.get_course_success_rate(course_ids[0])
            self.assertEqual(analysis['total_episodes'], 1)
            
        finally:
            Path(temp_file.name).unlink(missing_ok=True)


def run_tests():
    """Run all tests"""
    print("🧪 Running Episodic Memory Test Suite")
    print("="*60)
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEpisode))
    suite.addTests(loader.loadTestsFromTestCase(TestEpisodicMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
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
        print("\n🎉 Episodic Memory System is production-ready!")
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
