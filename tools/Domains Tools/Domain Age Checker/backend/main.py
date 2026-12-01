import asyncio
from typing import List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from whois_service import fetch_domain_whois
from supabase_service import save_domain_check, get_recent_checks

app = FastAPI(
    title="Domain Age Checker API",
    description="High-performance domain WHOIS and age lookup service",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DomainCheckRequest(BaseModel):
    domains: List[str] = Field(..., max_length=10, description="Array of up to 10 domain URLs")

@app.get("/")
def read_root():
    return {"message": "Domain Age Checker API Operational", "status": "online"}

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "domain-age-checker"}

@app.post("/api/check-domains")
@app.post("/api/check-bulk")
async def check_domains(payload: DomainCheckRequest):
    raw_domains = payload.domains
    if not raw_domains:
        raise HTTPException(status_code=400, detail="No domain URLs provided.")
        
    # Limit up to 10 URLs per bulk check as requested
    targets = raw_domains[:10]
    
    # Process concurrently with asyncio to ensure fast processing
    loop = asyncio.get_event_loop()
    tasks = [loop.run_in_executor(None, fetch_domain_whois, item) for item in targets if item.strip()]
    
    results = await asyncio.gather(*tasks)
    
    # Save results to Supabase asynchronously in background
    for item in results:
        if "error" not in item:
            save_domain_check(item)
            
    return {
        "success": True,
        "count": len(results),
        "data": results
    }

@app.get("/api/recent-checks")
def fetch_recent():
    data = get_recent_checks(10)
    return {"success": True, "data": data}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
