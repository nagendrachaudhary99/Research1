"""
Procedural Memory System for CourseBench
Extracts and stores reusable procedures (strategies) from episodic memories
"""

import json
import logging
import time
from collections import defaultdict, Counter
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
import statistics

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Procedure:
    """A reusable scheduling strategy extracted from successful episodes"""
    
    procedure_type: str
    pattern: Dict[str, Any]
    conditions: Dict[str, Any]
    success_metrics: Dict[str, Any]
    usage_count: int = 0
    created_timestamp: Optional[float] = None
    last_used_timestamp: Optional[float] = None
    
    def __post_init__(self):
        """Initialize computed fields"""
        if self.created_timestamp is None:
            self.created_timestamp = time.time()
        
        # Validate inputs
        self._validate()
    
    def _validate(self):
        """Validate procedure data"""
        if not self.procedure_type:
            raise ValueError("procedure_type cannot be empty")
        if not isinstance(self.pattern, dict):
            raise ValueError("pattern must be a dictionary")
        if not isinstance(self.conditions, dict):
            raise ValueError("conditions must be a dictionary")
        if not isinstance(self.success_metrics, dict):
            raise ValueError("success_metrics must be a dictionary")
        if self.usage_count < 0:
            raise ValueError("usage_count cannot be negative")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert procedure to dictionary for JSON serialization"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Procedure':
        """Create procedure from dictionary"""
        return cls(**data)
    
    def use(self):
        """Mark procedure as used"""
        self.usage_count += 1
        self.last_used_timestamp = time.time()
    
    def get_effectiveness_score(self) -> float:
        """Calculate effectiveness score based on success metrics"""
        base_score = self.success_metrics.get('avg_gpa', 0.0)
        success_rate = self.success_metrics.get('success_rate', 0.0)
        sample_size = self.success_metrics.get('sample_size', 1)
        
        # Weight by success rate and sample size confidence
        confidence_factor = min(1.0, sample_size / 10.0)  # More confidence with more samples
        return base_score * success_rate * confidence_factor
    
    def is_applicable(self, context: Dict[str, Any]) -> bool:
        """Check if procedure is applicable to given context"""
        if not context:
            return True
        
        # Check if all conditions are met
        for condition_key, condition_value in self.conditions.items():
            if condition_key == 'applies_to_all':
                continue
            
            if condition_key in context:
                if context[condition_key] != condition_value:
                    return False
        
        return True


class ProceduralMemory:
    """
    Extracts and stores reusable procedures from episodic memory
    
    Learns successful strategies from past experiences and makes them
    available for future course planning decisions.
    """
    
    def __init__(self, episodic_memory, storage_path: str = "procedural_memory.json"):
        """
        Initialize procedural memory system
        
        Args:
            episodic_memory: EpisodicMemory instance to extract from
            storage_path: Path to JSON storage file
        """
        self.episodic_memory = episodic_memory
        self.storage_path = Path(storage_path)
        self.procedures: List[Procedure] = []
        
        # Load existing procedures
        self._load()
        logger.info(f"Initialized ProceduralMemory with {len(self.procedures)} procedures")
    
    def extract_procedures(self, min_episodes: int = 3, min_success_rate: float = 0.6) -> List[Procedure]:
        """
        Extract procedures from successful episodes
        
        Args:
            min_episodes: Minimum episodes needed to extract procedures
            min_success_rate: Minimum success rate for procedures
            
        Returns:
            List of extracted procedures
        """
        try:
            successful_episodes = self.episodic_memory.get_successful_episodes(min_gpa=3.5)
            
            if len(successful_episodes) < min_episodes:
                logger.warning(f"Need {min_episodes} episodes. Have {len(successful_episodes)}")
                return []
            
            logger.info(f"Extracting procedures from {len(successful_episodes)} successful episodes")
            
            # Extract different types of procedures
            new_procedures = []
            new_procedures.extend(self._extract_department_balance_rules(successful_episodes))
            new_procedures.extend(self._extract_course_combination_rules(successful_episodes))
            new_procedures.extend(self._extract_workload_rules(successful_episodes))
            new_procedures.extend(self._extract_semester_timing_rules(successful_episodes))
            new_procedures.extend(self._extract_prerequisite_sequencing_rules(successful_episodes))
            
            # Filter by success rate and merge with existing procedures
            filtered_procedures = [p for p in new_procedures 
                                 if p.success_metrics['success_rate'] >= min_success_rate]
            
            # Merge with existing procedures (avoid duplicates)
            self._merge_procedures(filtered_procedures)
            
            # Save to disk
            self._save()
            
            logger.info(f"Extracted {len(filtered_procedures)} new procedures, "
                       f"total: {len(self.procedures)}")
            
            return filtered_procedures
            
        except Exception as e:
            logger.error(f"Failed to extract procedures: {e}")
            return []
    
    def _extract_department_balance_rules(self, episodes: List) -> List[Procedure]:
        """Extract rules about balancing courses across departments"""
        try:
            dept_patterns = defaultdict(list)
            
            for ep in episodes:
                dept_counts = Counter()
                for course_id in ep.courses:
                    # Extract department from course ID (e.g., CS112 -> CS, MATH181 -> MATH)
                    dept = ''.join(filter(str.isalpha, course_id))
                    dept_counts[dept] += 1
                
                # Create pattern key from department distribution
                pattern_key = tuple(sorted(dept_counts.items()))
                dept_patterns[pattern_key].append(ep)
            
            procedures = []
            total_episodes = len(self.episodic_memory.episodes)
            
            for pattern, eps in dept_patterns.items():
                if len(eps) >= 2:  # Need at least 2 examples
                    avg_gpa = statistics.mean(ep.gpa_outcome for ep in eps)
                    avg_workload = statistics.mean(ep.workload_rating for ep in eps 
                                                 if ep.workload_rating is not None)
                    avg_satisfaction = statistics.mean(ep.satisfaction for ep in eps 
                                                     if ep.satisfaction is not None)
                    
                    procedures.append(Procedure(
                        procedure_type="department_balance",
                        pattern={
                            'department_distribution': dict(pattern),
                            'max_per_dept': max((count for _, count in pattern), default=1),
                            'total_courses': sum(count for _, count in pattern),
                            'departments': [dept for dept, _ in pattern]
                        },
                        conditions={
                            'applies_to_all': True,
                            'min_courses': sum(count for _, count in pattern),
                            'max_courses': sum(count for _, count in pattern)
                        },
                        success_metrics={
                            'success_rate': len(eps) / total_episodes if total_episodes > 0 else 0,
                            'avg_gpa': avg_gpa,
                            'avg_workload': avg_workload if avg_workload else None,
                            'avg_satisfaction': avg_satisfaction if avg_satisfaction else None,
                            'sample_size': len(eps),
                            'confidence': min(1.0, len(eps) / 5.0)  # More confidence with more samples
                        }
                    ))
            
            logger.debug(f"Extracted {len(procedures)} department balance procedures")
            return procedures
            
        except Exception as e:
            logger.error(f"Failed to extract department balance rules: {e}")
            return []
    
    def _extract_course_combination_rules(self, episodes: List) -> List[Procedure]:
        """Extract rules about courses that work well together"""
        try:
            combinations = defaultdict(list)
            
            for ep in episodes:
                if len(ep.courses) >= 2:
                    # Generate all pairs of courses in the episode
                    for i, c1 in enumerate(ep.courses):
                        for c2 in ep.courses[i+1:]:
                            pair = tuple(sorted([c1, c2]))
                            combinations[pair].append(ep)
            
            procedures = []
            total_episodes = len(self.episodic_memory.episodes)
            
            for pair, eps in combinations.items():
                if len(eps) >= 2:  # Need at least 2 examples
                    avg_gpa = statistics.mean(ep.gpa_outcome for ep in eps)
                    avg_workload = statistics.mean(ep.workload_rating for ep in eps 
                                                 if ep.workload_rating is not None)
                    
                    # Determine synergy level
                    synergy_level = 'high' if avg_gpa >= 3.7 else 'medium' if avg_gpa >= 3.3 else 'low'
                    
                    procedures.append(Procedure(
                        procedure_type="course_combination",
                        pattern={
                            'course_pair': list(pair),
                            'synergy_level': synergy_level,
                            'recommended': synergy_level in ['high', 'medium'],
                            'departments': [
                                ''.join(filter(str.isalpha, pair[0])),
                                ''.join(filter(str.isalpha, pair[1]))
                            ]
                        },
                        conditions={
                            'applies_to_all': True,
                            'requires_both_courses': True
                        },
                        success_metrics={
                            'success_rate': len(eps) / total_episodes if total_episodes > 0 else 0,
                            'avg_gpa': avg_gpa,
                            'avg_workload': avg_workload if avg_workload else None,
                            'sample_size': len(eps),
                            'synergy_score': avg_gpa * (len(eps) / 10.0)  # Weight by frequency
                        }
                    ))
            
            logger.debug(f"Extracted {len(procedures)} course combination procedures")
            return procedures
            
        except Exception as e:
            logger.error(f"Failed to extract course combination rules: {e}")
            return []
    
    def _extract_workload_rules(self, episodes: List) -> List[Procedure]:
        """Extract rules about managing workload"""
        try:
            workload_patterns = defaultdict(list)
            
            for ep in episodes:
                if ep.workload_rating is not None:
                    # Pattern based on number of courses and perceived workload
                    pattern_key = (len(ep.courses), ep.workload_rating)
                    workload_patterns[pattern_key].append(ep)
            
            procedures = []
            total_episodes = len(self.episodic_memory.episodes)
            
            for (num_courses, workload_rating), eps in workload_patterns.items():
                if len(eps) >= 2:  # Need at least 2 examples
                    avg_gpa = statistics.mean(ep.gpa_outcome for ep in eps)
                    avg_satisfaction = statistics.mean(ep.satisfaction for ep in eps 
                                                     if ep.satisfaction is not None)
                    
                    # Determine if this workload is manageable
                    is_manageable = workload_rating <= 3 and avg_gpa >= 3.5
                    is_optimal = workload_rating <= 3 and avg_gpa >= 3.7 and (avg_satisfaction or 0) >= 4
                    
                    procedures.append(Procedure(
                        procedure_type="workload_management",
                        pattern={
                            'num_courses': num_courses,
                            'perceived_workload': workload_rating,
                            'is_manageable': is_manageable,
                            'is_optimal': is_optimal,
                            'workload_category': self._categorize_workload(workload_rating),
                            'course_load_category': self._categorize_course_load(num_courses)
                        },
                        conditions={
                            'applies_to_all': True,
                            'target_course_count': num_courses,
                            'max_workload_tolerance': workload_rating
                        },
                        success_metrics={
                            'success_rate': len(eps) / total_episodes if total_episodes > 0 else 0,
                            'avg_gpa': avg_gpa,
                            'avg_satisfaction': avg_satisfaction if avg_satisfaction else None,
                            'sample_size': len(eps),
                            'manageability_score': avg_gpa * (5 - workload_rating) / 4  # Higher score for lower workload
                        }
                    ))
            
            logger.debug(f"Extracted {len(procedures)} workload management procedures")
            return procedures
            
        except Exception as e:
            logger.error(f"Failed to extract workload rules: {e}")
            return []
    
    def _extract_semester_timing_rules(self, episodes: List) -> List[Procedure]:
        """Extract rules about semester timing and course sequencing"""
        try:
            timing_patterns = defaultdict(list)
            
            for ep in episodes:
                # Extract semester type (Fall/Spring) and year patterns
                semester_type = 'Fall' if 'Fall' in ep.semester else 'Spring' if 'Spring' in ep.semester else 'Other'
                
                # Group by semester type and course characteristics
                cs_courses = [c for c in ep.courses if ''.join(filter(str.isalpha, c)) == 'CS']
                math_courses = [c for c in ep.courses if ''.join(filter(str.isalpha, c)) == 'MATH']
                
                pattern_key = (
                    semester_type,
                    len(cs_courses),
                    len(math_courses),
                    len(ep.courses)
                )
                timing_patterns[pattern_key].append(ep)
            
            procedures = []
            total_episodes = len(self.episodic_memory.episodes)
            
            for (semester_type, cs_count, math_count, total_count), eps in timing_patterns.items():
                if len(eps) >= 2:  # Need at least 2 examples
                    avg_gpa = statistics.mean(ep.gpa_outcome for ep in eps)
                    
                    procedures.append(Procedure(
                        procedure_type="semester_timing",
                        pattern={
                            'semester_type': semester_type,
                            'cs_course_count': cs_count,
                            'math_course_count': math_count,
                            'total_course_count': total_count,
                            'is_cs_heavy': cs_count >= total_count // 2,
                            'is_balanced': abs(cs_count - math_count) <= 1
                        },
                        conditions={
                            'semester_type': semester_type,
                            'applies_to_all': False
                        },
                        success_metrics={
                            'success_rate': len(eps) / total_episodes if total_episodes > 0 else 0,
                            'avg_gpa': avg_gpa,
                            'sample_size': len(eps),
                            'seasonal_effectiveness': avg_gpa * len(eps)
                        }
                    ))
            
            logger.debug(f"Extracted {len(procedures)} semester timing procedures")
            return procedures
            
        except Exception as e:
            logger.error(f"Failed to extract semester timing rules: {e}")
            return []
    
    def _extract_prerequisite_sequencing_rules(self, episodes: List) -> List[Procedure]:
        """Extract rules about prerequisite sequencing and course progression"""
        try:
            # Group episodes by student to analyze progression
            student_episodes = defaultdict(list)
            for ep in episodes:
                student_episodes[ep.student_id].append(ep)
            
            procedures = []
            sequence_patterns = defaultdict(list)
            
            for student_id, eps in student_episodes.items():
                if len(eps) >= 2:  # Need progression data
                    # Sort by timestamp to get chronological order
                    eps_sorted = sorted(eps, key=lambda x: x.timestamp)
                    
                    # Look for course progressions
                    for i in range(len(eps_sorted) - 1):
                        current_ep = eps_sorted[i]
                        next_ep = eps_sorted[i + 1]
                        
                        # Find courses that appear in sequence
                        current_courses = set(current_ep.courses)
                        next_courses = set(next_ep.courses)
                        
                        # Look for prerequisite-like patterns (e.g., CS112 -> CS157)
                        for curr_course in current_courses:
                            for next_course in next_courses:
                                if self._is_likely_prerequisite_sequence(curr_course, next_course):
                                    sequence_key = (curr_course, next_course)
                                    sequence_patterns[sequence_key].append((current_ep, next_ep))
            
            total_episodes = len(self.episodic_memory.episodes)
            
            for (prereq_course, follow_course), episode_pairs in sequence_patterns.items():
                if len(episode_pairs) >= 2:  # Need at least 2 examples
                    # Calculate success metrics for the sequence
                    prereq_gpas = [pair[0].gpa_outcome for pair in episode_pairs]
                    follow_gpas = [pair[1].gpa_outcome for pair in episode_pairs]
                    
                    avg_prereq_gpa = statistics.mean(prereq_gpas)
                    avg_follow_gpa = statistics.mean(follow_gpas)
                    
                    procedures.append(Procedure(
                        procedure_type="prerequisite_sequencing",
                        pattern={
                            'prerequisite_course': prereq_course,
                            'follow_up_course': follow_course,
                            'sequence_effectiveness': avg_follow_gpa / avg_prereq_gpa if avg_prereq_gpa > 0 else 1.0,
                            'recommended_sequence': avg_follow_gpa >= 3.5,
                            'departments': [
                                ''.join(filter(str.isalpha, prereq_course)),
                                ''.join(filter(str.isalpha, follow_course))
                            ]
                        },
                        conditions={
                            'requires_prerequisite': prereq_course,
                            'applies_to_all': False
                        },
                        success_metrics={
                            'success_rate': len(episode_pairs) / total_episodes if total_episodes > 0 else 0,
                            'avg_gpa': avg_follow_gpa,
                            'prerequisite_gpa': avg_prereq_gpa,
                            'sample_size': len(episode_pairs),
                            'sequence_strength': avg_follow_gpa * len(episode_pairs)
                        }
                    ))
            
            logger.debug(f"Extracted {len(procedures)} prerequisite sequencing procedures")
            return procedures
            
        except Exception as e:
            logger.error(f"Failed to extract prerequisite sequencing rules: {e}")
            return []
    
    def _is_likely_prerequisite_sequence(self, course1: str, course2: str) -> bool:
        """Determine if two courses are likely in a prerequisite sequence"""
        # Extract department and number
        dept1 = ''.join(filter(str.isalpha, course1))
        dept2 = ''.join(filter(str.isalpha, course2))
        
        # Must be same department
        if dept1 != dept2:
            return False
        
        # Extract course numbers
        try:
            num1 = int(''.join(filter(str.isdigit, course1)))
            num2 = int(''.join(filter(str.isdigit, course2)))
            
            # Follow-up course should have higher number
            return num2 > num1 and (num2 - num1) <= 100  # Reasonable progression
        except ValueError:
            return False
    
    def _categorize_workload(self, workload_rating: int) -> str:
        """Categorize workload rating"""
        if workload_rating <= 2:
            return 'light'
        elif workload_rating <= 3:
            return 'moderate'
        elif workload_rating <= 4:
            return 'heavy'
        else:
            return 'overwhelming'
    
    def _categorize_course_load(self, num_courses: int) -> str:
        """Categorize course load"""
        if num_courses <= 3:
            return 'light'
        elif num_courses <= 4:
            return 'normal'
        elif num_courses <= 5:
            return 'heavy'
        else:
            return 'overloaded'
    
    def _merge_procedures(self, new_procedures: List[Procedure]):
        """Merge new procedures with existing ones, avoiding duplicates"""
        for new_proc in new_procedures:
            # Check if similar procedure already exists
            existing_proc = self._find_similar_procedure(new_proc)
            
            if existing_proc:
                # Update existing procedure with new data
                self._update_procedure(existing_proc, new_proc)
            else:
                # Add new procedure
                self.procedures.append(new_proc)
    
    def _find_similar_procedure(self, procedure: Procedure) -> Optional[Procedure]:
        """Find similar existing procedure"""
        for existing in self.procedures:
            if (existing.procedure_type == procedure.procedure_type and
                self._procedures_are_similar(existing, procedure)):
                return existing
        return None
    
    def _procedures_are_similar(self, proc1: Procedure, proc2: Procedure) -> bool:
        """Check if two procedures are similar enough to merge"""
        if proc1.procedure_type != proc2.procedure_type:
            return False
        
        # Type-specific similarity checks
        if proc1.procedure_type == "department_balance":
            return (proc1.pattern.get('department_distribution') == 
                   proc2.pattern.get('department_distribution'))
        
        elif proc1.procedure_type == "course_combination":
            return (set(proc1.pattern.get('course_pair', [])) == 
                   set(proc2.pattern.get('course_pair', [])))
        
        elif proc1.procedure_type == "workload_management":
            return (proc1.pattern.get('num_courses') == proc2.pattern.get('num_courses') and
                   proc1.pattern.get('perceived_workload') == proc2.pattern.get('perceived_workload'))
        
        return False
    
    def _update_procedure(self, existing: Procedure, new: Procedure):
        """Update existing procedure with new data"""
        # Merge success metrics (weighted average)
        existing_weight = existing.success_metrics.get('sample_size', 1)
        new_weight = new.success_metrics.get('sample_size', 1)
        total_weight = existing_weight + new_weight
        
        # Update GPA with weighted average
        existing_gpa = existing.success_metrics.get('avg_gpa', 0)
        new_gpa = new.success_metrics.get('avg_gpa', 0)
        existing.success_metrics['avg_gpa'] = (
            (existing_gpa * existing_weight + new_gpa * new_weight) / total_weight
        )
        
        # Update sample size
        existing.success_metrics['sample_size'] = total_weight
        
        # Update success rate
        existing_rate = existing.success_metrics.get('success_rate', 0)
        new_rate = new.success_metrics.get('success_rate', 0)
        existing.success_metrics['success_rate'] = (
            (existing_rate * existing_weight + new_rate * new_weight) / total_weight
        )
    
    def retrieve_procedure(self, procedure_type: Optional[str] = None, 
                          context: Optional[Dict[str, Any]] = None) -> Optional[Procedure]:
        """
        Retrieve the best-performing procedure matching criteria
        
        Args:
            procedure_type: Type of procedure to retrieve
            context: Context for applicability checking
            
        Returns:
            Best matching procedure or None
        """
        try:
            candidates = self.procedures
            
            # Filter by type if specified
            if procedure_type:
                candidates = [p for p in candidates if p.procedure_type == procedure_type]
            
            # Filter by context applicability
            if context:
                candidates = [p for p in candidates if p.is_applicable(context)]
            
            if not candidates:
                logger.debug(f"No procedures found for type={procedure_type}, context={context}")
                return None
            
            # Select best procedure based on effectiveness score
            best = max(candidates, key=lambda p: p.get_effectiveness_score())
            best.use()  # Mark as used
            
            # Save updated usage count
            self._save()
            
            logger.debug(f"Retrieved procedure: {best.procedure_type} with score {best.get_effectiveness_score():.3f}")
            return best
            
        except Exception as e:
            logger.error(f"Failed to retrieve procedure: {e}")
            return None
    
    def get_procedures_by_type(self, procedure_type: str) -> List[Procedure]:
        """Get all procedures of a specific type"""
        return [p for p in self.procedures if p.procedure_type == procedure_type]
    
    def get_top_procedures(self, n: int = 5) -> List[Procedure]:
        """Get top N procedures by effectiveness score"""
        return sorted(self.procedures, key=lambda p: p.get_effectiveness_score(), reverse=True)[:n]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive procedural memory statistics"""
        try:
            if not self.procedures:
                return {'total_procedures': 0}
            
            by_type = defaultdict(int)
            effectiveness_scores = []
            usage_counts = []
            
            for p in self.procedures:
                by_type[p.procedure_type] += 1
                effectiveness_scores.append(p.get_effectiveness_score())
                usage_counts.append(p.usage_count)
            
            return {
                'total_procedures': len(self.procedures),
                'by_type': dict(by_type),
                'avg_success_rate': statistics.mean(p.success_metrics['success_rate'] for p in self.procedures),
                'avg_effectiveness_score': statistics.mean(effectiveness_scores),
                'total_usage': sum(usage_counts),
                'most_used_type': max(by_type.items(), key=lambda x: x[1])[0] if by_type else None,
                'storage_path': str(self.storage_path),
                'last_extraction': max(p.created_timestamp for p in self.procedures) if self.procedures else None
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats: {e}")
            return {'error': str(e)}
    
    def print_summary(self):
        """Print comprehensive human-readable summary"""
        try:
            stats = self.get_stats()
            
            print("\n" + "="*60)
            print("🔧 PROCEDURAL MEMORY SYSTEM - SUMMARY")
            print("="*60)
            
            if stats.get('error'):
                print(f"❌ Error: {stats['error']}")
                return
            
            print(f"📊 BASIC STATISTICS:")
            print(f"   Total Procedures: {stats['total_procedures']:,}")
            print(f"   Total Usage: {stats['total_usage']:,}")
            print(f"   Average Success Rate: {stats['avg_success_rate']:.1%}")
            print(f"   Average Effectiveness: {stats['avg_effectiveness_score']:.3f}")
            
            if stats.get('by_type'):
                print(f"\n🎯 PROCEDURES BY TYPE:")
                for ptype, count in sorted(stats['by_type'].items()):
                    print(f"   {ptype.replace('_', ' ').title()}: {count}")
            
            if stats.get('most_used_type'):
                print(f"\n🏆 MOST USED TYPE: {stats['most_used_type'].replace('_', ' ').title()}")
            
            # Show top procedures
            top_procedures = self.get_top_procedures(3)
            if top_procedures:
                print(f"\n⭐ TOP PROCEDURES:")
                for i, proc in enumerate(top_procedures, 1):
                    print(f"   {i}. {proc.procedure_type.replace('_', ' ').title()}")
                    print(f"      Effectiveness: {proc.get_effectiveness_score():.3f}")
                    print(f"      Usage: {proc.usage_count} times")
                    print(f"      Success Rate: {proc.success_metrics['success_rate']:.1%}")
            
            print(f"\n💾 STORAGE:")
            print(f"   Storage Path: {stats['storage_path']}")
            if stats.get('last_extraction'):
                from datetime import datetime
                last_time = datetime.fromtimestamp(stats['last_extraction'])
                print(f"   Last Extraction: {last_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            print("="*60)
            
        except Exception as e:
            logger.error(f"Failed to print summary: {e}")
            print(f"❌ Error printing summary: {e}")
    
    def export_procedures_report(self) -> Dict[str, Any]:
        """Export comprehensive procedures report"""
        try:
            report = {
                'generation_timestamp': time.time(),
                'statistics': self.get_stats(),
                'procedures_by_type': {},
                'top_procedures': [],
                'recommendations': []
            }
            
            # Group procedures by type
            for proc_type in set(p.procedure_type for p in self.procedures):
                type_procedures = self.get_procedures_by_type(proc_type)
                report['procedures_by_type'][proc_type] = [p.to_dict() for p in type_procedures]
            
            # Top procedures
            top_procedures = self.get_top_procedures(5)
            report['top_procedures'] = [p.to_dict() for p in top_procedures]
            
            # Generate recommendations
            report['recommendations'] = self._generate_usage_recommendations()
            
            return report
            
        except Exception as e:
            logger.error(f"Failed to export procedures report: {e}")
            return {'error': str(e)}
    
    def _generate_usage_recommendations(self) -> List[str]:
        """Generate recommendations for using procedures"""
        recommendations = []
        
        if not self.procedures:
            recommendations.append("Extract procedures from episodic memory to get started")
            return recommendations
        
        # Analyze usage patterns
        unused_procedures = [p for p in self.procedures if p.usage_count == 0]
        if unused_procedures:
            recommendations.append(f"Consider using {len(unused_procedures)} unused procedures")
        
        # Find most effective procedures
        top_procedures = self.get_top_procedures(3)
        if top_procedures:
            best_proc = top_procedures[0]
            recommendations.append(f"Most effective procedure: {best_proc.procedure_type} "
                                 f"(effectiveness: {best_proc.get_effectiveness_score():.3f})")
        
        # Type-specific recommendations
        by_type = defaultdict(list)
        for p in self.procedures:
            by_type[p.procedure_type].append(p)
        
        for proc_type, procs in by_type.items():
            avg_effectiveness = statistics.mean(p.get_effectiveness_score() for p in procs)
            if avg_effectiveness > 2.0:  # High effectiveness threshold
                recommendations.append(f"High-value {proc_type} procedures available "
                                     f"(avg effectiveness: {avg_effectiveness:.3f})")
        
        return recommendations
    
    def _save(self):
        """Save procedures to JSON file with error handling"""
        try:
            # Create backup if file exists
            if self.storage_path.exists():
                backup_path = self.storage_path.with_suffix('.json.backup')
                self.storage_path.rename(backup_path)
            
            # Save data
            data = [procedure.to_dict() for procedure in self.procedures]
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.debug(f"Saved {len(self.procedures)} procedures to {self.storage_path}")
            
        except Exception as e:
            logger.error(f"Failed to save procedural memory: {e}")
            # Restore backup if save failed
            backup_path = self.storage_path.with_suffix('.json.backup')
            if backup_path.exists():
                backup_path.rename(self.storage_path)
            raise
    
    def _load(self):
        """Load procedures from JSON file with error handling"""
        if not self.storage_path.exists():
            logger.info("No existing procedural memory file found")
            return
        
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
            
            # Load procedures
            self.procedures = []
            for procedure_data in data:
                try:
                    procedure = Procedure.from_dict(procedure_data)
                    self.procedures.append(procedure)
                except Exception as e:
                    logger.warning(f"Skipped invalid procedure: {e}")
            
            logger.info(f"Loaded {len(self.procedures)} procedures from {self.storage_path}")
            
        except Exception as e:
            logger.error(f"Failed to load procedural memory: {e}")
            # Initialize empty memory
            self.procedures = []


# Convenience functions for easy usage
def create_procedure(procedure_type: str, pattern: Dict[str, Any], 
                    conditions: Dict[str, Any], success_metrics: Dict[str, Any]) -> Procedure:
    """Convenience function to create a procedure"""
    return Procedure(
        procedure_type=procedure_type,
        pattern=pattern,
        conditions=conditions,
        success_metrics=success_metrics
    )


def load_procedural_memory(episodic_memory, storage_path: str = "procedural_memory.json") -> ProceduralMemory:
    """Convenience function to load procedural memory"""
    return ProceduralMemory(episodic_memory=episodic_memory, storage_path=storage_path)
