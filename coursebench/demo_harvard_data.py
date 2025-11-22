#!/usr/bin/env python3
"""
Harvard Course Enrollment Data Demo

Demonstrates how to use Harvard course enrollment data from Fall 2015
with the CourseBench memory testing framework.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.data.catalog_generator import generate_harvard_catalog, sample_student_profile, degree_requirements
from src.data.harvard_enrollment_loader import HarvardEnrollmentLoader
from src.memory.none import NoneMemory
from src.agents.scheduler_agent import propose_schedule
from src.core.metrics import compute_metrics
import time


def demo_harvard_data_loading():
    """Demonstrate loading and analyzing Harvard enrollment data"""
    print("\n" + "="*80)
    print("🎓 Harvard Course Enrollment Data Demo")
    print("="*80)
    
    # Load Harvard enrollment data
    csv_path = 'src/data/harvard-course-enrollment-fall-2015.csv'
    loader = HarvardEnrollmentLoader(csv_path)
    
    print("\n📊 Loading Harvard Fall 2015 enrollment data...")
    stats = loader.get_enrollment_stats()
    
    print(f"\n📈 Harvard Enrollment Statistics:")
    print(f"   Total courses: {stats['total_courses']:,}")
    print(f"   Total enrollment: {stats['total_enrollment']:,}")
    print(f"   Average enrollment per course: {stats['average_enrollment']:.1f}")
    print(f"   Number of departments: {stats['departments']}")
    print(f"   Enrollment range: {stats['enrollment_range'][0]} - {stats['enrollment_range'][1]}")
    
    # Show top departments
    print(f"\n🏛️  Top 10 Departments by Course Count:")
    sorted_depts = sorted(stats['department_counts'].items(), 
                         key=lambda x: x[1], reverse=True)
    for i, (dept, count) in enumerate(sorted_depts[:10], 1):
        enrollment = stats['department_enrollments'].get(dept, 0)
        print(f"   {i:2d}. {dept:12s}: {count:3d} courses ({enrollment:,} students)")
    
    return loader


def demo_coursebench_conversion():
    """Demonstrate converting Harvard data to CourseBench format"""
    print("\n" + "="*60)
    print("🔄 Converting to CourseBench Format")
    print("="*60)
    
    # Generate Harvard catalog
    print("\n⚙️  Converting Harvard data to CourseBench course objects...")
    catalog = generate_harvard_catalog(n=100, seed=42)
    
    print(f"✅ Converted {len(catalog)} Harvard courses to CourseBench format")
    
    # Show sample courses
    print(f"\n📚 Sample Harvard Courses (CourseBench format):")
    for i, course in enumerate(catalog[:8], 1):
        prereq_str = ', '.join(course.prereqs) if course.prereqs else 'None'
        print(f"   {i}. {course.id:8s}: {course.name[:40]:40s}")
        print(f"      Dept: {course.dept:4s} | Credits: {course.credits} | Time: {course.timeslot:8s} | Prerequisites: {prereq_str}")
    
    # Department distribution
    dept_counts = {}
    for course in catalog:
        dept_counts[course.dept] = dept_counts.get(course.dept, 0) + 1
    
    print(f"\n🏛️  Department Distribution in Sample:")
    sorted_depts = sorted(dept_counts.items(), key=lambda x: x[1], reverse=True)
    for dept, count in sorted_depts[:10]:
        print(f"   {dept:6s}: {count:2d} courses")
    
    return catalog


def demo_memory_integration():
    """Demonstrate using Harvard data with CourseBench memory systems"""
    print("\n" + "="*60)
    print("🧠 Memory System Integration")
    print("="*60)
    
    # Generate test data
    catalog = generate_harvard_catalog(n=50, seed=42)
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    by_id = {c.id: c for c in catalog}
    
    print(f"\n📋 Test Setup:")
    print(f"   Catalog size: {len(catalog)} courses")
    print(f"   Student completed: {len(profile.taken)} courses")
    print(f"   Credit cap: {profile.credit_cap} credits/semester")
    
    # Test with memory backend
    print(f"\n🔍 Testing with NoneMemory backend...")
    backend = NoneMemory()
    backend.load(catalog, profile, rules)
    
    # Test course recall
    queries = [
        "computer science",
        "mathematics", 
        "statistics",
        "physics",
        "general education"
    ]
    
    print(f"\n🔎 Course Recall Tests:")
    for query in queries:
        courses = backend.recall_course(query, k=3)
        print(f"   Query: '{query:15s}' → Found {len(courses):2d} courses")
        for course_id in courses[:2]:  # Show top 2
            course = by_id.get(course_id)
            if course:
                print(f"      • {course.id}: {course.name[:35]}")
    
    # Test schedule generation
    print(f"\n📅 Schedule Generation Test:")
    start_time = time.time()
    schedule = propose_schedule(backend, profile, rules, by_id)
    generation_time = time.time() - start_time
    
    total_credits = sum(by_id[cid].credits for cid in schedule)
    print(f"   Generated schedule: {len(schedule)} courses ({total_credits} credits)")
    print(f"   Generation time: {generation_time:.3f} seconds")
    
    print(f"\n📋 Proposed Schedule:")
    for i, course_id in enumerate(schedule, 1):
        course = by_id[course_id]
        print(f"   {i}. {course.id:8s}: {course.name[:35]:35s} ({course.credits} credits, {course.timeslot})")
    
    return backend, schedule


def demo_performance_comparison():
    """Compare performance between synthetic and Harvard data"""
    print("\n" + "="*60)
    print("⚡ Performance Comparison")
    print("="*60)
    
    from src.data.catalog_generator import generate_catalog
    
    # Test with synthetic data
    print(f"\n🔬 Testing with synthetic data...")
    start_time = time.time()
    synthetic_catalog = generate_catalog(n=100, seed=42)
    synthetic_time = time.time() - start_time
    
    # Test with Harvard data
    print(f"🎓 Testing with Harvard data...")
    start_time = time.time()
    harvard_catalog = generate_harvard_catalog(n=100, seed=42)
    harvard_time = time.time() - start_time
    
    print(f"\n⏱️  Generation Time Comparison:")
    print(f"   Synthetic data: {synthetic_time:.3f} seconds")
    print(f"   Harvard data:   {harvard_time:.3f} seconds")
    print(f"   Ratio:          {harvard_time/synthetic_time:.1f}x")
    
    # Compare course characteristics
    print(f"\n📊 Course Characteristics Comparison:")
    
    # Synthetic stats
    syn_depts = set(c.dept for c in synthetic_catalog)
    syn_credits = [c.credits for c in synthetic_catalog]
    syn_avg_credits = sum(syn_credits) / len(syn_credits)
    
    # Harvard stats  
    har_depts = set(c.dept for c in harvard_catalog)
    har_credits = [c.credits for c in harvard_catalog]
    har_avg_credits = sum(har_credits) / len(har_credits)
    
    print(f"   Departments:")
    print(f"     Synthetic: {len(syn_depts):2d} ({', '.join(sorted(syn_depts))})")
    print(f"     Harvard:   {len(har_depts):2d} ({', '.join(sorted(list(har_depts)[:8]))}{'...' if len(har_depts) > 8 else ''})")
    
    print(f"   Average Credits:")
    print(f"     Synthetic: {syn_avg_credits:.1f}")
    print(f"     Harvard:   {har_avg_credits:.1f}")


def main():
    """Run the complete Harvard data demo"""
    print("🚀 Starting Harvard Course Enrollment Data Demo...")
    
    try:
        # Demo 1: Data loading and analysis
        loader = demo_harvard_data_loading()
        
        # Demo 2: CourseBench conversion
        catalog = demo_coursebench_conversion()
        
        # Demo 3: Memory system integration
        backend, schedule = demo_memory_integration()
        
        # Demo 4: Performance comparison
        demo_performance_comparison()
        
        print("\n" + "="*80)
        print("✅ Harvard Data Demo Complete!")
        print("="*80)
        print("\n🎯 Key Takeaways:")
        print("   • Successfully loaded 2,869 Harvard courses from Fall 2015")
        print("   • Converted Harvard data to CourseBench format with realistic prerequisites")
        print("   • Integrated seamlessly with existing memory backends")
        print("   • Demonstrated course recall and schedule generation")
        print("   • Harvard data provides more diverse and realistic course catalogs")
        
        print("\n📖 Usage:")
        print("   from src.data.catalog_generator import generate_harvard_catalog")
        print("   catalog = generate_harvard_catalog(n=100, seed=42)")
        
        print("\n🔗 Next Steps:")
        print("   • Try with different memory backends (vector, structured, reflective)")
        print("   • Experiment with different catalog sizes and seeds")
        print("   • Use Harvard data for more realistic benchmarking")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("Make sure the Harvard CSV file is available at:")
        print("   src/data/harvard-course-enrollment-fall-2015.csv")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
