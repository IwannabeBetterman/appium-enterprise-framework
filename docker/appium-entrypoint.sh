#!/bin/bash
set -euo pipefail

ADB_HOST="${ANDROID_ADB_SERVER_HOST:-host.docker.internal}"
ADB_PORT="${ANDROID_ADB_SERVER_PORT:-5554}"
APPIUM_PORT="${APPIUM_PORT:-4723}"

echo "Connecting to Android device at ${ADB_HOST}:${ADB_PORT} ..."
adb connect "${ADB_HOST}:${ADB_PORT}" || true
adb devices

echo "Starting Appium on 0.0.0.0:${APPIUM_PORT} ..."
exec appium --address 0.0.0.0 --port "${APPIUM_PORT}" --log /tmp/appium.log --log-level info
