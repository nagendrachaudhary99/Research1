#!/bin/bash
# Test script for RAG demos

echo "=================================="
echo "Testing RAG Demo Scripts"
echo "=================================="

# Activate virtual environment
source .venv/bin/activate

echo ""
echo "1. Testing Vector RAG Demo..."
echo "----------------------------------"
python demo_vector_rag.py
if [ $? -eq 0 ]; then
    echo "✅ Vector RAG Demo: SUCCESS"
else
    echo "❌ Vector RAG Demo: FAILED"
fi

echo ""
echo "2. Testing Structured RAG Demo..."
echo "----------------------------------"
python demo_structured_rag.py
if [ $? -eq 0 ]; then
    echo "✅ Structured RAG Demo: SUCCESS"
else
    echo "❌ Structured RAG Demo: FAILED"
fi

echo ""
echo "3. Testing Reflective RAG Demo..."
echo "----------------------------------"
python demo_reflective_rag.py
if [ $? -eq 0 ]; then
    echo "✅ Reflective RAG Demo: SUCCESS"
else
    echo "❌ Reflective RAG Demo: FAILED"
fi

echo ""
echo "=================================="
echo "All tests complete!"
echo "=================================="

