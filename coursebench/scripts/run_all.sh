#!/usr/bin/env bash
set -e
pytest -q
python -m src.core.experiment --trials 30
python -m src.core.analyze
echo "Full run done. See results/."
