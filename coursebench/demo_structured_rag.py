"""
Demonstration of Structured Memory RAG Pipeline
Shows SQL-based data ingestion and natural language query generation
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.memory.structured_rag import StructuredRAGMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements


def demo_basic_usage():
    """Demonstrate basic Structured RAG usage"""
    print("=" * 80)
    print("DEMO 1: Basic Structured RAG Memory Usage")
    print("=" * 80)
    
    # Generate sample data
    print("\n1. Generating sample course catalog...")
    catalog = generate_catalog(n=100, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"   Generated {len(catalog)} courses")
    print(f"   Student has taken: {len(profile.taken)} courses")
    
    # Initialize Structured RAG Memory
    print("\n2. Initializing Structured RAG Memory...")
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    memory = StructuredRAGMemory(llm_provider=llm_provider, llm_kwargs=llm_kwargs)
    
    # Load data
    print("\n3. Loading data into SQL database...")
    memory.load(catalog, profile, rules)
    
    stats = memory.get_stats()
    print(f"   Stats: {stats}")
    
    # Test SQL search
    print("\n4. Testing SQL-based course search...")
    queries = [
        ("programming", "Text search for 'programming'"),
        ("CS", "Text search for 'CS'"),
        ("MATH", "Text search for 'MATH'")
    ]
    
    for query, description in queries:
        courses = memory.recall_course(query, k=3)
        print(f"\n   {description}")
        print(f"   Found courses: {courses[:3]}")
        for cid in courses[:3]:
            if cid in memory.by_id:
                course = memory.by_id[cid]
                print(f"      - {cid}: {course.name}")
    
    print("\n✅ Basic usage demo complete!")


def demo_custom_sql_queries():
    """Demonstrate custom SQL queries"""
    print("\n" + "=" * 80)
    print("DEMO 2: Custom SQL Queries")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    memory = StructuredRAGMemory(llm_provider=llm_provider, llm_kwargs=llm_kwargs)
    memory.load(catalog, profile, None)
    
    # Execute custom SQL queries
    print("\n2. Executing custom SQL queries...")
    
    queries = [
        ("SELECT * FROM courses WHERE dept = 'CS' LIMIT 5", "All CS courses"),
        ("SELECT * FROM courses WHERE credits >= 4 LIMIT 5", "Courses with 4+ credits"),
        ("SELECT DISTINCT dept FROM courses", "All departments"),
        ("""SELECT c.id, c.name, COUNT(p.req_id) as prereq_count
            FROM courses c
            LEFT JOIN prereqs p ON c.id = p.course_id
            GROUP BY c.id
            HAVING prereq_count > 0
            LIMIT 5""", "Courses with prerequisites")
    ]
    
    for sql, description in queries:
        print(f"\n   {description}:")
        print(f"   SQL: {sql[:80]}...")
        try:
            results = memory.execute_sql(sql)
            print(f"   Results: {len(results)} rows")
            if results:
                print(f"   First row: {results[0]}")
        except Exception as e:
            print(f"   Error: {e}")
    
    print("\n✅ Custom SQL demo complete!")


def demo_natural_language_queries():
    """Demonstrate natural language to SQL conversion"""
    print("\n" + "=" * 80)
    print("DEMO 3: Natural Language to SQL (LLM-Powered)")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory with mock LLM...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    memory = StructuredRAGMemory(llm_provider=llm_provider, llm_kwargs=llm_kwargs)
    memory.load(catalog, profile, None)
    
    # Ask natural language questions
    print("\n2. Converting natural language to SQL...")
    
    questions = [
        "Show me all CS courses",
        "What math courses are available?",
        "List courses with no prerequisites",
        "Which courses has the student taken?"
    ]
    
    for question in questions:
        print(f"\n   Q: {question}")
        try:
            result = memory.recall_course_with_nl(question, k=5)
            print(f"   Generated SQL: {result.query.sql_query}")
            print(f"   Found {result.row_count} results")
            if result.results:
                print(f"   First result: {result.results[0]}")
        except Exception as e:
            print(f"   Error: {e}")
    
    print("\n✅ Natural language query demo complete!")


def demo_question_answering():
    """Demonstrate question answering with LLM augmentation"""
    print("\n" + "=" * 80)
    print("DEMO 4: Question Answering with LLM Augmentation")
    print("=" * 80)
    
    # Setup
    print("\n1. Setting up memory...")
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    memory = StructuredRAGMemory(llm_provider=llm_provider, llm_kwargs=llm_kwargs)
    memory.load(catalog, profile, None)
    
    # Ask questions
    print("\n2. Asking questions with LLM augmentation...")
    
    questions = [
        "What programming courses are available?",
        "How many CS courses are in the catalog?",
        "What are the prerequisites for advanced courses?",
        "Which courses can I take with no prerequisites?"
    ]
    
    for question in questions:
        print(f"\n   Q: {question}")
        try:
            result = memory.ask_question(question)
            print(f"   SQL: {result.query.sql_query}")
            print(f"   Results: {result.row_count} rows")
            if result.augmented_response:
                print(f"   A: {result.augmented_response[:200]}...")
        except Exception as e:
            print(f"   Error: {e}")
    
    print("\n✅ Question answering demo complete!")


def demo_multi_format_ingestion():
    """Demonstrate ingesting from multiple formats"""
    print("\n" + "=" * 80)
    print("DEMO 5: Multi-Format Data Ingestion")
    print("=" * 80)
    
    # Initialize memory
    print("\n1. Initializing memory...")
    from src.core.llm_detector import get_optimal_llm_config
    llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
    memory = StructuredRAGMemory(llm_provider=llm_provider, llm_kwargs=llm_kwargs)
    
    # Load from dict list (simulating CSV/JSON)
    print("\n2. Loading data from dict list...")
    course_data = [
        {"id": "CS101", "name": "Intro to Programming", "dept": "CS", "number": "101", "credits": "3"},
        {"id": "CS201", "name": "Data Structures", "dept": "CS", "number": "201", "credits": "4"},
        {"id": "MATH101", "name": "Calculus I", "dept": "MATH", "number": "101", "credits": "4"}
    ]
    
    loader = memory.parser.loader
    count = loader.load_from_dict_list(course_data, 'custom_courses')
    print(f"   Loaded {count} courses")
    
    # Show schema
    print("\n3. Database schema:")
    schema = memory.get_schema_info()
    for table, columns in schema.items():
        print(f"   Table '{table}': {columns}")
    
    # Query the custom table
    print("\n4. Querying custom table...")
    results = memory.execute_sql("SELECT * FROM custom_courses")
    print(f"   Found {len(results)} rows")
    for row in results:
        print(f"   - {row}")
    
    print("\n✅ Multi-format ingestion demo complete!")


def demo_comparison_with_original():
    """Compare with original Structured Memory"""
    print("\n" + "=" * 80)
    print("DEMO 6: Comparison with Original Structured Memory")
    print("=" * 80)
    
    catalog = generate_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    
    # Original Structured Memory
    print("\n1. Testing original Structured Memory...")
    from src.memory.structured import StructuredMemory
    original = StructuredMemory()
    original.load(catalog, profile, None)
    
    original_results = original.recall_course("programming", k=5)
    print(f"   Original results: {original_results[:5]}")
    
    # New Structured RAG Memory
    print("\n2. Testing new Structured RAG Memory...")
    rag = StructuredRAGMemory(llm_provider='mock')
    rag.load(catalog, profile, None)
    
    rag_results = rag.recall_course("programming", k=5)
    print(f"   RAG results: {rag_results[:5]}")
    
    # Compare
    print("\n3. Comparison:")
    print(f"   Original count: {len(original_results)}")
    print(f"   RAG count: {len(rag_results)}")
    print(f"   Overlap: {len(set(original_results[:5]) & set(rag_results[:5]))} courses")
    
    # Test RAG-specific features
    print("\n4. Testing RAG-specific features (not available in original):")
    
    # Custom SQL
    print("   a) Custom SQL query:")
    custom_results = rag.recall_course_with_sql("SELECT id FROM courses WHERE dept = 'CS'", k=3)
    print(f"      Found {len(custom_results)} CS courses: {custom_results[:3]}")
    
    # Natural language
    print("   b) Natural language query:")
    nl_result = rag.recall_course_with_nl("Show me all math courses")
    print(f"      Generated SQL: {nl_result.query.sql_query}")
    print(f"      Found {nl_result.row_count} courses")
    
    # Schema info
    print("   c) Schema information:")
    schema = rag.get_schema_info()
    print(f"      Tables: {list(schema.keys())}")
    
    print("\n✅ Comparison demo complete!")


def main():
    """Run all demos"""
    print("\n" + "🗄️" * 40)
    print("Structured Memory RAG Pipeline - Complete Demonstration")
    print("🗄️" * 40)
    
    try:
        demo_basic_usage()
        demo_custom_sql_queries()
        demo_natural_language_queries()
        demo_question_answering()
        demo_multi_format_ingestion()
        demo_comparison_with_original()
        
        print("\n" + "=" * 80)
        print("🎉 All demos completed successfully!")
        print("=" * 80)
        print("\nNext steps:")
        print("1. Try with real LLM providers (OpenAI, Anthropic) for better SQL generation")
        print("2. Ingest your own data from CSV/JSON/SQL files")
        print("3. Create custom SQL queries for complex analyses")
        print("4. Use natural language queries for intuitive data access")
        
    except Exception as e:
        print(f"\n❌ Error in demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

