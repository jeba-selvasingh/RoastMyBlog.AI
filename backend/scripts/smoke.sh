#!/usr/bin/env sh
# Quick CI/local smoke: API tests (no Ollama required).
set -e
cd "$(dirname "$0")/.."
pytest -q
