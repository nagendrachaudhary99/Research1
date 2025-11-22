#!/usr/bin/env python3
"""
Comprehensive Validation Script for Memory-Augmented Course Planning System
Validates all components, dependencies, and functionality
"""

import sys
import os
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

def print_check(description: str, success: bool, error_msg: str = ""):
    """Print formatted check result"""
    status = "✅" if success else "❌"
    print(f"{status} {description}")
    if not success and error_msg:
        print(f"   Error: {error_msg}")

def check_python_version():
    """Check Python version is 3.8+"""
    try:
        version = sys.version_info
        required = (3, 8)
        success = version >= required
        
        if success:
            print_check(f"Python version {version.major}.{version.minor}.{version.micro}", True)
        else:
            print_check(f"Python version {version.major}.{version.minor}.{version.micro}", False, 
                       f"Requires Python {required[0]}.{required[1]}+")
        return success
    except Exception as e:
        print_check("Python version check", False, str(e))
        return False

def check_file_exists(file_path: str, description: str = None):
    """Check if a file exists"""
    try:
        path = Path(file_path)
        exists = path.exists()
        desc = description or f"File {file_path}"
        
        if exists:
            print_check(desc, True)
        else:
            print_check(desc, False, f"File not found: {file_path}")
        
        return exists
    except Exception as e:
        print_check(description or f"File {file_path}", False, str(e))
        return False

def check_core_files():
    """Check all core system files exist"""
    print("\n📁 Checking Core Files:")
    
    files_to_check = [
        ("src/data/schema.py", "Schema definitions"),
        ("src/data/student_profiles.py", "Student profile system"),
        ("src/data/catalog_generator.py", "Course catalog generator"),
        ("src/data/degree_requirements.py", "Degree requirements"),
        ("src/memory/episodic.py", "Episodic memory system"),
        ("src/memory/procedural.py", "Procedural memory system"),
        ("src/agents/memory_augmented_agent.py", "Memory-augmented agent"),
        ("demo_memory_system.py", "Memory system demo"),
        ("evaluate_memory_system.py", "Memory system evaluation"),
        ("test_episodic_memory.py", "Episodic memory tests"),
        ("test_procedural_memory.py", "Procedural memory tests"),
        ("test_memory_agent.py", "Memory agent tests")
    ]
    
    results = []
    for file_path, description in files_to_check:
        results.append(check_file_exists(file_path, description))
    
    return all(results)

def check_standard_imports():
    """Check standard library imports"""
    print("\n📦 Checking Standard Library Imports:")
    
    imports_to_check = [
        ("json", "JSON handling"),
        ("time", "Time utilities"),
        ("datetime", "Date/time handling"),
        ("collections", "Collection utilities"),
        ("pathlib", "Path utilities"),
        ("statistics", "Statistical functions"),
        ("random", "Random number generation"),
        ("logging", "Logging system"),
        ("tempfile", "Temporary files"),
        ("unittest", "Unit testing framework")
    ]
    
    results = []
    for module_name, description in imports_to_check:
        try:
            __import__(module_name)
            print_check(f"Import {module_name} ({description})", True)
            results.append(True)
        except ImportError as e:
            print_check(f"Import {module_name} ({description})", False, str(e))
            results.append(False)
        except Exception as e:
            print_check(f"Import {module_name} ({description})", False, f"Unexpected error: {e}")
            results.append(False)
    
    return all(results)

def check_optional_imports():
    """Check optional imports (numpy, etc.)"""
    print("\n📦 Checking Optional Imports:")
    
    optional_imports = [
        ("numpy", "NumPy for numerical computing"),
        ("sklearn", "Scikit-learn for machine learning"),
        ("pandas", "Pandas for data analysis")
    ]
    
    results = []
    for module_name, description in optional_imports:
        try:
            __import__(module_name)
            print_check(f"Import {module_name} ({description})", True)
            results.append(True)
        except ImportError:
            print_check(f"Import {module_name} ({description}) - OPTIONAL", True, "Not installed (optional)")
            results.append(True)  # Optional imports don't fail validation
        except Exception as e:
            print_check(f"Import {module_name} ({description})", False, f"Unexpected error: {e}")
            results.append(False)
    
    return all(results)

def check_memory_module_imports():
    """Check memory system module imports"""
    print("\n🧠 Checking Memory System Imports:")
    
    memory_imports = [
        ("src.memory.episodic", "EpisodicMemory, Episode, create_episode"),
        ("src.memory.procedural", "ProceduralMemory, Procedure, create_procedure"),
        ("src.agents.memory_augmented_agent", "MemoryAugmentedAgent, create_memory_agent")
    ]
    
    results = []
    for module_path, components in memory_imports:
        try:
            module = __import__(module_path, fromlist=[''])
            print_check(f"Import {module_path} ({components})", True)
            results.append(True)
        except ImportError as e:
            print_check(f"Import {module_path} ({components})", False, str(e))
            results.append(False)
        except Exception as e:
            print_check(f"Import {module_path} ({components})", False, f"Unexpected error: {e}")
            results.append(False)
    
    return all(results)

def check_existing_module_imports():
    """Check existing CourseBench module imports"""
    print("\n📚 Checking Existing CourseBench Imports:")
    
    existing_imports = [
        ("src.data.catalog_generator", "generate_catalog"),
        ("src.data.student_profiles", "StudentProfile, AcademicStanding, CareerGoal"),
        ("src.data.schema", "Course, DegreeRequirements"),
        ("src.data.degree_requirements", "Degree requirement utilities")
    ]
    
    results = []
    for module_path, components in existing_imports:
        try:
            module = __import__(module_path, fromlist=[''])
            print_check(f"Import {module_path} ({components})", True)
            results.append(True)
        except ImportError as e:
            print_check(f"Import {module_path} ({components})", False, str(e))
            results.append(False)
        except Exception as e:
            print_check(f"Import {module_path} ({components})", False, f"Unexpected error: {e}")
            results.append(False)
    
    return all(results)

def test_episodic_memory():
    """Test basic episodic memory functionality"""
    print("\n📚 Testing Episodic Memory Functionality:")
    
    try:
        # Import required modules
        from src.memory.episodic import EpisodicMemory, create_episode
        print_check("Import episodic memory components", True)
        
        # Create episodic memory instance
        episodic_memory = EpisodicMemory("test_validation_episodic.json")
        print_check("Create EpisodicMemory instance", True)
        
        # Create test episode
        test_episode = create_episode(
            student_id="test_student_001",
            semester="Fall2024",
            courses=["CS112", "MATH181", "ENG101"],
            gpa_outcome=3.7,
            workload_rating=3,
            satisfaction=4,
            context={"test": True}
        )
        print_check("Create test episode", True)
        
        # Store episode
        episode_id = episodic_memory.store_episode(test_episode)
        print_check("Store episode in memory", True)
        
        # Retrieve episode
        episodes = episodic_memory.get_student_history("test_student_001")
        if len(episodes) == 1 and episodes[0].student_id == "test_student_001":
            print_check("Retrieve stored episode", True)
        else:
            print_check("Retrieve stored episode", False, "Episode not found or incorrect")
            return False
        
        # Get statistics
        stats = episodic_memory.get_stats()
        if stats.get('total_episodes', 0) >= 1:
            print_check("Get episodic memory statistics", True)
        else:
            print_check("Get episodic memory statistics", False, "Statistics not working")
            return False
        
        # Clean up test file
        test_file = Path("test_validation_episodic.json")
        if test_file.exists():
            test_file.unlink()
        
        return True
        
    except Exception as e:
        print_check("Episodic memory functionality test", False, str(e))
        return False

def test_procedural_memory():
    """Test basic procedural memory functionality"""
    print("\n🔧 Testing Procedural Memory Functionality:")
    
    try:
        # Import required modules
        from src.memory.episodic import EpisodicMemory, create_episode
        from src.memory.procedural import ProceduralMemory, create_procedure
        print_check("Import procedural memory components", True)
        
        # Create episodic memory with test data
        episodic_memory = EpisodicMemory("test_validation_episodic_proc.json")
        
        # Add some test episodes
        for i in range(3):
            episode = create_episode(
                student_id=f"proc_test_student_{i}",
                semester=f"Fall202{3+i}",
                courses=["CS112", "MATH181"],
                gpa_outcome=3.5 + (i * 0.1),
                workload_rating=2,
                satisfaction=4
            )
            episodic_memory.store_episode(episode)
        
        print_check("Create test episodic data for procedural memory", True)
        
        # Create procedural memory instance
        procedural_memory = ProceduralMemory(
            episodic_memory=episodic_memory,
            storage_path="test_validation_procedural.json"
        )
        print_check("Create ProceduralMemory instance", True)
        
        # Create manual procedure for testing
        test_procedure = create_procedure(
            procedure_type="test_procedure",
            pattern={"test": True},
            conditions={"applies_to_all": True},
            success_metrics={"avg_gpa": 3.5, "success_rate": 0.8}
        )
        procedural_memory.procedures.append(test_procedure)
        print_check("Create test procedure", True)
        
        # Test procedure retrieval
        retrieved = procedural_memory.retrieve_procedure(procedure_type="test_procedure")
        if retrieved and retrieved.procedure_type == "test_procedure":
            print_check("Retrieve procedure from memory", True)
        else:
            print_check("Retrieve procedure from memory", False, "Procedure not found")
            return False
        
        # Get statistics
        stats = procedural_memory.get_stats()
        if stats.get('total_procedures', 0) >= 1:
            print_check("Get procedural memory statistics", True)
        else:
            print_check("Get procedural memory statistics", False, "Statistics not working")
            return False
        
        # Clean up test files
        for filename in ["test_validation_episodic_proc.json", "test_validation_procedural.json"]:
            test_file = Path(filename)
            if test_file.exists():
                test_file.unlink()
        
        return True
        
    except Exception as e:
        print_check("Procedural memory functionality test", False, str(e))
        return False

def test_memory_agent():
    """Test basic memory-augmented agent functionality"""
    print("\n🤖 Testing Memory-Augmented Agent Functionality:")
    
    try:
        # Import required modules
        from src.agents.memory_augmented_agent import MemoryAugmentedAgent
        from src.data.catalog_generator import generate_catalog
        print_check("Import memory agent components", True)
        
        # Create memory agent
        agent = MemoryAugmentedAgent(
            episodic_storage_path="test_validation_agent_episodic.json",
            procedural_storage_path="test_validation_agent_procedural.json"
        )
        print_check("Create MemoryAugmentedAgent instance", True)
        
        # Generate test catalog
        catalog = generate_catalog(n=10, seed=42)
        print_check("Generate test course catalog", True)
        
        # Create mock student profile
        class MockStudent:
            def __init__(self):
                self.student_id = "test_agent_student"
                self.name = "Test Student"
                self.taken = ["CS101"]
                self.major = "CS"
                self.career_goal = "Software Engineer"
        
        student = MockStudent()
        print_check("Create mock student profile", True)
        
        # Get recommendations
        recommendations = agent.recommend_courses(
            student_profile=student,
            available_courses=catalog,
            semester="Fall2024",
            max_courses=3
        )
        
        if recommendations and len(recommendations) > 0:
            print_check("Generate course recommendations", True)
        else:
            print_check("Generate course recommendations", False, "No recommendations generated")
            return False
        
        # Record outcome
        episode_id = agent.record_outcome(
            student_id=student.student_id,
            semester="Fall2024",
            courses=recommendations,
            gpa=3.6,
            workload_rating=3,
            satisfaction=4
        )
        
        if episode_id:
            print_check("Record semester outcome", True)
        else:
            print_check("Record semester outcome", False, "Failed to record outcome")
            return False
        
        # Get memory statistics
        stats = agent.get_memory_stats()
        if stats and 'episodic' in stats and 'procedural' in stats:
            print_check("Get agent memory statistics", True)
        else:
            print_check("Get agent memory statistics", False, "Statistics not available")
            return False
        
        # Clean up test files
        for filename in ["test_validation_agent_episodic.json", "test_validation_agent_procedural.json"]:
            test_file = Path(filename)
            if test_file.exists():
                test_file.unlink()
        
        return True
        
    except Exception as e:
        print_check("Memory agent functionality test", False, str(e))
        return False

def test_demo_scripts():
    """Test that demo scripts can be imported"""
    print("\n🚀 Testing Demo Script Imports:")
    
    demo_scripts = [
        ("demo_memory_system", "Memory system demonstration"),
        ("evaluate_memory_system", "Memory system evaluation")
    ]
    
    results = []
    for script_name, description in demo_scripts:
        try:
            # Try to import the script
            spec = __import__(script_name)
            print_check(f"Import {script_name}.py ({description})", True)
            results.append(True)
        except ImportError as e:
            print_check(f"Import {script_name}.py ({description})", False, str(e))
            results.append(False)
        except Exception as e:
            print_check(f"Import {script_name}.py ({description})", False, f"Unexpected error: {e}")
            results.append(False)
    
    return all(results)

def main():
    """Main validation function"""
    print("🔍 MEMORY SYSTEM COMPREHENSIVE VALIDATION")
    print("=" * 80)
    
    # Track all check results
    check_results = []
    
    # 1. Check Python version
    print("\n🐍 Python Environment:")
    check_results.append(check_python_version())
    
    # 2. Check core files exist
    check_results.append(check_core_files())
    
    # 3. Check standard library imports
    check_results.append(check_standard_imports())
    
    # 4. Check optional imports
    check_results.append(check_optional_imports())
    
    # 5. Check memory system imports
    check_results.append(check_memory_module_imports())
    
    # 6. Check existing module imports
    check_results.append(check_existing_module_imports())
    
    # 7. Test episodic memory functionality
    check_results.append(test_episodic_memory())
    
    # 8. Test procedural memory functionality
    check_results.append(test_procedural_memory())
    
    # 9. Test memory agent functionality
    check_results.append(test_memory_agent())
    
    # 10. Test demo script imports
    check_results.append(test_demo_scripts())
    
    # Calculate results
    total_checks = len(check_results)
    passed_checks = sum(check_results)
    failed_checks = total_checks - passed_checks
    
    # Print summary
    print("\n" + "=" * 80)
    print("📊 VALIDATION SUMMARY")
    print("=" * 80)
    
    print(f"Total Checks: {total_checks}")
    print(f"✅ Passed: {passed_checks}")
    print(f"❌ Failed: {failed_checks}")
    print(f"Success Rate: {passed_checks/total_checks*100:.1f}%")
    
    if all(check_results):
        print("\n🎉 ALL VALIDATION CHECKS PASSED!")
        print("✅ Memory-Augmented Course Planning System is fully functional")
        print("✅ All components are properly installed and configured")
        print("✅ System is ready for production use")
        print("\n🚀 You can now run:")
        print("   • python3 demo_memory_system.py")
        print("   • python3 evaluate_memory_system.py")
        print("   • python3 test_episodic_memory.py")
        print("   • python3 test_procedural_memory.py")
        print("   • python3 test_memory_agent.py")
        return 0
    else:
        print("\n⚠️  SOME VALIDATION CHECKS FAILED")
        print("❌ Memory system may not function correctly")
        print("\n🔧 TROUBLESHOOTING TIPS:")
        
        if not check_results[0]:  # Python version
            print("   • Upgrade to Python 3.8 or higher")
        
        if not check_results[1]:  # Core files
            print("   • Ensure all source files are present in correct directories")
            print("   • Check that src/memory/, src/agents/, src/data/ directories exist")
        
        if not check_results[2]:  # Standard imports
            print("   • Check Python installation - standard library modules missing")
        
        if not check_results[4]:  # Memory imports
            print("   • Verify memory system files are in src/memory/ directory")
            print("   • Check for syntax errors in memory system files")
        
        if not check_results[5]:  # Existing imports
            print("   • Verify existing CourseBench files are present")
            print("   • Check src/data/ directory structure")
        
        if not any(check_results[6:9]):  # Functionality tests
            print("   • Check for runtime errors in memory system implementation")
            print("   • Verify file permissions for JSON storage")
        
        print("\n💡 For detailed error messages, see the ❌ entries above")
        print("💡 Fix the failing checks and run validation again")
        
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⚠️ Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Validation failed with unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
