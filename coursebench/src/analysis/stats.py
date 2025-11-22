"""
Statistical analysis tools for CourseBench experiments.
Implements bootstrap confidence intervals, permutation tests, and Cliff's delta for effect sizes.
"""
import numpy as np
import pandas as pd
from typing import List, Tuple, Dict, Any
from scipy import stats
from scipy.stats import mannwhitneyu
import warnings

def bootstrap_ci(data: np.ndarray, confidence: float = 0.95, n_bootstrap: int = 2000, 
                random_state: int = 42) -> Tuple[float, float]:
    """
    Calculate bootstrap confidence interval for a statistic.
    
    Args:
        data: Array of observations
        confidence: Confidence level (default 0.95 for 95% CI)
        n_bootstrap: Number of bootstrap samples
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (lower_bound, upper_bound)
    """
    if len(data) == 0:
        return (np.nan, np.nan)
    
    np.random.seed(random_state)
    n = len(data)
    bootstrap_means = []
    
    for _ in range(n_bootstrap):
        # Sample with replacement
        bootstrap_sample = np.random.choice(data, size=n, replace=True)
        bootstrap_means.append(np.mean(bootstrap_sample))
    
    # Calculate confidence interval
    alpha = 1 - confidence
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    
    ci_lower = np.percentile(bootstrap_means, lower_percentile)
    ci_upper = np.percentile(bootstrap_means, upper_percentile)
    
    return ci_lower, ci_upper

def bootstrap_ci_for_proportion(data: np.ndarray, confidence: float = 0.95, 
                               n_bootstrap: int = 2000, random_state: int = 42) -> Tuple[float, float]:
    """
    Calculate bootstrap confidence interval for a proportion (e.g., validity rate).
    
    Args:
        data: Binary array (0/1) or array of proportions
        confidence: Confidence level
        n_bootstrap: Number of bootstrap samples
        random_state: Random seed
        
    Returns:
        Tuple of (lower_bound, upper_bound)
    """
    if len(data) == 0:
        return (np.nan, np.nan)
    
    # Handle different data types
    if np.all(np.isin(data, [0, 1])):
        # Binary data
        binary_data = data.astype(int)
    elif np.all(data >= 0) and np.all(data <= 1):
        # Proportion data (0-1)
        binary_data = (data > 0.5).astype(int)
    else:
        # Percentage data (0-100)
        binary_data = (data > 50).astype(int)
    
    np.random.seed(random_state)
    n = len(binary_data)
    bootstrap_proportions = []
    
    for _ in range(n_bootstrap):
        bootstrap_sample = np.random.choice(binary_data, size=n, replace=True)
        bootstrap_proportions.append(np.mean(bootstrap_sample))
    
    alpha = 1 - confidence
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    
    ci_lower = np.percentile(bootstrap_proportions, lower_percentile)
    ci_upper = np.percentile(bootstrap_proportions, upper_percentile)
    
    return ci_lower, ci_upper

def permutation_test(group1: np.ndarray, group2: np.ndarray, n_permutations: int = 10000,
                    random_state: int = 42, alternative: str = 'two-sided') -> Tuple[float, float]:
    """
    Perform permutation test for difference between two groups.
    
    Args:
        group1: First group data
        group2: Second group data
        n_permutations: Number of permutations
        random_state: Random seed
        alternative: 'two-sided', 'greater', or 'less'
        
    Returns:
        Tuple of (test_statistic, p_value)
    """
    if len(group1) == 0 or len(group2) == 0:
        return (np.nan, np.nan)
    
    np.random.seed(random_state)
    
    # Calculate observed difference
    observed_diff = np.mean(group1) - np.mean(group2)
    
    # Combine groups
    combined = np.concatenate([group1, group2])
    n1 = len(group1)
    n_total = len(combined)
    
    # Generate permutations
    permuted_diffs = []
    
    for _ in range(n_permutations):
        # Randomly shuffle combined data
        shuffled = np.random.permutation(combined)
        perm_group1 = shuffled[:n1]
        perm_group2 = shuffled[n1:]
        
        perm_diff = np.mean(perm_group1) - np.mean(perm_group2)
        permuted_diffs.append(perm_diff)
    
    permuted_diffs = np.array(permuted_diffs)
    
    # Calculate p-value based on alternative hypothesis
    if alternative == 'two-sided':
        p_value = np.mean(np.abs(permuted_diffs) >= np.abs(observed_diff))
    elif alternative == 'greater':
        p_value = np.mean(permuted_diffs >= observed_diff)
    elif alternative == 'less':
        p_value = np.mean(permuted_diffs <= observed_diff)
    else:
        raise ValueError("alternative must be 'two-sided', 'greater', or 'less'")
    
    return observed_diff, p_value

def cliffs_delta(group1: np.ndarray, group2: np.ndarray) -> Tuple[float, str]:
    """
    Calculate Cliff's delta effect size.
    
    Args:
        group1: First group data
        group2: Second group data
        
    Returns:
        Tuple of (delta, interpretation)
    """
    if len(group1) == 0 or len(group2) == 0:
        return (np.nan, "insufficient data")
    
    n1, n2 = len(group1), len(group2)
    
    # Count pairs where group1 > group2
    count_greater = 0
    count_less = 0
    
    for x in group1:
        for y in group2:
            if x > y:
                count_greater += 1
            elif x < y:
                count_less += 1
    
    # Calculate Cliff's delta
    delta = (count_greater - count_less) / (n1 * n2)
    
    # Interpret effect size
    abs_delta = abs(delta)
    if abs_delta < 0.11:
        interpretation = "negligible"
    elif abs_delta < 0.28:
        interpretation = "small"
    elif abs_delta < 0.43:
        interpretation = "medium"
    else:
        interpretation = "large"
    
    return delta, interpretation

def mann_whitney_u_test(group1: np.ndarray, group2: np.ndarray, 
                       alternative: str = 'two-sided') -> Tuple[float, float]:
    """
    Perform Mann-Whitney U test (non-parametric alternative to t-test).
    
    Args:
        group1: First group data
        group2: Second group data
        alternative: 'two-sided', 'greater', or 'less'
        
    Returns:
        Tuple of (statistic, p_value)
    """
    if len(group1) == 0 or len(group2) == 0:
        return (np.nan, np.nan)
    
    try:
        statistic, p_value = mannwhitneyu(group1, group2, alternative=alternative)
        return statistic, p_value
    except ValueError as e:
        warnings.warn(f"Mann-Whitney U test failed: {e}")
        return (np.nan, np.nan)

def effect_size_analysis(group1: np.ndarray, group2: np.ndarray, 
                        group1_name: str = "Group 1", group2_name: str = "Group 2") -> Dict[str, Any]:
    """
    Comprehensive effect size analysis between two groups.
    
    Args:
        group1: First group data
        group2: Second group data
        group1_name: Name for first group
        group2_name: Name for second group
        
    Returns:
        Dictionary with effect size statistics
    """
    results = {
        'group1_name': group1_name,
        'group2_name': group2_name,
        'group1_n': len(group1),
        'group2_n': len(group2),
        'group1_mean': np.mean(group1) if len(group1) > 0 else np.nan,
        'group2_mean': np.mean(group2) if len(group2) > 0 else np.nan,
        'group1_std': np.std(group1, ddof=1) if len(group1) > 0 else np.nan,
        'group2_std': np.std(group2, ddof=1) if len(group2) > 0 else np.nan,
    }
    
    # Cliff's delta
    delta, delta_interpretation = cliffs_delta(group1, group2)
    results.update({
        'cliffs_delta': delta,
        'cliffs_delta_interpretation': delta_interpretation
    })
    
    # Cohen's d (if both groups have variance)
    if len(group1) > 1 and len(group2) > 1:
        pooled_std = np.sqrt(((len(group1) - 1) * np.var(group1, ddof=1) + 
                              (len(group2) - 1) * np.var(group2, ddof=1)) / 
                             (len(group1) + len(group2) - 2))
        if pooled_std > 0:
            cohens_d = (np.mean(group1) - np.mean(group2)) / pooled_std
            results['cohens_d'] = cohens_d
        else:
            results['cohens_d'] = np.nan
    else:
        results['cohens_d'] = np.nan
    
    # Mann-Whitney U test
    mw_stat, mw_p = mann_whitney_u_test(group1, group2)
    results.update({
        'mann_whitney_statistic': mw_stat,
        'mann_whitney_p_value': mw_p
    })
    
    # Permutation test
    perm_stat, perm_p = permutation_test(group1, group2)
    results.update({
        'permutation_test_statistic': perm_stat,
        'permutation_test_p_value': perm_p
    })
    
    return results

def backend_comparison_analysis(df: pd.DataFrame, metric: str = 'valid_plan_pct', 
                               confidence: float = 0.95) -> pd.DataFrame:
    """
    Comprehensive statistical analysis comparing backends on a metric.
    
    Args:
        df: DataFrame with experiment results
        metric: Column name for the metric to analyze
        confidence: Confidence level for CIs
        
    Returns:
        DataFrame with statistical analysis results
    """
    backends = df['backend'].unique()
    results = []
    
    for backend in backends:
        backend_data = df[df['backend'] == backend][metric].values
        
        if len(backend_data) == 0:
            continue
        
        # Basic statistics
        mean_val = np.mean(backend_data)
        std_val = np.std(backend_data, ddof=1)
        
        # Bootstrap CI
        ci_lower, ci_upper = bootstrap_ci_for_proportion(backend_data, confidence=confidence)
        
        results.append({
            'backend': backend,
            'n': len(backend_data),
            'mean': mean_val,
            'std': std_val,
            'ci_lower': ci_lower,
            'ci_upper': ci_upper,
            'ci_width': ci_upper - ci_lower
        })
    
    return pd.DataFrame(results)

def pairwise_comparisons(df: pd.DataFrame, metric: str = 'valid_plan_pct') -> pd.DataFrame:
    """
    Perform pairwise statistical comparisons between all backends.
    
    Args:
        df: DataFrame with experiment results
        metric: Column name for the metric to analyze
        
    Returns:
        DataFrame with pairwise comparison results
    """
    backends = df['backend'].unique()
    comparisons = []
    
    for i, backend1 in enumerate(backends):
        for j, backend2 in enumerate(backends):
            if i >= j:  # Avoid duplicate comparisons
                continue
            
            group1 = df[df['backend'] == backend1][metric].values
            group2 = df[df['backend'] == backend2][metric].values
            
            if len(group1) == 0 or len(group2) == 0:
                continue
            
            # Effect size analysis
            effect_results = effect_size_analysis(group1, group2, backend1, backend2)
            
            comparisons.append({
                'backend1': backend1,
                'backend2': backend2,
                'comparison': f"{backend1} vs {backend2}",
                'mean_diff': effect_results['group1_mean'] - effect_results['group2_mean'],
                'cliffs_delta': effect_results['cliffs_delta'],
                'cliffs_interpretation': effect_results['cliffs_delta_interpretation'],
                'cohens_d': effect_results['cohens_d'],
                'mann_whitney_p': effect_results['mann_whitney_p_value'],
                'permutation_p': effect_results['permutation_test_p_value'],
                'significant_mw': effect_results['mann_whitney_p_value'] < 0.05,
                'significant_perm': effect_results['permutation_test_p_value'] < 0.05
            })
    
    return pd.DataFrame(comparisons)

def robustness_analysis(df: pd.DataFrame, noise_levels: List[float] = None) -> Dict[str, pd.DataFrame]:
    """
    Analyze robustness across different noise levels.
    
    Args:
        df: DataFrame with experiment results
        noise_levels: List of noise levels to analyze (if None, uses all available)
        
    Returns:
        Dictionary with robustness analysis results
    """
    if noise_levels is None:
        noise_levels = sorted(df['noise_prereq'].unique()) if 'noise_prereq' in df.columns else [0.0]
    
    robustness_results = {}
    
    for noise_level in noise_levels:
        if 'noise_prereq' in df.columns:
            noise_data = df[df['noise_prereq'] == noise_level]
        else:
            noise_data = df  # No noise column, use all data
        
        if len(noise_data) == 0:
            continue
        
        # Analyze by backend
        backend_analysis = backend_comparison_analysis(noise_data, 'valid_plan_pct')
        robustness_results[f'noise_{noise_level}'] = backend_analysis
    
    return robustness_results

def generate_table1(df: pd.DataFrame, metric: str = 'valid_plan_pct', 
                    confidence: float = 0.95) -> str:
    """
    Generate Table 1 with Mean ± 95% CI for publication.
    
    Args:
        df: DataFrame with experiment results
        metric: Column name for the metric
        confidence: Confidence level
        
    Returns:
        Formatted table string
    """
    analysis = backend_comparison_analysis(df, metric, confidence)
    
    # Sort by mean performance (descending)
    analysis = analysis.sort_values('mean', ascending=False)
    
    table_lines = []
    table_lines.append("Table 1: Backend Performance Comparison")
    table_lines.append("=" * 50)
    table_lines.append(f"{'Backend':<12} {'N':<4} {'Mean ± 95% CI':<20} {'CI Width':<10}")
    table_lines.append("-" * 50)
    
    for _, row in analysis.iterrows():
        mean_ci = f"{row['mean']:.3f} ± {row['ci_width']/2:.3f}"
        table_lines.append(f"{row['backend']:<12} {row['n']:<4} {mean_ci:<20} {row['ci_width']:.3f}")
    
    table_lines.append("")
    table_lines.append(f"Confidence Level: {confidence*100:.0f}%")
    table_lines.append(f"Metric: {metric}")
    
    return "\n".join(table_lines)

def statistical_summary(df: pd.DataFrame, metric: str = 'valid_plan_pct') -> str:
    """
    Generate comprehensive statistical summary.
    
    Args:
        df: DataFrame with experiment results
        metric: Column name for the metric
        
    Returns:
        Formatted summary string
    """
    summary_lines = []
    summary_lines.append("Statistical Analysis Summary")
    summary_lines.append("=" * 40)
    summary_lines.append("")
    
    # Backend comparison
    backend_analysis = backend_comparison_analysis(df, metric)
    summary_lines.append("Backend Performance (Mean ± 95% CI):")
    for _, row in backend_analysis.sort_values('mean', ascending=False).iterrows():
        ci_str = f"[{row['ci_lower']:.3f}, {row['ci_upper']:.3f}]"
        summary_lines.append(f"  {row['backend']:<12}: {row['mean']:.3f} {ci_str}")
    
    summary_lines.append("")
    
    # Pairwise comparisons
    pairwise = pairwise_comparisons(df, metric)
    if len(pairwise) > 0:
        summary_lines.append("Pairwise Comparisons (Cliff's Delta):")
        for _, row in pairwise.iterrows():
            significance = "***" if row['significant_mw'] and row['significant_perm'] else ""
            summary_lines.append(f"  {row['comparison']:<20}: δ={row['cliffs_delta']:.3f} ({row['cliffs_interpretation']}) {significance}")
    
    summary_lines.append("")
    summary_lines.append("Significance levels: *** p < 0.001")
    
    return "\n".join(summary_lines)
