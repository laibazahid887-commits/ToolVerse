import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional

from services.seo_analyzer import analyze_seo
from services.supabase_client import save_audit_record, get_audit_history

app = FastAPI(title="Website SEO Score Checker API")

# Enable CORS for local static HTML files or separate dev servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    url: str
    targetKeyword: Optional[str] = ""
    keyword: Optional[str] = ""

@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "SEO Score Checker API (Python)",
        "timestamp": os.getenv("PORT", "5000")
    }

@app.get("/api/history")
def audit_history():
    try:
        history = get_audit_history(20)
        return {"success": True, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve audit history: {str(e)}")

@app.post("/api/analyze")
def analyze_endpoint(payload: AnalyzeRequest):
    target_url = payload.url.strip() if payload.url else ""
    target_kw = (payload.targetKeyword or payload.keyword or "").strip()

    if not target_url:
        raise HTTPException(status_code=400, detail="Please provide a valid website URL.")

    try:
        audit_result = analyze_seo(target_url, target_kw)
        
        # Save audit asynchronously / non-blocking fallback
        try:
            save_audit_record(audit_result)
        except Exception as save_err:
            print(f"[Backend Warning] Could not save audit record: {save_err}")

        return audit_result
    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as err:
        print(f"[Backend Exception] SEO Analysis Error: {err}")
        raise HTTPException(status_code=500, detail=str(err) or "An error occurred while analyzing the website SEO score.")

# Serve static frontend files (HTML, CSS, JS) at root path
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 5000))
    print("=================================================")
    print(f"SEO Score Checker Python API running on port {port}")
    print("=================================================")
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=True)
