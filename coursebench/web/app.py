"""
CourseBench Web UI - FastAPI Application

A modern web interface for testing memory backends in AI agents for course planning.
"""

from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import json
import pandas as pd
import io
import os
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.memory.none import NoneMemory
from src.memory.vector import VectorMemory
from src.memory.structured import StructuredMemory
from src.memory.reflective import ReflectiveMemory
from src.memory.solver import SolverMemory
from src.agents.scheduler_agent import propose_schedule
from src.agents.reviewer_agent import review
from src.core.metrics import compute_metrics
from src.core.experiment import simulate_multi_semester, run_scaling_experiment, run_enhanced_experiment_with_diagnostics
from src.core.diagnostic_logger import DiagnosticLogger
from src.core.case_study_visualizer import generate_case_study_visualization

app = FastAPI(title="CourseBench", description="Memory in Small AI Agents for Course Planning")

# Mount static files
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# Templates
templates = Jinja2Templates(directory="web/templates")

# Memory backends
BACKENDS = {
    "none": NoneMemory,
    "vector": VectorMemory,
    "structured": StructuredMemory,
    "reflective": ReflectiveMemory,
    "solver": SolverMemory,
}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main dashboard page."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/multi-semester", response_class=HTMLResponse)
async def multi_semester_page(request: Request):
    """Multi-semester simulation page."""
    return templates.TemplateResponse("multi_semester.html", {"request": request})

@app.get("/scaling", response_class=HTMLResponse)
async def scaling_page(request: Request):
    """Scaling experiments page."""
    return templates.TemplateResponse("scaling.html", {"request": request})

@app.get("/case-studies", response_class=HTMLResponse)
async def case_studies_page(request: Request):
    """Case studies page."""
    return templates.TemplateResponse("case_studies.html", {"request": request})

@app.get("/enhanced", response_class=HTMLResponse)
async def enhanced_page(request: Request):
    """Enhanced experiments page."""
    return templates.TemplateResponse("enhanced.html", {"request": request})

@app.get("/analysis", response_class=HTMLResponse)
async def analysis_page(request: Request):
    """Statistical analysis page."""
    return templates.TemplateResponse("analysis.html", {"request": request})

@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    """File upload page."""
    return templates.TemplateResponse("upload.html", {"request": request})

@app.get("/test", response_class=HTMLResponse)
async def test_page(request: Request):
    """Interactive testing page."""
    return templates.TemplateResponse("test.html", {"request": request})

@app.get("/results", response_class=HTMLResponse)
async def results_page(request: Request):
    """Results visualization page."""
    return templates.TemplateResponse("results.html", {"request": request})

@app.post("/api/upload/catalog")
async def upload_catalog(file: UploadFile = File(...)):
    """Upload and validate course catalog."""
    try:
        content = await file.read()
        
        # Try to parse as JSON
        try:
            data = json.loads(content)
            return {"status": "success", "message": f"Catalog uploaded: {len(data)} courses", "data": data}
        except json.JSONDecodeError:
            # Try to parse as CSV
            try:
                df = pd.read_csv(io.StringIO(content.decode()))
                data = df.to_dict('records')
                return {"status": "success", "message": f"Catalog uploaded: {len(data)} courses", "data": data}
            except Exception as e:
                return {"status": "error", "message": f"Failed to parse file: {str(e)}"}
                
    except Exception as e:
        return {"status": "error", "message": f"Upload failed: {str(e)}"}

@app.post("/api/upload/profile")
async def upload_profile(file: UploadFile = File(...)):
    """Upload and validate student profile."""
    try:
        content = await file.read()
        data = json.loads(content)
        return {"status": "success", "message": f"Profile uploaded", "data": data}
    except Exception as e:
        return {"status": "error", "message": f"Upload failed: {str(e)}"}

@app.post("/api/generate/sample")
async def generate_sample_data():
    """Generate sample course catalog and student profile."""
    try:
        catalog = generate_catalog(n=50, seed=42)
        profile = sample_student_profile(catalog, seed=42)
        
        # Convert to JSON-serializable format
        catalog_data = []
        for course in catalog:
            catalog_data.append({
                "id": course.id,
                "name": course.name,
                "dept": course.dept,
                "number": course.number,
                "credits": course.credits,
                "timeslot": course.timeslot,
                "prereqs": course.prereqs
            })
        
        profile_data = {
            "taken": profile.taken,
            "credit_cap": profile.credit_cap,
            "prefer_times": profile.prefer_times,
            "avoid_depts": profile.avoid_depts
        }
        
        return {
            "status": "success",
            "catalog": catalog_data,
            "profile": profile_data
        }
    except Exception as e:
        return {"status": "error", "message": f"Generation failed: {str(e)}"}

@app.post("/api/test/backend")
async def test_backend(
    backend: str = Form(...),
    catalog: str = Form(...),
    profile: str = Form(...),
    trials: int = Form(5)
):
    """Test a specific memory backend."""
    try:
        # Parse input data
        catalog_data = json.loads(catalog)
        profile_data = json.loads(profile)
        
        # Convert to internal format
        from src.data.schema import Course, StudentProfile
        courses = []
        for c in catalog_data:
            courses.append(Course(
                id=c["id"],
                name=c["name"],
                dept=c["dept"],
                number=c["number"],
                credits=c["credits"],
                timeslot=c["timeslot"],
                prereqs=c["prereqs"]
            ))
        
        student = StudentProfile(
            taken=profile_data["taken"],
            credit_cap=profile_data["credit_cap"],
            prefer_times=profile_data.get("prefer_times"),
            avoid_depts=profile_data.get("avoid_depts")
        )
        
        rules = degree_requirements()
        
        # Run experiments
        results = []
        for trial in range(trials):
            backend_instance = BACKENDS[backend]()
            backend_instance.load(courses, student, rules)
            by_id = {c.id: c for c in courses}
            
            plan_ids = propose_schedule(backend_instance, student, rules, by_id)
            validation = review(plan_ids, student, by_id, rules)
            metrics = compute_metrics(validation)
            
            results.append({
                "trial": trial,
                "valid": metrics["valid"],
                "total_credits": metrics["total_credits"],
                "wasted_slots": metrics["wasted_slots"],
                "errors": {
                    "prereq": metrics["e_prereq"],
                    "credit": metrics["e_credit"],
                    "dup": metrics["e_dup"],
                    "time": metrics["e_time"],
                    "degree": metrics["e_degree"]
                },
                "planned_courses": plan_ids
            })
        
        # Calculate summary statistics
        valid_count = sum(1 for r in results if r["valid"])
        avg_credits = sum(r["total_credits"] for r in results) / len(results)
        avg_wasted = sum(r["wasted_slots"] for r in results) / len(results)
        
        return {
            "status": "success",
            "backend": backend,
            "trials": trials,
            "summary": {
                "validity_rate": valid_count / trials,
                "avg_credits": avg_credits,
                "avg_wasted": avg_wasted
            },
            "results": results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Test failed: {str(e)}"}

@app.post("/api/test/all")
async def test_all_backends(
    catalog: str = Form(...),
    profile: str = Form(...),
    trials: int = Form(10)
):
    """Test all memory backends and compare results."""
    try:
        # Parse input data
        catalog_data = json.loads(catalog)
        profile_data = json.loads(profile)
        
        # Convert to internal format
        from src.data.schema import Course, StudentProfile
        courses = []
        for c in catalog_data:
            courses.append(Course(
                id=c["id"],
                name=c["name"],
                dept=c["dept"],
                number=c["number"],
                credits=c["credits"],
                timeslot=c["timeslot"],
                prereqs=c["prereqs"]
            ))
        
        student = StudentProfile(
            taken=profile_data["taken"],
            credit_cap=profile_data["credit_cap"],
            prefer_times=profile_data.get("prefer_times"),
            avoid_depts=profile_data.get("avoid_depts")
        )
        
        rules = degree_requirements()
        
        # Test all backends
        all_results = {}
        for backend_name in BACKENDS.keys():
            results = []
            for trial in range(trials):
                backend_instance = BACKENDS[backend_name]()
                backend_instance.load(courses, student, rules)
                by_id = {c.id: c for c in courses}
                
                plan_ids = propose_schedule(backend_instance, student, rules, by_id)
                validation = review(plan_ids, student, by_id, rules)
                metrics = compute_metrics(validation)
                
                results.append({
                    "trial": trial,
                    "valid": metrics["valid"],
                    "total_credits": metrics["total_credits"],
                    "wasted_slots": metrics["wasted_slots"],
                    "errors": {
                        "prereq": metrics["e_prereq"],
                        "credit": metrics["e_credit"],
                        "dup": metrics["e_dup"],
                        "time": metrics["e_time"],
                        "degree": metrics["e_degree"]
                    }
                })
            
            # Calculate summary for this backend
            valid_count = sum(1 for r in results if r["valid"])
            avg_credits = sum(r["total_credits"] for r in results) / len(results)
            avg_wasted = sum(r["wasted_slots"] for r in results) / len(results)
            
            all_results[backend_name] = {
                "summary": {
                    "validity_rate": valid_count / trials,
                    "avg_credits": avg_credits,
                    "avg_wasted": avg_wasted
                },
                "results": results
            }
        
        return {
            "status": "success",
            "trials": trials,
            "backends": all_results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Test failed: {str(e)}"}

@app.get("/api/results/latest")
async def get_latest_results():
    """Get the latest experimental results."""
    try:
        results_path = Path("results/metrics.csv")
        if results_path.exists():
            df = pd.read_csv(results_path)
            return {
                "status": "success",
                "data": df.to_dict('records')
            }
        else:
            return {"status": "error", "message": "No results found"}
    except Exception as e:
        return {"status": "error", "message": f"Failed to load results: {str(e)}"}

@app.post("/api/multi-semester")
async def run_multi_semester_simulation(
    backend: str = Form(...),
    trials: int = Form(3),
    total_credits: int = Form(120),
    cs_required: int = Form(5),
    math_required: int = Form(3)
):
    """Run multi-semester graduation simulation."""
    try:
        if backend not in BACKENDS:
            return {"status": "error", "message": f"Unknown backend: {backend}"}
        
        results = []
        for trial in range(trials):
            result = simulate_multi_semester(
                backend, 
                trial, 
                total_credits=total_credits,
                cs_required=cs_required,
                math_required=math_required
            )
            results.append(result)
        
        # Calculate summary statistics
        graduation_success = sum(1 for r in results if r['graduation_success'])
        avg_credits = sum(r['total_credits_earned'] for r in results) / len(results)
        avg_cs = sum(r['cs_courses_taken'] for r in results) / len(results)
        avg_math = sum(r['math_courses_taken'] for r in results) / len(results)
        avg_valid_semesters = sum(r['valid_semesters'] for r in results) / len(results)
        
        return {
            "status": "success",
            "backend": backend,
            "trials": trials,
            "requirements": {
                "total_credits": total_credits,
                "cs_required": cs_required,
                "math_required": math_required
            },
            "summary": {
                "graduation_success_rate": graduation_success / trials,
                "avg_credits_earned": avg_credits,
                "avg_cs_courses": avg_cs,
                "avg_math_courses": avg_math,
                "avg_valid_semesters": avg_valid_semesters
            },
            "results": results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Multi-semester simulation failed: {str(e)}"}

@app.post("/api/multi-semester/compare")
async def compare_multi_semester_backends(
    trials: int = Form(3),
    total_credits: int = Form(120),
    cs_required: int = Form(5),
    math_required: int = Form(3)
):
    """Compare all backends in multi-semester simulation."""
    try:
        all_results = []
        
        for backend_name in BACKENDS.keys():
            backend_results = []
            for trial in range(trials):
                result = simulate_multi_semester(
                    backend_name, 
                    trial, 
                    total_credits=total_credits,
                    cs_required=cs_required,
                    math_required=math_required
                )
                backend_results.append(result)
            
            # Calculate summary for this backend
            graduation_success = sum(1 for r in backend_results if r['graduation_success'])
            avg_credits = sum(r['total_credits_earned'] for r in backend_results) / len(backend_results)
            avg_cs = sum(r['cs_courses_taken'] for r in backend_results) / len(backend_results)
            avg_math = sum(r['math_courses_taken'] for r in backend_results) / len(backend_results)
            avg_valid_semesters = sum(r['valid_semesters'] for r in backend_results) / len(backend_results)
            
            all_results.append({
                "backend": backend_name,
                "graduation_success_rate": graduation_success / trials,
                "avg_credits_earned": avg_credits,
                "avg_cs_courses": avg_cs,
                "avg_math_courses": avg_math,
                "avg_valid_semesters": avg_valid_semesters,
                "results": backend_results
            })
        
        return {
            "status": "success",
            "trials": trials,
            "requirements": {
                "total_credits": total_credits,
                "cs_required": cs_required,
                "math_required": math_required
            },
            "comparison": all_results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Multi-semester comparison failed: {str(e)}"}

@app.post("/api/scaling")
async def run_scaling_simulation(
    backend: str = Form(...),
    trials: int = Form(3),
    catalog_sizes: str = Form("100,300,600,1000")
):
    """Run scaling experiment for a specific backend."""
    try:
        if backend not in BACKENDS:
            return {"status": "error", "message": f"Unknown backend: {backend}"}
        
        # Parse catalog sizes
        sizes = [int(x.strip()) for x in catalog_sizes.split(',')]
        
        # Run scaling experiment
        results = []
        for size in sizes:
            for trial in range(trials):
                from src.core.experiment import run_once
                result = run_once(backend, trial, catalog_size=size)
                results.append(result)
        
        # Calculate summary statistics
        import pandas as pd
        df = pd.DataFrame(results)
        summary = df.groupby('catalog_size').agg({
            'valid_plan_pct': ['mean', 'std'],
            'time_per_trial': ['mean', 'std'],
            'avg_credits': ['mean', 'std']
        }).round(3)
        
        return {
            "status": "success",
            "backend": backend,
            "trials": trials,
            "catalog_sizes": sizes,
            "summary": summary.to_dict(),
            "results": results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Scaling simulation failed: {str(e)}"}

@app.post("/api/scaling/compare")
async def compare_scaling_backends(
    trials: int = Form(3),
    catalog_sizes: str = Form("100,300,600,1000")
):
    """Compare all backends in scaling experiment."""
    try:
        # Parse catalog sizes
        sizes = [int(x.strip()) for x in catalog_sizes.split(',')]
        
        all_results = []
        
        for backend_name in BACKENDS.keys():
            backend_results = []
            for size in sizes:
                for trial in range(trials):
                    from src.core.experiment import run_once
                    result = run_once(backend_name, trial, catalog_size=size)
                    backend_results.append(result)
            
            # Calculate summary for this backend
            import pandas as pd
            df_backend = pd.DataFrame(backend_results)
            summary = df_backend.groupby('catalog_size').agg({
                'valid_plan_pct': ['mean', 'std'],
                'time_per_trial': ['mean', 'std'],
                'avg_credits': ['mean', 'std']
            }).round(3)
            
            all_results.append({
                "backend": backend_name,
                "summary": summary.to_dict(),
                "results": backend_results
            })
        
        return {
            "status": "success",
            "trials": trials,
            "catalog_sizes": sizes,
            "comparison": all_results
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Scaling comparison failed: {str(e)}"}

# Enhanced Experiments API
@app.post("/api/enhanced/run")
async def run_enhanced_experiment(request: dict):
    """Run enhanced experiment with advanced features."""
    try:
        trials = request.get('trials', 10)
        backend = request.get('backend', 'all')
        catalog_size = request.get('catalog_size', 100)
        noise_prereq = request.get('noise_prereq', 0.2)
        forgetting_rate = request.get('forgetting_rate', 0.1)
        drift_probability = request.get('drift_probability', 0.1)
        enable_repair = request.get('enable_repair', False)
        enable_diagnostics = request.get('enable_diagnostics', True)
        
        results = []
        backend_performance = {}
        
        backends_to_test = list(BACKENDS.keys()) if backend == 'all' else [backend]
        
        for backend_name in backends_to_test:
            backend_results = []
            for trial in range(trials):
                result = run_enhanced_experiment_with_diagnostics(
                    backend_name=backend_name,
                    seed=trial,
                    catalog_size=catalog_size,
                    noise_prereq=noise_prereq,
                    forgetting_rate=forgetting_rate,
                    drift_probability=drift_probability,
                    enable_repair=enable_repair,
                    enable_diagnostics=enable_diagnostics
                )
                backend_results.append(result)
                results.append(result)
            
            # Calculate performance for this backend
            valid_count = sum(1 for r in backend_results if r.get('valid', False))
            avg_credits = sum(r.get('total_credits', 0) for r in backend_results) / len(backend_results)
            repair_success = sum(r.get('repair_successes_total', 0) for r in backend_results) / max(1, sum(r.get('repair_attempts_total', 0) for r in backend_results))
            
            backend_performance[backend_name] = {
                'validity': (valid_count / len(backend_results)) * 100,
                'avg_credits': avg_credits,
                'repair_success': repair_success * 100
            }
        
        # Save results
        results_df = pd.DataFrame(results)
        results_file = f"results/enhanced_noise{noise_prereq}_forget{forgetting_rate}_drift{drift_probability}.csv"
        Path("results").mkdir(exist_ok=True)
        results_df.to_csv(results_file, index=False)
        
        return {
            "status": "success",
            "total_experiments": len(results),
            "valid_plans": (sum(1 for r in results if r.get('valid', False)) / len(results)) * 100,
            "avg_credits": sum(r.get('total_credits', 0) for r in results) / len(results),
            "repair_success": sum(r.get('repair_successes_total', 0) for r in results) / max(1, sum(r.get('repair_attempts_total', 0) for r in results)) * 100,
            "backend_performance": backend_performance,
            "results_file": results_file
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Case Studies API
@app.post("/api/case-studies/generate")
async def generate_case_studies(request: dict):
    """Generate case studies with diagnostic logging."""
    try:
        trials = request.get('trials', 5)
        catalog_size = request.get('catalog_size', 100)
        noise_prereq = request.get('noise_prereq', 0.2)
        forgetting_rate = request.get('forgetting_rate', 0.1)
        drift_probability = request.get('drift_probability', 0.1)
        enable_repair = request.get('enable_repair', False)
        
        # Initialize diagnostic logger
        logger = DiagnosticLogger()
        
        # Run experiments with diagnostic logging
        backends = ["none", "vector", "structured", "reflective"]
        failed_plans = 0
        
        for backend in backends:
            for trial in range(trials):
                result = run_enhanced_experiment_with_diagnostics(
                    backend_name=backend,
                    seed=trial,
                    catalog_size=catalog_size,
                    noise_prereq=noise_prereq,
                    forgetting_rate=forgetting_rate,
                    drift_probability=drift_probability,
                    enable_repair=enable_repair,
                    enable_diagnostics=True
                )
                
                if not result.get('valid', False):
                    failed_plans += 1
        
        # Save case studies
        case_studies_file = logger.save_case_studies()
        
        # Generate HTML visualization
        html_file = generate_case_study_visualization()
        
        return {
            "status": "success",
            "failed_plans": failed_plans,
            "case_studies_file": str(case_studies_file),
            "html_file": str(html_file)
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

# Statistical Analysis API
@app.post("/api/analysis/run")
async def run_statistical_analysis(request: dict):
    """Run comprehensive statistical analysis."""
    try:
        results_file = request.get('results_file', 'baseline.csv')
        metric = request.get('metric', 'valid_plan_pct')
        confidence = request.get('confidence', 0.95)
        bootstrap_samples = request.get('bootstrap_samples', 2000)
        permutation_tests = request.get('permutation_tests', 10000)
        generate_plots = request.get('generate_plots', True)
        robustness_analysis = request.get('robustness_analysis', False)
        
        # Import analysis functions
        from src.core.analyze import comprehensive_analysis
        from src.analysis.stats import backend_comparison_analysis, pairwise_comparisons
        
        # Load data
        if results_file == 'auto':
            # Find the most recent results file
            result_files = [
                "results/baseline.csv",
                "results/enhanced_noise0.2.csv", 
                "results/multi_semester.csv",
                "results/scale.csv"
            ]
            for file in result_files:
                if Path(file).exists():
                    results_file = file
                    break
        
        df = pd.read_csv(results_file)
        
        # Run analysis
        analysis_results = comprehensive_analysis(df)
        
        # Generate additional statistics
        backend_analysis = backend_comparison_analysis(df, metric, confidence)
        pairwise = pairwise_comparisons(df, metric)
        
        # Extract key metrics
        backend_performance = {}
        for _, row in backend_analysis.iterrows():
            backend_performance[row['backend']] = {
                'mean': row['mean'],
                'ci_width': row['ci_width']
            }
        
        significant_differences = []
        for _, row in pairwise.iterrows():
            if row['significant_mw']:
                significant_differences.append({
                    'comparison': row['comparison'],
                    'cliffs_delta': row['cliffs_delta'],
                    'interpretation': row['cliffs_interpretation']
                })
        
        return {
            "status": "success",
            "backend_performance": backend_performance,
            "significant_differences": significant_differences,
            "table1_file": "results/table1.txt",
            "summary_file": "results/statistical_summary.txt"
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
