#!/usr/bin/env python3
"""
Test script to demonstrate reflective memory capabilities.
"""
import sys
from pathlib import Path
import random

# Add src to path
sys.path.append(str(Path(__file__).parent))

from src.data.catalog_generator import generate_catalog, sample_student_profile, degree_requirements
from src.memory.reflective import ReflectiveMemory
from src.agents.scheduler_agent import propose_schedule
from src.agents.reviewer_agent import review

def test_reflective_memory():
    """Test reflective memory with intentional violations."""
    print("🧠 Testing Enhanced Reflective Memory")
    print("=" * 50)
    
    # Generate catalog with high noise to create violations
    catalog = generate_catalog(n=50, seed=42, noise_prereq=0.8)  # High noise
    profile = sample_student_profile(catalog, seed=42)
    rules = degree_requirements()
    
    print(f"📚 Generated catalog with {len(catalog)} courses")
    print(f"👤 Student has taken {len(profile.taken)} courses")
    print(f"🎯 Credit cap: {profile.credit_cap}")
    print()
    
    # Initialize reflective memory
    backend = ReflectiveMemory()
    backend.load(catalog, profile, rules)
    by_id = {c.id: c for c in catalog}
    
    # Generate initial plan (or create a deliberately bad one for testing)
    print("🔄 Generating initial plan...")
    plan_ids = propose_schedule(backend, profile, rules, by_id)
    
    # For testing purposes, let's create a plan with intentional violations
    print("🧪 Creating test plan with intentional violations...")
    test_plan = []
    
    # Add some courses that might have violations
    available_courses = [c.id for c in catalog if c.id not in profile.taken]
    test_plan = available_courses[:6]  # Take 6 courses (might exceed credit cap)
    
    # Add a duplicate
    if len(test_plan) > 1:
        test_plan.append(test_plan[0])  # Add duplicate
    
    # Add a course with missing prerequisites
    for course in catalog:
        if course.id not in profile.taken and course.prereqs:
            # Find a course with prerequisites not in taken courses
            missing_prereqs = [p for p in course.prereqs if p not in profile.taken]
            if missing_prereqs:
                test_plan.append(course.id)
                break
    
    plan_ids = test_plan
    print(f"📋 Test plan (with violations): {plan_ids}")
    
    # Validate initial plan
    initial_validation = review(plan_ids, profile, by_id, rules)
    print(f"✅ Initial plan valid: {initial_validation['valid']}")
    if not initial_validation['valid']:
        print(f"❌ Initial violations: {initial_validation['errors']}")
    print()
    
    # Perform self-reflection
    print("🔍 Performing self-reflection...")
    reflection_result = backend.self_reflect(plan_ids, profile, rules, by_id)
    print(f"📊 Violations found: {reflection_result['violation_count']}")
    print(f"🔧 Violation details: {reflection_result['violations_found']}")
    print()
    
    # Attempt self-repair if violations found
    if reflection_result['violation_count'] > 0:
        print("🔧 Attempting self-repair...")
        repaired_plan, repair_report = backend.self_repair(
            reflection_result['violations_found'], profile, rules, by_id
        )
        
        print(f"📋 Repaired plan: {repaired_plan}")
        print(f"✅ Repair successful: {repair_report['success']}")
        print(f"🔧 SQL corrections applied: {len(repair_report['sql_corrections'])}")
        for correction in repair_report['sql_corrections']:
            print(f"   - {correction}")
        print(f"🔄 Replanning attempts: {repair_report['replanning_attempts']}")
        print()
        
        # Final validation
        final_validation = review(repaired_plan, profile, by_id, rules)
        print(f"✅ Final plan valid: {final_validation['valid']}")
        if not final_validation['valid']:
            print(f"❌ Remaining violations: {final_validation['errors']}")
    else:
        print("✅ No violations found - no repair needed!")
    
    print()
    
    # Display reflection statistics
    print("📊 Reflection Statistics:")
    stats = backend.get_reflection_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print()
    print("✅ Reflective memory test complete!")

if __name__ == "__main__":
    test_reflective_memory()
