# ⚡ Quick Start Guide - Memory-Augmented Course Planning

> **Get up and running with the memory system in 5 minutes!**

## ⚡ 5-Minute Setup

### Prerequisites
- Python 3.8+ installed
- Terminal/Command Prompt access
- 5 minutes of your time

### Step 1: Verify Files (30 seconds)
```bash
cd "/Users/nagendrachaudhary/Desktop/Research 1/coursebench"
python3 validate_memory_system.py
```
**What this does**: Checks that all required files exist and imports work correctly.

**Expected output**: ✅ All 10 checks should pass

### Step 2: Install Dependencies (1 minute)
```bash
# Optional but recommended for enhanced performance
pip3 install numpy scikit-learn
```
**What this does**: Installs numerical libraries for advanced vector operations.

**Note**: System works without these, but performance is enhanced with them.

### Step 3: Run Demo (2-3 minutes)
```bash
python3 demo_memory_system.py
```
**What this does**: Demonstrates the complete memory system with 3 students across 3 semesters.

**Expected output**: 
- 🎓 Student recommendations with course details
- 📊 Semester outcomes and learning progress
- 🧠 Final memory statistics and trends

### Step 4: Run Evaluation (2-3 minutes)
```bash
python3 evaluate_memory_system.py
```
**What this does**: Compares memory-augmented agent vs random baseline.

**Expected output**: 
- 📈 GPA improvement (should see +6-7% improvement)
- 🏆 Student success rates (100% vs 0%)
- 📊 Detailed performance statistics

---

## 📁 File Structure Explanation

```
coursebench/
├── 🧠 Core Memory System
│   ├── src/memory/episodic.py          # Stores student experiences
│   ├── src/memory/procedural.py        # Extracts successful strategies  
│   └── src/agents/memory_augmented_agent.py  # Intelligent planning
│
├── 🎯 Ready-to-Run Scripts
│   ├── demo_memory_system.py           # Complete system showcase
│   ├── evaluate_memory_system.py       # Performance evaluation
│   └── validate_memory_system.py       # System validation
│
├── 🧪 Testing & Validation
│   ├── test_episodic_memory.py         # 17 episodic tests
│   ├── test_procedural_memory.py       # 19 procedural tests
│   └── test_memory_agent.py            # 16 agent tests
│
└── 📊 Generated Results
    ├── episodic_memory.json            # Student experience data
    └── procedural_memory.json          # Extracted strategies
```

---

## 🎯 What Each Component Does

### 📚 Episodic Memory (`episodic.py`)
**Purpose**: Remembers individual student semester experiences
- **Stores**: Courses taken, GPA outcomes, workload ratings, satisfaction
- **Analyzes**: Student performance trends and success patterns
- **Provides**: Historical context for recommendations

**Think of it as**: The system's "diary" of student experiences

### 🔧 Procedural Memory (`procedural.py`)
**Purpose**: Extracts reusable strategies from successful experiences
- **Learns**: Department balance rules, course combinations, workload patterns
- **Stores**: Proven strategies with success rates
- **Applies**: Best practices to new recommendations

**Think of it as**: The system's "wisdom" learned from experience

### 🤖 Memory-Augmented Agent (`memory_augmented_agent.py`)
**Purpose**: Combines both memories for intelligent course planning
- **Retrieves**: Relevant student history (episodic)
- **Applies**: Proven strategies (procedural)
- **Adapts**: Recommendations to individual context
- **Learns**: Continuously from new outcomes

**Think of it as**: The "intelligent advisor" that gets smarter over time

---

## 🧪 Understanding the Output

### Demo System Output
```
🎓 SEMESTER 1 - FALL 2024
==========================================
👤 Student: alice_2024 (Junior, Software Engineer track)

🎯 COURSE RECOMMENDATIONS:
   1. CS112 - Data Structures (CS, 4 credits) ⭐
   2. MATH181 - Calculus II (MATH, 4 credits) ⭐
   3. ENG101 - Writing (ENG, 3 credits)
   4. HIST205 - World History (HIST, 3 credits)

📊 SEMESTER OUTCOME:
   GPA: 3.67 | Workload: 3/5 | Satisfaction: 4/5 ✅
```

### Evaluation Output
```
📊 FINAL EVALUATION RESULTS
==========================================
Memory Agent Average GPA: 3.351
Baseline Average GPA:     3.137
Improvement:              +0.214 (+6.8%) 🏆

Student Success Rate:     100% vs 0%
Semester Win Rate:        75% vs 25%
```

### Memory Statistics
```
🧠 EPISODIC MEMORY STATISTICS:
   📚 Total Episodes: 30
   🎯 Successful Episodes (GPA ≥ 3.5): 18 (60%)
   📈 Average GPA Trend: +0.15 per semester

🔧 PROCEDURAL MEMORY STATISTICS:
   ⚙️ Total Procedures: 9
   🏆 High-Success Procedures: 6 (67%)
   📊 Most Effective: department_balance (85% success)
```

---

## 📊 Key Metrics to Watch

### 🎯 Success Indicators
- **GPA Improvement**: Look for +5% to +25% over baseline
- **Student Success Rate**: Should be 80-100% (students benefiting)
- **Procedure Extraction**: 5-15 procedures from training data
- **Memory Growth**: Episodes and procedures increasing over time

### 📈 Performance Benchmarks
| Metric | Good | Excellent |
|--------|------|-----------|
| GPA Improvement | +3% to +8% | +8% to +25% |
| Success Rate | 60-80% | 80-100% |
| Procedures Extracted | 3-8 | 8-15 |
| Win Rate vs Baseline | 60-70% | 70-85% |

### 🔍 What to Look For
- **Consistent Improvement**: Memory agent should outperform baseline
- **Learning Evidence**: Procedures extracted from successful episodes
- **Adaptation**: Recommendations change based on student context
- **Robustness**: System handles various student profiles

---

## 🐛 Troubleshooting

### Common Issues & Quick Fixes

#### ❌ "ModuleNotFoundError: No module named 'src'"
**Problem**: Python can't find the source modules
**Fix**: Make sure you're in the correct directory
```bash
cd "/Users/nagendrachaudhary/Desktop/Research 1/coursebench"
pwd  # Should show the coursebench directory
```

#### ❌ "No module named 'numpy'"
**Problem**: NumPy not installed (optional dependency)
**Fix**: Either install NumPy or ignore (system works without it)
```bash
pip3 install numpy  # Install NumPy
# OR just continue - system has fallbacks
```

#### ❌ Validation shows failures
**Problem**: Some system components not working
**Fix**: Check the specific failure and ensure all files are present
```bash
ls src/memory/  # Should show episodic.py, procedural.py
ls src/agents/  # Should show memory_augmented_agent.py
```

#### ❌ Demo runs but no improvement shown
**Problem**: Random variation in small test
**Fix**: This is normal - run evaluation for statistical significance
```bash
python3 evaluate_memory_system.py  # More robust testing
```

#### ❌ "Permission denied" errors
**Problem**: File permissions or directory access
**Fix**: Check file permissions and directory access
```bash
ls -la  # Check file permissions
chmod +x *.py  # Make scripts executable if needed
```

### 🔧 Advanced Troubleshooting

#### Performance Issues
- **Slow execution**: Install NumPy for faster computations
- **Memory usage**: System uses <50MB, check available RAM
- **File I/O errors**: Ensure write permissions in directory

#### Unexpected Results
- **No procedures extracted**: Normal with small datasets (<5 episodes)
- **Low improvement**: Expected with random baseline variation
- **Missing output files**: Check directory write permissions

---

## ✅ Success Checklist

### After Running Demo
- [ ] ✅ All 10 validation checks passed
- [ ] 📊 Demo completed without errors
- [ ] 🎓 Saw student recommendations and outcomes
- [ ] 🧠 Memory statistics displayed
- [ ] 📁 Files `episodic_memory.json` and `procedural_memory.json` created

### After Running Evaluation
- [ ] 📈 Memory agent showed GPA improvement over baseline
- [ ] 🏆 Student success rate > 50%
- [ ] 📊 Detailed results table displayed
- [ ] 🔧 Procedures extracted and applied
- [ ] ✅ "SUCCESS" message displayed

### System Health Check
- [ ] 🐍 Python 3.8+ confirmed
- [ ] 📁 All required files present
- [ ] 🧪 All imports working
- [ ] 💾 JSON files being created/updated
- [ ] 📊 Consistent results across runs

---

## 🚀 Next Steps After Successful Run

### 1. 🔬 Explore the Results
```bash
# View the generated memory files
cat episodic_memory.json | head -20
cat procedural_memory.json | head -20
```

### 2. 🧪 Run Individual Tests
```bash
# Test specific components
python3 test_episodic_memory.py
python3 test_procedural_memory.py
python3 test_memory_agent.py
```

### 3. 🎯 Customize the System
- Modify student profiles in demo scripts
- Adjust evaluation parameters
- Experiment with different course catalogs

### 4. 📊 Analyze Performance
- Study the generated JSON files
- Compare results across multiple runs
- Identify most effective procedures

### 5. 📝 Document Your Findings
- Note key performance metrics
- Identify interesting patterns
- Prepare results for research paper

### 6. 🔧 Extend the System
- Add new procedure types
- Implement additional memory features
- Integrate with real course data

---

## 💡 Pro Tips

### 🎯 Getting Better Results
- **Run multiple times**: Average results across 3-5 runs
- **Larger datasets**: Modify scripts to use more students/semesters
- **Real data**: Replace synthetic data with actual course information

### 📊 Understanding Variations
- **Random baseline**: Results vary due to randomness - this is expected
- **Small datasets**: Larger improvements with more training data
- **Procedure quality**: More episodes → better strategy extraction

### 🔬 Research Applications
- **Compare algorithms**: Test different memory architectures
- **Ablation studies**: Disable episodic or procedural memory
- **Parameter tuning**: Adjust thresholds and success criteria

---

## 📞 Quick Reference

### Essential Commands
```bash
# Complete system test (5 minutes)
python3 validate_memory_system.py && python3 demo_memory_system.py && python3 evaluate_memory_system.py

# Individual components
python3 demo_memory_system.py      # See system in action
python3 evaluate_memory_system.py  # Performance comparison
python3 validate_memory_system.py  # System health check
```

### Key Files to Check
- `episodic_memory.json` - Student experience data
- `procedural_memory.json` - Extracted strategies
- Terminal output - Performance metrics and results

### Success Metrics
- **GPA Improvement**: +5% to +25%
- **Success Rate**: 80-100%
- **Procedures**: 5-15 extracted strategies

**🎉 Congratulations! You now have a working memory-augmented course planning system!**

---

*Need help? Check the main README.md or create an issue for support.*
