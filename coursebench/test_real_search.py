#!/usr/bin/env python3
"""
Test Real vs Dummy Search Results

Shows the difference between dummy results (NoneMemory) and intelligent results.
Creates a catalog that includes CS120 and tests real search functionality.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.data.schema import Course
from src.memory.none import NoneMemory
import random


def create_custom_catalog_with_cs120():
    """Create a custom catalog that includes CS120"""
    print("🏗️  Creating custom catalog with CS120...")
    
    # Generate base catalog
    base_catalog = generate_catalog(n=20, seed=42)
    
    # Add CS120 manually
    cs120 = Course(
        id="CS120",
        name="Introduction to Programming",
        dept="CS",
        number=120,
        credits=3,
        timeslot="MWF-9",
        prereqs=[]
    )
    
    # Add some related courses
    cs121 = Course(
        id="CS121",
        name="Data Structures",
        dept="CS", 
        number=121,
        credits=3,
        timeslot="TR-11",
        prereqs=["CS120"]
    )
    
    cs220 = Course(
        id="CS220",
        name="Algorithms",
        dept="CS",
        number=220, 
        credits=4,
        timeslot="MWF-11",
        prereqs=["CS120", "CS121"]
    )
    
    # Add to catalog
    custom_catalog = base_catalog + [cs120, cs121, cs220]
    
    print(f"✅ Created catalog with {len(custom_catalog)} courses")
    
    # Show CS courses
    cs_courses = [c for c in custom_catalog if c.dept == 'CS']
    print(f"\n📚 CS Courses Available:")
    for course in sorted(cs_courses, key=lambda x: x.number):
        prereq_str = ', '.join(course.prereqs) if course.prereqs else 'None'
        print(f"  {course.id}: {course.name} (Prerequisites: {prereq_str})")
    
    return custom_catalog


def test_dummy_vs_intelligent_search(catalog):
    """Test dummy vs intelligent search behavior"""
    print(f"\n🔍 Testing Search Behavior")
    print("=" * 50)
    
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    # Test 1: NoneMemory (Dummy Results)
    print("\n1️⃣  NONE MEMORY (Dummy Results):")
    print("-" * 35)
    
    none_memory = NoneMemory()
    none_memory.load(catalog, profile, rules)
    
    queries = ["CS120", "programming", "algorithms", "data structures", "xyz123"]
    
    for query in queries:
        results = none_memory.recall_course(query, k=3)
        print(f"Query '{query}': {results}")
    
    print("\n❌ PROBLEM: Same results for all queries (dummy behavior)")
    
    # Test 2: Show what intelligent search should do
    print(f"\n2️⃣  INTELLIGENT SEARCH (What it should do):")
    print("-" * 45)
    
    # Simulate intelligent search behavior
    def intelligent_search(query, catalog, k=3):
        """Simulate what intelligent search should return"""
        query_lower = query.lower()
        
        # Smart matching based on query content
        if 'cs120' in query_lower or query_lower == 'cs120':
            # Look for CS120 specifically
            matches = [c for c in catalog if c.id == 'CS120']
            if matches:
                return [matches[0].id]
            else:
                # Return similar CS courses
                return [c.id for c in catalog if c.dept == 'CS' and 100 <= c.number <= 199][:k]
        
        elif 'programming' in query_lower:
            # Look for intro programming courses
            matches = [c for c in catalog if 'programming' in c.name.lower() or 'intro' in c.name.lower()]
            return [c.id for c in matches][:k]
        
        elif 'algorithm' in query_lower:
            # Look for algorithm courses
            matches = [c for c in catalog if 'algorithm' in c.name.lower()]
            return [c.id for c in matches][:k]
        
        elif 'data structure' in query_lower:
            # Look for data structure courses
            matches = [c for c in catalog if 'data structure' in c.name.lower()]
            return [c.id for c in matches][:k]
        
        else:
            # Default: return first few courses
            return [c.id for c in catalog[:k]]
    
    for query in queries:
        results = intelligent_search(query, catalog, k=3)
        print(f"Query '{query}': {results}")
    
    print("\n✅ SOLUTION: Different results based on query content")


def show_solutions():
    """Show how to get real intelligent results"""
    print(f"\n💡 HOW TO GET REAL INTELLIGENT RESULTS:")
    print("=" * 50)
    
    print("\n1️⃣  Use Harvard Real Data:")
    print("   from src.data.catalog_generator import generate_harvard_catalog")
    print("   catalog = generate_harvard_catalog(n=100, seed=42)")
    print("   # This uses real Harvard course data with real course names")
    
    print("\n2️⃣  Use Structured RAG (when OpenAI is installed):")
    print("   from src.memory.structured_rag import StructuredRAGMemory")
    print("   memory = StructuredRAGMemory(llm_provider='openai')")
    print("   # This uses SQL queries and LLM for intelligent search")
    
    print("\n3️⃣  Use Vector RAG (when dependencies installed):")
    print("   from src.memory.vector_rag import VectorRAGMemory") 
    print("   memory = VectorRAGMemory(llm_provider='openai')")
    print("   # This uses semantic similarity for intelligent matching")
    
    print("\n4️⃣  Use Reflective RAG (most advanced):")
    print("   from src.memory.reflective_rag import ReflectiveRAGMemory")
    print("   memory = ReflectiveRAGMemory(llm_provider='openai')")
    print("   # This combines all approaches with self-correction")
    
    print(f"\n🚫 DON'T USE NoneMemory for real applications:")
    print("   NoneMemory is just a baseline that returns dummy results")
    print("   It's designed to show how bad 'no memory' performs")


def main():
    """Run the complete test"""
    print("🧪 Real vs Dummy Search Results Test")
    print("=" * 60)
    
    # Create catalog with CS120
    catalog = create_custom_catalog_with_cs120()
    
    # Test search behavior
    test_dummy_vs_intelligent_search(catalog)
    
    # Show solutions
    show_solutions()
    
    print(f"\n🎯 SUMMARY:")
    print("=" * 60)
    print("❌ You were getting dummy results because:")
    print("   1. CS120 wasn't in the generated catalog")
    print("   2. NoneMemory always returns the same courses")
    print("   3. No intelligent search was happening")
    
    print(f"\n✅ To get real intelligent results:")
    print("   1. Use Harvard data (has real course names)")
    print("   2. Use Structured/Vector/Reflective RAG")
    print("   3. Install missing dependencies (openai, numpy, etc.)")
    print("   4. Avoid NoneMemory for real applications")


if __name__ == "__main__":
    main()
