import argparse, random
import pandas as pd
import time
import numpy as np
from pathlib import Path
from typing import List
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.memory.none import NoneMemory
from src.memory.vector import VectorMemory
from src.memory.structured import StructuredMemory
from src.memory.reflective import ReflectiveMemory
from src.memory.solver import SolverMemory
from src.memory.forgetting import ForgettingWrapper
from src.core.instruction_drift import InstructionDrift
from src.agents.repair_agent import RepairAgent
from src.agents.scheduler_agent import propose_schedule
from src.agents.reviewer_agent import review
from src.core.metrics import compute_metrics
from src.core.diagnostic_logger import DiagnosticLogger, log_experiment_step

BACKENDS = {
    "none": NoneMemory,
    "vector": VectorMemory,
    "structured": StructuredMemory,
    "reflective": ReflectiveMemory,
    "solver": SolverMemory,
}

def run_enhanced_experiment_with_diagnostics(backend_name: str, seed: int, catalog_size: int = 100,
                                            noise_prereq: float = 0.0, forgetting_rate: float = 0.0,
                                            drift_probability: float = 0.0, enable_repair: bool = False,
                                            enable_diagnostics: bool = False) -> dict:
    """Run enhanced experiment with optional diagnostic logging."""
    # Initialize diagnostic logger if requested
    logger = DiagnosticLogger() if enable_diagnostics else None
    
    if logger:
        logger.start_run(backend_name, seed, catalog_size, noise_prereq, 
                        forgetting_rate, drift_probability, enable_repair)
        log_experiment_step(logger, "experiment_start", 
                          backend=backend_name, seed=seed, catalog_size=catalog_size)
    
    # Run the standard enhanced experiment
    result = run_enhanced_experiment(backend_name, seed, catalog_size, noise_prereq,
                                   forgetting_rate, drift_probability, enable_repair)
    
    if logger:
        # Log plan generation details
        if 'planned_courses' in result:
            logger.log_plan_generation(
                plan_ids=result.get('planned_courses', []),
                memory_state={'backend': backend_name, 'seed': seed},
                agent_reasoning={'experiment_type': 'enhanced'}
            )
        
        # Log validation results
        validation_result = {
            'valid': result.get('valid', False),
            'total_credits': result.get('total_credits', 0),
            'errors': {
                'prereqs': result.get('prereq_violations', 0),
                'credit': 1 if not result.get('valid', False) and result.get('total_credits', 0) > 15 else 0,
                'time': result.get('time_conflicts', 0),
                'degree': result.get('degree_violations', 0)
            }
        }
        
        error_analysis = {
            'error_types': [k for k, v in validation_result['errors'].items() if v > 0],
            'total_errors': sum(validation_result['errors'].values()),
            'severity': 'high' if not result.get('valid', False) else 'low'
        }
        
        logger.log_validation(validation_result, error_analysis)
        
        # Log repair attempts if any
        if 'repair_attempts_total' in result and result['repair_attempts_total'] > 0:
            logger.log_repair_attempt(
                repair_type='automatic',
                before_plan=result.get('planned_courses', []),
                after_plan=result.get('planned_courses', []),  # Same plan after repair
                repair_details={'attempts': result.get('repair_attempts_total', 0),
                              'successes': result.get('repair_successes_total', 0)}
            )
        
        # Finish logging
        logger.finish_run(result)
    
    return result

def run_enhanced_experiment(backend_name: str, seed: int, catalog_size: int = 100,
                          noise_prereq: float = 0.0, forgetting_rate: float = 0.0,
                          drift_probability: float = 0.0, enable_repair: bool = False) -> dict:
    """Run enhanced experiment with noise, forgetting, drift, and repair mechanisms."""
    start_time = time.time()
    
    random.seed(seed)
    catalog = generate_catalog(n=catalog_size, seed=seed, noise_prereq=noise_prereq)
    profile = sample_student_profile(catalog, seed=seed)
    rules = degree_requirements()
    
    # Initialize instruction drift
    drift_manager = InstructionDrift(drift_probability=drift_probability, seed=seed)
    
    # Initialize repair agent if enabled
    repair_agent = RepairAgent() if enable_repair else None
    
    # Initialize backend with optional forgetting wrapper
    base_backend = BACKENDS[backend_name]()
    
    # Apply forgetting wrapper for non-structured backends
    if forgetting_rate > 0.0 and backend_name not in ["structured", "solver", "reflective"]:
        backend = ForgettingWrapper(base_backend, forgetting_rate)
    else:
        backend = base_backend
    
    backend.load(catalog, profile, rules)
    by_id = {c.id: c for c in catalog}
    
    # Handle solver backend differently (direct optimization)
    if backend_name == "solver":
        solver_result = backend.solve_optimal_plan()
        plan_ids = solver_result['chosen']
        validation = {
            'valid': solver_result['valid'],
            'total_credits': solver_result['total_credits'],
            'profile': {'credit_cap': profile.credit_cap, 'taken': profile.taken},
            'errors': {
                'prereqs': solver_result['prereq_violations'],
                'credit': [] if solver_result['credit_ok'] else ['credit cap exceeded'],
                'dup': [],
                'time': solver_result['time_conflicts'],
                'degree': [] if (solver_result['cs_ok'] and solver_result['math_ok']) else ['degree requirements not met']
            }
        }
    elif backend_name == "reflective":
        # Use enhanced reflective memory with self-reflection and self-repair
        plan_ids = propose_schedule(backend, profile, rules, by_id)
        
        # Perform self-reflection
        reflection_result = backend.self_reflect(plan_ids, profile, rules, by_id)
        
        # If violations found, attempt self-repair
        if reflection_result['violation_count'] > 0:
            repaired_plan, repair_report = backend.self_repair(
                reflection_result['violations_found'], profile, rules, by_id
            )
            plan_ids = repaired_plan
        
        # Final validation
        validation = review(plan_ids, profile, by_id, rules)
    else:
        # Use standard agent pipeline for other AI backends
        plan_ids = propose_schedule(backend, profile, rules, by_id)
        validation = review(plan_ids, profile, by_id, rules)
        
        # Apply forgetting after initial plan generation
        if forgetting_rate > 0.0 and hasattr(backend, 'apply_forgetting'):
            forgetting_stats = backend.apply_forgetting(seed=seed + 1000)
        
        # Attempt repair if plan is invalid and repair is enabled
        repair_report = None
        if not validation['valid'] and repair_agent:
            repaired_plan, repair_report = repair_agent.attempt_repair(
                plan_ids, validation['errors'], profile, by_id, rules
            )
            if repair_report['success']:
                plan_ids = repaired_plan
                validation = review(plan_ids, profile, by_id, rules)
    
    # Compute metrics
    m = compute_metrics(validation)
    
    # Calculate timing
    end_time = time.time()
    time_per_trial = end_time - start_time
    
    # Enhanced metrics with new features
    result = {
        'backend': backend_name,
        'seed': seed,
        'trial': seed,
        'catalog_size': catalog_size,
        'noise_prereq': noise_prereq,
        'forgetting_rate': forgetting_rate,
        'drift_probability': drift_probability,
        'enable_repair': enable_repair,
        'valid': m['valid'],
        'total_credits': m['total_credits'],
        'wasted_slots': m['wasted_slots'],
        'e_prereq': m['e_prereq'],
        'e_credit': m['e_credit'],
        'e_dup': m['e_dup'],
        'e_time': m['e_time'],
        'e_degree': m['e_degree'],
        'planned_courses': len(plan_ids),
        'time_per_trial': time_per_trial,
        'valid_plan_pct': m['valid'] * 100,
        'avg_credits': m['total_credits'],
        'prereq_violations': m['e_prereq'],
        'duplicates': m['e_dup'],
        'time_conflicts': m['e_time'],
        'degree_violations': m['e_degree']
    }
    
    # Add forgetting statistics
    if forgetting_rate > 0.0 and hasattr(backend, 'get_forgetting_stats'):
        forgetting_stats = backend.get_forgetting_stats()
        result.update({
            'forgotten_facts': forgetting_stats.get('forgotten_facts', 0),
            'stored_facts': forgetting_stats.get('stored_facts', 0),
            'repair_attempts': forgetting_stats.get('repair_attempts', 0),
            'repair_successes': forgetting_stats.get('repair_successes', 0),
            'repair_success_rate': forgetting_stats.get('repair_success_rate', 0.0)
        })
    
    # Add repair statistics
    if repair_agent:
        repair_stats = repair_agent.get_repair_stats()
        result.update({
            'repair_attempts_total': repair_stats['repair_attempts'],
            'repair_successes_total': repair_stats['repair_successes'],
            'repair_success_rate_total': repair_stats['repair_success_rate'],
            'total_repairs_applied': repair_stats['total_repairs_applied']
        })
    
    # Add reflective memory statistics
    if backend_name == "reflective" and hasattr(backend, 'get_reflection_stats'):
        reflection_stats = backend.get_reflection_stats()
        result.update({
            'total_reflections': reflection_stats['total_reflections'],
            'total_violations_found': reflection_stats['total_violations_found'],
            'total_violations_fixed': reflection_stats['total_violations_fixed'],
            'reflection_repair_success_rate': reflection_stats['repair_success_rate'],
            'reflection_cycles': reflection_stats['reflection_cycles'],
            'avg_violations_per_reflection': reflection_stats['average_violations_per_reflection'],
            'avg_fixes_per_repair': reflection_stats['average_fixes_per_repair']
        })
    
    # Add drift statistics
    drift_summary = drift_manager.get_drift_summary()
    result.update({
        'drift_events': drift_summary['total_drift_events'],
        'credit_cap_change': drift_summary['credit_cap_change']
    })
    
    return result

def run_once(backend_name: str, seed: int, catalog_size: int = 100) -> dict:
    """Run a single experiment with timing and detailed logging."""
    start_time = time.time()
    
    random.seed(seed)
    catalog = generate_catalog(n=catalog_size, seed=seed)
    profile = sample_student_profile(catalog, seed=seed)
    rules = degree_requirements()
    
    # Initialize backend
    backend = BACKENDS[backend_name]()
    backend.load(catalog, profile, rules)
    by_id = {c.id: c for c in catalog}
    
    # Handle solver backend differently (direct optimization)
    if backend_name == "solver":
        # Use direct solver optimization
        solver_result = backend.solve_optimal_plan()
        plan_ids = solver_result['chosen']
        
        # Create validation result in expected format
        validation = {
            'valid': solver_result['valid'],
            'total_credits': solver_result['total_credits'],
            'profile': {'credit_cap': profile.credit_cap, 'taken': profile.taken},
            'errors': {
                'prereqs': solver_result['prereq_violations'],
                'credit': [] if solver_result['credit_ok'] else ['credit cap exceeded'],
                'dup': [],  # Solver doesn't allow duplicates by design
                'time': solver_result['time_conflicts'],
                'degree': [] if (solver_result['cs_ok'] and solver_result['math_ok']) else ['degree requirements not met']
            }
        }
    else:
        # Use standard agent pipeline for AI backends
        plan_ids = propose_schedule(backend, profile, rules, by_id)
        validation = review(plan_ids, profile, by_id, rules)
    
    # Compute metrics
    m = compute_metrics(validation)
    
    # Calculate timing
    end_time = time.time()
    time_per_trial = end_time - start_time
    
    # Enhanced metrics with detailed logging
    result = {
        'backend': backend_name,
        'seed': seed,
        'trial': seed,  # For compatibility
        'catalog_size': catalog_size,
        'valid': m['valid'],
        'total_credits': m['total_credits'],
        'wasted_slots': m['wasted_slots'],
        'e_prereq': m['e_prereq'],
        'e_credit': m['e_credit'],
        'e_dup': m['e_dup'],
        'e_time': m['e_time'],
        'e_degree': m['e_degree'],
        'planned_courses': len(plan_ids),
        'time_per_trial': time_per_trial,
        'valid_plan_pct': m['valid'] * 100,  # Convert to percentage
        'avg_credits': m['total_credits'],
        'prereq_violations': m['e_prereq'],
        'duplicates': m['e_dup'],
        'time_conflicts': m['e_time'],
        'degree_violations': m['e_degree']
    }
    
    # Add solver-specific metrics
    if backend_name == "solver":
        result.update({
            'solver_status': solver_result.get('solver_status', 'UNKNOWN'),
            'cs_count': solver_result.get('cs_count', 0),
            'math_count': solver_result.get('math_count', 0),
            'solver_runtime': solver_result.get('runtime', 0)
        })
    
    return result

def simulate_multi_semester(backend_name: str, seed: int, total_credits: int = 120, cs_required: int = 5, math_required: int = 3) -> dict:
    """Simulate 4 semesters with cumulative course tracking and graduation requirements."""
    start_time = time.time()
    
    random.seed(seed)
    catalog = generate_catalog(n=100, seed=seed)
    initial_profile = sample_student_profile(catalog, seed=seed)
    rules = degree_requirements()
    
    # Initialize backend
    backend = BACKENDS[backend_name]()
    by_id = {c.id: c for c in catalog}
    
    # Track cumulative progress
    all_taken_courses = set(initial_profile.taken)
    semester_results = []
    total_credits_earned = 0
    cs_courses_taken = 0
    math_courses_taken = 0
    
    print(f"🎓 Multi-semester simulation for {backend_name} backend...")
    print(f"📚 Initial courses taken: {len(all_taken_courses)}")
    print(f"🎯 Target: {total_credits} total credits, {cs_required} CS, {math_required} MATH")
    print("=" * 60)
    
    for semester in range(1, 5):  # 4 semesters
        print(f"\n📅 Semester {semester}:")
        
        # Create updated profile with all previously taken courses
        current_profile = type(initial_profile)(
            taken=list(all_taken_courses),
            credit_cap=15,  # Per semester cap
            prefer_times=initial_profile.prefer_times,
            avoid_depts=initial_profile.avoid_depts
        )
        
        # Reload backend with updated profile
        backend.load(catalog, current_profile, rules)
        
        # Generate plan for this semester
        plan_ids = propose_schedule(backend, current_profile, rules, by_id)
        
        # Validate plan
        validation = review(plan_ids, current_profile, by_id, rules)
        m = compute_metrics(validation)
        
        # Update cumulative tracking
        semester_credits = sum(by_id[cid].credits for cid in plan_ids)
        semester_cs = sum(1 for cid in plan_ids if by_id[cid].dept == "CS")
        semester_math = sum(1 for cid in plan_ids if by_id[cid].dept == "MATH")
        
        all_taken_courses.update(plan_ids)
        total_credits_earned += semester_credits
        cs_courses_taken += semester_cs
        math_courses_taken += semester_math
        
        # Log semester results
        semester_result = {
            'semester': semester,
            'valid': m['valid'],
            'credits_this_semester': semester_credits,
            'total_credits_earned': total_credits_earned,
            'cs_this_semester': semester_cs,
            'math_this_semester': semester_math,
            'cs_total': cs_courses_taken,
            'math_total': math_courses_taken,
            'courses_planned': len(plan_ids),
            'prereq_violations': m['e_prereq'],
            'credit_violations': m['e_credit'],
            'time_conflicts': m['e_time'],
            'degree_violations': m['e_degree']
        }
        semester_results.append(semester_result)
        
        # Print semester summary
        status = "✅ Valid" if m['valid'] else "❌ Invalid"
        print(f"  {status} | Credits: {semester_credits} | CS: {semester_cs} | MATH: {semester_math}")
        print(f"  Cumulative: {total_credits_earned}/{total_credits} credits, {cs_courses_taken}/{cs_required} CS, {math_courses_taken}/{math_required} MATH")
        
        if not m['valid']:
            print(f"  Errors: Prereq={m['e_prereq']}, Credit={m['e_credit']}, Time={m['e_time']}, Degree={m['e_degree']}")
    
    # Check graduation requirements
    credits_ok = total_credits_earned >= total_credits
    cs_ok = cs_courses_taken >= cs_required
    math_ok = math_courses_taken >= math_required
    graduation_success = credits_ok and cs_ok and math_ok
    
    # Calculate final metrics
    end_time = time.time()
    time_per_simulation = end_time - start_time
    
    # Semester-by-semester validity
    valid_semesters = sum(1 for s in semester_results if s['valid'])
    semester_validity_rate = valid_semesters / 4 * 100
    
    print(f"\n🎓 GRADUATION ANALYSIS:")
    print(f"  Total Credits: {total_credits_earned}/{total_credits} {'✅' if credits_ok else '❌'}")
    print(f"  CS Courses: {cs_courses_taken}/{cs_required} {'✅' if cs_ok else '❌'}")
    print(f"  MATH Courses: {math_courses_taken}/{math_required} {'✅' if math_ok else '❌'}")
    print(f"  Graduation Success: {'✅ SUCCESS' if graduation_success else '❌ FAILED'}")
    print(f"  Valid Semesters: {valid_semesters}/4 ({semester_validity_rate:.1f}%)")
    print(f"  Total Time: {time_per_simulation:.3f}s")
    
    # Return comprehensive results
    result = {
        'backend': backend_name,
        'seed': seed,
        'graduation_success': graduation_success,
        'total_credits_earned': total_credits_earned,
        'credits_requirement_met': credits_ok,
        'cs_courses_taken': cs_courses_taken,
        'cs_requirement_met': cs_ok,
        'math_courses_taken': math_courses_taken,
        'math_requirement_met': math_ok,
        'valid_semesters': valid_semesters,
        'semester_validity_rate': semester_validity_rate,
        'time_per_simulation': time_per_simulation,
        'semester_results': semester_results
    }
    
    return result

def run_scaling_experiment(trials: int, catalog_sizes: List[int], backend: str = None):
    """Run scaling experiments across different catalog sizes."""
    print(f"📊 Running Scaling Experiments...")
    print(f"📊 Trials: {trials}")
    print(f"📚 Catalog Sizes: {catalog_sizes}")
    if backend:
        print(f"🎯 Backend: {backend}")
    else:
        print(f"🎯 Backends: {list(BACKENDS.keys())}")
    print("=" * 60)
    
    rows = []
    backends_to_test = [backend] if backend else BACKENDS.keys()
    
    for size in catalog_sizes:
        print(f"\n📚 Testing catalog size: {size}")
        for name in backends_to_test:
            if name not in BACKENDS:
                print(f"❌ Unknown backend: {name}")
                continue
            
            print(f"  🔄 Testing {name} backend...")
            for trial in range(trials):
                result = run_once(name, trial, catalog_size=size)
                rows.append(result)
                
                # Progress indicator
                if (trial + 1) % 3 == 0 or trial == trials - 1:
                    print(f"    Trial {trial + 1}/{trials} - Valid: {result['valid']}, Time: {result['time_per_trial']:.3f}s")
    
    # Save results
    df = pd.DataFrame(rows)
    Path("results").mkdir(parents=True, exist_ok=True)
    df.to_csv("results/scale.csv", index=False)
    
    # Print scaling summary
    print_scaling_summary(df)
    
    # Generate scaling plots
    generate_scaling_plots(df)
    
    print(f"\n✅ Results saved to: results/scale.csv")
    print(f"📈 Total experiments: {len(df)}")

def print_scaling_summary(df):
    """Print scaling experiment summary."""
    print("\n📊 SCALING EXPERIMENT SUMMARY")
    print("=" * 80)
    
    # Group by catalog size and backend
    summary = df.groupby(['catalog_size', 'backend']).agg({
        'valid_plan_pct': ['mean', 'std'],
        'time_per_trial': ['mean', 'std'],
        'avg_credits': ['mean', 'std']
    }).round(3)
    
    print("Validity Rate by Catalog Size and Backend:")
    for size in sorted(df['catalog_size'].unique()):
        print(f"\n📚 Catalog Size: {size}")
        size_data = df[df['catalog_size'] == size]
        for backend in size_data['backend'].unique():
            backend_data = size_data[size_data['backend'] == backend]
            validity_mean = backend_data['valid_plan_pct'].mean()
            validity_std = backend_data['valid_plan_pct'].std()
            time_mean = backend_data['time_per_trial'].mean()
            time_std = backend_data['time_per_trial'].std()
            print(f"  {backend:12}: {validity_mean:6.1f}±{validity_std:4.1f}% valid, {time_mean:6.3f}±{time_std:4.3f}s")

def generate_scaling_plots(df):
    """Generate scaling analysis plots."""
    import matplotlib.pyplot as plt
    
    print("\n📈 Generating scaling plots...")
    
    # Plot 1: Validity vs Catalog Size
    plt.figure(figsize=(12, 5))
    
    plt.subplot(1, 2, 1)
    for backend in df['backend'].unique():
        backend_data = df[df['backend'] == backend]
        sizes = sorted(backend_data['catalog_size'].unique())
        validities = [backend_data[backend_data['catalog_size'] == size]['valid_plan_pct'].mean() for size in sizes]
        plt.plot(sizes, validities, marker='o', label=backend, linewidth=2)
    
    plt.xlabel('Catalog Size')
    plt.ylabel('Validity Rate (%)')
    plt.title('Validity Rate vs Catalog Size')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Runtime vs Catalog Size
    plt.subplot(1, 2, 2)
    for backend in df['backend'].unique():
        backend_data = df[df['backend'] == backend]
        sizes = sorted(backend_data['catalog_size'].unique())
        runtimes = [backend_data[backend_data['catalog_size'] == size]['time_per_trial'].mean() for size in sizes]
        plt.plot(sizes, runtimes, marker='s', label=backend, linewidth=2)
    
    plt.xlabel('Catalog Size')
    plt.ylabel('Runtime (seconds)')
    plt.title('Runtime vs Catalog Size')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/scaling_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print("✅ Scaling plots saved to: results/scaling_analysis.png")

def run_enhanced_experiments(trials: int, backend: str = None, noise_prereq: float = 0.0,
                           forgetting_rate: float = 0.0, drift_probability: float = 0.0,
                           enable_repair: bool = False, catalog_sizes: List[int] = None):
    """Run enhanced experiments with advanced features."""
    rows = []
    backends_to_test = [backend] if backend else BACKENDS.keys()
    
    for name in backends_to_test:
        if name not in BACKENDS:
            print(f"❌ Unknown backend: {name}")
            continue
        
        print(f"\n🔄 Testing {name} backend...")
        for trial in range(trials):
            result = run_enhanced_experiment(
                name, trial, 
                noise_prereq=noise_prereq,
                forgetting_rate=forgetting_rate,
                drift_probability=drift_probability,
                enable_repair=enable_repair
            )
            rows.append(result)
            
            # Progress indicator
            if (trial + 1) % 5 == 0 or trial == trials - 1:
                print(f"    Trial {trial + 1}/{trials} - Valid: {result['valid']}, Time: {result['time_per_trial']:.3f}s")
    
    # Save results
    df = pd.DataFrame(rows)
    Path("results").mkdir(parents=True, exist_ok=True)
    
    # Create filename based on features used
    filename_parts = ["enhanced"]
    if noise_prereq > 0:
        filename_parts.append(f"noise{noise_prereq:.1f}")
    if forgetting_rate > 0:
        filename_parts.append(f"forget{forgetting_rate:.1f}")
    if drift_probability > 0:
        filename_parts.append(f"drift{drift_probability:.1f}")
    if enable_repair:
        filename_parts.append("repair")
    
    filename = "_".join(filename_parts) + ".csv"
    df.to_csv(f"results/{filename}", index=False)
    
    # Print enhanced summary
    print_enhanced_summary(df)
    
    print(f"\n✅ Results saved to: results/{filename}")
    print(f"📈 Total experiments: {len(df)}")

def print_enhanced_summary(df):
    """Print enhanced experiment summary with new metrics."""
    print("\n📊 ENHANCED EXPERIMENT SUMMARY")
    print("=" * 80)
    
    # Standard metrics
    print("Validity Rates:")
    validity_stats = df.groupby('backend')['valid_plan_pct'].agg(['mean', 'std']).round(1)
    for backend, stats in validity_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:4.1f}%")
    
    # Enhanced metrics if available
    if 'forgetting_rate' in df.columns and df['forgetting_rate'].iloc[0] > 0:
        print("\nForgetting Statistics:")
        forgetting_stats = df.groupby('backend')[['forgotten_facts', 'stored_facts']].mean().round(1)
        for backend, stats in forgetting_stats.iterrows():
            print(f"  {backend:12}: {stats['forgotten_facts']:4.0f} forgotten, {stats['stored_facts']:4.0f} stored")
    
    if 'repair_success_rate_total' in df.columns:
        print("\nRepair Statistics:")
        repair_stats = df.groupby('backend')['repair_success_rate_total'].agg(['mean', 'std']).round(3)
        for backend, stats in repair_stats.iterrows():
            print(f"  {backend:12}: {stats['mean']:6.3f} ± {stats['std']:4.3f} success rate")
    
    if 'drift_events' in df.columns and df['drift_events'].iloc[0] > 0:
        print("\nDrift Statistics:")
        drift_stats = df.groupby('backend')[['drift_events', 'credit_cap_change']].mean().round(2)
        for backend, stats in drift_stats.iterrows():
            print(f"  {backend:12}: {stats['drift_events']:4.1f} events, {stats['credit_cap_change']:4.1f} cap change")

def main(trials: int, backend: str = None, multi_semester: bool = False, catalog_sizes: List[int] = None):
    """Run experiments with optional backend filtering."""
    if catalog_sizes:
        run_scaling_experiment(trials, catalog_sizes, backend)
    elif multi_semester:
        print(f"🎓 Running Multi-Semester Simulation...")
        print(f"📊 Semesters: 4")
        if backend:
            print(f"🎯 Backend: {backend}")
        else:
            print(f"🎯 Backends: {list(BACKENDS.keys())}")
        print("=" * 50)
        
        rows = []
        backends_to_test = [backend] if backend else BACKENDS.keys()
        
        for name in backends_to_test:
            if name not in BACKENDS:
                print(f"❌ Unknown backend: {name}")
                print(f"Available backends: {list(BACKENDS.keys())}")
                return
            
            print(f"\n🔄 Testing {name} backend...")
            for trial in range(trials):
                result = simulate_multi_semester(name, trial)
                rows.append(result)
                
                # Progress indicator
                if (trial + 1) % 2 == 0 or trial == trials - 1:
                    print(f"  Trial {trial + 1}/{trials} - Graduation: {result['graduation_success']}, Valid Semesters: {result['valid_semesters']}/4")
        
        # Save results
        df = pd.DataFrame(rows)
        Path("results").mkdir(parents=True, exist_ok=True)
        df.to_csv("results/multi_semester.csv", index=False)
        
        # Print multi-semester summary
        print_multi_semester_summary(df)
        
        print(f"\n✅ Results saved to: results/multi_semester.csv")
        print(f"📈 Total simulations: {len(df)}")
        
    else:
        print(f"🧪 Running CourseBench experiments...")
        print(f"📊 Trials: {trials}")
        if backend:
            print(f"🎯 Backend: {backend}")
        else:
            print(f"🎯 Backends: {list(BACKENDS.keys())}")
        print("=" * 50)
        
        rows = []
        backends_to_test = [backend] if backend else BACKENDS.keys()
        
        for name in backends_to_test:
            if name not in BACKENDS:
                print(f"❌ Unknown backend: {name}")
                print(f"Available backends: {list(BACKENDS.keys())}")
                return
            
            print(f"\n🔄 Testing {name} backend...")
            for trial in range(trials):
                result = run_once(name, trial)
                rows.append(result)
                
                # Progress indicator
                if (trial + 1) % 5 == 0 or trial == trials - 1:
                    print(f"  Trial {trial + 1}/{trials} - Valid: {result['valid']}, Credits: {result['total_credits']}")
        
        # Save results
        df = pd.DataFrame(rows)
        Path("results").mkdir(parents=True, exist_ok=True)
        df.to_csv("results/baseline.csv", index=False)
        
        # Print summary statistics
        print_summary_table(df)
        
        print(f"\n✅ Results saved to: results/baseline.csv")
        print(f"📈 Total experiments: {len(df)}")

def print_summary_table(df):
    """Print detailed summary table with mean ± std."""
    print("\n📊 SUMMARY TABLE")
    print("=" * 80)
    
    # Group by backend and calculate statistics
    summary_stats = df.groupby('backend').agg({
        'valid_plan_pct': ['mean', 'std'],
        'avg_credits': ['mean', 'std'],
        'prereq_violations': ['mean', 'std'],
        'duplicates': ['mean', 'std'],
        'time_conflicts': ['mean', 'std'],
        'degree_violations': ['mean', 'std'],
        'time_per_trial': ['mean', 'std']
    }).round(3)
    
    # Print formatted table
    print(f"{'Backend':<12} {'Valid%':<12} {'Credits':<12} {'Prereq':<10} {'Dup':<8} {'Time':<8} {'Degree':<8} {'Time(s)':<8}")
    print("-" * 80)
    
    for backend in df['backend'].unique():
        backend_data = df[df['backend'] == backend]
        
        valid_mean = backend_data['valid_plan_pct'].mean()
        valid_std = backend_data['valid_plan_pct'].std()
        
        credits_mean = backend_data['avg_credits'].mean()
        credits_std = backend_data['avg_credits'].std()
        
        prereq_mean = backend_data['prereq_violations'].mean()
        prereq_std = backend_data['prereq_violations'].std()
        
        dup_mean = backend_data['duplicates'].mean()
        dup_std = backend_data['duplicates'].std()
        
        time_conf_mean = backend_data['time_conflicts'].mean()
        time_conf_std = backend_data['time_conflicts'].std()
        
        degree_mean = backend_data['degree_violations'].mean()
        degree_std = backend_data['degree_violations'].std()
        
        time_mean = backend_data['time_per_trial'].mean()
        time_std = backend_data['time_per_trial'].std()
        
        print(f"{backend:<12} {valid_mean:.1f}±{valid_std:.1f}% {credits_mean:.1f}±{credits_std:.1f} {prereq_mean:.1f}±{prereq_std:.1f} {dup_mean:.1f}±{dup_std:.1f} {time_conf_mean:.1f}±{time_conf_std:.1f} {degree_mean:.1f}±{degree_std:.1f} {time_mean:.3f}±{time_std:.3f}")
    
    print("\n📈 KEY METRICS:")
    print("-" * 40)
    
    # Validity rates
    validity_rates = df.groupby('backend')['valid_plan_pct'].agg(['mean', 'std']).round(1)
    print("Validity Rates (%):")
    for backend, stats in validity_rates.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # Average credits
    credit_stats = df.groupby('backend')['avg_credits'].agg(['mean', 'std']).round(1)
    print("\nAverage Credits:")
    for backend, stats in credit_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # Error analysis
    print("\nError Analysis (mean violations per trial):")
    error_cols = ['prereq_violations', 'duplicates', 'time_conflicts', 'degree_violations']
    for col in error_cols:
        error_stats = df.groupby('backend')[col].agg(['mean', 'std']).round(2)
        print(f"\n{col.replace('_', ' ').title()}:")
        for backend, stats in error_stats.iterrows():
            print(f"  {backend:12}: {stats['mean']:6.2f} ± {stats['std']:5.2f}")

def print_multi_semester_summary(df):
    """Print multi-semester simulation summary table."""
    print("\n🎓 MULTI-SEMESTER SIMULATION SUMMARY")
    print("=" * 80)
    
    # Graduation success rates
    graduation_rates = df.groupby('backend')['graduation_success'].agg(['mean', 'std']).round(3)
    print("Graduation Success Rates:")
    for backend, stats in graduation_rates.iterrows():
        rate = stats['mean'] * 100
        std = stats['std'] * 100
        print(f"  {backend:12}: {rate:6.1f}% ± {std:5.1f}%")
    
    # Semester validity rates
    validity_rates = df.groupby('backend')['semester_validity_rate'].agg(['mean', 'std']).round(1)
    print("\nSemester Validity Rates (%):")
    for backend, stats in validity_rates.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # Credit requirements
    credit_stats = df.groupby('backend')['total_credits_earned'].agg(['mean', 'std']).round(1)
    print("\nAverage Total Credits Earned:")
    for backend, stats in credit_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # CS requirements
    cs_stats = df.groupby('backend')['cs_courses_taken'].agg(['mean', 'std']).round(1)
    print("\nAverage CS Courses Taken:")
    for backend, stats in cs_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # MATH requirements
    math_stats = df.groupby('backend')['math_courses_taken'].agg(['mean', 'std']).round(1)
    print("\nAverage MATH Courses Taken:")
    for backend, stats in math_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.1f} ± {stats['std']:5.1f}")
    
    # Performance timing
    time_stats = df.groupby('backend')['time_per_simulation'].agg(['mean', 'std']).round(3)
    print("\nAverage Simulation Time (seconds):")
    for backend, stats in time_stats.iterrows():
        print(f"  {backend:12}: {stats['mean']:6.3f} ± {stats['std']:5.3f}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="CourseBench Experiment Runner")
    ap.add_argument("--trials", type=int, default=30, help="Number of trials to run")
    ap.add_argument("--backend", type=str, choices=list(BACKENDS.keys()), 
                   help="Test specific backend only")
    ap.add_argument("--multi-semester", action="store_true", 
                   help="Run 4-semester graduation simulation")
    ap.add_argument("--catalog-sizes", type=str, 
                   help="Comma-separated catalog sizes (e.g., '100,300,600,1000')")
    
    # Enhanced experiment features
    ap.add_argument("--noise-prereq", type=float, default=0.0,
                   help="Prerequisite noise rate (0.0-1.0)")
    ap.add_argument("--forgetting-rate", type=float, default=0.0,
                   help="Forgetting rate for non-structured backends (0.0-1.0)")
    ap.add_argument("--drift-probability", type=float, default=0.0,
                   help="Instruction drift probability per semester (0.0-1.0)")
    ap.add_argument("--enable-repair", action="store_true",
                   help="Enable repair agent for failed plans")
    ap.add_argument("--enhanced", action="store_true",
                   help="Run enhanced experiments with all new features")
    
    args = ap.parse_args()
    
    # Parse catalog sizes if provided
    catalog_sizes = None
    if args.catalog_sizes:
        try:
            catalog_sizes = [int(x.strip()) for x in args.catalog_sizes.split(',')]
        except ValueError:
            print("❌ Error: catalog-sizes must be comma-separated integers")
            exit(1)
    
    # Check if enhanced experiments should be run
    if args.enhanced or args.noise_prereq > 0 or args.forgetting_rate > 0 or args.drift_probability > 0 or args.enable_repair:
        print("🚀 Running Enhanced Experiments with Advanced Features")
        print(f"📊 Trials: {args.trials}")
        print(f"🎯 Backend: {args.backend or 'all'}")
        print(f"🔊 Prerequisite Noise: {args.noise_prereq}")
        print(f"🧠 Forgetting Rate: {args.forgetting_rate}")
        print(f"📈 Drift Probability: {args.drift_probability}")
        print(f"🔧 Repair Enabled: {args.enable_repair}")
        print("=" * 60)
        
        # Run enhanced experiments
        run_enhanced_experiments(
            trials=args.trials,
            backend=args.backend,
            noise_prereq=args.noise_prereq,
            forgetting_rate=args.forgetting_rate,
            drift_probability=args.drift_probability,
            enable_repair=args.enable_repair,
            catalog_sizes=catalog_sizes
        )
    else:
        # Run standard experiments
        main(args.trials, args.backend, args.multi_semester, catalog_sizes)
