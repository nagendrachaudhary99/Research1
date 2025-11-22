#!/usr/bin/env python3
"""Test script for scaling API debugging."""

import sys
import os
sys.path.append('.')

def test_scaling_imports():
    """Test if all scaling imports work."""
    try:
        print("Testing imports...")
        from src.core.experiment import run_once
        print("✅ run_once imported successfully")
        
        import pandas as pd
        print("✅ pandas imported successfully")
        
        # Test a simple run_once call
        result = run_once("vector", 0, catalog_size=100)
        print(f"✅ run_once test successful: {result}")
        
        return True
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_scaling_function():
    """Test the scaling function directly."""
    try:
        print("\nTesting scaling function...")
        
        # Simulate the API call
        backend = "vector"
        trials = 1
        catalog_sizes = "100,300"
        sizes = [int(x.strip()) for x in catalog_sizes.split(',')]
        
        results = []
        for size in sizes:
            for trial in range(trials):
                from src.core.experiment import run_once
                result = run_once(backend, trial, catalog_size=size)
                results.append(result)
                print(f"  Size {size}, Trial {trial}: {result['valid']}")
        
        # Calculate summary statistics
        import pandas as pd
        df = pd.DataFrame(results)
        summary = df.groupby('catalog_size').agg({
            'valid_plan_pct': ['mean', 'std'],
            'time_per_trial': ['mean', 'std'],
            'avg_credits': ['mean', 'std']
        }).round(3)
        
        print(f"✅ Scaling function test successful")
        print(f"Results: {len(results)} experiments")
        print(f"Summary shape: {summary.shape}")
        
        return True
    except Exception as e:
        print(f"❌ Scaling function test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 Testing Scaling API Components")
    print("=" * 50)
    
    success1 = test_scaling_imports()
    success2 = test_scaling_function()
    
    if success1 and success2:
        print("\n✅ All tests passed! Scaling API should work.")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
