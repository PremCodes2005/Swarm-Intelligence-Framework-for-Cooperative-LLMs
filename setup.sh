#!/usr/bin/env bash
set -e

echo "=== Swarm Intelligence Framework setup ==="

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required."
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "Node.js/npm is required for the frontend."
  exit 1
fi

cd backend

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
fi

cd ../frontend
npm install

echo ""
echo "Setup complete."
echo "Terminal 1:"
echo "  cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000"
echo ""
echo "Terminal 2:"
echo "  cd frontend && npm run dev"
