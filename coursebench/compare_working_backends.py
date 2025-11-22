#!/usr/bin/env python3
"""
Working Backend Comparison Tool
Uses backends that don't require external dependencies
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.memory.none import NoneMemory
from src.memory.simple_vector import SimpleVectorMemory
from src.memory.structured import StructuredMemory
from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from typing import Dict, Any, List
import time


class WorkingBackendComparison:
    """Compare memory backends that work without external dependencies"""
    
    def __init__(self, catalog_size: int = 50):
        print("🎯 Working Backend Comparison Tool - CourseBench")
        print("="*60)
        
        # Generate test data
        print("📊 Generating test data...")
        self.catalog = generate_catalog(n=catalog_size, seed=42)
        self.profile = sample_student_profile(self.catalog, seed=42)
        self.rules = degree_requirements()
        
        print(f"   ✅ Generated {len(self.catalog)} courses")
        print(f"   ✅ Student profile: {len(self.profile.taken)} courses taken")
        
        # Initialize memory backends
        print("\n🧠 Initializing memory backends...")
        
        # NoneMemory (intelligent search)
        print("   🔧 Loading NoneMemory...")
        self.none_memory = NoneMemory()
        self.none_memory.load(self.catalog, self.profile, self.rules)
        
        # SimpleVectorMemory (TF-IDF without dependencies)
        print("   🔧 Loading SimpleVectorMemory...")
        self.vector_memory = SimpleVectorMemory()
        self.vector_memory.load(self.catalog, self.profile, self.rules)
        
        # StructuredMemory (SQL-based)
        print("   🔧 Loading StructuredMemory...")
        self.structured_memory = StructuredMemory()
        self.structured_memory.load(self.catalog, self.profile, self.rules)
        
        print("   ✅ All backends ready!")
        
        # Store comparison results
        self.comparison_history = []
    
    def compare_search(self, query: str, k: int = 5) -> Dict[str, Any]:
        """Compare search results across all backends"""
        print(f"\n{'='*80}")
        print(f"🔍 Query: '{query}'")
        print(f"{'='*80}")
        
        results = {
            'query': query,
            'timestamp': time.time()
        }
        
        # Test NoneMemory
        print("\n1️⃣  NONE MEMORY (Intelligent Search)")
        print("-" * 50)
        start = time.time()
        none_results = self.none_memory.recall_course(query, k=k)
        none_time = time.time() - start
        
        print(f"⏱️  Time: {none_time:.4f}s")
        print(f"📊 Found: {len(none_results)} courses")
        if none_results:
            print("📝 Results:")
            for i, course_id in enumerate(none_results[:k], 1):
                course = self.none_memory.by_id.get(course_id)
                if course:
                    print(f"   {i}. {course_id}: {course.name} ({course.dept}{course.number})")
        else:
            print("   ❌ No results found")
        
        results['none'] = {
            'results': none_results[:k],
            'count': len(none_results),
            'time': none_time
        }
        
        # Test SimpleVectorMemory
        print("\n2️⃣  SIMPLE VECTOR MEMORY (TF-IDF Similarity)")
        print("-" * 50)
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
        
        # Test StructuredMemory
        print("\n3️⃣  STRUCTURED MEMORY (SQL Database)")
        print("-" * 50)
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
        
        # Analysis
        print(f"\n{'='*80}")
        print("📊 COMPARISON ANALYSIS")
        print(f"{'='*80}")
        
        # Results overlap
        none_set = set(none_results[:k])
        vector_set = set(vector_results[:k])
        structured_set = set(structured_results[:k])
        
        print(f"\n🔢 Results Overlap:")
        print(f"   None ∩ Vector: {len(none_set & vector_set)} courses")
        print(f"   None ∩ Structured: {len(none_set & structured_set)} courses")
        print(f"   Vector ∩ Structured: {len(vector_set & structured_set)} courses")
        print(f"   All three agree: {len(none_set & vector_set & structured_set)} courses")
        
        # Performance
        times = [none_time, vector_time, structured_time]
        fastest_idx = times.index(min(times))
        backend_names = ['None', 'Vector', 'Structured']
        
        print(f"\n⚡ Performance:")
        print(f"   Fastest: {backend_names[fastest_idx]} ({min(times):.4f}s)")
        
        # Recommendation
        print(f"\n🏆 Recommendation:")
        if len(vector_set) > 0:
            print("   ✅ Best: VECTOR MEMORY")
            print("      Reason: Semantic similarity with good results")
        elif len(none_set) > 0:
            print("   ✅ Best: NONE MEMORY")
            print("      Reason: Intelligent keyword matching")
        else:
            print("   ✅ Best: STRUCTURED MEMORY")
            print("      Reason: Fallback option")
        
        self.comparison_history.append(results)
        return results
    
    def run_preset_comparisons(self):
        """Run a series of preset comparisons"""
        print(f"\n🧪 Running Preset Comparison Scenarios")
        print("="*60)
        
        scenarios = [
            ("CS", "Computer Science courses"),
            ("programming", "Programming-related courses"),
            ("math", "Mathematics courses"),
            ("algorithms", "Algorithm courses"),
            ("CS120", "Specific course search"),
            ("advanced computer science", "Complex query")
        ]
        
        for i, (query, description) in enumerate(scenarios, 1):
            print(f"\n{'─'*60}")
            print(f"Scenario {i}/{len(scenarios)}: {description}")
            print(f"Query: '{query}'")
            print(f"{'─'*60}")
            
            self.compare_search(query, k=5)
            
            if i < len(scenarios):
                input("\nPress Enter to continue to next scenario...")
    
    def interactive_mode(self):
        """Interactive comparison mode"""
        print(f"\n🎮 Interactive Mode")
        print("="*60)
        print("Enter queries to compare backends (type 'quit' to exit)")
        
        while True:
            try:
                query = input("\n🔍 Enter query: ").strip()
                if query.lower() in ['quit', 'exit', 'q']:
                    break
                if query:
                    self.compare_search(query, k=5)
            except KeyboardInterrupt:
                break
        
        print("\n👋 Goodbye!")
    
    def summary_report(self):
        """Generate summary report of all comparisons"""
        if not self.comparison_history:
            print("No comparisons performed yet.")
            return
        
        print(f"\n📋 SUMMARY REPORT")
        print("="*60)
        
        total_comparisons = len(self.comparison_history)
        print(f"Total comparisons: {total_comparisons}")
        
        # Average performance
        none_times = [r['none']['time'] for r in self.comparison_history]
        vector_times = [r['vector']['time'] for r in self.comparison_history]
        structured_times = [r['structured']['time'] for r in self.comparison_history]
        
        print(f"\n⚡ Average Performance:")
        print(f"   None Memory: {sum(none_times)/len(none_times):.4f}s")
        print(f"   Vector Memory: {sum(vector_times)/len(vector_times):.4f}s")
        print(f"   Structured Memory: {sum(structured_times)/len(structured_times):.4f}s")
        
        # Success rates
        none_success = sum(1 for r in self.comparison_history if r['none']['count'] > 0)
        vector_success = sum(1 for r in self.comparison_history if r['vector']['count'] > 0)
        structured_success = sum(1 for r in self.comparison_history if r['structured']['count'] > 0)
        
        print(f"\n📊 Success Rates:")
        print(f"   None Memory: {none_success}/{total_comparisons} ({100*none_success/total_comparisons:.1f}%)")
        print(f"   Vector Memory: {vector_success}/{total_comparisons} ({100*vector_success/total_comparisons:.1f}%)")
        print(f"   Structured Memory: {structured_success}/{total_comparisons} ({100*structured_success/total_comparisons:.1f}%)")


def main():
    """Main function"""
    print("🚀 Starting Working Backend Comparison")
    
    # Initialize comparison tool
    comparison = WorkingBackendComparison(catalog_size=50)
    
    # Run preset comparisons
    comparison.run_preset_comparisons()
    
    # Show summary
    comparison.summary_report()
    
    # Optional interactive mode
    print(f"\n🎮 Would you like to try interactive mode? (y/n)")
    if input().lower().startswith('y'):
        comparison.interactive_mode()
    
    print(f"\n✅ Comparison complete!")


if __name__ == "__main__":
    main()
