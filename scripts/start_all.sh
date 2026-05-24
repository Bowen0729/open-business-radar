#!/bin/bash

echo "========================================"
echo "  Business Radar Startup Script"
echo "========================================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKEND_DIR="$PROJECT_ROOT"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
CONDA_PYTHON="C:/Users/bowen/.conda/envs/open-business-radar/python.exe"

echo "SCRIPT_DIR: $SCRIPT_DIR"
echo "PROJECT_ROOT: $PROJECT_ROOT"
echo "BACKEND_DIR: $BACKEND_DIR"
echo "FRONTEND_DIR: $FRONTEND_DIR"
echo "CONDA_PYTHON: $CONDA_PYTHON"
echo ""

echo "[1/2] Starting Backend API..."
cd "$BACKEND_DIR"
"$CONDA_PYTHON" scripts/run_api.py &
BACKEND_PID=$!

echo ""
echo "[2/2] Starting Frontend..."
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "  Services starting..."
echo "  - Backend API: http://localhost:8000"
echo "  - Frontend:     http://localhost:5173"
echo "========================================"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM

wait
