#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

echo "Starting full Docker stack (Jenkins + Appium)..."
docker compose up -d jenkins appium

echo ""
echo "Services:"
echo "  Jenkins : http://localhost:8080"
echo "  Appium  : http://localhost:4723/status"
echo ""
echo "Run smoke tests:"
echo "  ./scripts/docker/run_smoke.sh"
echo ""
echo "Get Jenkins initial password:"
echo "  docker exec appium-jenkins cat /var/jenkins_home/secrets/initialAdminPassword"
