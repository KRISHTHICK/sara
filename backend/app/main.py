from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os
import uvicorn
from dotenv import load_dotenv

from .rag_store import RAGStore, ingest_files, query_rag

load_dotenv()


app = FastAPI(title="Energy Grid Fault Diagnosis Agent")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# frontend directory
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

DATA_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "data"))
rag = RAGStore(index_path="./faiss_index", embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))

class DiagnoseRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class UploadResponse(BaseModel):
    filename: str
    status: str

# serve frontend index.html
@app.get("/")
def root():
    return FileResponse(os.path.join(frontend_dir, "index.html"))

@app.get("/status")
def status():
    return {"ready": True}

@app.post("/upload-log", response_model=UploadResponse)
async def upload_log(file: UploadFile = File(...)):
    os.makedirs(DATA_DIR, exist_ok=True)
    dest = os.path.join(DATA_DIR, file.filename)
    with open(dest, "wb") as f:
        f.write(await file.read())
    ingest_files(rag, [dest])
    return {"filename": file.filename, "status": "ingested"}

@app.post("/diagnose")
async def diagnose(req: DiagnoseRequest):
    if not req.query:
        raise HTTPException(status_code=400, detail="Query required")
    try:
        answer = query_rag(rag, req.query, top_k=req.top_k)
        if not answer:
            answer = "No data ingested yet. Upload CSV first."
    except Exception as e:
        answer = f"Error querying RAG: {str(e)}"
    return {"query": req.query, "diagnosis": answer}

@app.get("/demo")
def demo():
    return {
        "diagnosis": "Under-voltage fault detected at 14:31–14:32 with high current load (25–27 A).",
        "suggestions": [
            "Check transformer tap changer.",
            "Inspect feeder lines for overload.",
            "Verify SCADA sensor calibration."
        ]
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
