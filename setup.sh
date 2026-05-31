#!/usr/bin/env bash
set -e

echo ""
echo "=== RAG Chatbot Setup ==="

echo ""
echo "[1/3] Setting up Python backend..."
cd backend

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "  Created .env from .env.example — edit it with your credentials!"
fi

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..

echo ""
echo "[2/3] Setting up React frontend..."
cd frontend
npm install
cd ..

echo ""
echo "[3/3] Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit backend/.env with your GROQ_API_KEY and DATABASE_URL"
echo "  2. Create the PostgreSQL database: createdb chatbot"
echo "  3. Start backend:  cd backend && source venv/bin/activate && uvicorn main:app --reload"
echo "  4. Start frontend: cd frontend && npm run dev"
echo "  5. Open http://localhost:5173"
echo ""
