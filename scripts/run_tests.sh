#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

PLATFORM="${1:-android}"
ENV="${2:-dev}"
WORKERS="${3:-1}"
RERUNS="${4:-0}"

CMD="pytest tests/${PLATFORM}/ --platform=${PLATFORM} --env=${ENV} -v"

if [ "$WORKERS" -gt 1 ]; then
    CMD="$CMD -n $WORKERS"
fi

if [ "$RERUNS" -gt 0 ]; then
    CMD="$CMD --reruns $RERUNS"
fi

echo "Running: $CMD"
cd "$PROJECT_ROOT"
eval "$CMD"

echo ""
echo "To view Allure report:"
echo "  allure serve reports/allure-results"
