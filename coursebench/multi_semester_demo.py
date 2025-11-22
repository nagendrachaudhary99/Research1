#!/usr/bin/env python3
"""
Multi-semester simulation demo with realistic graduation requirements.
"""

import subprocess
import sys

def run_multi_semester_demo():
    """Run multi-semester simulation with different credit requirements."""
    print("🎓 CourseBench Multi-Semester Simulation Demo")
    print("=" * 60)
    
    # Test with more realistic requirements (60 credits total)
    print("\n📚 Testing with 60 total credits (15 per semester average)...")
    print("🎯 Requirements: 60 credits, 5 CS, 3 MATH")
    
    try:
        # Modify the experiment to use 60 credits instead of 120
        result = subprocess.run([
            sys.executable, "-c", """
import sys
sys.path.append('src')
from src.core.experiment import simulate_multi_semester

# Test with 60 credits total
result = simulate_multi_semester('vector', 0, total_credits=60, cs_required=5, math_required=3)
print(f'Graduation Success: {result[\"graduation_success\"]}')
print(f'Total Credits: {result[\"total_credits_earned\"]}/60')
print(f'CS Courses: {result[\"cs_courses_taken\"]}/5')
print(f'MATH Courses: {result[\"math_courses_taken\"]}/3')
"""
        ], capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"❌ Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Failed to run simulation: {e}")

if __name__ == "__main__":
    run_multi_semester_demo()
