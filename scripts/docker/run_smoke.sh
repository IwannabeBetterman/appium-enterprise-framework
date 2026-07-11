#!/usr/bin/env bash
set -euo pipefail

ENV="${1:-docker}"
DEVICE="${2:-host.docker.internal:5554}"
TEST_PATH="${3:-tests/android/test_home.py -m smoke}"
RERUNS="${4:-1}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
cd "$PROJECT_ROOT"

echo "Starting Appium container..."
docker compose up -d appium
docker compose ps

echo "Waiting for Appium healthcheck..."
sleep 15

# shellcheck disable=SC2086
docker compose run --rm test-runner \
  pytest ${TEST_PATH} \
  --platform=android \
  --env="${ENV}" \
  --device="${DEVICE}" \
  -v --reruns "${RERUNS}"
