from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from app.config import CORS_ORIGINS
from app.domain_checker import check_domain_hosting
from app.supabase_client import save_domain_check, get_recent_checks, MEMORY_CHECK_LOGS

app = FastAPI(
    title="Domain Hosting Checker API",
    description="Real-time Domain, WHOIS, IP ASN, and Hosting Provider Lookup Service",
    version="1.0.0"
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CheckDomainRequest(BaseModel):
    domain: str

class CheckDomainResponse(BaseModel):
    given_url: str
    domain: str
    hosting: str
    registrar: str
    server_ip: str
    name_servers: str
    creation_date: str
    expiration_date: str
    updation_date: str
    timestamp: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "Domain Hosting Checker API",
        "endpoints": {
            "check": "/api/check-domain [POST]",
            "recent": "/api/recent-checks [GET]",
            "stats": "/api/stats [GET]"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/check-domain", response_model=CheckDomainResponse)
def api_check_domain(payload: CheckDomainRequest):
    raw_input = payload.domain.strip()
    if not raw_input:
        raise HTTPException(status_code=400, detail="Domain or URL parameter is required.")
        
    result = check_domain_hosting(raw_input)
    save_domain_check(result)
    return result

@app.get("/api/check-domain-get", response_model=CheckDomainResponse)
def api_check_domain_get(domain: str = Query(..., description="Target domain or URL")):
    if not domain.strip():
        raise HTTPException(status_code=400, detail="Domain query parameter is required.")
        
    result = check_domain_hosting(domain)
    save_domain_check(result)
    return result

@app.get("/api/recent-checks")
def api_recent_checks(limit: int = 15):
    logs = get_recent_checks(limit)
    return {"checks": logs}

@app.get("/api/stats")
def api_stats():
    total_checks = len(MEMORY_CHECK_LOGS)
    domains = set([log.get("domain") for log in MEMORY_CHECK_LOGS if log.get("domain")])
    return {
        "total_checks_session": total_checks,
        "unique_domains_checked": len(domains),
        "status": "operational"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
