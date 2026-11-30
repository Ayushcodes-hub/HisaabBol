# HisaabBol

Voice-first digital khata and business assistant.

## Development

Backend:
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload

Frontend:
cd frontend
npm install
npm run dev
