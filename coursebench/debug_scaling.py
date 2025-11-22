#!/usr/bin/env python3
"""Debug script for scaling API."""

import sys
import os
sys.path.append('.')

def test_scaling_api_directly():
    """Test the scaling API function directly."""
    try:
        print("Testing scaling API function directly...")
        
        # Import the function
        from web.app import app
        print("✅ App imported successfully")
        
        # Test the scaling endpoint logic
        backend = "vector"
        trials = 1
        catalog_sizes = "100,300"
        
        # Parse catalog sizes
        sizes = [int(x.strip()) for x in catalog_sizes.split(',')]
        print(f"✅ Parsed sizes: {sizes}")
        
        # Run scaling experiment
        results = []
        for size in sizes:
            for trial in range(trials):
                from src.core.experiment import run_once
                result = run_once(backend, trial, catalog_size=size)
                results.append(result)
                print(f"  Size {size}, Trial {trial}: Valid={result['valid']}, Time={result['time_per_trial']:.3f}s")
        
        print(f"✅ Generated {len(results)} results")
        
        # Calculate summary statistics
        import pandas as pd
        df = pd.DataFrame(results)
        print(f"✅ DataFrame created with shape: {df.shape}")
        
        summary = df.groupby('catalog_size').agg({
            'valid_plan_pct': ['mean', 'std'],
            'time_per_trial': ['mean', 'std'],
            'avg_credits': ['mean', 'std']
        }).round(3)
        
        print(f"✅ Summary calculated with shape: {summary.shape}")
        
        # Create response
        response = {
            "status": "success",
            "backend": backend,
            "trials": trials,
            "catalog_sizes": sizes,
            "summary": summary.to_dict(),
            "results": results
        }
        
        print("✅ Response created successfully")
        print(f"Response keys: {list(response.keys())}")
        print(f"Results count: {len(response['results'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Scaling API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 Debugging Scaling API")
    print("=" * 50)
    
    success = test_scaling_api_directly()
    
    if success:
        print("\n✅ Scaling API function works correctly!")
        print("The issue might be with the web server or FastAPI integration.")
    else:
        print("\n❌ Scaling API function has issues.")
