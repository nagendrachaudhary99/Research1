"""
Demonstration of Reflective Memory RAG Pipeline
Shows the most advanced memory system combining Vector + Structured + LLM-powered reflection
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.memory.reflective_rag import ReflectiveRAGMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements


def demo_basic_usage():
    """Demonstrate basic Reflective RAG usage"""
    print("=" * 80)
    print("DEMO 1: Basic Reflective RAG Memory Usage")
    print("=" * 80)
    
    # Get optimal LLM configuration
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    embedder_type = 'openai' if llm_provider == 'openai' else 'tfidf'
    
    # Generate sample data
    print("\n1. Generating sample course catalog...")
    catalog = generate_catalog(n=100, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"   Generated {len(catalog)} courses")
    print(f"   Student has taken: {len(profile.taken)} courses")
    
    # Initialize Reflective RAG Memory
    print("\n2. Initializing Reflective RAG Memory (most advanced)...")
    memory = ReflectiveRAGMemory(
        embedder_type=embedder_type,
        vector_store_type='inmemory',
        llm_provider=llm_provider,
        llm_kwargs=llm_kwargs,
        embedder_kwargs=embedder_kwargs,
        top_k=5
    )
    
    # Load data
    print("\n3. Loading data into hybrid memory system...")
    memory.load(catalog, profile, rules)
    
    stats = memory.get_stats()
    print(f"   Memory type: {stats['memory_type']}")
    print(f"   Has vector: {stats['has_vector']}")
    print(f"   Has structured: {stats['has_structured']}")
    print(f"   Has reflection: {stats['has_reflection']}")
    print(f"   Has repair: {stats['has_repair']}")
    
    # Test hybrid search
    print("\n4. Testing hybrid course search...")
    modes = ['vector', 'structured', 'hybrid']
    
    for mode in modes:
        courses = memory.recall_course("programming", k=3, mode=mode)
        print(f"\n   Mode: {mode}")
        print(f"   Found courses: {courses[:3]}")
    
    print("\n✅ Basic usage demo complete!")


def demo_self_reflection():
    """Demonstrate self-reflection capabilities"""
    print("\n" + "=" * 80)
    print("DEMO 2: Self-Reflection")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    memory = ReflectiveRAGMemory(
        embedder_type='tfidf',
        vector_store_type='inmemory',
        llm_provider='mock'
    )
    memory.load(catalog, profile, rules)
    
    # Create a problematic plan
    print("\n2. Creating a plan with intentional violations...")
    
    # Get some valid courses
    valid_courses = memory.recall_course("CS", k=5, mode='structured')
    
    # Create problematic plan
    problematic_plan = []
    
    # Add duplicates
    if valid_courses:
        problematic_plan.extend(valid_courses[:3])
        problematic_plan.append(valid_courses[0])  # Duplicate
    
    # Add non-existent course
    problematic_plan.append("CS999")
    
    print(f"   Problematic plan: {problematic_plan}")
    
    # Perform reflection
    print("\n3. Performing self-reflection...")
    reflection = memory.self_reflect(problematic_plan, use_llm=False)
    
    print(f"   Total violations: {reflection['violation_count']}")
    print(f"   Violations by type:")
    for v_type, violations in reflection['violations_sql'].items():
        if violations:
            print(f"      {v_type}: {len(violations)}")
            for v in violations[:2]:  # Show first 2
                print(f"         - {v}")
    
    print("\n✅ Self-reflection demo complete!")


def demo_self_repair():
    """Demonstrate self-repair capabilities"""
    print("\n" + "=" * 80)
    print("DEMO 3: Self-Repair")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    memory = ReflectiveRAGMemory(llm_provider='mock')
    memory.load(catalog, profile, rules)
    
    # Create problematic plan
    print("\n2. Creating and reflecting on problematic plan...")
    courses = memory.recall_course("CS", k=3, mode='structured')
    problematic_plan = courses + [courses[0], "CS999"]  # Add duplicate and invalid
    
    reflection = memory.self_reflect(problematic_plan, use_llm=False)
    print(f"   Original plan: {problematic_plan}")
    print(f"   Violations found: {reflection['violation_count']}")
    
    # Perform repair
    print("\n3. Performing self-repair...")
    repaired_plan, repair_report = memory.self_repair(use_llm=False, max_repair_cycles=3)
    
    print(f"   Repair success: {repair_report['success']}")
    print(f"   SQL corrections applied: {len(repair_report['sql_corrections'])}")
    print(f"   Replanning attempts: {repair_report['replanning_attempts']}")
    print(f"   Final plan: {repaired_plan}")
    print(f"   Violations fixed:")
    for v_type, fixed in repair_report['violations_fixed'].items():
        print(f"      {v_type}: {len(fixed)} fixed")
    
    # Verify repair
    print("\n4. Verifying repair...")
    verification = memory.self_reflect(repaired_plan, use_llm=False)
    print(f"   Remaining violations: {verification['violation_count']}")
    
    print("\n✅ Self-repair demo complete!")


def demo_llm_powered_features():
    """Demonstrate LLM-powered reflection and repair"""
    print("\n" + "=" * 80)
    print("DEMO 4: LLM-Powered Reflection and Repair")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory with LLM support...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    memory = ReflectiveRAGMemory(llm_provider='mock')
    memory.load(catalog, profile, rules)
    
    # Create plan with violations
    print("\n2. Creating plan with violations...")
    courses = memory.recall_course("CS", k=3, mode='hybrid')
    test_plan = courses + [courses[0]]  # Add duplicate
    
    # LLM-powered reflection
    print("\n3. Performing LLM-powered reflection...")
    reflection = memory.self_reflect(test_plan, use_llm=True)
    
    print(f"   Violations found: {reflection['violation_count']}")
    if 'llm_analysis' in reflection:
        print(f"   LLM Analysis available: Yes")
        print(f"   Analysis preview: {reflection['llm_analysis']['analysis'][:200]}...")
    
    # LLM-powered repair
    print("\n4. Performing LLM-powered repair...")
    repaired_plan, repair_report = memory.self_repair(use_llm=True, max_repair_cycles=2)
    
    print(f"   Repair success: {repair_report['success']}")
    if 'llm_suggestions' in repair_report:
        print(f"   LLM Suggestions available: Yes")
        print(f"   Suggestions preview: {repair_report['llm_suggestions']['suggestions'][:200]}...")
    
    print("\n✅ LLM-powered features demo complete!")


def demo_hybrid_querying():
    """Demonstrate hybrid querying capabilities"""
    print("\n" + "=" * 80)
    print("DEMO 5: Hybrid Querying (Vector + SQL + LLM)")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    memory = ReflectiveRAGMemory(llm_provider='mock')
    memory.load(catalog, profile, rules)
    
    # Test different query modes
    print("\n2. Testing different query approaches...")
    
    questions = [
        "What programming courses are available?",
        "Show me math courses",
        "What are the prerequisites for advanced CS courses?"
    ]
    
    for question in questions:
        print(f"\n   Q: {question}")
        
        # Try vector-based
        try:
            vector_answer = memory.ask_question(question, mode='vector')
            print(f"      Vector mode: {vector_answer.response[:100]}...")
        except Exception as e:
            print(f"      Vector mode error: {e}")
        
        # Try SQL-based
        try:
            sql_answer = memory.ask_question(question, mode='sql')
            print(f"      SQL mode: {sql_answer.augmented_response[:100]}...")
        except Exception as e:
            print(f"      SQL mode error: {e}")
    
    print("\n✅ Hybrid querying demo complete!")


def demo_comprehensive_statistics():
    """Demonstrate comprehensive statistics tracking"""
    print("\n" + "=" * 80)
    print("DEMO 6: Comprehensive Statistics")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up and using memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    memory = ReflectiveRAGMemory(llm_provider='mock')
    memory.load(catalog, profile, rules)
    
    # Perform some operations
    courses = memory.recall_course("CS", k=3)
    test_plan = courses + [courses[0]]
    
    reflection = memory.self_reflect(test_plan, use_llm=False)
    repaired, report = memory.self_repair(use_llm=False)
    
    # Get stats
    print("\n2. Comprehensive statistics:")
    
    # General stats
    stats = memory.get_stats()
    print(f"\n   General:")
    print(f"      Total courses: {stats.get('total_courses', 'N/A')}")
    print(f"      Courses taken: {stats.get('courses_taken', 'N/A')}")
    print(f"      Vector store count: {stats.get('vector_store_count', 'N/A')}")
    print(f"      Database tables: {len(stats.get('tables', []))}")
    
    # Reflection stats
    reflection_stats = memory.get_reflection_stats()
    print(f"\n   Reflection & Repair:")
    print(f"      Total reflections: {reflection_stats['total_reflections']}")
    print(f"      Violations found: {reflection_stats['total_violations_found']}")
    print(f"      Violations fixed: {reflection_stats['total_violations_fixed']}")
    print(f"      Repair attempts: {reflection_stats['repair_attempts']}")
    print(f"      Successful repairs: {reflection_stats['successful_repairs']}")
    print(f"      Repair success rate: {reflection_stats['repair_success_rate']:.1%}")
    print(f"      LLM usage rate: {reflection_stats['llm_usage_rate']:.1%}")
    
    print("\n✅ Statistics demo complete!")


def demo_comparison():
    """Compare with simpler memory systems"""
    print("\n" + "=" * 80)
    print("DEMO 7: Comparison with Other Memory Systems")
    print("=" * 80)
    
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    # Test all systems
    print("\n1. Testing Vector Memory RAG...")
    from src.memory.vector_rag import VectorRAGMemory
    vector = VectorRAGMemory(embedder_type='tfidf', vector_store_type='inmemory', llm_provider='mock')
    vector.load(catalog, profile, rules)
    vector_results = vector.recall_course("programming", k=5)
    print(f"   Found: {len(vector_results)} courses")
    
    print("\n2. Testing Structured Memory RAG...")
    from src.memory.structured_rag import StructuredRAGMemory
    structured = StructuredRAGMemory(llm_provider='mock')
    structured.load(catalog, profile, rules)
    structured_results = structured.recall_course("programming", k=5)
    print(f"   Found: {len(structured_results)} courses")
    
    print("\n3. Testing Reflective Memory RAG...")
    reflective = ReflectiveRAGMemory(llm_provider='mock')
    reflective.load(catalog, profile, rules)
    reflective_results = reflective.recall_course("programming", k=5, mode='hybrid')
    print(f"   Found: {len(reflective_results)} courses")
    
    # Compare features
    print("\n4. Feature comparison:")
    print(f"   {'Feature':<30} {'Vector':<10} {'Structured':<12} {'Reflective':<12}")
    print(f"   {'-'*30} {'-'*10} {'-'*12} {'-'*12}")
    print(f"   {'Semantic Search':<30} {'✅':<10} {'❌':<12} {'✅':<12}")
    print(f"   {'SQL Queries':<30} {'❌':<10} {'✅':<12} {'✅':<12}")
    print(f"   {'Natural Language to SQL':<30} {'❌':<10} {'✅':<12} {'✅':<12}")
    print(f"   {'Self-Reflection':<30} {'❌':<10} {'❌':<12} {'✅':<12}")
    print(f"   {'Self-Repair':<30} {'❌':<10} {'❌':<12} {'✅':<12}")
    print(f"   {'LLM Augmentation':<30} {'✅':<10} {'✅':<12} {'✅✅':<12}")
    
    print("\n✅ Comparison demo complete!")


def main():
    """Run all demos"""
    print("\n" + "🧠" * 40)
    print("Reflective Memory RAG Pipeline - Complete Demonstration")
    print("Most Advanced Memory System: Vector + Structured + Reflection + Repair")
    print("🧠" * 40)
    
    try:
        demo_basic_usage()
        demo_self_reflection()
        demo_self_repair()
        demo_llm_powered_features()
        demo_hybrid_querying()
        demo_comprehensive_statistics()
        demo_comparison()
        
        print("\n" + "=" * 80)
        print("🎉 All demos completed successfully!")
        print("=" * 80)
        print("\nKey Features Demonstrated:")
        print("✅ Vector RAG: Semantic search and embeddings")
        print("✅ Structured RAG: SQL database and natural language queries")
        print("✅ Self-Reflection: Automatic violation detection")
        print("✅ Self-Repair: Intelligent plan correction")
        print("✅ LLM Augmentation: Enhanced analysis and suggestions")
        print("\nNext steps:")
        print("1. Try with real LLM providers (OpenAI, Anthropic) for best results")
        print("2. Use sentence-transformers for better semantic search")
        print("3. Enable LLM features for intelligent reflection and repair")
        print("4. Integrate into CourseBench experiments")
        
    except Exception as e:
        print(f"\n❌ Error in demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

