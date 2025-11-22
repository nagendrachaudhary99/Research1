#!/usr/bin/env python3
"""
RAG Systems Comparison Tool with OpenAI Support
Enhanced version that uses OpenAI embeddings and LLM
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.memory.vector_rag import VectorRAGMemory
from src.memory.structured_rag import StructuredRAGMemory
from src.memory.reflective_rag import ReflectiveRAGMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from config_openai import load_openai_key, test_openai_connection, is_openai_available
import os


def initialize_with_openai(catalog_size: int = 100, use_openai: bool = True):
    """Initialize comparison with OpenAI support"""
    
    print("\n" + "="*80)
    print("🔑 OpenAI-Enhanced RAG Systems Comparison")
    print("="*80)
    
    # Check OpenAI availability first
    if use_openai and not is_openai_available():
        print("\n⚠️  OpenAI library not available!")
        print("   This might be due to:")
        print("   1. Library not installed: pip install openai")
        print("   2. Version compatibility issues")
        print("   3. Virtual environment problems")
        
        choice = input("\n   Continue with mock LLM? (y/n): ").strip().lower()
        if choice != 'y':
            print("\n👋 Please fix OpenAI installation first")
            sys.exit(0)
        use_openai = False
    
    # Load API key
    api_key = None
    if use_openai:
        api_key = load_openai_key()
        
        if not api_key:
            print("\n⚠️  No OpenAI API key found!")
            print("   Options:")
            print("   1. Run: python config_openai.py")
            print("   2. Set environment variable: export OPENAI_API_KEY=sk-...")
            print("   3. Continue with mock LLM (no API calls)")
            
            choice = input("\n   Continue with mock LLM? (y/n): ").strip().lower()
            if choice != 'y':
                print("\n👋 Please configure OpenAI first: python config_openai.py")
                sys.exit(0)
            use_openai = False
        else:
            print(f"\n✅ OpenAI API key loaded: {api_key[:8]}...{api_key[-4:]}")
            
            # Test connection
            print("\n🧪 Testing OpenAI connection...")
            if not test_openai_connection(api_key):
                print("\n⚠️  OpenAI connection failed!")
                choice = input("   Continue with mock LLM? (y/n): ").strip().lower()
                if choice != 'y':
                    sys.exit(1)
                use_openai = False
    
    # Generate test data
    print("\n📚 Generating course catalog...")
    catalog = generate_catalog(n=catalog_size, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"   ✅ Generated {len(catalog)} courses")
    print(f"   ✅ Student has taken {len(profile.taken)} courses")
    
    # Prepare kwargs
    if use_openai:
        embedder_kwargs = {'api_key': api_key, 'model': 'text-embedding-ada-002'}
        llm_kwargs = {'api_key': api_key, 'model': 'gpt-3.5-turbo'}
        embedder_type = 'openai'
        llm_provider = 'openai'
        print("\n🚀 Using OpenAI for embeddings and LLM")
    else:
        embedder_kwargs = {}
        llm_kwargs = {}
        embedder_type = 'tfidf'
        llm_provider = 'mock'
        print("\n🤖 Using TF-IDF embeddings and Mock LLM")
    
    # Initialize systems
    print("\n" + "="*80)
    print("Initializing RAG Systems...")
    print("="*80 + "\n")
    
    systems = {}
    
    # Vector Memory
    print("1/3 Initializing Vector Memory RAG...")
    systems['vector'] = VectorRAGMemory(
        embedder_type=embedder_type,
        embedder_kwargs=embedder_kwargs,
        vector_store_type='inmemory',
        llm_provider=llm_provider,
        llm_kwargs=llm_kwargs
    )
    systems['vector'].load(catalog, profile, rules)
    print("   ✅ Vector Memory ready")
    
    # Structured Memory
    print("\n2/3 Initializing Structured Memory RAG...")
    systems['structured'] = StructuredRAGMemory(
        llm_provider=llm_provider,
        llm_kwargs=llm_kwargs
    )
    systems['structured'].load(catalog, profile, rules)
    print("   ✅ Structured Memory ready")
    
    # Reflective Memory
    print("\n3/3 Initializing Reflective Memory RAG...")
    systems['reflective'] = ReflectiveRAGMemory(
        embedder_type=embedder_type,
        embedder_kwargs=embedder_kwargs,
        vector_store_type='inmemory',
        llm_provider=llm_provider,
        llm_kwargs=llm_kwargs
    )
    systems['reflective'].load(catalog, profile, rules)
    print("   ✅ Reflective Memory ready")
    
    print("\n" + "="*80)
    print("✅ All systems initialized!")
    print("="*80)
    
    if use_openai:
        print("\n💡 Benefits of OpenAI:")
        print("   ✅ Better semantic understanding")
        print("   ✅ More accurate embeddings")
        print("   ✅ Real natural language responses")
        print("   ✅ Improved SQL generation")
    
    return systems, catalog, profile, rules, use_openai


def compare_query(systems, query: str, k: int = 5):
    """Compare a query across all systems"""
    
    print("\n" + "="*80)
    print(f"🔍 Query: '{query}'")
    print("="*80 + "\n")
    
    results = {}
    
    # Vector Memory
    print("1️⃣  VECTOR MEMORY")
    print("-" * 80)
    vector_results = systems['vector'].recall_course(query, k=k)
    print(f"📊 Found: {len(vector_results)} courses")
    if vector_results:
        for i, course_id in enumerate(vector_results[:3], 1):
            course = systems['vector'].by_id.get(course_id)
            if course:
                print(f"   {i}. {course_id}: {course.name}")
    results['vector'] = vector_results
    
    # Structured Memory  
    print("\n2️⃣  STRUCTURED MEMORY")
    print("-" * 80)
    structured_results = systems['structured'].recall_course(query, k=k)
    print(f"📊 Found: {len(structured_results)} courses")
    if structured_results:
        for i, course_id in enumerate(structured_results[:3], 1):
            course = systems['structured'].by_id.get(course_id)
            if course:
                print(f"   {i}. {course_id}: {course.name}")
    results['structured'] = structured_results
    
    # Reflective Memory
    print("\n3️⃣  REFLECTIVE MEMORY")
    print("-" * 80)
    reflective_results = systems['reflective'].recall_course(query, k=k, mode='hybrid')
    print(f"📊 Found: {len(reflective_results)} courses")
    if reflective_results:
        for i, course_id in enumerate(reflective_results[:3], 1):
            course = systems['reflective'].vector_memory.by_id.get(course_id)
            if course:
                print(f"   {i}. {course_id}: {course.name}")
    results['reflective'] = reflective_results
    
    # Overlap analysis
    print("\n" + "="*80)
    print("📊 OVERLAP ANALYSIS")
    print("="*80)
    
    vector_set = set(vector_results[:k])
    structured_set = set(structured_results[:k])
    reflective_set = set(reflective_results[:k])
    
    all_agree = vector_set & structured_set & reflective_set
    
    print(f"\n   Vector ∩ Structured: {len(vector_set & structured_set)} courses")
    print(f"   Vector ∩ Reflective: {len(vector_set & reflective_set)} courses")
    print(f"   All three agree: {len(all_agree)} courses")
    
    if all_agree:
        print(f"\n   Courses all systems agree on: {list(all_agree)[:3]}")
    
    return results


def demo_with_llm_augmentation(systems, use_openai: bool):
    """Demo LLM-augmented retrieval"""
    
    print("\n" + "="*80)
    print("🤖 LLM-AUGMENTED QUERY DEMO")
    print("="*80)
    
    if use_openai:
        print("\n✨ Using OpenAI GPT for natural language responses!")
    else:
        print("\n🤖 Using Mock LLM (configure OpenAI for real responses)")
    
    query = "What programming courses would you recommend?"
    
    print(f"\n🔍 Query: '{query}'\n")
    
    # Vector Memory with LLM
    print("1️⃣  VECTOR MEMORY + LLM")
    print("-" * 80)
    response = systems['vector'].retrieval.query(query)
    response_text = response.response if hasattr(response, 'response') else str(response)
    print(f"📝 Response:\n{response_text[:200]}...\n")
    
    # Reflective Memory with LLM
    print("2️⃣  REFLECTIVE MEMORY + LLM")
    print("-" * 80)
    response = systems['reflective'].ask_question(query)
    response_text = response.response if hasattr(response, 'response') else str(response)
    print(f"📝 Response:\n{response_text[:200]}...")
    
    if use_openai:
        print("\n✅ Notice how OpenAI provides detailed, natural responses!")
    else:
        print("\n💡 Tip: Configure OpenAI to see real intelligent responses!")


def main():
    """Main entry point"""
    
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          🚀 OpenAI-Enhanced RAG Systems Comparison Tool                      ║
║                                                                              ║
║     Experience the power of OpenAI embeddings and GPT-based responses!      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize with OpenAI
    systems, catalog, profile, rules, use_openai = initialize_with_openai(catalog_size=50)
    
    # Demo queries
    print("\n" + "="*80)
    print("📊 RUNNING COMPARISON DEMOS")
    print("="*80)
    
    queries = [
        "programming courses",
        "advanced mathematics",
        "CS courses"
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'─'*80}")
        print(f"Demo {i}/{len(queries)}")
        print(f"{'─'*80}")
        
        compare_query(systems, query)
        
        if i < len(queries):
            input("\nPress Enter to continue...")
    
    # LLM augmentation demo
    demo_with_llm_augmentation(systems, use_openai)
    
    print("\n" + "="*80)
    print("✅ Demo Complete!")
    print("="*80)
    
    if use_openai:
        print("\n🎉 You experienced OpenAI-enhanced RAG!")
        print("   ✅ Better embeddings")
        print("   ✅ Smarter responses")
        print("   ✅ Natural language understanding")
    else:
        print("\n💡 Want better results?")
        print("   1. Run: python config_openai.py")
        print("   2. Configure your OpenAI API key")
        print("   3. Run this script again")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()

