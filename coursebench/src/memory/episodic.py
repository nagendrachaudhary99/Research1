"""
Episodic Memory System for CourseBench
Stores and analyzes individual semester experiences (episodes) for course planning
"""

import json
import time
import logging
from datetime import datetime
from collections import defaultdict
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import statistics

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Episode:
    """A single academic episode (semester experience)"""
    
    student_id: str
    semester: str
    courses: List[str]
    gpa_outcome: float
    workload_rating: Optional[int] = None  # 1-5 scale
    satisfaction: Optional[int] = None     # 1-5 scale
    context: Optional[Dict[str, Any]] = None
    timestamp: Optional[float] = None
    episode_id: Optional[str] = None
    
    def __post_init__(self):
        """Initialize computed fields"""
        if self.context is None:
            self.context = {}
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.episode_id is None:
            self.episode_id = f"{self.student_id}_{self.semester}_{int(self.timestamp)}"
        
        # Validate inputs
        self._validate()
    
    def _validate(self):
        """Validate episode data"""
        if not self.student_id:
            raise ValueError("student_id cannot be empty")
        if not self.semester:
            raise ValueError("semester cannot be empty")
        if not self.courses:
            raise ValueError("courses list cannot be empty")
        if not 0.0 <= self.gpa_outcome <= 4.0:
            raise ValueError("gpa_outcome must be between 0.0 and 4.0")
        if self.workload_rating is not None and not 1 <= self.workload_rating <= 5:
            raise ValueError("workload_rating must be between 1 and 5")
        if self.satisfaction is not None and not 1 <= self.satisfaction <= 5:
            raise ValueError("satisfaction must be between 1 and 5")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert episode to dictionary for JSON serialization"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Episode':
        """Create episode from dictionary"""
        return cls(**data)
    
    def get_course_count(self) -> int:
        """Get number of courses in this episode"""
        return len(self.courses)
    
    def is_successful(self, min_gpa: float = 3.5) -> bool:
        """Check if episode meets success criteria"""
        return self.gpa_outcome >= min_gpa
    
    def get_formatted_date(self) -> str:
        """Get human-readable timestamp"""
        return datetime.fromtimestamp(self.timestamp).strftime("%Y-%m-%d %H:%M:%S")


class EpisodicMemory:
    """
    Production-ready episodic memory system for course planning
    
    Stores and analyzes student semester experiences to enable:
    - Pattern recognition in successful course combinations
    - Personalized recommendations based on similar students
    - Trend analysis for individual students
    - Workload and satisfaction prediction
    """
    
    def __init__(self, storage_path: str = "episodic_memory.json", max_episodes: int = 10000):
        """
        Initialize episodic memory system
        
        Args:
            storage_path: Path to JSON storage file
            max_episodes: Maximum episodes to keep in memory
        """
        self.storage_path = Path(storage_path)
        self.max_episodes = max_episodes
        self.episodes: List[Episode] = []
        self.student_index: Dict[str, List[str]] = defaultdict(list)  # student_id -> episode_ids
        self.course_index: Dict[str, List[str]] = defaultdict(list)   # course_id -> episode_ids
        self.semester_index: Dict[str, List[str]] = defaultdict(list) # semester -> episode_ids
        
        # Load existing data
        self._load()
        logger.info(f"Initialized EpisodicMemory with {len(self.episodes)} episodes")
    
    def store_episode(self, episode: Episode) -> str:
        """
        Store a new episode with full error handling
        
        Args:
            episode: Episode to store
            
        Returns:
            episode_id: Unique identifier for the stored episode
            
        Raises:
            ValueError: If episode data is invalid
            IOError: If storage fails
        """
        try:
            # Validate episode
            episode._validate()
            
            # Check for duplicates
            existing = self._find_duplicate(episode)
            if existing:
                logger.warning(f"Duplicate episode found: {existing.episode_id}")
                return existing.episode_id
            
            # Add to memory
            self.episodes.append(episode)
            
            # Update indices
            self.student_index[episode.student_id].append(episode.episode_id)
            for course in episode.courses:
                self.course_index[course].append(episode.episode_id)
            self.semester_index[episode.semester].append(episode.episode_id)
            
            # Trim if exceeding max episodes
            if len(self.episodes) > self.max_episodes:
                self._trim_oldest_episodes()
            
            # Save to disk
            self._save()
            
            logger.info(f"Stored episode: {episode.episode_id}")
            return episode.episode_id
            
        except Exception as e:
            logger.error(f"Failed to store episode: {e}")
            raise
    
    def get_student_history(self, student_id: str) -> List[Episode]:
        """
        Get all episodes for a specific student, sorted by timestamp
        
        Args:
            student_id: Student identifier
            
        Returns:
            List of episodes for the student
        """
        try:
            episode_ids = self.student_index.get(student_id, [])
            episodes = [ep for ep in self.episodes if ep.episode_id in episode_ids]
            return sorted(episodes, key=lambda x: x.timestamp)
        except Exception as e:
            logger.error(f"Failed to get student history for {student_id}: {e}")
            return []
    
    def get_successful_episodes(self, min_gpa: float = 3.5, min_satisfaction: Optional[int] = None) -> List[Episode]:
        """
        Get episodes that meet success criteria
        
        Args:
            min_gpa: Minimum GPA threshold
            min_satisfaction: Optional minimum satisfaction rating
            
        Returns:
            List of successful episodes
        """
        try:
            successful = []
            for episode in self.episodes:
                if episode.gpa_outcome >= min_gpa:
                    if min_satisfaction is None or (episode.satisfaction and episode.satisfaction >= min_satisfaction):
                        successful.append(episode)
            return successful
        except Exception as e:
            logger.error(f"Failed to get successful episodes: {e}")
            return []
    
    def analyze_student_trends(self, student_id: str) -> Optional[Dict[str, Any]]:
        """
        Comprehensive analysis of student performance trends
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with trend analysis or None if no data
        """
        try:
            history = self.get_student_history(student_id)
            if not history:
                return None
            
            # Basic statistics
            gpas = [ep.gpa_outcome for ep in history]
            workloads = [ep.workload_rating for ep in history if ep.workload_rating is not None]
            satisfactions = [ep.satisfaction for ep in history if ep.satisfaction is not None]
            course_counts = [len(ep.courses) for ep in history]
            
            # Trend analysis
            gpa_trend = "stable"
            if len(gpas) >= 2:
                if gpas[-1] > gpas[0] + 0.2:
                    gpa_trend = "improving"
                elif gpas[-1] < gpas[0] - 0.2:
                    gpa_trend = "declining"
            
            # Course pattern analysis
            all_courses = []
            for ep in history:
                all_courses.extend(ep.courses)
            course_frequency = defaultdict(int)
            for course in all_courses:
                course_frequency[course] += 1
            
            most_taken_courses = sorted(course_frequency.items(), key=lambda x: x[1], reverse=True)[:5]
            
            return {
                'student_id': student_id,
                'total_semesters': len(history),
                'total_courses_taken': len(set(all_courses)),
                'avg_gpa': statistics.mean(gpas),
                'gpa_std': statistics.stdev(gpas) if len(gpas) > 1 else 0.0,
                'gpa_trend': gpa_trend,
                'min_gpa': min(gpas),
                'max_gpa': max(gpas),
                'avg_course_load': statistics.mean(course_counts),
                'avg_workload_rating': statistics.mean(workloads) if workloads else None,
                'avg_satisfaction': statistics.mean(satisfactions) if satisfactions else None,
                'most_taken_courses': most_taken_courses,
                'success_rate': len([ep for ep in history if ep.is_successful()]) / len(history),
                'first_semester': history[0].semester,
                'last_semester': history[-1].semester,
                'time_span_days': (history[-1].timestamp - history[0].timestamp) / 86400
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze trends for {student_id}: {e}")
            return None
    
    def find_similar_students(self, student_id: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Find students with similar academic patterns
        
        Args:
            student_id: Target student
            top_k: Number of similar students to return
            
        Returns:
            List of (student_id, similarity_score) tuples
        """
        try:
            target_history = self.get_student_history(student_id)
            if not target_history:
                return []
            
            target_courses = set()
            for ep in target_history:
                target_courses.update(ep.courses)
            
            similarities = []
            for other_student in self.student_index.keys():
                if other_student == student_id:
                    continue
                
                other_history = self.get_student_history(other_student)
                other_courses = set()
                for ep in other_history:
                    other_courses.update(ep.courses)
                
                # Jaccard similarity
                intersection = len(target_courses & other_courses)
                union = len(target_courses | other_courses)
                similarity = intersection / union if union > 0 else 0.0
                
                if similarity > 0:
                    similarities.append((other_student, similarity))
            
            similarities.sort(key=lambda x: x[1], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Failed to find similar students for {student_id}: {e}")
            return []
    
    def get_course_success_rate(self, course_id: str) -> Dict[str, Any]:
        """
        Analyze success rate and patterns for a specific course
        
        Args:
            course_id: Course identifier
            
        Returns:
            Dictionary with course analysis
        """
        try:
            episode_ids = self.course_index.get(course_id, [])
            episodes = [ep for ep in self.episodes if ep.episode_id in episode_ids]
            
            if not episodes:
                return {'course_id': course_id, 'total_episodes': 0}
            
            gpas = [ep.gpa_outcome for ep in episodes]
            workloads = [ep.workload_rating for ep in episodes if ep.workload_rating is not None]
            satisfactions = [ep.satisfaction for ep in episodes if ep.satisfaction is not None]
            
            successful_episodes = [ep for ep in episodes if ep.is_successful()]
            
            return {
                'course_id': course_id,
                'total_episodes': len(episodes),
                'success_rate': len(successful_episodes) / len(episodes),
                'avg_gpa': statistics.mean(gpas),
                'gpa_std': statistics.stdev(gpas) if len(gpas) > 1 else 0.0,
                'avg_workload': statistics.mean(workloads) if workloads else None,
                'avg_satisfaction': statistics.mean(satisfactions) if satisfactions else None,
                'unique_students': len(set(ep.student_id for ep in episodes))
            }
            
        except Exception as e:
            logger.error(f"Failed to analyze course {course_id}: {e}")
            return {'course_id': course_id, 'error': str(e)}
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive memory statistics
        
        Returns:
            Dictionary with system statistics
        """
        try:
            if not self.episodes:
                return {
                    'total_episodes': 0,
                    'unique_students': 0,
                    'unique_courses': 0,
                    'unique_semesters': 0
                }
            
            gpas = [ep.gpa_outcome for ep in self.episodes]
            workloads = [ep.workload_rating for ep in self.episodes if ep.workload_rating is not None]
            satisfactions = [ep.satisfaction for ep in self.episodes if ep.satisfaction is not None]
            course_counts = [len(ep.courses) for ep in self.episodes]
            
            successful_episodes = self.get_successful_episodes()
            
            return {
                'total_episodes': len(self.episodes),
                'unique_students': len(self.student_index),
                'unique_courses': len(self.course_index),
                'unique_semesters': len(self.semester_index),
                'avg_episodes_per_student': len(self.episodes) / len(self.student_index) if self.student_index else 0,
                'successful_episodes': len(successful_episodes),
                'success_rate': len(successful_episodes) / len(self.episodes),
                'avg_gpa': statistics.mean(gpas),
                'gpa_std': statistics.stdev(gpas) if len(gpas) > 1 else 0.0,
                'avg_course_load': statistics.mean(course_counts),
                'avg_workload_rating': statistics.mean(workloads) if workloads else None,
                'avg_satisfaction': statistics.mean(satisfactions) if satisfactions else None,
                'data_completeness': {
                    'workload_ratings': len(workloads) / len(self.episodes),
                    'satisfaction_ratings': len(satisfactions) / len(self.episodes)
                },
                'storage_path': str(self.storage_path),
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {'error': str(e)}
    
    def print_summary(self):
        """Print comprehensive human-readable summary"""
        try:
            stats = self.get_stats()
            
            print("\n" + "="*60)
            print("📚 EPISODIC MEMORY SYSTEM - SUMMARY")
            print("="*60)
            
            if stats.get('error'):
                print(f"❌ Error: {stats['error']}")
                return
            
            print(f"📊 BASIC STATISTICS:")
            print(f"   Total Episodes: {stats['total_episodes']:,}")
            print(f"   Unique Students: {stats['unique_students']:,}")
            print(f"   Unique Courses: {stats['unique_courses']:,}")
            print(f"   Unique Semesters: {stats['unique_semesters']:,}")
            print(f"   Avg Episodes/Student: {stats['avg_episodes_per_student']:.1f}")
            
            print(f"\n🎯 PERFORMANCE METRICS:")
            print(f"   Successful Episodes: {stats['successful_episodes']:,} ({stats['success_rate']:.1%})")
            print(f"   Average GPA: {stats['avg_gpa']:.2f} (±{stats['gpa_std']:.2f})")
            print(f"   Average Course Load: {stats['avg_course_load']:.1f} courses/semester")
            
            if stats['avg_workload_rating']:
                print(f"   Average Workload Rating: {stats['avg_workload_rating']:.1f}/5")
            if stats['avg_satisfaction']:
                print(f"   Average Satisfaction: {stats['avg_satisfaction']:.1f}/5")
            
            print(f"\n📈 DATA QUALITY:")
            workload_pct = stats['data_completeness']['workload_ratings'] * 100
            satisfaction_pct = stats['data_completeness']['satisfaction_ratings'] * 100
            print(f"   Workload Ratings: {workload_pct:.1f}% complete")
            print(f"   Satisfaction Ratings: {satisfaction_pct:.1f}% complete")
            
            print(f"\n💾 STORAGE:")
            print(f"   Storage Path: {stats['storage_path']}")
            print(f"   Last Updated: {stats['last_updated']}")
            
            print("="*60)
            
        except Exception as e:
            logger.error(f"Failed to print summary: {e}")
            print(f"❌ Error printing summary: {e}")
    
    def export_student_report(self, student_id: str) -> Optional[Dict[str, Any]]:
        """
        Generate comprehensive report for a specific student
        
        Args:
            student_id: Student identifier
            
        Returns:
            Detailed student report or None if no data
        """
        try:
            history = self.get_student_history(student_id)
            if not history:
                return None
            
            trends = self.analyze_student_trends(student_id)
            similar_students = self.find_similar_students(student_id)
            
            return {
                'student_id': student_id,
                'report_generated': datetime.now().isoformat(),
                'episode_history': [ep.to_dict() for ep in history],
                'trend_analysis': trends,
                'similar_students': similar_students,
                'recommendations': self._generate_recommendations(student_id, history, similar_students)
            }
            
        except Exception as e:
            logger.error(f"Failed to export report for {student_id}: {e}")
            return None
    
    def _find_duplicate(self, episode: Episode) -> Optional[Episode]:
        """Find if episode already exists"""
        for existing in self.episodes:
            if (existing.student_id == episode.student_id and 
                existing.semester == episode.semester and
                set(existing.courses) == set(episode.courses)):
                return existing
        return None
    
    def _trim_oldest_episodes(self):
        """Remove oldest episodes when exceeding max_episodes"""
        while len(self.episodes) > self.max_episodes:
            removed = self.episodes.pop(0)
            
            # Update indices
            self.student_index[removed.student_id].remove(removed.episode_id)
            if not self.student_index[removed.student_id]:
                del self.student_index[removed.student_id]
            
            for course in removed.courses:
                self.course_index[course].remove(removed.episode_id)
                if not self.course_index[course]:
                    del self.course_index[course]
            
            self.semester_index[removed.semester].remove(removed.episode_id)
            if not self.semester_index[removed.semester]:
                del self.semester_index[removed.semester]
            
            logger.info(f"Trimmed old episode: {removed.episode_id}")
    
    def _generate_recommendations(self, student_id: str, history: List[Episode], similar_students: List[Tuple[str, float]]) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        if not history:
            return recommendations
        
        # Analyze recent performance
        recent_gpa = history[-1].gpa_outcome if history else 0.0
        
        if recent_gpa < 3.0:
            recommendations.append("Consider reducing course load next semester")
            recommendations.append("Seek academic support resources")
        
        # Workload analysis
        recent_workload = history[-1].workload_rating if history and history[-1].workload_rating else None
        if recent_workload and recent_workload >= 4:
            recommendations.append("Recent workload was high - consider balancing with easier courses")
        
        # Similar student analysis
        if similar_students:
            recommendations.append(f"Found {len(similar_students)} students with similar course patterns")
        
        return recommendations
    
    def _save(self):
        """Save episodes to JSON file with error handling"""
        try:
            # Create backup if file exists
            if self.storage_path.exists():
                backup_path = self.storage_path.with_suffix('.json.backup')
                self.storage_path.rename(backup_path)
            
            # Save data
            data = [episode.to_dict() for episode in self.episodes]
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.debug(f"Saved {len(self.episodes)} episodes to {self.storage_path}")
            
        except Exception as e:
            logger.error(f"Failed to save episodic memory: {e}")
            # Restore backup if save failed
            backup_path = self.storage_path.with_suffix('.json.backup')
            if backup_path.exists():
                backup_path.rename(self.storage_path)
            raise
    
    def _load(self):
        """Load episodes from JSON file with error handling"""
        if not self.storage_path.exists():
            logger.info("No existing episodic memory file found")
            return
        
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
            
            # Load episodes
            self.episodes = []
            for episode_data in data:
                try:
                    episode = Episode.from_dict(episode_data)
                    self.episodes.append(episode)
                except Exception as e:
                    logger.warning(f"Skipped invalid episode: {e}")
            
            # Rebuild indices
            self._rebuild_indices()
            
            logger.info(f"Loaded {len(self.episodes)} episodes from {self.storage_path}")
            
        except Exception as e:
            logger.error(f"Failed to load episodic memory: {e}")
            # Initialize empty memory
            self.episodes = []
            self._rebuild_indices()
    
    def _rebuild_indices(self):
        """Rebuild all indices from episodes"""
        self.student_index = defaultdict(list)
        self.course_index = defaultdict(list)
        self.semester_index = defaultdict(list)
        
        for episode in self.episodes:
            self.student_index[episode.student_id].append(episode.episode_id)
            for course in episode.courses:
                self.course_index[course].append(episode.episode_id)
            self.semester_index[episode.semester].append(episode.episode_id)


# Convenience functions for easy usage
def create_episode(student_id: str, semester: str, courses: List[str], gpa_outcome: float, 
                  workload_rating: Optional[int] = None, satisfaction: Optional[int] = None, 
                  context: Optional[Dict[str, Any]] = None) -> Episode:
    """Convenience function to create an episode"""
    return Episode(
        student_id=student_id,
        semester=semester,
        courses=courses,
        gpa_outcome=gpa_outcome,
        workload_rating=workload_rating,
        satisfaction=satisfaction,
        context=context
    )


def load_episodic_memory(storage_path: str = "episodic_memory.json") -> EpisodicMemory:
    """Convenience function to load episodic memory"""
    return EpisodicMemory(storage_path=storage_path)
