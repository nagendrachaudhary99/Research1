# CourseBench Dockerfile
# Multi-stage build for efficient containerization
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create results directory
RUN mkdir -p results/case_studies

# Development stage
FROM base as development

# Install development dependencies
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    black \
    flake8 \
    mypy

# Expose web server port
EXPOSE 8000

# Default command for development
CMD ["python", "-m", "uvicorn", "web.app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Production stage
FROM base as production

# Create non-root user
RUN useradd --create-home --shell /bin/bash coursebench

# Change ownership of app directory
RUN chown -R coursebench:coursebench /app

# Switch to non-root user
USER coursebench

# Expose web server port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command for production
CMD ["python", "-m", "uvicorn", "web.app:app", "--host", "0.0.0.0", "--port", "8000"]

# Experiment stage
FROM base as experiment

# Install additional dependencies for experiments
RUN pip install --no-cache-dir \
    jupyter \
    notebook \
    ipykernel

# Create experiment script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "🧪 Running CourseBench Experiment"\n\
cd /app\n\
python -m src.core.experiment --trials 10 --backend all\n\
python -m src.core.analyze\n\
echo "✅ Experiment completed successfully"\n\
' > /app/run_experiment.sh && chmod +x /app/run_experiment.sh

# Default command for experiments
CMD ["/app/run_experiment.sh"]
