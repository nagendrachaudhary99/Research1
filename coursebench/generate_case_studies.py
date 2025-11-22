#!/usr/bin/env python3
"""
Generate case studies for CourseBench experiments.
Runs experiments with diagnostic logging and creates HTML visualizations.
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.append('src')

from src.core.experiment import run_enhanced_experiment_with_diagnostics
from src.core.diagnostic_logger import DiagnosticLogger
from src.core.case_study_visualizer import generate_case_study_visualization

def generate_case_studies():
    """Generate case studies by running experiments with diagnostic logging."""
    print("📚 Generating CourseBench Case Studies")
    print("=" * 50)
    
    # Create results directory
    Path("results/case_studies").mkdir(parents=True, exist_ok=True)
    
    # Initialize diagnostic logger
    logger = DiagnosticLogger()
    
    # Run experiments with diagnostic logging
    backends = ["none", "vector", "structured", "reflective"]
    trials_per_backend = 5
    
    print(f"🧪 Running {trials_per_backend} trials per backend with diagnostic logging...")
    
    for backend in backends:
        print(f"\n🔄 Testing {backend} backend...")
        
        for trial in range(trials_per_backend):
            seed = trial + 1
            
            try:
                # Run experiment with diagnostics
                result = run_enhanced_experiment_with_diagnostics(
                    backend_name=backend,
                    seed=seed,
                    catalog_size=100,
                    noise_prereq=0.2,  # Add some noise to increase failure rate
                    forgetting_rate=0.1 if backend not in ["structured", "reflective"] else 0.0,
                    drift_probability=0.1,
                    enable_repair=backend == "reflective",
                    enable_diagnostics=True
                )
                
                print(f"   Trial {trial + 1}: Valid={result.get('valid', False)}, "
                      f"Credits={result.get('total_credits', 0)}")
                
            except Exception as e:
                print(f"   Trial {trial + 1}: Error - {e}")
                continue
    
    # Save case studies
    print("\n💾 Saving case studies...")
    case_studies_file = logger.save_case_studies()
    print(f"✅ Case studies saved to: {case_studies_file}")
    
    # Generate diagnostic summary
    print("\n📊 Generating diagnostic summary...")
    summary = logger.generate_diagnostic_summary()
    print("Diagnostic Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    # Generate HTML visualization
    print("\n🎨 Generating HTML visualization...")
    try:
        html_file = generate_case_study_visualization()
        print(f"✅ HTML visualization saved to: {html_file}")
    except Exception as e:
        print(f"❌ Error generating HTML visualization: {e}")
    
    print("\n🎉 Case study generation complete!")
    print("📁 Check results/case_studies/ for all outputs")

if __name__ == "__main__":
    generate_case_studies()
