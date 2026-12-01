from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from analyzer import analyze_url
from database import save_test_result, get_recent_history

app = FastAPI(
    title="Mobile Friendly Test API",
    description="Python FastAPI backend for real-time mobile friendliness audit",
    version="1.0.0"
)

# Enable CORS for frontend localhost access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    url: str

@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "engine": "Python FastAPI",
        "version": "1.0.0"
    }

@app.post("/api/analyze")
async def analyze_endpoint(payload: AnalyzeRequest):
    if not payload.url or not isinstance(payload.url, str):
        raise HTTPException(status_code=400, detail="Valid URL parameter is required")
    
    print(f"[Python Analyzer] Processing real-time audit for: {payload.url}")
    result = await analyze_url(payload.url)
    
    # Save test result to history storage
    saved_record = save_test_result(result)
    
    return {
        "success": True,
        "data": result,
        "savedRecord": saved_record
    }

@app.get("/api/history")
async def history_endpoint(limit: int = Query(default=15, ge=1, le=50)):
    history = get_recent_history(limit)
    return {
        "success": True,
        "history": history
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=5000, reload=True)
