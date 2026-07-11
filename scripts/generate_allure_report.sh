#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
RESULTS_DIR="$PROJECT_ROOT/reports/allure-results"
REPORT_DIR="$PROJECT_ROOT/reports/allure-report"

if ! command -v allure &> /dev/null; then
    echo "Error: allure CLI not found. Install it first:"
    echo "  npm install -g allure-commandline"
    exit 1
fi

if [ ! -d "$RESULTS_DIR" ] || [ -z "$(ls -A "$RESULTS_DIR" 2>/dev/null)" ]; then
    echo "Error: No Allure results found in $RESULTS_DIR"
    echo "Run tests first: pytest tests/android/ --platform=android -v"
    exit 1
fi

echo "Generating Allure report..."
allure generate "$RESULTS_DIR" -o "$REPORT_DIR" --clean
echo "Report generated at: $REPORT_DIR"
echo "Open with: allure open $REPORT_DIR"
