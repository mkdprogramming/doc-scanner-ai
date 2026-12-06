"""FastAPI app for Doc Scanner AI."""
import os, uuid
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from src.classifier import scan_text, extract_text_from_bytes

app = FastAPI(title="Doc Scanner AI", version="1.0.0",
              description="Upload a document, get type, fields and summary — local AI heuristic, no key needed.")
STORE: dict[str, dict] = {}  # in-memory demo store

@app.get("/health")
def health():
    return {"status": "ok", "service": "doc-scanner-ai", "mode": "local-heuristic"}

@app.post("/scan")
async def scan(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > int(os.getenv("MAX_UPLOAD_MB", "10")) * 1024 * 1024:
        return JSONResponse({"error": "file too large"}, status_code=413)
    text = extract_text_from_bytes(data, file.filename or "doc.txt")
    result = scan_text(text)
    doc_id = str(uuid.uuid4())[:8]
    STORE[doc_id] = {"id": doc_id, "filename": file.filename, "type": result.doc_type,
                     "confidence": result.confidence, "fields": result.fields,
                     "summary": result.summary, "word_count": result.word_count}
    return STORE[doc_id]

@app.get("/documents")
def list_documents():
    return list(STORE.values())

@app.get("/documents/{doc_id}")
def get_document(doc_id: str):
    return STORE.get(doc_id) or JSONResponse({"error": "not found"}, status_code=404)

@app.get("/")
def root():
    return {"message": "Doc Scanner AI — see /docs", "endpoints": ["/scan", "/documents", "/health"]}

@app.get("/ui")
def ui():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"))
