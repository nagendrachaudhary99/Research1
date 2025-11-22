#!/usr/bin/env python3
"""
Interactive RAG Systems Comparison Tool
Compare Vector, Structured, and Reflective Memory side-by-side
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Use working vector memory instead of RAG version that requires numpy
try:
    from src.memory.vector_rag import VectorRAGMemory
    VECTOR_RAG_AVAILABLE = True
except ImportError:
    from src.memory.simple_vector import SimpleVectorMemory as VectorRAGMemory
    VECTOR_RAG_AVAILABLE = False
try:
    from src.memory.structured_rag import StructuredRAGMemory
    STRUCTURED_RAG_AVAILABLE = True
except ImportError:
    from src.memory.structured import StructuredMemory as StructuredRAGMemory
    STRUCTURED_RAG_AVAILABLE = False

try:
    from src.memory.reflective_rag import ReflectiveRAGMemory
    REFLECTIVE_RAG_AVAILABLE = True
except ImportError:
    from src.memory.reflective import ReflectiveMemory as ReflectiveRAGMemory
    REFLECTIVE_RAG_AVAILABLE = False
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from typing import Dict, Any, List
import time


class RAGComparison:
    """Interactive tool to compare all three RAG systems"""
    
    def __init__(self, catalog_size: int = 100):
        print("🎯 RAG Systems Comparison Tool - CourseBench")
        print("Initializing memory systems...")
        
        # Generate test data
        self.catalog = generate_catalog(n=catalog_size, seed=42)
        self.profile = sample_student_profile(self.catalog, seed=42)
        self.rules = degree_requirements()
        
        # Get optimal LLM configuration
        from src.core.llm_detector import get_optimal_llm_config
        llm_provider, llm_kwargs, embedder_kwargs = get_optimal_llm_config()
        
        embedder_type = 'openai' if llm_provider == 'openai' else 'tfidf'
        
        # Initialize all three systems
        if VECTOR_RAG_AVAILABLE:
            self.vector_memory = VectorRAGMemory(
                embedder_type=embedder_type,
                vector_store_type='inmemory',
                llm_provider=llm_provider,
                embedder_kwargs=embedder_kwargs,
                llm_kwargs=llm_kwargs
            )
        else:
            # Use simple vector memory as fallback
            self.vector_memory = VectorRAGMemory()
        self.vector_memory.load(self.catalog, self.profile, self.rules)
        
        if STRUCTURED_RAG_AVAILABLE:
            self.structured_memory = StructuredRAGMemory(
                llm_provider=llm_provider,
                llm_kwargs=llm_kwargs
            )
        else:
            self.structured_memory = StructuredRAGMemory()
        self.structured_memory.load(self.catalog, self.profile, self.rules)
        
        if REFLECTIVE_RAG_AVAILABLE:
            self.reflective_memory = ReflectiveRAGMemory(
                embedder_type=embedder_type,
                vector_store_type='inmemory',
                llm_provider=llm_provider,
                embedder_kwargs=embedder_kwargs,
                llm_kwargs=llm_kwargs
            )
        else:
            self.reflective_memory = ReflectiveRAGMemory()
        self.reflective_memory.load(self.catalog, self.profile, self.rules)
        
        print("✅ All systems ready")
        
        # Store comparison results
        self.comparison_history = []
    
    def compare_search(self, query: str, k: int = 5) -> Dict[str, Any]:
        """Compare search results across all three systems"""
        print(f"\n{'='*80}")
        print(f"🔍 Query: '{query}'")
        print(f"{'='*80}\n")
        
        results = {
            'query': query,
            'timestamp': time.time()
        }
        
        # Vector Memory
        print("1️⃣  VECTOR MEMORY (Semantic Search)")
        print("-" * 80)
        start = time.time()
        vector_results = self.vector_memory.recall_course(query, k=k)
        vector_time = time.time() - start
        
        print(f"⏱️  Time: {vector_time:.4f}s")
        print(f"📊 Found: {len(vector_results)} courses")
        if vector_results:
            print("📝 Results:")
            for i, course_id in enumerate(vector_results[:k], 1):
                course = self.vector_memory.by_id.get(course_id)
                if course:
                    print(f"   {i}. {course_id}: {course.name} ({course.dept}{course.number})")
        else:
            print("   ❌ No results found")
        
        results['vector'] = {
            'results': vector_results[:k],
            'count': len(vector_results),
            'time': vector_time
        }
        
        # Structured Memory
        print(f"\n2️⃣  STRUCTURED MEMORY (SQL Database)")
        print("-" * 80)
        start = time.time()
        structured_results = self.structured_memory.recall_course(query, k=k)
        structured_time = time.time() - start
        
        print(f"⏱️  Time: {structured_time:.4f}s")
        print(f"📊 Found: {len(structured_results)} courses")
        if structured_results:
            print("📝 Results:")
            for i, course_id in enumerate(structured_results[:k], 1):
                course = self.structured_memory.by_id.get(course_id)
                if course:
                    print(f"   {i}. {course_id}: {course.name} ({course.dept}{course.number})")
        else:
            print("   ❌ No results found")
        
        results['structured'] = {
            'results': structured_results[:k],
            'count': len(structured_results),
            'time': structured_time
        }
        
        # Reflective Memory
        print(f"\n3️⃣  REFLECTIVE MEMORY (Hybrid: Vector + SQL)")
        print("-" * 80)
        start = time.time()
        reflective_results = self.reflective_memory.recall_course(query, k=k, mode='hybrid')
        reflective_time = time.time() - start
        
        print(f"⏱️  Time: {reflective_time:.4f}s")
        print(f"📊 Found: {len(reflective_results)} courses")
        if reflective_results:
            print("📝 Results:")
            for i, course_id in enumerate(reflective_results[:k], 1):
                course = self.reflective_memory.vector_memory.by_id.get(course_id)
                if course:
                    print(f"   {i}. {course_id}: {course.name} ({course.dept}{course.number})")
        else:
            print("   ❌ No results found")
        
        results['reflective'] = {
            'results': reflective_results[:k],
            'count': len(reflective_results),
            'time': reflective_time
        }
        
        # Analysis
        print(f"\n{'='*80}")
        print("📊 COMPARISON ANALYSIS")
        print(f"{'='*80}")
        
        # Overlap analysis
        vector_set = set(vector_results[:k])
        structured_set = set(structured_results[:k])
        reflective_set = set(reflective_results[:k])
        
        all_results = vector_set | structured_set | reflective_set
        
        print(f"\n🔢 Results Overlap:")
        print(f"   Vector ∩ Structured: {len(vector_set & structured_set)} courses")
        print(f"   Vector ∩ Reflective: {len(vector_set & reflective_set)} courses")
        print(f"   Structured ∩ Reflective: {len(structured_set & reflective_set)} courses")
        print(f"   All three agree: {len(vector_set & structured_set & reflective_set)} courses")
        
        print(f"\n⚡ Performance:")
        times = [
            ('Vector', vector_time),
            ('Structured', structured_time),
            ('Reflective', reflective_time)
        ]
        fastest = min(times, key=lambda x: x[1])
        print(f"   Fastest: {fastest[0]} ({fastest[1]:.4f}s)")
        
        print(f"\n🏆 Recommendation:")
        self._print_recommendation(query, results)
        
        self.comparison_history.append(results)
        return results
    
    def _print_recommendation(self, query: str, results: Dict[str, Any]):
        """Provide intelligent recommendation based on results"""
        vector_count = results['vector']['count']
        structured_count = results['structured']['count']
        reflective_count = results['reflective']['count']
        
        # Check if query contains SQL-like keywords
        sql_keywords = ['all', 'count', 'how many', 'list', 'show', 'credits', 'prerequisites']
        is_sql_like = any(kw in query.lower() for kw in sql_keywords)
        
        # Check if query is semantic/fuzzy
        semantic_keywords = ['similar', 'like', 'about', 'related', 'recommend']
        is_semantic = any(kw in query.lower() for kw in semantic_keywords)
        
        if is_sql_like and structured_count > 0:
            print("   ✅ Best: STRUCTURED MEMORY")
            print("      Reason: Query requires precise database lookup")
        elif is_semantic and vector_count > 0:
            print("   ✅ Best: VECTOR MEMORY")
            print("      Reason: Query requires semantic/meaning-based search")
        elif reflective_count > max(vector_count, structured_count):
            print("   ✅ Best: REFLECTIVE MEMORY")
            print("      Reason: Hybrid approach found more relevant results")
        elif reflective_count > 0:
            print("   ✅ Best: REFLECTIVE MEMORY")
            print("      Reason: Combines benefits of both systems")
        else:
            print("   ⚠️  All systems found limited results for this query")
    
    def test_reflection(self, plan: List[str]) -> Dict[str, Any]:
        """Test reflection and repair capabilities (Reflective only)"""
        print(f"\n{'='*80}")
        print(f"🧠 Testing Self-Reflection & Self-Repair")
        print(f"{'='*80}\n")
        
        print(f"📝 Test plan: {plan}\n")
        
        print("1️⃣  VECTOR MEMORY")
        print("-" * 80)
        print("❌ No reflection capability")
        
        print("\n2️⃣  STRUCTURED MEMORY")
        print("-" * 80)
        print("❌ No reflection capability")
        
        print("\n3️⃣  REFLECTIVE MEMORY")
        print("-" * 80)
        
        # Reflection
        print("🔍 Performing self-reflection...")
        reflection = self.reflective_memory.self_reflect(plan, use_llm=False)
        
        total_violations = sum(len(v) for v in reflection.get('violations', {}).values())
        print(f"✅ Found {total_violations} violations:\n")
        
        for vtype, violations in reflection.get('violations', {}).items():
            if violations:
                print(f"   {vtype.upper()}: {len(violations)}")
                for v in violations:
                    print(f"      - {v}")
        
        if total_violations > 0:
            print(f"\n🔧 Attempting self-repair...")
            repaired_plan, report = self.reflective_memory.self_repair(
                reflection['violations'],
                use_llm=False
            )
            
            remaining = sum(len(v) for v in report['remaining_violations'].values())
            fixed = report['total_violations_fixed']
            
            print(f"   Fixed: {fixed} violations")
            print(f"   Remaining: {remaining} violations")
            print(f"   Success: {'✅ Yes' if report['success'] else '❌ No'}")
            print(f"   Final plan: {repaired_plan}")
        else:
            print("\n✅ Plan is valid - no repairs needed!")
            repaired_plan = plan
            report = {'success': True}
        
        print(f"\n{'='*80}")
        print("🏆 WINNER: REFLECTIVE MEMORY")
        print("   Only system with self-reflection and self-repair capabilities!")
        print(f"{'='*80}")
        
        return {
            'reflection': reflection,
            'repair': report if total_violations > 0 else None,
            'final_plan': repaired_plan
        }
    
    def interactive_mode(self):
        """Run interactive comparison mode"""
        print(f"\n{'='*80}")
        print("🎮 INTERACTIVE MODE")
        print(f"{'='*80}")
        print("\nAvailable commands:")
        print("  search <query>     - Compare search across all systems")
        print("  test <courses>     - Test reflection on a plan (e.g., 'test CS101,CS201,CS301')")
        print("  examples           - Show example queries")
        print("  stats              - Show system statistics")
        print("  history            - Show comparison history")
        print("  help               - Show this help")
        print("  quit               - Exit")
        print(f"\n{'='*80}\n")
        
        while True:
            try:
                user_input = input("RAG> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Thanks for using RAG Comparison Tool!")
                    break
                
                elif user_input.lower() == 'help':
                    self.show_help()
                
                elif user_input.lower() == 'examples':
                    self.show_examples()
                
                elif user_input.lower() == 'stats':
                    self.show_stats()
                
                elif user_input.lower() == 'history':
                    self.show_history()
                
                elif user_input.lower().startswith('search '):
                    query = user_input[7:].strip()
                    if query:
                        self.compare_search(query)
                    else:
                        print("❌ Please provide a search query")
                
                elif user_input.lower().startswith('test '):
                    courses = user_input[5:].strip()
                    if courses:
                        plan = [c.strip() for c in courses.split(',')]
                        self.test_reflection(plan)
                    else:
                        print("❌ Please provide courses (e.g., 'test CS101,CS201')")
                
                else:
                    # Assume it's a search query
                    self.compare_search(user_input)
            
            except KeyboardInterrupt:
                print("\n\n👋 Thanks for using RAG Comparison Tool!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def show_help(self):
        """Show help information"""
        print(f"\n{'='*80}")
        print("📖 HELP")
        print(f"{'='*80}")
        print("\n🔍 SEARCH QUERIES:")
        print("   Just type your question naturally:")
        print("   - 'programming courses'")
        print("   - 'advanced math with no prerequisites'")
        print("   - 'all CS courses'")
        print("\n🧠 REFLECTION TESTS:")
        print("   Use 'test' command with comma-separated course IDs:")
        print("   - 'test CS101,CS201,CS301'")
        print("   - 'test MATH140,MATH140' (test duplicate detection)")
        print("\n📊 OTHER COMMANDS:")
        print("   - examples: Show example queries")
        print("   - stats: System statistics")
        print("   - history: View comparison history")
        print(f"{'='*80}\n")
    
    def show_examples(self):
        """Show example queries"""
        print(f"\n{'='*80}")
        print("💡 EXAMPLE QUERIES")
        print(f"{'='*80}")
        print("\n🔍 Semantic Queries (Best for Vector/Reflective):")
        print("   - 'programming courses'")
        print("   - 'machine learning and AI'")
        print("   - 'database systems'")
        print("\n📊 Structured Queries (Best for Structured/Reflective):")
        print("   - 'CS courses'")
        print("   - 'MATH courses'")
        print("   - 'all courses'")
        print("\n🧠 Reflection Tests (Only Reflective):")
        print("   - 'test CS101,CS201' (valid plan)")
        print("   - 'test CS101,CS101' (duplicate detection)")
        print("   - Get course IDs first with 'CS courses' then test")
        print(f"{'='*80}\n")
    
    def show_stats(self):
        """Show system statistics"""
        print(f"\n{'='*80}")
        print("📊 SYSTEM STATISTICS")
        print(f"{'='*80}")
        
        print(f"\n📚 Data:")
        print(f"   Total courses: {len(self.catalog)}")
        print(f"   Courses taken: {len(self.profile.taken)}")
        
        print(f"\n1️⃣  Vector Memory:")
        stats = self.vector_memory.get_stats()
        print(f"   Vector store count: {stats.get('vector_store_count', 0)}")
        print(f"   Embedding dimension: {stats.get('embedding_dimension', 0)}")
        
        print(f"\n2️⃣  Structured Memory:")
        stats = self.structured_memory.get_stats()
        print(f"   Database tables: {stats.get('database_tables', 0)}")
        print(f"   Tables: {', '.join(stats.get('tables', []))}")
        
        print(f"\n3️⃣  Reflective Memory:")
        stats = self.reflective_memory.get_stats()
        print(f"   Total reflections: {stats.get('total_reflections', 0)}")
        print(f"   Violations found: {stats.get('total_violations_found', 0)}")
        print(f"   Violations fixed: {stats.get('total_violations_fixed', 0)}")
        
        print(f"\n📈 Comparisons run: {len(self.comparison_history)}")
        print(f"{'='*80}\n")
    
    def show_history(self):
        """Show comparison history"""
        print(f"\n{'='*80}")
        print("📜 COMPARISON HISTORY")
        print(f"{'='*80}\n")
        
        if not self.comparison_history:
            print("No comparisons yet. Try a search query!")
        else:
            for i, result in enumerate(self.comparison_history[-10:], 1):
                print(f"{i}. '{result['query']}'")
                print(f"   Vector: {result['vector']['count']} results ({result['vector']['time']:.4f}s)")
                print(f"   Structured: {result['structured']['count']} results ({result['structured']['time']:.4f}s)")
                print(f"   Reflective: {result['reflective']['count']} results ({result['reflective']['time']:.4f}s)")
                print()
        
        print(f"{'='*80}\n")
    
    def run_preset_comparisons(self):
        """Run preset comparison scenarios"""
        print(f"\n{'='*80}")
        print("🎯 PRESET COMPARISON SCENARIOS")
        print(f"{'='*80}\n")
        
        scenarios = [
            {
                'name': 'Semantic Search',
                'query': 'programming courses',
                'description': 'Tests semantic understanding'
            },
            {
                'name': 'Department Search',
                'query': 'CS courses',
                'description': 'Tests structured lookup'
            },
            {
                'name': 'Complex Query',
                'query': 'advanced computer science',
                'description': 'Tests hybrid capabilities'
            }
        ]
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"\n{'─'*80}")
            print(f"Scenario {i}/{len(scenarios)}: {scenario['name']}")
            print(f"Description: {scenario['description']}")
            print(f"{'─'*80}")
            
            self.compare_search(scenario['query'])
            
            if i < len(scenarios):
                input("\nPress Enter to continue to next scenario...")
        
        # Reflection test
        print(f"\n{'─'*80}")
        print(f"Scenario {len(scenarios)+1}/{len(scenarios)+1}: Self-Reflection & Repair")
        print(f"Description: Tests self-correction capabilities")
        print(f"{'─'*80}")
        
        # Get some CS courses for testing
        cs_courses = [c.id for c in self.catalog if c.dept == 'CS'][:3]
        if len(cs_courses) >= 2:
            # Create problematic plan with duplicate
            test_plan = [cs_courses[0], cs_courses[1], cs_courses[0]]
            self.test_reflection(test_plan)


def main():
    """Main entry point"""
    import sys
    
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║               🎯 RAG SYSTEMS COMPARISON TOOL - CourseBench                   ║
║                                                                              ║
║  Compare Vector, Structured, and Reflective Memory RAG systems side-by-side ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("\nSelect mode:")
    print("  1. Interactive mode (you ask questions)")
    print("  2. Preset scenarios (automatic comparison)")
    print("  3. Both (preset first, then interactive)")
    
    while True:
        choice = input("\nYour choice (1/2/3): ").strip()
        if choice in ['1', '2', '3']:
            break
        print("❌ Invalid choice. Please enter 1, 2, or 3")
    
    # Initialize comparison tool
    comparison = RAGComparison(catalog_size=100)
    
    if choice == '2':
        comparison.run_preset_comparisons()
        print("\n✅ All preset scenarios completed!")
    elif choice == '3':
        comparison.run_preset_comparisons()
        print("\n✅ Preset scenarios completed!")
        input("\nPress Enter to start interactive mode...")
        comparison.interactive_mode()
    else:
        comparison.interactive_mode()


if __name__ == "__main__":
    main()

