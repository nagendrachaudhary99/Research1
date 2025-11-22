# CourseBench Makefile
# Provides convenient commands for development, testing, and deployment

.PHONY: help install clean test lint format build run web repro experiment case-studies docker-build docker-run docker-experiment

# Default target
help:
	@echo "CourseBench - AI Memory Strategy Research Framework"
	@echo "=================================================="
	@echo ""
	@echo "Available commands:"
	@echo "  make install          - Install dependencies and setup environment"
	@echo "  make clean            - Clean up generated files and caches"
	@echo "  make test             - Run all tests"
	@echo "  make lint             - Run linting checks"
	@echo "  make format           - Format code with black"
	@echo "  make build            - Build the project"
	@echo "  make run              - Run a quick experiment"
	@echo "  make web              - Start the web interface"
	@echo "  make repro            - Run one experiment end-to-end (reproducible)"
	@echo "  make experiment       - Run comprehensive experiments"
	@echo "  make case-studies     - Generate case study visualizations"
	@echo "  make docker-build       - Build Docker image"
	@echo "  make docker-run        - Run Docker container"
	@echo "  make docker-experiment - Run experiments in Docker"
	@echo ""

# Environment setup
install:
	@echo "🔧 Setting up CourseBench environment..."
	python3 -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt
	@echo "✅ Environment setup complete!"

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	rm -rf .venv
	rm -rf __pycache__
	rm -rf src/**/__pycache__
	rm -rf .pytest_cache
	rm -rf results/*.csv
	rm -rf results/*.png
	rm -rf results/*.txt
	rm -rf results/case_studies/*.json
	rm -rf results/case_studies/*.html
	find . -name "*.pyc" -delete
	find . -name "*.pyo" -delete
	@echo "✅ Cleanup complete!"

# Testing
test:
	@echo "🧪 Running tests..."
	.venv/bin/python -m pytest tests/ -v
	@echo "✅ Tests completed!"

# Linting
lint:
	@echo "🔍 Running linting checks..."
	.venv/bin/flake8 src/ --max-line-length=100 --ignore=E203,W503
	.venv/bin/mypy src/ --ignore-missing-imports
	@echo "✅ Linting complete!"

# Code formatting
format:
	@echo "🎨 Formatting code..."
	.venv/bin/black src/ --line-length=100
	@echo "✅ Code formatting complete!"

# Build project
build: clean install
	@echo "🏗️ Building CourseBench..."
	@echo "✅ Build complete!"

# Quick run
run:
	@echo "🚀 Running quick experiment..."
	.venv/bin/python -m src.core.experiment --trials 5 --backend all
	@echo "✅ Quick run complete!"

# Web interface
web:
	@echo "🌐 Starting web interface..."
	.venv/bin/python start_web.py &
	@echo "✅ Web interface started at http://localhost:8000"

# Reproducible experiment (one experiment end-to-end)
repro: install
	@echo "🔄 Running reproducible experiment..."
	@echo "=================================="
	@echo "Step 1: Running baseline experiment..."
	.venv/bin/python -m src.core.experiment --trials 10 --backend none
	.venv/bin/python -m src.core.experiment --trials 10 --backend vector
	.venv/bin/python -m src.core.experiment --trials 10 --backend structured
	.venv/bin/python -m src.core.experiment --trials 10 --backend reflective
	@echo "Step 2: Running enhanced experiment with noise..."
	.venv/bin/python -m src.core.experiment --trials 5 --noise-prereq 0.2 --enhanced
	@echo "Step 3: Running multi-semester simulation..."
	.venv/bin/python -m src.core.experiment --trials 3 --multi-semester
	@echo "Step 4: Running scaling experiment..."
	.venv/bin/python -m src.core.experiment --trials 3 --catalog-sizes 100,300
	@echo "Step 5: Generating analysis..."
	.venv/bin/python -m src.core.analyze
	@echo "Step 6: Generating case studies..."
	.venv/bin/python generate_case_studies.py
	@echo "✅ Reproducible experiment complete!"
	@echo "📊 Results available in results/ directory"
	@echo "📁 Case studies available in results/case_studies/"

# Comprehensive experiments
experiment:
	@echo "🧪 Running comprehensive experiments..."
	@echo "====================================="
	@echo "Running baseline experiments..."
	.venv/bin/python -m src.core.experiment --trials 30 --backend all
	@echo "Running enhanced experiments..."
	.venv/bin/python -m src.core.experiment --trials 20 --noise-prereq 0.3 --forgetting-rate 0.1 --enhanced
	@echo "Running multi-semester experiments..."
	.venv/bin/python -m src.core.experiment --trials 15 --multi-semester
	@echo "Running scaling experiments..."
	.venv/bin/python -m src.core.experiment --trials 10 --catalog-sizes 100,300,600,1000
	@echo "Running reflective memory experiments..."
	.venv/bin/python -m src.core.experiment --trials 20 --backend reflective --noise-prereq 0.2 --enhanced
	@echo "Generating comprehensive analysis..."
	.venv/bin/python -m src.core.analyze
	@echo "✅ Comprehensive experiments complete!"

# Case studies
case-studies:
	@echo "📚 Generating case studies..."
	.venv/bin/python generate_case_studies.py
	@echo "✅ Case studies generated!"
	@echo "📁 View results/case_studies/vector_vs_structured_reflective.html"

# Docker commands
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t coursebench:latest .
	@echo "✅ Docker image built!"

docker-run:
	@echo "🐳 Running Docker container..."
	docker run -p 8000:8000 -v $(PWD)/results:/app/results coursebench:latest
	@echo "✅ Docker container running!"

docker-experiment:
	@echo "🐳 Running experiments in Docker..."
	docker run --rm -v $(PWD)/results:/app/results coursebench:latest /app/run_experiment.sh
	@echo "✅ Docker experiments complete!"

# Development workflow
dev-setup: install
	@echo "🛠️ Setting up development environment..."
	.venv/bin/pip install pytest pytest-cov black flake8 mypy
	@echo "✅ Development environment ready!"

# Full workflow
full: clean install test lint format build repro
	@echo "🎉 Full workflow complete!"

# Quick development cycle
quick: format lint test run
	@echo "⚡ Quick development cycle complete!"

# Documentation
docs:
	@echo "📖 Generating documentation..."
	@echo "README.md contains comprehensive documentation"
	@echo "✅ Documentation ready!"

# Status check
status:
	@echo "📊 CourseBench Status"
	@echo "===================="
	@echo "Python version: $$(python --version)"
	@echo "Virtual environment: $$(if [ -d .venv ]; then echo "✅ Active"; else echo "❌ Not found"; fi)"
	@echo "Dependencies: $$(if [ -f requirements.txt ]; then echo "✅ Found"; else echo "❌ Missing"; fi)"
	@echo "Results directory: $$(if [ -d results ]; then echo "✅ Found"; else echo "❌ Missing"; fi)"
	@echo "Case studies: $$(if [ -d results/case_studies ]; then echo "✅ Found"; else echo "❌ Missing"; fi)"
	@echo "Docker: $$(if command -v docker >/dev/null 2>&1; then echo "✅ Available"; else echo "❌ Not installed"; fi)"
