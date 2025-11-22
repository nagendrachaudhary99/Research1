"""
Visualization tools for reflective memory repair success over time.
"""
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from typing import Dict, List

def plot_repair_success_over_time(csv_file: str, output_dir: str = "results"):
    """
    Plot repair success rates over time for reflective memory experiments.
    
    Args:
        csv_file: Path to CSV file with reflective memory results
        output_dir: Directory to save plots
    """
    df = pd.read_csv(csv_file)
    
    # Filter for reflective memory results
    reflective_df = df[df['backend'] == 'reflective'].copy()
    
    if reflective_df.empty:
        print("❌ No reflective memory results found in the data")
        return
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Plot 1: Repair Success Rate Over Time
    plt.figure(figsize=(12, 8))
    
    # Group by trial to show progression over time
    if 'trial' in reflective_df.columns:
        trial_groups = reflective_df.groupby('trial').agg({
            'reflection_repair_success_rate': 'mean',
            'total_violations_found': 'mean',
            'total_violations_fixed': 'mean'
        }).reset_index()
        
        plt.subplot(2, 2, 1)
        plt.plot(trial_groups['trial'], trial_groups['reflection_repair_success_rate'], 
                marker='o', linewidth=2, markersize=6)
        plt.title('Repair Success Rate Over Trials')
        plt.xlabel('Trial Number')
        plt.ylabel('Success Rate')
        plt.grid(True, alpha=0.3)
        plt.ylim(0, 1)
    
    # Plot 2: Violations Found vs Fixed
    if 'total_violations_found' in reflective_df.columns and 'total_violations_fixed' in reflective_df.columns:
        plt.subplot(2, 2, 2)
        
        # Scatter plot of violations found vs fixed
        plt.scatter(reflective_df['total_violations_found'], 
                   reflective_df['total_violations_fixed'], 
                   alpha=0.6, s=50)
        
        # Perfect repair line
        max_violations = max(reflective_df['total_violations_found'].max(), 
                           reflective_df['total_violations_fixed'].max())
        plt.plot([0, max_violations], [0, max_violations], 'r--', alpha=0.7, label='Perfect Repair')
        
        plt.title('Violations Found vs Fixed')
        plt.xlabel('Violations Found')
        plt.ylabel('Violations Fixed')
        plt.legend()
        plt.grid(True, alpha=0.3)
    
    # Plot 3: Reflection Cycles Distribution
    if 'reflection_cycles' in reflective_df.columns:
        plt.subplot(2, 2, 3)
        plt.hist(reflective_df['reflection_cycles'], bins=10, alpha=0.7, edgecolor='black')
        plt.title('Distribution of Reflection Cycles')
        plt.xlabel('Number of Reflection Cycles')
        plt.ylabel('Frequency')
        plt.grid(True, alpha=0.3)
    
    # Plot 4: Average Violations per Reflection
    if 'avg_violations_per_reflection' in reflective_df.columns:
        plt.subplot(2, 2, 4)
        
        # Box plot by trial groups if available
        if 'trial' in reflective_df.columns:
            trial_bins = pd.cut(reflective_df['trial'], bins=5, labels=['Early', 'Mid-Early', 'Mid', 'Mid-Late', 'Late'])
            reflective_df['trial_group'] = trial_bins
            
            plt.boxplot([reflective_df[reflective_df['trial_group'] == group]['avg_violations_per_reflection'].dropna() 
                        for group in ['Early', 'Mid-Early', 'Mid', 'Mid-Late', 'Late']],
                       labels=['Early', 'Mid-Early', 'Mid', 'Mid-Late', 'Late'])
        else:
            plt.hist(reflective_df['avg_violations_per_reflection'].dropna(), bins=10, alpha=0.7, edgecolor='black')
        
        plt.title('Average Violations per Reflection')
        plt.xlabel('Trial Period' if 'trial' in reflective_df.columns else 'Violations per Reflection')
        plt.ylabel('Frequency' if 'trial' not in reflective_df.columns else 'Average Violations')
        plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/reflective_repair_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Reflective repair analysis saved to: {output_dir}/reflective_repair_analysis.png")

def plot_reflection_comparison(csv_file: str, output_dir: str = "results"):
    """
    Compare reflection capabilities across different backends.
    
    Args:
        csv_file: Path to CSV file with experiment results
        output_dir: Directory to save plots
    """
    df = pd.read_csv(csv_file)
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    plt.figure(figsize=(15, 10))
    
    # Plot 1: Validity Rate Comparison
    plt.subplot(2, 3, 1)
    validity_by_backend = df.groupby('backend')['valid_plan_pct'].agg(['mean', 'std']).reset_index()
    plt.bar(validity_by_backend['backend'], validity_by_backend['mean'], 
           yerr=validity_by_backend['std'], capsize=5, alpha=0.7)
    plt.title('Validity Rate by Backend')
    plt.ylabel('Validity Rate (%)')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Error Types by Backend
    plt.subplot(2, 3, 2)
    error_cols = ['e_prereq', 'e_credit', 'e_time', 'e_degree', 'e_dup']
    available_errors = [col for col in error_cols if col in df.columns]
    
    if available_errors:
        error_by_backend = df.groupby('backend')[available_errors].mean()
        error_by_backend.plot(kind='bar', ax=plt.gca())
        plt.title('Average Errors by Backend')
        plt.ylabel('Average Error Count')
        plt.xticks(rotation=45)
        plt.legend(title='Error Type')
        plt.grid(True, alpha=0.3)
    
    # Plot 3: Reflection Statistics (Reflective vs Others)
    if 'reflective' in df['backend'].values:
        plt.subplot(2, 3, 3)
        
        # Compare reflective with other backends
        reflective_stats = df[df['backend'] == 'reflective']
        other_backends = df[df['backend'] != 'reflective']
        
        metrics = ['total_violations_found', 'total_violations_fixed']
        available_metrics = [m for m in metrics if m in df.columns]
        
        if available_metrics:
            reflective_means = reflective_stats[available_metrics].mean()
            other_means = other_backends[available_metrics].mean()
            
            x = np.arange(len(available_metrics))
            width = 0.35
            
            plt.bar(x - width/2, reflective_means, width, label='Reflective', alpha=0.7)
            plt.bar(x + width/2, other_means, width, label='Other Backends', alpha=0.7)
            
            plt.title('Reflection Capabilities')
            plt.ylabel('Average Count')
            plt.xticks(x, available_metrics, rotation=45)
            plt.legend()
            plt.grid(True, alpha=0.3)
    
    # Plot 4: Repair Success Rate
    plt.subplot(2, 3, 4)
    if 'reflection_repair_success_rate' in df.columns:
        repair_by_backend = df.groupby('backend')['reflection_repair_success_rate'].agg(['mean', 'std']).reset_index()
        plt.bar(repair_by_backend['backend'], repair_by_backend['mean'], 
               yerr=repair_by_backend['std'], capsize=5, alpha=0.7)
        plt.title('Repair Success Rate by Backend')
        plt.ylabel('Repair Success Rate')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
    
    # Plot 5: Reflection Cycles
    plt.subplot(2, 3, 5)
    if 'reflection_cycles' in df.columns:
        cycles_by_backend = df.groupby('backend')['reflection_cycles'].agg(['mean', 'std']).reset_index()
        plt.bar(cycles_by_backend['backend'], cycles_by_backend['mean'], 
               yerr=cycles_by_backend['std'], capsize=5, alpha=0.7)
        plt.title('Average Reflection Cycles by Backend')
        plt.ylabel('Reflection Cycles')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
    
    # Plot 6: Violations per Reflection
    plt.subplot(2, 3, 6)
    if 'avg_violations_per_reflection' in df.columns:
        violations_by_backend = df.groupby('backend')['avg_violations_per_reflection'].agg(['mean', 'std']).reset_index()
        plt.bar(violations_by_backend['backend'], violations_by_backend['mean'], 
               yerr=violations_by_backend['std'], capsize=5, alpha=0.7)
        plt.title('Average Violations per Reflection')
        plt.ylabel('Violations per Reflection')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/reflection_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Reflection comparison saved to: {output_dir}/reflection_comparison.png")

def generate_reflection_report(csv_file: str, output_dir: str = "results"):
    """
    Generate comprehensive reflection analysis report.
    
    Args:
        csv_file: Path to CSV file with experiment results
        output_dir: Directory to save report
    """
    df = pd.read_csv(csv_file)
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    report_lines = []
    report_lines.append("# Reflective Memory Analysis Report")
    report_lines.append("=" * 50)
    report_lines.append("")
    
    # Overall statistics
    total_experiments = len(df)
    reflective_experiments = len(df[df['backend'] == 'reflective'])
    
    report_lines.append(f"Total Experiments: {total_experiments}")
    report_lines.append(f"Reflective Memory Experiments: {reflective_experiments}")
    report_lines.append("")
    
    if reflective_experiments > 0:
        reflective_df = df[df['backend'] == 'reflective']
        
        # Reflection statistics
        report_lines.append("## Reflective Memory Statistics")
        report_lines.append("-" * 30)
        
        if 'total_reflections' in reflective_df.columns:
            avg_reflections = reflective_df['total_reflections'].mean()
            report_lines.append(f"Average Reflections per Experiment: {avg_reflections:.2f}")
        
        if 'total_violations_found' in reflective_df.columns:
            avg_violations_found = reflective_df['total_violations_found'].mean()
            report_lines.append(f"Average Violations Found: {avg_violations_found:.2f}")
        
        if 'total_violations_fixed' in reflective_df.columns:
            avg_violations_fixed = reflective_df['total_violations_fixed'].mean()
            report_lines.append(f"Average Violations Fixed: {avg_violations_fixed:.2f}")
        
        if 'reflection_repair_success_rate' in reflective_df.columns:
            avg_success_rate = reflective_df['reflection_repair_success_rate'].mean()
            report_lines.append(f"Average Repair Success Rate: {avg_success_rate:.3f}")
        
        if 'reflection_cycles' in reflective_df.columns:
            avg_cycles = reflective_df['reflection_cycles'].mean()
            report_lines.append(f"Average Reflection Cycles: {avg_cycles:.2f}")
        
        report_lines.append("")
        
        # Backend comparison
        report_lines.append("## Backend Comparison")
        report_lines.append("-" * 20)
        
        validity_comparison = df.groupby('backend')['valid_plan_pct'].agg(['mean', 'std']).round(2)
        for backend, stats in validity_comparison.iterrows():
            report_lines.append(f"{backend:12}: {stats['mean']:6.2f} ± {stats['std']:4.2f}%")
        
        report_lines.append("")
    
    # Save report
    report_path = f"{output_dir}/reflection_analysis_report.txt"
    with open(report_path, 'w') as f:
        f.write('\n'.join(report_lines))
    
    print(f"✅ Reflection analysis report saved to: {report_path}")
    
    # Print summary to console
    print("\n".join(report_lines))

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m src.core.visualize_reflection <csv_file>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    if not Path(csv_file).exists():
        print(f"❌ File not found: {csv_file}")
        sys.exit(1)
    
    print(f"📊 Analyzing reflective memory results from: {csv_file}")
    
    # Generate all visualizations and reports
    plot_repair_success_over_time(csv_file)
    plot_reflection_comparison(csv_file)
    generate_reflection_report(csv_file)
    
    print("✅ All reflective memory analysis complete!")
