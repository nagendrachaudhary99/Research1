#!/usr/bin/env python3
"""
Test OpenAI Integration

Verifies that the system is properly configured to use OpenAI
instead of mock responses.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.llm_detector import get_optimal_llm_config, load_openai_key
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements


def test_api_key_loading():
    """Test that API key is properly loaded"""
    print("1. Testing API key loading...")
    api_key = load_openai_key()
    
    if api_key and api_key != 'your_openai_api_key_here':
        print(f"   ✅ API key loaded: {api_key[:8]}...{api_key[-4:]}")
        return True
    else:
        print("   ❌ No valid API key found")
        return False


def test_llm_configuration():
    """Test LLM configuration"""
    print("\n2. Testing LLM configuration...")
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    
    print(f"   Provider: {llm_provider}")
    print(f"   LLM Model: {llm_kwargs.get('model', 'N/A')}")
    print(f"   Embedder Model: {embedder_kwargs.get('model', 'N/A')}")
    
    if llm_provider == 'openai':
        print("   ✅ Configured to use OpenAI")
        return True
    else:
        print("   ❌ Still using mock LLM")
        return False


def test_basic_functionality():
    """Test basic system functionality"""
    print("\n3. Testing basic functionality...")
    
    # Generate test data
    catalog = generate_catalog(n=20, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"   ✅ Generated {len(catalog)} courses")
    print(f"   ✅ Student profile: {len(profile.taken)} courses taken")
    
    return True


def test_harvard_data_integration():
    """Test Harvard data integration"""
    print("\n4. Testing Harvard data integration...")
    
    try:
        from src.data.catalog_generator import generate_harvard_catalog
        harvard_catalog = generate_harvard_catalog(n=10, seed=42)
        print(f"   ✅ Harvard data: {len(harvard_catalog)} courses loaded")
        return True
    except Exception as e:
        print(f"   ⚠️  Harvard data issue: {e}")
        return False


def main():
    """Run all tests"""
    print("🧪 Testing OpenAI Integration")
    print("=" * 50)
    
    tests = [
        test_api_key_loading,
        test_llm_configuration,
        test_basic_functionality,
        test_harvard_data_integration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"   ❌ Test failed: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System ready to use OpenAI.")
        print("\n📝 Next steps:")
        print("   • Run: python compare_rag_systems.py")
        print("   • Run: python demo_vector_rag.py")
        print("   • Run: python demo_harvard_data.py")
    else:
        print("⚠️  Some tests failed. Check your configuration.")
        print("\n🔧 Troubleshooting:")
        print("   • Verify .env file has valid OPENAI_API_KEY")
        print("   • Install missing dependencies: pip install -r requirements.txt")
        print("   • Check API key has sufficient credits")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
