#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"

echo "========================================="
echo "  OTDR Predict - A iniciar o sistema     "
echo "========================================="

VENV_PYTHON="$DIR/.venv/bin/python"
if [ ! -f "$VENV_PYTHON" ]; then
    echo "Ambiente virtual (.venv) não encontrado. A criar..."
    python3 -m venv "$DIR/.venv"
    "$VENV_PYTHON" -m pip install -r "$DIR/backend/requirements.txt"
fi

echo "A iniciar o backend FastAPI em http://127.0.0.1:8000 ..."
cd "$DIR/backend"
"$VENV_PYTHON" -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

echo "A iniciar o frontend Next.js em http://localhost:3000 ..."
cd "$DIR/otdr-predict-front"
npm run dev &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT

echo ""
echo "Sistema em execução:"
echo "  -> Backend API:  http://127.0.0.1:8000 (Docs: http://127.0.0.1:8000/docs)"
echo "  -> Frontend App: http://localhost:3000"
echo ""
echo "Pressione Ctrl+C para encerrar..."
wait
