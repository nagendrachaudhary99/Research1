"""
Demonstration of Vector Memory RAG Pipeline
Shows complete data ingestion and query retrieval workflow
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.memory.vector_rag import VectorRAGMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements


def demo_basic_usage():
    """Demonstrate basic Vector RAG usage"""
    print("=" * 80)
    print("DEMO 1: Basic Vector RAG Memory Usage")
    print("=" * 80)
    
    # Generate sample data
    print("\n1. Generating sample course catalog...")
    catalog = generate_catalog(n=100, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"   Generated {len(catalog)} courses")
    print(f"   Student has taken: {len(profile.taken)} courses")
    
    # Initialize Vector RAG Memory
    print("\n2. Initializing Vector RAG Memory...")
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    embedder_type = 'openai' if llm_provider == 'openai' else 'tfidf'
    
    memory = VectorRAGMemory(
        embedder_type=embedder_type,
        vector_store_type='inmemory',
        llm_provider=llm_provider,
        embedder_kwargs=embedder_kwargs,
        llm_kwargs=llm_kwargs,
        top_k=5
    )
    
    # Load data
    print("\n3. Loading data into memory...")
    memory.load(catalog, profile, rules)
    
    stats = memory.get_stats()
    print(f"   Stats: {stats}")
    
    # Test semantic search
    print("\n4. Testing semantic course search...")
    queries = [
        "programming courses",
        "mathematics and statistics",
        "database systems",
        "advanced computer science"
    ]
    
    for query in queries:
        courses = memory.recall_course(query, k=3)
        print(f"\n   Query: '{query}'")
        print(f"   Found courses: {courses[:3]}")
        for cid in courses[:3]:
            course = memory.by_id[cid]
            print(f"      - {cid}: {course.name} ({course.dept}{course.number})")
    
    print("\n✅ Basic usage demo complete!")


def demo_llm_augmented():
    """Demonstrate LLM-augmented retrieval"""
    print("\n" + "=" * 80)
    print("DEMO 2: LLM-Augmented Course Retrieval")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    memory = VectorRAGMemory(
        embedder_type='tfidf',
        vector_store_type='inmemory',
        llm_provider='mock'
    )
    memory.load(catalog, profile, None)
    
    # Ask questions
    print("\n2. Asking questions with LLM augmentation...")
    questions = [
        "What programming courses are available?",
        "What are the prerequisites for advanced CS courses?",
        "Which math courses should I take first?",
        "What courses can I take with no prerequisites?"
    ]
    
    for question in questions:
        print(f"\n   Q: {question}")
        response = memory.ask_question(question)
        print(f"   Retrieved {len(response.context.retrieved_texts)} relevant courses")
        print(f"   Top course: {response.context.metadata[0].get('course_id', 'N/A')}")
        print(f"   A: {response.response[:200]}...")
    
    print("\n✅ LLM-augmented demo complete!")


def demo_multi_format_ingestion():
    """Demonstrate ingesting from multiple formats"""
    print("\n" + "=" * 80)
    print("DEMO 3: Multi-Format Data Ingestion")
    print("=" * 80)
    
    # Initialize memory
    print("\n1. Initializing memory...")
    memory = VectorRAGMemory(
        embedder_type='tfidf',
        vector_store_type='inmemory',
        llm_provider='mock'
    )
    
    # Ingest from text list
    print("\n2. Ingesting from text list...")
    course_texts = [
        "CS101: Introduction to Programming. Learn Python basics, data types, control flow. Prerequisites: None. Credits: 3",
        "CS201: Data Structures. Arrays, linked lists, trees, graphs. Prerequisites: CS101. Credits: 4",
        "CS301: Algorithms. Sorting, searching, dynamic programming. Prerequisites: CS201, MATH201. Credits: 4",
        "MATH101: Calculus I. Limits, derivatives, integrals. Prerequisites: None. Credits: 4",
        "MATH201: Linear Algebra. Vectors, matrices, eigenvalues. Prerequisites: MATH101. Credits: 3",
        "STAT101: Statistics. Probability, distributions, hypothesis testing. Prerequisites: MATH101. Credits: 3"
    ]
    
    count = memory.ingestion.ingest_text_list(course_texts, source='manual_entry')
    print(f"   Ingested {count} courses from text list")
    
    # Show what was ingested
    print("\n3. Memory statistics:")
    stats = memory.ingestion.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Test retrieval
    print("\n4. Testing retrieval on ingested data...")
    context = memory.retrieval.retrieve("What courses teach programming?", k=3)
    print(f"   Found {len(context.retrieved_texts)} relevant documents")
    for i, (text, score) in enumerate(zip(context.retrieved_texts, context.scores)):
        print(f"   {i+1}. (score: {score:.3f}) {text[:80]}...")
    
    print("\n✅ Multi-format ingestion demo complete!")


def demo_advanced_features():
    """Demonstrate advanced features"""
    print("\n" + "=" * 80)
    print("DEMO 4: Advanced Features")
    print("=" * 80)
    
    # Initialize with different embedders (if available)
    print("\n1. Testing different configurations...")
    
    configs = [
        {'embedder_type': 'tfidf', 'vector_store_type': 'inmemory', 'name': 'TF-IDF + In-Memory'},
        # Uncomment if you have these libraries installed:
        # {'embedder_type': 'sentence-transformer', 'vector_store_type': 'faiss', 
        #  'embedder_kwargs': {'model_name': 'all-MiniLM-L6-v2'}, 'name': 'Sentence Transformer + FAISS'},
    ]
    
    catalog = generate_catalog(n=30, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    for config in configs:
        name = config.pop('name')
        print(f"\n   Testing: {name}")
        try:
            memory = VectorRAGMemory(**config)
            memory.load(catalog, profile, None)
            
            # Quick test
            courses = memory.recall_course("programming", k=3)
            print(f"      ✅ Found {len(courses)} courses")
            print(f"      Courses: {courses}")
        except Exception as e:
            print(f"      ⚠️  Skipped: {e}")
    
    # Test saving and loading
    print("\n2. Testing save/load...")
    memory = VectorRAGMemory(embedder_type='tfidf', vector_store_type='inmemory')
    memory.load(catalog, profile, None)
    
    save_path = "/tmp/coursebench_vector_rag_test"
    memory.save(save_path)
    print(f"   Saved to {save_path}")
    
    # Load back
    memory2 = VectorRAGMemory(embedder_type='tfidf', vector_store_type='inmemory')
    memory2.load_state(save_path)
    print(f"   Loaded successfully")
    
    # Verify
    courses1 = memory.recall_course("database", k=3)
    courses2 = memory2.recall_course("database", k=3)
    print(f"   Original: {courses1}")
    print(f"   Loaded: {courses2}")
    
    print("\n✅ Advanced features demo complete!")


def demo_comparison_with_original():
    """Compare with original Vector Memory"""
    print("\n" + "=" * 80)
    print("DEMO 5: Comparison with Original Vector Memory")
    print("=" * 80)
    
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    # Original Vector Memory
    print("\n1. Testing original Vector Memory...")
    from src.memory.vector import VectorMemory
    original = VectorMemory()
    original.load(catalog, profile, None)
    
    original_results = original.recall_course("programming courses", k=5)
    print(f"   Original results: {original_results[:5]}")
    
    # New Vector RAG Memory
    print("\n2. Testing new Vector RAG Memory...")
    rag = VectorRAGMemory(embedder_type='tfidf', vector_store_type='inmemory')
    rag.load(catalog, profile, None)
    
    rag_results = rag.recall_course("programming courses", k=5)
    print(f"   RAG results: {rag_results[:5]}")
    
    # Compare
    print("\n3. Comparison:")
    print(f"   Original count: {len(original_results)}")
    print(f"   RAG count: {len(rag_results)}")
    print(f"   Overlap: {len(set(original_results[:5]) & set(rag_results[:5]))} courses")
    
    print("\n✅ Comparison demo complete!")


def main():
    """Run all demos"""
    print("\n" + "🎓" * 40)
    print("Vector Memory RAG Pipeline - Complete Demonstration")
    print("🎓" * 40)
    
    try:
        demo_basic_usage()
        demo_llm_augmented()
        demo_multi_format_ingestion()
        demo_advanced_features()
        demo_comparison_with_original()
        
        print("\n" + "=" * 80)
        print("🎉 All demos completed successfully!")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Try with real LLM providers (OpenAI, Anthropic)")
        print("2. Install sentence-transformers for better embeddings")
        print("3. Use FAISS or ChromaDB for larger datasets")
        print("4. Ingest your own course data from CSV/PDF/Database")
        
    except Exception as e:
        print(f"\n❌ Error in demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

