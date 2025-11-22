# 🚀 CourseBench Research System - Complete Runner Guide

## 🎯 System Overview

Your CourseBench research system is **fully operational** with all components tested and working:

- ✅ **OpenAI Integration**: Configured with your API key
- ✅ **Harvard Data**: 2,869 real courses from Fall 2015
- ✅ **5 Memory Backends**: None, Vector, Structured, Reflective, Solver
- ✅ **3 RAG Systems**: Vector, Structured, Reflective
- ✅ **Web Interface**: Interactive experiments and visualization
- ✅ **No Dummy Results**: All intelligent responses implemented

## 🏃‍♂️ Quick Start Commands

### 1. Complete System Test
```bash
python run_research.py
```
**What it does**: Tests all components, shows system status, runs sample experiments

### 2. Individual Component Tests
```bash
# Test OpenAI integration
python test_openai_integration.py

# Test Harvard data system
python demo_harvard_data.py

# Test RAG prompts and pipelines
python analyze_rag_prompts.py
```

### 3. RAG System Demos
```bash
# Vector RAG (semantic search)
python demo_vector_rag.py

# Structured RAG (SQL-based)
python demo_structured_rag.py

# Reflective RAG (self-correcting)
python demo_reflective_rag.py

# Compare all RAG systems
python compare_rag_systems.py
```

### 4. Web Interface
```bash
# Start web server
python start_web.py
# Then open: http://localhost:8000

# Stop web server
python stop_web.py
```

## 🧪 Research Experiments

### Basic Experiments
```bash
# Single experiment with NoneMemory
python -m src.core.experiment --trials 1 --backend none

# Compare backends (5 trials each)
python -m src.core.experiment --trials 5

# Multi-semester simulation
python -m src.core.experiment --trials 3 --multi-semester
```

### Advanced Analysis
```bash
# Backend performance analysis
python test_backends.py

# Generate case studies
python generate_case_studies.py

# Statistical analysis
python test_statistical_analysis.py
```

## 📊 Data Systems

### Harvard Course Data
- **Source**: `src/data/harvard-course-enrollment-fall-2015.csv`
- **Size**: 2,869 courses from 69 departments
- **Usage**: `generate_harvard_catalog(n=100, seed=42)`

### Synthetic Data
- **Generation**: `generate_catalog(n=50, seed=42)`
- **Departments**: CS, ENG, MATH, PHYS, STAT
- **Features**: Realistic prerequisites, credit hours, time slots

## 🧠 Memory Backends

### 1. NoneMemory (Intelligent Search)
- **Features**: Keyword matching, scoring, ranking
- **Best for**: Baseline comparisons, simple queries
- **Usage**: Fast, no external dependencies

### 2. VectorMemory (Semantic Search)
- **Features**: TF-IDF or OpenAI embeddings
- **Best for**: Semantic similarity, complex queries
- **Usage**: Requires embeddings computation

### 3. StructuredMemory (SQL-based)
- **Features**: Natural language to SQL conversion
- **Best for**: Precise queries, complex filtering
- **Usage**: Database-backed search

### 4. ReflectiveMemory (Self-correcting)
- **Features**: Plan analysis, violation detection, auto-repair
- **Best for**: Course planning, constraint satisfaction
- **Usage**: Most intelligent, requires LLM

### 5. SolverMemory (Constraint-based)
- **Features**: Formal constraint solving
- **Best for**: Optimization problems
- **Usage**: Mathematical guarantees

## 🌐 Web Interface Features

### Available Pages
- **Home**: System overview and quick access
- **Experiments**: Run and compare backends
- **Analysis**: View results and statistics
- **Scaling**: Performance analysis
- **Enhanced**: Advanced experiments

### Interactive Features
- Real-time experiment execution
- Backend comparison charts
- Data upload and processing
- Multi-semester planning
- Result visualization

## 🔧 Configuration

### OpenAI Setup
Your system automatically detects OpenAI configuration from:
1. `.env` file (recommended)
2. `.openai_config` file
3. Environment variables

### Environment Variables
```bash
OPENAI_API_KEY=your_api_key_here
```

## 📈 Research Capabilities

### 1. Backend Comparison
- Performance metrics
- Accuracy analysis
- Speed benchmarks
- Memory usage

### 2. Data Analysis
- Harvard vs synthetic data
- Course distribution analysis
- Prerequisite network analysis
- Enrollment pattern analysis

### 3. RAG Evaluation
- Prompt effectiveness
- Response quality
- Context utilization
- Error analysis

### 4. Multi-semester Simulation
- Graduation planning
- Course sequencing
- Constraint satisfaction
- Timeline optimization

## 🎯 Research Workflows

### Workflow 1: Basic Backend Comparison
```bash
# 1. Run comprehensive test
python run_research.py

# 2. Compare specific backends
python compare_rag_systems.py

# 3. Analyze results
python test_backends.py
```

### Workflow 2: Harvard Data Analysis
```bash
# 1. Load and analyze Harvard data
python demo_harvard_data.py

# 2. Compare with synthetic data
python -c "
from src.data.catalog_generator import generate_catalog, generate_harvard_catalog
synthetic = generate_catalog(n=100, seed=42)
harvard = generate_harvard_catalog(n=100, seed=42)
print(f'Synthetic: {len(synthetic)} courses')
print(f'Harvard: {len(harvard)} courses')
"

# 3. Run experiments with Harvard data
python -m src.core.experiment --trials 5 --use-harvard
```

### Workflow 3: RAG System Evaluation
```bash
# 1. Analyze prompts
python analyze_rag_prompts.py

# 2. Test each system
python demo_vector_rag.py
python demo_structured_rag.py
python demo_reflective_rag.py

# 3. Compare performance
python compare_rag_systems.py
```

### Workflow 4: Web-based Research
```bash
# 1. Start web interface
python start_web.py

# 2. Open browser to http://localhost:8000

# 3. Run experiments through web UI

# 4. Download results and analyze
```

## 🔍 Troubleshooting

### Common Issues

1. **OpenAI not working**
   - Check `.env` file has correct API key
   - Run `python test_openai_integration.py`

2. **Harvard data not loading**
   - Verify CSV file exists at correct path
   - Check file permissions

3. **Web interface not starting**
   - Check port 8000 is available
   - Install FastAPI dependencies if needed

4. **Experiments failing**
   - Check memory backend configuration
   - Verify data generation works

### Debug Commands
```bash
# Check system status
python -c "from src.core.llm_detector import print_llm_status; print_llm_status()"

# Test data loading
python -c "from src.data.catalog_generator import generate_catalog; print(len(generate_catalog(n=10)))"

# Test memory backend
python -c "from src.memory.none import NoneMemory; m = NoneMemory(); print('NoneMemory works')"
```

## 📚 Research Papers and Documentation

### Key Files
- `RESEARCH_PAPER.tex`: Main research paper
- `coursebench_full_paper.tex`: Complete paper
- `DATASET_CARD.md`: Dataset documentation
- `DOCUMENTATION.md`: Technical documentation

### Results Directory
- `results/`: All experimental results
- `results/case_studies/`: Detailed case studies
- `results/backend_analysis.csv`: Performance analysis

## 🎉 Success Indicators

Your system is working correctly if:
- ✅ `python run_research.py` completes successfully
- ✅ OpenAI integration shows "Ready" status
- ✅ Harvard data loads 2,869 courses
- ✅ Memory backends return intelligent results
- ✅ Web interface starts without errors
- ✅ No dummy results in any component

## 🚀 Ready for Research!

Your CourseBench system is **fully operational** and ready for research. All components have been tested, all dummy results removed, and all systems integrated with your OpenAI configuration.

**Start with**: `python run_research.py` to see everything in action!
