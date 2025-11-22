#!/usr/bin/env python3
"""
Quick test script to demonstrate different backends with --backend flag
"""

import subprocess
import sys

def test_backend(backend_name, trials=10):
    """Test a specific backend and show results."""
    print(f"\n🧪 Testing {backend_name} backend with {trials} trials...")
    print("=" * 60)
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "src.core.experiment", 
            "--trials", str(trials), 
            "--backend", backend_name
        ], capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"❌ Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Failed to run experiment: {e}")

def main():
    """Test all backends individually."""
    print("🎓 CourseBench Backend Testing")
    print("=" * 50)
    
    backends = ["none", "vector", "structured", "reflective"]
    trials = 10
    
    for backend in backends:
        test_backend(backend, trials)
        print("\n" + "="*60 + "\n")
    
    print("🎉 All backend tests completed!")
    print("📊 Check results/baseline.csv for detailed data")

if __name__ == "__main__":
    main()
