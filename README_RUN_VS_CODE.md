# Run in VS Code (GUI-focused steps)

1. Open this folder in VS Code: File -> Open Folder -> select `energy-grid-agent`.
2. Backend: open `backend/app/main.py`. Use Run & Debug to create a configuration that runs: uvicorn app.main:app --reload --port 8000
3. Install dependencies: open `backend/requirements.txt`, then use the terminal or Python extension to install requirements.
4. Frontend: open `frontend/package.json`. In VS Code's NPM Scripts panel click `dev` to start the frontend (Vite). Default URL: http://localhost:5173
5. Use the frontend to send queries to: http://localhost:8000/diagnose
6. To upload logs use POST /upload-log (form file upload).

Notes:
- Edit backend/.env to set EMBEDDING_MODEL and other keys.
- If using Ollama, ensure Ollama is running locally and providing embed/complete endpoints.
