"""
Diagnostic logging system for CourseBench experiments.
Captures detailed information about failed plans for case study analysis.
"""
import json
import time
from typing import List, Dict, Any, Optional
from pathlib import Path
from src.data.schema import Course, StudentProfile, DegreeRequirements

class DiagnosticLogger:
    """
    Captures detailed diagnostic information about experiment runs,
    particularly focusing on failed plans for case study analysis.
    """
    
    def __init__(self, output_dir: str = "results/case_studies"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.current_run = None
        self.failed_plans = []
        self.successful_plans = []
        
    def start_run(self, backend_name: str, seed: int, catalog_size: int = 100, 
                  noise_prereq: float = 0.0, forgetting_rate: float = 0.0,
                  drift_probability: float = 0.0, enable_repair: bool = False):
        """Start logging a new experiment run."""
        self.current_run = {
            'backend': backend_name,
            'seed': seed,
            'catalog_size': catalog_size,
            'noise_prereq': noise_prereq,
            'forgetting_rate': forgetting_rate,
            'drift_probability': drift_probability,
            'enable_repair': enable_repair,
            'start_time': time.time(),
            'steps': [],
            'plan_generation': {},
            'validation': {},
            'repair_attempts': [],
            'final_result': None
        }
        
    def log_step(self, step_name: str, details: Dict[str, Any]):
        """Log a step in the experiment process."""
        if self.current_run is None:
            return
            
        step_log = {
            'step': step_name,
            'timestamp': time.time(),
            'details': details
        }
        self.current_run['steps'].append(step_log)
        
    def log_plan_generation(self, plan_ids: List[str], memory_state: Dict[str, Any],
                           agent_reasoning: Dict[str, Any]):
        """Log plan generation details."""
        if self.current_run is None:
            return
            
        self.current_run['plan_generation'] = {
            'proposed_plan': plan_ids,
            'memory_state': memory_state,
            'agent_reasoning': agent_reasoning,
            'timestamp': time.time()
        }
        
    def log_validation(self, validation_result: Dict[str, Any], 
                      error_analysis: Dict[str, Any]):
        """Log validation results and error analysis."""
        if self.current_run is None:
            return
            
        self.current_run['validation'] = {
            'validation_result': validation_result,
            'error_analysis': error_analysis,
            'timestamp': time.time()
        }
        
    def log_repair_attempt(self, repair_type: str, before_plan: List[str], 
                          after_plan: List[str], repair_details: Dict[str, Any]):
        """Log a repair attempt."""
        if self.current_run is None:
            return
            
        repair_log = {
            'repair_type': repair_type,
            'before_plan': before_plan,
            'after_plan': after_plan,
            'repair_details': repair_details,
            'timestamp': time.time()
        }
        self.current_run['repair_attempts'].append(repair_log)
        
    def finish_run(self, final_result: Dict[str, Any]):
        """Finish logging the current run."""
        if self.current_run is None:
            return
            
        self.current_run['end_time'] = time.time()
        self.current_run['duration'] = self.current_run['end_time'] - self.current_run['start_time']
        self.current_run['final_result'] = final_result
        
        # Determine if this was a failed plan
        is_failed = not final_result.get('valid', False)
        
        if is_failed:
            self.failed_plans.append(self.current_run.copy())
            # Keep only first 3 failed plans per backend
            backend_failures = [p for p in self.failed_plans if p['backend'] == self.current_run['backend']]
            if len(backend_failures) > 3:
                # Remove oldest failure for this backend
                oldest_idx = next(i for i, p in enumerate(self.failed_plans) 
                                if p['backend'] == self.current_run['backend'])
                self.failed_plans.pop(oldest_idx)
        else:
            self.successful_plans.append(self.current_run.copy())
            
        # Save individual run
        self._save_run()
        self.current_run = None
        
    def _save_run(self):
        """Save the current run to JSON file."""
        if self.current_run is None:
            return
            
        backend = self.current_run['backend']
        seed = self.current_run['seed']
        filename = f"{backend}_seed{seed}_run.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(self.current_run, f, indent=2, default=str)
            
    def save_case_studies(self):
        """Save case studies for failed plans."""
        case_studies = {
            'metadata': {
                'total_failed_plans': len(self.failed_plans),
                'total_successful_plans': len(self.successful_plans),
                'backends_with_failures': list(set(p['backend'] for p in self.failed_plans)),
                'generated_at': time.time()
            },
            'failed_plans': self.failed_plans,
            'successful_plans': self.successful_plans[:5]  # Keep first 5 successful for comparison
        }
        
        case_studies_file = self.output_dir / "case_studies.json"
        with open(case_studies_file, 'w') as f:
            json.dump(case_studies, f, indent=2, default=str)
            
        return case_studies_file
        
    def generate_diagnostic_summary(self) -> Dict[str, Any]:
        """Generate a summary of diagnostic information."""
        if not self.failed_plans:
            return {"message": "No failed plans to analyze"}
            
        # Analyze failure patterns
        failure_analysis = {}
        
        for backend in set(p['backend'] for p in self.failed_plans):
            backend_failures = [p for p in self.failed_plans if p['backend'] == backend]
            
            # Common error types
            error_types = {}
            for failure in backend_failures:
                if 'validation' in failure and 'error_analysis' in failure['validation']:
                    errors = failure['validation']['error_analysis'].get('error_types', [])
                    for error_type in errors:
                        error_types[error_type] = error_types.get(error_type, 0) + 1
            
            # Average failure time
            avg_duration = sum(p['duration'] for p in backend_failures) / len(backend_failures)
            
            failure_analysis[backend] = {
                'failure_count': len(backend_failures),
                'common_errors': error_types,
                'average_duration': avg_duration,
                'seeds': [p['seed'] for p in backend_failures]
            }
            
        return {
            'total_failures': len(self.failed_plans),
            'failure_analysis': failure_analysis,
            'recommendations': self._generate_recommendations(failure_analysis)
        }
        
    def _generate_recommendations(self, failure_analysis: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on failure analysis."""
        recommendations = []
        
        for backend, analysis in failure_analysis.items():
            if analysis['failure_count'] > 0:
                recommendations.append(f"{backend}: {analysis['failure_count']} failures - "
                                     f"Common errors: {list(analysis['common_errors'].keys())}")
                
        return recommendations

def create_diagnostic_logger() -> DiagnosticLogger:
    """Factory function to create a diagnostic logger."""
    return DiagnosticLogger()

def log_experiment_step(logger: DiagnosticLogger, step_name: str, **kwargs):
    """Convenience function to log experiment steps."""
    logger.log_step(step_name, kwargs)

def analyze_failed_plan(plan_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze a failed plan to extract key diagnostic information.
    
    Args:
        plan_data: Dictionary containing plan generation and validation data
        
    Returns:
        Dictionary with diagnostic analysis
    """
    analysis = {
        'plan_id': plan_data.get('proposed_plan', []),
        'validation_errors': plan_data.get('validation', {}).get('validation_result', {}).get('errors', {}),
        'error_summary': {},
        'potential_fixes': [],
        'diagnostic_insights': []
    }
    
    # Analyze error types
    errors = analysis['validation_errors']
    error_counts = {error_type: len(error_list) for error_type, error_list in errors.items()}
    analysis['error_summary'] = error_counts
    
    # Generate potential fixes
    if errors.get('prereqs'):
        analysis['potential_fixes'].append("Add missing prerequisite courses to plan")
    if errors.get('credit'):
        analysis['potential_fixes'].append("Reduce total credits or increase credit cap")
    if errors.get('time'):
        analysis['potential_fixes'].append("Resolve time conflicts by changing course timeslots")
    if errors.get('degree'):
        analysis['potential_fixes'].append("Add required CS/MATH courses to meet degree requirements")
        
    # Generate diagnostic insights
    total_errors = sum(error_counts.values())
    if total_errors > 5:
        analysis['diagnostic_insights'].append("High error count suggests systematic planning issues")
    if error_counts.get('prereqs', 0) > 0:
        analysis['diagnostic_insights'].append("Prerequisite violations indicate memory/recall problems")
    if error_counts.get('time', 0) > 0:
        analysis['diagnostic_insights'].append("Time conflicts suggest scheduling algorithm issues")
        
    return analysis
