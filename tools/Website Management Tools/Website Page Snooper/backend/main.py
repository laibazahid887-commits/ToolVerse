import os
import time
import re
import json
import hashlib
import asyncio
from typing import Optional, Dict, Any
from urllib.parse import urlparse, urljoin
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
import httpx
from bs4 import BeautifulSoup
import uvicorn

app = FastAPI(
    title="Website Page Snooper API & Web App",
    description="Python FastAPI backend & lightweight frontend for real-time website HTML snooping",
    version="2.0.0"
)

# CORS Middleware Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def normalize_url(raw_url: str) -> str:
    """Ensure URL has http/https scheme and is valid."""
    url_str = raw_url.strip()
    if not re.match(r'^https?://', url_str, re.IGNORECASE):
        url_str = 'https://' + url_str
    
    parsed = urlparse(url_str)
    if not parsed.netloc:
        raise ValueError("Invalid URL provided")
    return url_str

def format_html(html_content: str) -> str:
    """Format and indent HTML code for clean display."""
    if not html_content:
        return ""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        formatted = soup.prettify()
        return formatted[:500000] # Limit formatted string size
    except Exception:
        return html_content[:500000]

def resolve_url(base_url: str, relative_path: Optional[str]) -> Optional[str]:
    """Resolve relative URLs against base URL."""
    if not relative_path:
        return None
    try:
        return urljoin(base_url, relative_path)
    except Exception:
        return relative_path

@app.post("/api/snoop")
async def snoop_webpage(request: Request):
    """Main endpoint to snoop and extract full webpage HTML, meta tags, and assets."""
    start_time = time.time()
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload format")

    raw_url = body.get("url")
    user_agent = body.get("userAgent")
    custom_headers = body.get("customHeaders") or {}

    if not raw_url:
        raise HTTPException(status_code=400, detail="URL is required")

    try:
        target_url = normalize_url(raw_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    default_ua = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36 WebsitePageSnooper/2.0"
    )
    
    headers = {
        "User-Agent": user_agent or default_ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        **custom_headers
    }

    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True, verify=False) as client:
            response = await client.get(target_url, headers=headers)
            end_time = time.time()
            response_time_ms = int((end_time - start_time) * 1000)

            raw_html = response.text
            page_size_kb = round(len(raw_html.encode('utf-8')) / 1024, 2)
            
            # Parse HTML with BeautifulSoup
            soup = BeautifulSoup(raw_html, 'html.parser')
            
            title_tag = soup.find('title')
            title = title_tag.get_text().strip() if title_tag else "No Title Found"

            # Extract Meta Tags
            meta_tags = []
            for tag in soup.find_all('meta'):
                name = (
                    tag.get('name') or 
                    tag.get('property') or 
                    tag.get('http-equiv') or 
                    tag.get('charset') or ''
                )
                content = tag.get('content') or ''
                if name or content:
                    meta_tags.append({"name": str(name), "content": str(content)})

            # Extract Headings (H1 - H4)
            headings = []
            for tag in soup.find_all(['h1', 'h2', 'h3', 'h4']):
                headings.append({
                    "tag": tag.name.upper(),
                    "text": tag.get_text().strip()[:150]
                })

            # Extract Scripts
            scripts = []
            for idx, script_tag in enumerate(soup.find_all('script'), start=1):
                src = script_tag.get('src')
                script_type = script_tag.get('type') or 'text/javascript'
                is_async = script_tag.has_attr('async')
                is_defer = script_tag.has_attr('defer')

                if src:
                    scripts.append({
                        "id": idx,
                        "type": "external",
                        "src": resolve_url(target_url, src),
                        "scriptType": script_type,
                        "async": is_async,
                        "defer": is_defer
                    })
                else:
                    code = script_tag.string or script_tag.get_text() or ''
                    snippet = code.strip()[:100] + "..." if len(code.strip()) > 100 else code.strip()
                    scripts.append({
                        "id": idx,
                        "type": "inline",
                        "codeLength": len(code),
                        "snippet": snippet
                    })

            # Extract Styles
            styles = []
            style_idx = 1
            for link_tag in soup.find_all('link', rel=lambda r: r and 'stylesheet' in r.lower() if isinstance(r, str) else False):
                href = link_tag.get('href')
                if href:
                    styles.append({
                        "id": style_idx,
                        "type": "external",
                        "href": resolve_url(target_url, href)
                    })
                    style_idx += 1

            for style_tag in soup.find_all('style'):
                code = style_tag.string or style_tag.get_text() or ''
                styles.append({
                    "id": style_idx,
                    "type": "inline",
                    "codeLength": len(code)
                })
                style_idx += 1

            # Extract Images
            images = []
            for idx, img_tag in enumerate(soup.find_all('img'), start=1):
                src = img_tag.get('src') or img_tag.get('data-src')
                alt = img_tag.get('alt') or ''
                if src:
                    images.append({
                        "id": idx,
                        "src": resolve_url(target_url, src),
                        "alt": alt
                    })

            # Extract Links
            links = []
            for idx, a_tag in enumerate(soup.find_all('a', href=True), start=1):
                href = a_tag.get('href')
                text = a_tag.get_text().strip() or '[No text]'
                if href and not href.startswith('javascript:'):
                    links.append({
                        "id": idx,
                        "href": resolve_url(target_url, href),
                        "text": text
                    })

            response_headers = {k: v for k, v in response.headers.items()}
            formatted_html = format_html(raw_html)

            result_data = {
                "url": target_url,
                "title": title,
                "statusCode": response.status_code,
                "statusText": response.reason_phrase if hasattr(response, 'reason_phrase') else str(response.status_code),
                "responseTime": response_time_ms,
                "pageSize": f"{page_size_kb} KB",
                "headers": response_headers,
                "metaTags": meta_tags,
                "headings": headings,
                "assets": {
                    "scriptsCount": len(scripts),
                    "stylesCount": len(styles),
                    "imagesCount": len(images),
                    "linksCount": len(links),
                    "scripts": scripts,
                    "styles": styles,
                    "images": images[:100],
                    "links": links[:150]
                },
                "rawHtml": raw_html,
                "formattedHtml": formatted_html
            }

            return JSONResponse({"success": True, "data": result_data})

    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to snoop webpage: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@app.get("/api/proxy")
async def proxy_url(url: str = Query(..., description="Target URL to proxy")):
    """CORS Proxy route for live preview or asset loading."""
    if not url:
        raise HTTPException(status_code=400, detail="Missing url parameter")
    try:
        target_url = normalize_url(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False) as client:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) WebsitePageSnooper/2.0"}
            resp = await client.get(target_url, headers=headers)
            excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
            resp_headers = {k: v for k, v in resp.headers.items() if k.lower() not in excluded_headers}
            return Response(content=resp.content, status_code=resp.status_code, headers=resp_headers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Proxy Error: {str(e)}")

@app.get("/api/snoop/stream")
async def snoop_stream(url: str = Query(...), interval: int = Query(5000)):
    """Server-Sent Events (SSE) stream for real-time webpage monitoring."""
    try:
        target_url = normalize_url(url)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid URL")

    async def event_generator():
        previous_hash = ""
        while True:
            try:
                start_time = time.time()
                async with httpx.AsyncClient(timeout=8.0, follow_redirects=True, verify=False) as client:
                    resp = await client.get(target_url, headers={"User-Agent": "WebsitePageSnooper-LiveMonitor/2.0"})
                    end_time = time.time()
                    resp_time = int((end_time - start_time) * 1000)
                    content = resp.text
                    current_hash = hashlib.md5(content.encode('utf-8')).hexdigest()

                    data_payload = {
                        "timestamp": datetime.now().isoformat(),
                        "status": resp.status_code,
                        "sizeBytes": len(content.encode('utf-8')),
                        "responseTime": resp_time,
                        "hasChanged": (previous_hash != "" and previous_hash != current_hash)
                    }
                    previous_hash = current_hash
                    yield f"data: {json.dumps(data_payload)}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'timestamp': datetime.now().isoformat(), 'error': str(e)})}\n\n"

            await asyncio.sleep(max(3, interval / 1000.0))

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "Website Page Snooper Python Backend",
        "timestamp": datetime.now().isoformat()
    }

# Mount Frontend static files
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
