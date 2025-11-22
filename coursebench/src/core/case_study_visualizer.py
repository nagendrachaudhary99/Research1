"""
Case study visualization tools for CourseBench.
Generates HTML tables showing vector failures vs structured/reflective fixes.
"""
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

class CaseStudyVisualizer:
    """
    Generates HTML visualizations for case studies comparing
    vector memory failures with structured/reflective memory fixes.
    """
    
    def __init__(self, case_studies_dir: str = "results/case_studies"):
        self.case_studies_dir = Path(case_studies_dir)
        self.case_studies_dir.mkdir(parents=True, exist_ok=True)
        
    def load_case_studies(self) -> Dict[str, Any]:
        """Load case studies from JSON file."""
        case_studies_file = self.case_studies_dir / "case_studies.json"
        
        if not case_studies_file.exists():
            return {"error": "No case studies found"}
            
        with open(case_studies_file, 'r') as f:
            return json.load(f)
            
    def generate_comparison_html(self) -> str:
        """Generate HTML table comparing vector failures with structured/reflective fixes."""
        case_studies = self.load_case_studies()
        
        if "error" in case_studies:
            return f"<p>Error: {case_studies['error']}</p>"
            
        # Find vector failures and corresponding structured/reflective successes
        vector_failures = [p for p in case_studies['failed_plans'] if p['backend'] == 'vector']
        structured_successes = [p for p in case_studies['successful_plans'] if p['backend'] == 'structured']
        reflective_successes = [p for p in case_studies['successful_plans'] if p['backend'] == 'reflective']
        
        html_content = self._generate_html_header()
        html_content += self._generate_summary_section(case_studies)
        html_content += self._generate_comparison_table(vector_failures, structured_successes, reflective_successes)
        html_content += self._generate_analysis_section(vector_failures)
        html_content += self._generate_html_footer()
        
        return html_content
        
    def _generate_html_header(self) -> str:
        """Generate HTML header with CSS styling."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CourseBench Case Studies: Vector Failures vs Structured/Reflective Fixes</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        h1, h2, h3 {
            color: #333;
            border-bottom: 2px solid #007acc;
            padding-bottom: 10px;
        }
        .summary-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .stat-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #007acc;
        }
        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #007acc;
        }
        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        .comparison-table th {
            background: #007acc;
            color: white;
            padding: 15px;
            text-align: left;
            font-weight: bold;
        }
        .comparison-table td {
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
        }
        .comparison-table tr:nth-child(even) {
            background: #f8f9fa;
        }
        .failure-cell {
            background: #ffebee;
            border-left: 4px solid #f44336;
        }
        .success-cell {
            background: #e8f5e8;
            border-left: 4px solid #4caf50;
        }
        .error-list {
            list-style: none;
            padding: 0;
        }
        .error-list li {
            background: #ffebee;
            margin: 5px 0;
            padding: 8px 12px;
            border-radius: 4px;
            border-left: 3px solid #f44336;
        }
        .fix-list {
            list-style: none;
            padding: 0;
        }
        .fix-list li {
            background: #e8f5e8;
            margin: 5px 0;
            padding: 8px 12px;
            border-radius: 4px;
            border-left: 3px solid #4caf50;
        }
        .backend-badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        .backend-vector { background: #e3f2fd; color: #1976d2; }
        .backend-structured { background: #f3e5f5; color: #7b1fa2; }
        .backend-reflective { background: #e8f5e8; color: #388e3c; }
        .insights-section {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .insight-item {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 6px;
            border-left: 4px solid #007acc;
        }
        .timestamp {
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
"""
        
    def _generate_summary_section(self, case_studies: Dict[str, Any]) -> str:
        """Generate summary statistics section."""
        metadata = case_studies.get('metadata', {})
        
        return f"""
        <h1>🧠 CourseBench Case Studies</h1>
        <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="summary-stats">
            <div class="stat-card">
                <div class="stat-number">{metadata.get('total_failed_plans', 0)}</div>
                <div>Failed Plans</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{metadata.get('total_successful_plans', 0)}</div>
                <div>Successful Plans</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(metadata.get('backends_with_failures', []))}</div>
                <div>Backends with Failures</div>
            </div>
        </div>
        
        <h2>📊 Analysis Overview</h2>
        <p>This analysis compares vector memory failures with structured and reflective memory fixes, 
        providing insights into how different memory strategies handle complex planning scenarios.</p>
        """
        
    def _generate_comparison_table(self, vector_failures: List[Dict], 
                                  structured_successes: List[Dict], 
                                  reflective_successes: List[Dict]) -> str:
        """Generate the main comparison table."""
        html = """
        <h2>🔄 Vector Failures vs Structured/Reflective Fixes</h2>
        <table class="comparison-table">
            <thead>
                <tr>
                    <th>Case</th>
                    <th>Vector Memory (Failure)</th>
                    <th>Structured Memory (Fix)</th>
                    <th>Reflective Memory (Fix)</th>
                    <th>Key Insights</th>
                </tr>
            </thead>
            <tbody>
        """
        
        # Match failures with successes by seed or similar conditions
        for i, failure in enumerate(vector_failures[:3]):  # First 3 failures
            seed = failure.get('seed', i)
            
            # Find corresponding structured success
            structured_match = next((s for s in structured_successes if s.get('seed') == seed), None)
            if not structured_match:
                structured_match = structured_successes[i % len(structured_successes)] if structured_successes else None
                
            # Find corresponding reflective success
            reflective_match = next((s for s in reflective_successes if s.get('seed') == seed), None)
            if not reflective_match:
                reflective_match = reflective_successes[i % len(reflective_successes)] if reflective_successes else None
            
            html += self._generate_comparison_row(i+1, failure, structured_match, reflective_match)
            
        html += """
            </tbody>
        </table>
        """
        
        return html
        
    def _generate_comparison_row(self, case_num: int, vector_failure: Dict, 
                               structured_success: Optional[Dict], 
                               reflective_success: Optional[Dict]) -> str:
        """Generate a single comparison row."""
        # Extract plan information
        vector_plan = vector_failure.get('plan_generation', {}).get('proposed_plan', [])
        vector_errors = vector_failure.get('validation', {}).get('validation_result', {}).get('errors', {})
        
        structured_plan = structured_success.get('plan_generation', {}).get('proposed_plan', []) if structured_success else []
        structured_errors = structured_success.get('validation', {}).get('validation_result', {}).get('errors', {}) if structured_success else {}
        
        reflective_plan = reflective_success.get('plan_generation', {}).get('proposed_plan', []) if reflective_success else []
        reflective_errors = reflective_success.get('validation', {}).get('validation_result', {}).get('errors', {}) if reflective_success else {}
        
        # Generate error lists
        vector_error_list = self._format_error_list(vector_errors)
        structured_error_list = self._format_error_list(structured_errors, is_success=True)
        reflective_error_list = self._format_error_list(reflective_errors, is_success=True)
        
        # Generate insights
        insights = self._generate_case_insights(vector_errors, structured_errors, reflective_errors)
        
        return f"""
        <tr>
            <td><strong>Case {case_num}</strong><br>
                <span class="timestamp">Seed: {vector_failure.get('seed', 'N/A')}</span>
            </td>
            <td class="failure-cell">
                <div class="backend-badge backend-vector">Vector</div>
                <p><strong>Plan:</strong> {', '.join(vector_plan[:5])}{'...' if len(vector_plan) > 5 else ''}</p>
                <p><strong>Errors:</strong></p>
                {vector_error_list}
            </td>
            <td class="success-cell">
                <div class="backend-badge backend-structured">Structured</div>
                <p><strong>Plan:</strong> {', '.join(structured_plan[:5])}{'...' if len(structured_plan) > 5 else ''}</p>
                <p><strong>Status:</strong> {'✅ Valid' if not structured_errors else '❌ Issues'}</p>
                {structured_error_list}
            </td>
            <td class="success-cell">
                <div class="backend-badge backend-reflective">Reflective</div>
                <p><strong>Plan:</strong> {', '.join(reflective_plan[:5])}{'...' if len(reflective_plan) > 5 else ''}</p>
                <p><strong>Status:</strong> {'✅ Valid' if not reflective_errors else '❌ Issues'}</p>
                {reflective_error_list}
            </td>
            <td>
                <div class="insight-item">
                    {insights}
                </div>
            </td>
        </tr>
        """
        
    def _format_error_list(self, errors: Dict[str, List], is_success: bool = False) -> str:
        """Format error list as HTML."""
        if is_success and not errors:
            return '<ul class="fix-list"><li>✅ No errors - Plan is valid</li></ul>'
            
        if not errors:
            return '<ul class="error-list"><li>No error details available</li></ul>'
            
        error_items = []
        for error_type, error_list in errors.items():
            if error_list:
                for error in error_list:
                    error_items.append(f"<li><strong>{error_type}:</strong> {error}</li>")
                    
        if not error_items:
            return '<ul class="fix-list"><li>✅ No errors</li></ul>'
            
        return f'<ul class="error-list">{"".join(error_items)}</ul>'
        
    def _generate_case_insights(self, vector_errors: Dict, structured_errors: Dict, 
                              reflective_errors: Dict) -> str:
        """Generate insights for a specific case."""
        insights = []
        
        # Compare error types
        vector_error_types = set(vector_errors.keys())
        structured_error_types = set(structured_errors.keys())
        reflective_error_types = set(reflective_errors.keys())
        
        if vector_error_types and not structured_error_types:
            insights.append("🔧 Structured memory resolved all vector memory errors")
        if vector_error_types and not reflective_error_types:
            insights.append("🧠 Reflective memory resolved all vector memory errors")
            
        # Specific error insights
        if 'prereqs' in vector_error_types:
            insights.append("📚 Prerequisite violations suggest memory recall issues")
        if 'time' in vector_error_types:
            insights.append("⏰ Time conflicts indicate scheduling algorithm problems")
        if 'credit' in vector_error_types:
            insights.append("💰 Credit cap violations suggest constraint checking failures")
            
        if not insights:
            insights.append("📊 No clear patterns identified in this case")
            
        return '<br>'.join(insights)
        
    def _generate_analysis_section(self, vector_failures: List[Dict]) -> str:
        """Generate analysis section with insights."""
        if not vector_failures:
            return "<h2>📈 Analysis</h2><p>No vector failures found for analysis.</p>"
            
        # Analyze common error patterns
        error_patterns = {}
        for failure in vector_failures:
            errors = failure.get('validation', {}).get('validation_result', {}).get('errors', {})
            for error_type, error_list in errors.items():
                if error_list:
                    error_patterns[error_type] = error_patterns.get(error_type, 0) + len(error_list)
                    
        # Generate insights
        insights = []
        if error_patterns:
            most_common = max(error_patterns.items(), key=lambda x: x[1])
            insights.append(f"Most common error type: <strong>{most_common[0]}</strong> ({most_common[1]} occurrences)")
            
        if 'prereqs' in error_patterns:
            insights.append("Prerequisite violations are common, suggesting memory recall issues")
        if 'time' in error_patterns:
            insights.append("Time conflicts indicate scheduling algorithm needs improvement")
        if 'credit' in error_patterns:
            insights.append("Credit cap violations suggest constraint checking problems")
            
        return f"""
        <div class="insights-section">
            <h2>📈 Analysis & Insights</h2>
            <h3>Common Error Patterns</h3>
            <ul>
                {''.join(f'<li>{insight}</li>' for insight in insights)}
            </ul>
            
            <h3>Error Type Distribution</h3>
            <ul>
                {''.join(f'<li><strong>{error_type}:</strong> {count} occurrences</li>' 
                        for error_type, count in error_patterns.items())}
            </ul>
            
            <h3>Recommendations</h3>
            <ul>
                <li>🔧 <strong>Structured Memory:</strong> Provides reliable constraint checking through SQL queries</li>
                <li>🧠 <strong>Reflective Memory:</strong> Offers self-repair capabilities for complex violations</li>
                <li>📊 <strong>Vector Memory:</strong> May need improved constraint awareness in recall process</li>
            </ul>
        </div>
        """
        
    def _generate_html_footer(self) -> str:
        """Generate HTML footer."""
        return """
    </div>
</body>
</html>
        """
        
    def save_comparison_html(self, filename: str = "vector_vs_structured_reflective.html") -> Path:
        """Generate and save the comparison HTML file."""
        html_content = self.generate_comparison_html()
        filepath = self.case_studies_dir / filename
        
        with open(filepath, 'w') as f:
            f.write(html_content)
            
        return filepath

def generate_case_study_visualization(case_studies_dir: str = "results/case_studies") -> Path:
    """Convenience function to generate case study visualization."""
    visualizer = CaseStudyVisualizer(case_studies_dir)
    return visualizer.save_comparison_html()
