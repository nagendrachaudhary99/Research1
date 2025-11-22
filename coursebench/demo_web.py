#!/usr/bin/env python3
"""
CourseBench Web UI Demo Script

Demonstrates the web interface capabilities with sample data.
"""

import requests
import json
import time
import webbrowser
from pathlib import Path

def demo_web_ui():
    """Demonstrate the CourseBench web interface."""
    print("🎓 CourseBench Web UI Demo")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Check if server is running
    try:
        response = requests.get(base_url, timeout=5)
        print("✅ Web server is running")
    except requests.exceptions.RequestException:
        print("❌ Web server is not running. Please start it with: python start_web.py")
        return
    
    # Generate sample data
    print("\n📊 Generating sample data...")
    try:
        response = requests.post(f"{base_url}/api/generate/sample")
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print(f"✅ Generated {len(data['catalog'])} courses and student profile")
            else:
                print(f"❌ Failed to generate sample data: {data.get('message', 'Unknown error')}")
                return
        else:
            print(f"❌ Failed to generate sample data (HTTP {response.status_code})")
            return
    except Exception as e:
        print(f"❌ Error generating sample data: {e}")
        return
    
    # Test a single backend
    print("\n🧪 Testing Vector Memory backend...")
    try:
        form_data = {
            'backend': 'vector',
            'catalog': json.dumps(data['catalog']),
            'profile': json.dumps(data['profile']),
            'trials': 5
        }
        
        response = requests.post(f"{base_url}/api/test/backend", data=form_data)
        if response.status_code == 200:
            result = response.json()
            if result['status'] == 'success':
                validity_rate = result['summary']['validity_rate'] * 100
                avg_credits = result['summary']['avg_credits']
                print(f"✅ Vector Memory Results:")
                print(f"   - Validity Rate: {validity_rate:.1f}%")
                print(f"   - Average Credits: {avg_credits:.1f}")
            else:
                print(f"❌ Test failed: {result['message']}")
        else:
            print("❌ Failed to run test")
    except Exception as e:
        print(f"❌ Error running test: {e}")
    
    # Test all backends
    print("\n🔄 Testing all memory backends...")
    try:
        form_data = {
            'catalog': json.dumps(data['catalog']),
            'profile': json.dumps(data['profile']),
            'trials': 3
        }
        
        response = requests.post(f"{base_url}/api/test/all", data=form_data)
        if response.status_code == 200:
            result = response.json()
            if result['status'] == 'success':
                print("✅ All Backends Results:")
                for backend, results in result['backends'].items():
                    validity = results['summary']['validity_rate'] * 100
                    credits = results['summary']['avg_credits']
                    print(f"   - {backend.upper()}: {validity:.1f}% valid, {credits:.1f} avg credits")
            else:
                print(f"❌ Test failed: {result['message']}")
        else:
            print("❌ Failed to run comparison test")
    except Exception as e:
        print(f"❌ Error running comparison: {e}")
    
    # Open browser
    print(f"\n🌐 Opening web interface in browser...")
    try:
        webbrowser.open(base_url)
        print("✅ Browser opened successfully")
    except Exception as e:
        print(f"❌ Failed to open browser: {e}")
        print(f"   Please manually open: {base_url}")
    
    print("\n🎉 Demo completed!")
    print("\nWeb UI Features:")
    print("  📤 Upload your own course catalogs and student profiles")
    print("  🧪 Test individual memory backends or compare all")
    print("  📊 View interactive results and visualizations")
    print("  📈 Analyze performance metrics and error patterns")
    print("  💾 Download results for further analysis")

if __name__ == "__main__":
    demo_web_ui()
