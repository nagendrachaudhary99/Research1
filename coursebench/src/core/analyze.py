import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import sys
import os

# Add analysis module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'analysis'))
from stats import (
    bootstrap_ci_for_proportion, backend_comparison_analysis, 
    pairwise_comparisons, generate_table1, statistical_summary,
    robustness_analysis
)

def bootstrap_ci(arr, iters=2000, alpha=0.05, seed=0):
    rng = np.random.default_rng(seed)
    boots = []
    n = len(arr)
    for _ in range(iters):
        sample = rng.choice(arr, size=n, replace=True)
        boots.append(np.mean(sample))
    lo = np.percentile(boots, 100*alpha/2)
    hi = np.percentile(boots, 100*(1-alpha/2))
    return lo, hi

def plot_robustness_curves(df, output_dir="results"):
    """
    Plot robustness curves showing performance across different noise levels.
    """
    if 'noise_prereq' not in df.columns:
        print("⚠️ No noise data found, skipping robustness curves")
        return
    
    noise_levels = sorted(df['noise_prereq'].unique())
    backends = df['backend'].unique()
    
    plt.figure(figsize=(12, 8))
    
    # Plot 1: Validity rate vs noise
    plt.subplot(2, 2, 1)
    for backend in backends:
        backend_data = df[df['backend'] == backend]
        validity_by_noise = []
        ci_lower = []
        ci_upper = []
        
        for noise in noise_levels:
            noise_data = backend_data[backend_data['noise_prereq'] == noise]['valid_plan_pct'].values
            if len(noise_data) > 0:
                mean_val = np.mean(noise_data)
                ci_l, ci_u = bootstrap_ci_for_proportion(noise_data)
                validity_by_noise.append(mean_val)
                ci_lower.append(ci_l)
                ci_upper.append(ci_u)
            else:
                validity_by_noise.append(np.nan)
                ci_lower.append(np.nan)
                ci_upper.append(np.nan)
        
        plt.plot(noise_levels, validity_by_noise, marker='o', label=backend, linewidth=2)
        # Add confidence intervals
        ci_lower = np.array(ci_lower)
        ci_upper = np.array(ci_upper)
        valid_mask = ~np.isnan(ci_lower) & ~np.isnan(ci_upper)
        if np.any(valid_mask):
            plt.fill_between(np.array(noise_levels)[valid_mask], 
                            ci_lower[valid_mask], ci_upper[valid_mask], 
                            alpha=0.2)
    
    plt.xlabel('Prerequisite Noise Level')
    plt.ylabel('Validity Rate (%)')
    plt.title('Robustness: Validity vs Noise')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Error counts vs noise
    plt.subplot(2, 2, 2)
    error_cols = ['e_prereq', 'e_credit', 'e_time', 'e_degree']
    available_errors = [col for col in error_cols if col in df.columns]
    
    if available_errors:
        for backend in backends:
            backend_data = df[df['backend'] == backend]
            total_errors_by_noise = []
            
            for noise in noise_levels:
                noise_data = backend_data[backend_data['noise_prereq'] == noise]
                if len(noise_data) > 0:
                    total_errors = noise_data[available_errors].sum(axis=1).mean()
                    total_errors_by_noise.append(total_errors)
                else:
                    total_errors_by_noise.append(np.nan)
            
            plt.plot(noise_levels, total_errors_by_noise, marker='s', label=backend, linewidth=2)
        
        plt.xlabel('Prerequisite Noise Level')
        plt.ylabel('Total Errors')
        plt.title('Robustness: Errors vs Noise')
        plt.legend()
        plt.grid(True, alpha=0.3)
    
    # Plot 3: Performance ranking across noise levels
    plt.subplot(2, 2, 3)
    ranking_data = []
    
    for noise in noise_levels:
        noise_df = df[df['noise_prereq'] == noise]
        if len(noise_df) == 0:
            continue
        
        # Calculate mean validity for each backend
        backend_means = noise_df.groupby('backend')['valid_plan_pct'].mean()
        # Rank backends (higher is better)
        rankings = backend_means.rank(ascending=False)
        ranking_data.append(rankings)
    
    if ranking_data:
        ranking_df = pd.DataFrame(ranking_data, index=noise_levels[:len(ranking_data)])
        for backend in ranking_df.columns:
            plt.plot(ranking_df.index, ranking_df[backend], marker='o', label=backend, linewidth=2)
        
        plt.xlabel('Prerequisite Noise Level')
        plt.ylabel('Performance Ranking')
        plt.title('Performance Ranking vs Noise')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.gca().invert_yaxis()  # Higher ranking = lower number
    
    # Plot 4: Effect size heatmap
    plt.subplot(2, 2, 4)
    if len(backends) > 1:
        # Calculate effect sizes between backends
        effect_matrix = np.zeros((len(backends), len(backends)))
        backend_list = list(backends)
        
        for i, backend1 in enumerate(backend_list):
            for j, backend2 in enumerate(backend_list):
                if i != j:
                    group1 = df[df['backend'] == backend1]['valid_plan_pct'].values
                    group2 = df[df['backend'] == backend2]['valid_plan_pct'].values
                    if len(group1) > 0 and len(group2) > 0:
                        # Calculate mean difference as effect size
                        effect_size = np.mean(group1) - np.mean(group2)
                        effect_matrix[i, j] = effect_size
        
        im = plt.imshow(effect_matrix, cmap='RdBu_r', aspect='auto')
        plt.colorbar(im, label='Effect Size (Mean Difference)')
        plt.xticks(range(len(backend_list)), backend_list, rotation=45)
        plt.yticks(range(len(backend_list)), backend_list)
        plt.title('Effect Size Matrix')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/robustness_curves.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Robustness curves saved to: {output_dir}/robustness_curves.png")

def comprehensive_analysis(df, output_dir="results"):
    """
    Perform comprehensive statistical analysis.
    """
    print("📊 Performing Comprehensive Statistical Analysis")
    print("=" * 60)
    
    # 1. Generate Table 1
    print("\n📋 Generating Table 1...")
    table1 = generate_table1(df, 'valid_plan_pct')
    print(table1)
    
    # Save table to file
    with open(f'{output_dir}/table1.txt', 'w') as f:
        f.write(table1)
    print(f"✅ Table 1 saved to: {output_dir}/table1.txt")
    
    # 2. Statistical summary
    print("\n📈 Generating Statistical Summary...")
    summary = statistical_summary(df, 'valid_plan_pct')
    print(summary)
    
    # Save summary to file
    with open(f'{output_dir}/statistical_summary.txt', 'w') as f:
        f.write(summary)
    print(f"✅ Statistical summary saved to: {output_dir}/statistical_summary.txt")
    
    # 3. Backend comparison analysis
    print("\n🔍 Backend Comparison Analysis...")
    backend_analysis = backend_comparison_analysis(df, 'valid_plan_pct')
    print(backend_analysis.to_string(index=False))
    
    # Save backend analysis
    backend_analysis.to_csv(f'{output_dir}/backend_analysis.csv', index=False)
    print(f"✅ Backend analysis saved to: {output_dir}/backend_analysis.csv")
    
    # 4. Pairwise comparisons
    print("\n⚖️ Pairwise Comparisons...")
    pairwise = pairwise_comparisons(df, 'valid_plan_pct')
    if len(pairwise) > 0:
        print(pairwise[['comparison', 'cliffs_delta', 'cliffs_interpretation', 'significant_mw']].to_string(index=False))
        pairwise.to_csv(f'{output_dir}/pairwise_comparisons.csv', index=False)
        print(f"✅ Pairwise comparisons saved to: {output_dir}/pairwise_comparisons.csv")
    
    # 5. Robustness analysis
    print("\n🛡️ Robustness Analysis...")
    plot_robustness_curves(df, output_dir)
    
    return {
        'table1': table1,
        'summary': summary,
        'backend_analysis': backend_analysis,
        'pairwise': pairwise
    }

def main():
    # Try to read different possible result files
    result_files = [
        "results/metrics.csv",
        "results/baseline.csv", 
        "results/enhanced_noise0.3.csv",
        "results/enhanced_noise0.4.csv"
    ]
    
    df = None
    for file in result_files:
        if Path(file).exists():
            print(f"📁 Reading results from: {file}")
            df = pd.read_csv(file)
            break
    
    if df is None:
        print("❌ No result files found. Please run experiments first.")
        return
    
    Path("results").mkdir(exist_ok=True)
    
    # Check if we have the required columns
    if 'valid_plan_pct' not in df.columns and 'valid' in df.columns:
        # Convert valid column to percentage
        df['valid_plan_pct'] = df['valid'] * 100
    
    # Original analysis (backward compatibility)
    print("📊 Running Original Analysis...")
    
    # 1) validity rate
    if 'valid' in df.columns:
        rates = df.groupby("backend")["valid"].mean()
        # Handle missing backends gracefully
        expected_backends = ["none","vector","structured","reflective"]
        available_backends = [b for b in expected_backends if b in rates.index]
        rates = rates.reindex(available_backends)
        
        cis = df.groupby("backend")["valid"].apply(lambda s: bootstrap_ci(s.values))
        cis = cis.reindex(available_backends)
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(rates.index, rates.values, alpha=0.7)
        
        # Add confidence intervals
        for i, b in enumerate(rates.index):
            if b in cis.index and not pd.isna(cis[b]):
                lo, hi = cis[b]
                plt.plot([i, i], [lo, hi], 'k-', linewidth=2)
                plt.plot([i-0.1, i+0.1], [lo, lo], 'k-', linewidth=2)
                plt.plot([i-0.1, i+0.1], [hi, hi], 'k-', linewidth=2)
        
        plt.title("Validity Rate (Mean with Bootstrap 95% CI)")
        plt.ylabel("Validity Rate")
        plt.xlabel("Memory Backend")
        plt.grid(True, alpha=0.3)
        plt.savefig("results/validity.png", dpi=300, bbox_inches="tight")
        plt.close()
        print("✅ Validity plot saved")

    # 2) avg credits
    if 'total_credits' in df.columns:
        credits = df.groupby("backend")["total_credits"].mean()
        credits = credits.reindex(available_backends)
        
        plt.figure(figsize=(10, 6))
        plt.bar(credits.index, credits.values, alpha=0.7)
        plt.title("Average Credits Scheduled")
        plt.ylabel("Credits")
        plt.xlabel("Memory Backend")
        plt.grid(True, alpha=0.3)
        plt.savefig("results/credits.png", dpi=300, bbox_inches="tight")
        plt.close()
        print("✅ Credits plot saved")

    # 3) error breakdown
    error_cols = ["e_prereq","e_credit","e_dup","e_time","e_degree"]
    available_error_cols = [col for col in error_cols if col in df.columns]
    
    if available_error_cols:
        errs = df.groupby("backend")[available_error_cols].mean()
        errs = errs.reindex(available_backends)
        
        plt.figure(figsize=(12, 6))
        errs.plot(kind="bar", ax=plt.gca())
        plt.title("Average Error Counts by Backend")
        plt.ylabel("Error Count")
        plt.xlabel("Memory Backend")
        plt.legend(title="Error Type")
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("results/errors.png", dpi=300, bbox_inches="tight")
        plt.close()
        print("✅ Errors plot saved")
    
    # Comprehensive analysis
    print("\n📊 Running Comprehensive Statistical Analysis...")
    try:
        analysis_results = comprehensive_analysis(df)
        print("\n✅ Comprehensive analysis complete!")
        
        # Print key findings
        print("\n🔍 Key Findings:")
        backend_analysis = analysis_results['backend_analysis']
        best_backend = backend_analysis.loc[backend_analysis['mean'].idxmax(), 'backend']
        best_mean = backend_analysis.loc[backend_analysis['mean'].idxmax(), 'mean']
        print(f"   Best performing backend: {best_backend} ({best_mean:.3f})")
        
        if len(analysis_results['pairwise']) > 0:
            significant_comparisons = analysis_results['pairwise'][
                analysis_results['pairwise']['significant_mw']
            ]
            if len(significant_comparisons) > 0:
                print(f"   Significant differences found: {len(significant_comparisons)}")
                for _, row in significant_comparisons.iterrows():
                    print(f"     - {row['comparison']}: δ={row['cliffs_delta']:.3f} ({row['cliffs_interpretation']})")
        
    except Exception as e:
        print(f"⚠️ Comprehensive analysis failed: {e}")
        print("   Continuing with basic analysis...")
    
    print("\n🎉 Analysis complete! Check the results/ directory for outputs.")

if __name__ == "__main__":
    main()
