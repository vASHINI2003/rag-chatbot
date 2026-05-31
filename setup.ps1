# RAG Chatbot Setup Script (Windows PowerShell)

Write-Host "`n=== RAG Chatbot Setup ===" -ForegroundColor Cyan

# Backend setup
Write-Host "`n[1/3] Setting up Python backend..." -ForegroundColor Yellow
Set-Location backend

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  Created .env from .env.example — edit it with your credentials!" -ForegroundColor Green
}

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

Set-Location ..

# Frontend setup
Write-Host "`n[2/3] Setting up React frontend..." -ForegroundColor Yellow
Set-Location frontend
npm install
Set-Location ..

Write-Host "`n[3/3] Setup complete!" -ForegroundColor Green
Write-Host @"

Next steps:
  1. Edit backend\.env with your GROQ_API_KEY and DATABASE_URL
  2. Create the PostgreSQL database: createdb chatbot
  3. Start backend:  cd backend && .\venv\Scripts\Activate.ps1 && uvicorn main:app --reload
  4. Start frontend: cd frontend && npm run dev
  5. Open http://localhost:5173

"@ -ForegroundColor White
