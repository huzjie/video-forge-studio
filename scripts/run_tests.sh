#!/usr/bin/env bash
# Run the full test suite with coverage.
set -e
cd "$(dirname "$0")/.."

export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
export VIDEOFORGE_SECRET_KEY=test-secret-key
export VIDEOFORGE_ENV=test
export VIDEOFORGE_ENGINES=mock

python -m pytest tests/ -v --cov=videoforge --cov-report=term-missing "$@"
