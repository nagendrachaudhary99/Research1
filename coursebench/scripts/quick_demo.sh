#!/usr/bin/env bash
set -e
python -m src.core.experiment --trials 3
python -m src.core.analyze
echo "Quick demo done. See results/ folder."
