import os
import re
import json
import asyncio
from datetime import datetime, timezone
from urllib.parse import urlparse, urljoin, urlunparse
from typing import Optional, List

import httpx
import warnings
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from dotenv import load_dotenv

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
from fastapi import FastAPI, Query, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

app = FastAPI(title="XML Sitemap Generator Python API", version="1.0.0")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def clean_url(raw_url: str, ignore_query: bool = True) -> str:
    try:
        parsed = urlparse(raw_url)
        path = parsed.path or '/'
        if len(path) > 1 and path.endswith('/'):
            path = path[:-1]
        
        query = '' if ignore_query else parsed.query
        
        cleaned = urlunparse((
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            path,
            parsed.params,
            query,
            ''  # strip fragment
        ))
        return cleaned
    except Exception:
        return raw_url

def is_asset(pathname: str) -> bool:
    asset_regex = re.compile(
        r'\.(png|jpg|jpeg|gif|svg|webp|ico|css|js|json|xml|pdf|doc|docx|zip|tar|gz|mp3|mp4|avi|mov|woff|woff2|ttf|eot|csv|xlsx)$',
        re.IGNORECASE
    )
    return bool(asset_regex.search(pathname))


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "server": "XML Sitemap Generator Python FastAPI Backend",
        "port": 5001
    }


@app.get("/api/crawl")
async def crawl(
    url: str = Query(..., description="Target website URL"),
    maxPages: int = Query(250, ge=1, le=1000),
    maxDepth: int = Query(5, ge=1, le=10),
    ignoreQuery: str = Query("true"),
    subdomains: str = Query("false")
):
    target_url_input = url.strip()
    if not target_url_input:
        raise HTTPException(status_code=400, detail="URL parameter is required")

    if not re.match(r'^https?://', target_url_input, re.IGNORECASE):
        target_url_input = "https://" + target_url_input

    ignore_query_params = (ignoreQuery.lower() != "false")
    include_subdomains = (subdomains.lower() == "true")

    try:
        parsed_base = urlparse(target_url_input)
        base_hostname = parsed_base.netloc.lower()
        base_clean_domain = re.sub(r'^www\.', '', base_hostname)
        initial_clean_url = clean_url(target_url_input, ignore_query_params)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid URL format")

    async def event_stream():
        visited = set()
        queue = []
        discovered_set = set()

        queue.append({"url": initial_clean_url, "depth": 0})
        discovered_set.add(initial_clean_url)
        visited.add(initial_clean_url)

        # Start event
        start_payload = {
            "type": "start",
            "baseUrl": initial_clean_url,
            "config": {
                "maxPages": maxPages,
                "maxDepth": maxDepth,
                "ignoreQueryParams": ignore_query_params,
                "includeSubdomains": include_subdomains
            }
        }
        yield f"data: {json.dumps(start_payload)}\n\n"

        crawled_count = 0
        start_time = datetime.now()

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 SitemapGenerator/1.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache"
        }

        limits = httpx.Limits(max_keepalive_connections=20, max_connections=50)

        async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=15.0, limits=limits) as client:
            
            # Helper to check domain match
            def is_allowed_domain(target_netloc: str, canonical_domain: str) -> bool:
                netloc_clean = re.sub(r'^www\.', '', target_netloc.lower())
                if include_subdomains:
                    return netloc_clean == canonical_domain or netloc_clean.endswith('.' + canonical_domain)
                return netloc_clean == canonical_domain

            # Optionally check /sitemap.xml to boost discovery of deep pages
            try:
                sitemap_url = urljoin(initial_clean_url, "/sitemap.xml")
                sm_res = await client.get(sitemap_url)
                if sm_res.status_code == 200 and "xml" in sm_res.headers.get("content-type", "").lower():
                    sm_soup = BeautifulSoup(sm_res.text, "html.parser")
                    for loc_tag in sm_soup.find_all("loc"):
                        loc_text = loc_tag.get_text().strip()
                        if loc_text and loc_text.startswith("http"):
                            parsed_loc = urlparse(loc_text)
                            if is_allowed_domain(parsed_loc.netloc, base_clean_domain) and not is_asset(parsed_loc.path):
                                cleaned_loc = clean_url(loc_text, ignore_query_params)
                                if cleaned_loc not in visited:
                                    visited.add(cleaned_loc)
                                    discovered_set.add(cleaned_loc)
                                    queue.append({"url": cleaned_loc, "depth": 1})
            except Exception:
                pass

            # Main Crawl Loop
            while queue and crawled_count < maxPages:
                current_item = queue.pop(0)
                current_url = current_item["url"]
                depth = current_item["depth"]

                crawled_count += 1
                status_code = 0
                content_type = ""
                lastmod = datetime.now(timezone.utc).isoformat()

                try:
                    response = await client.get(current_url)
                    status_code = response.status_code
                    content_type = response.headers.get("content-type", "")
                    raw_lastmod = response.headers.get("last-modified")
                    if raw_lastmod:
                        lastmod = raw_lastmod

                    final_url = str(response.url)
                    final_parsed = urlparse(final_url)
                    
                    # Update canonical base domain on first successful response
                    if depth == 0 and 200 <= status_code < 300:
                        non_www_domain = re.sub(r'^www\.', '', final_parsed.netloc.lower())
                        if non_www_domain:
                            canon_domain = non_www_domain
                    else:
                        canon_domain = base_clean_domain

                    entry = {
                        "loc": clean_url(final_url, ignore_query_params),
                        "depth": depth,
                        "statusCode": status_code,
                        "contentType": content_type,
                        "lastmod": lastmod
                    }

                    crawled_payload = {
                        "type": "crawled",
                        "entry": entry,
                        "stats": {
                            "crawledCount": crawled_count,
                            "discoveredCount": len(discovered_set),
                            "queueLength": len(queue)
                        }
                    }
                    yield f"data: {json.dumps(crawled_payload)}\n\n"

                    # Extract all internal links from HTML
                    if 200 <= status_code < 300 and "html" in content_type.lower() and depth < maxDepth:
                        html_text = response.text
                        soup = BeautifulSoup(html_text, "html.parser")

                        # Find all <a>, <link>, <area> tags
                        for element in soup.find_all(['a', 'link', 'area'], href=True):
                            href = element['href'].strip()
                            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                                continue

                            try:
                                absolute_url = urljoin(final_url, href)
                                parsed_abs = urlparse(absolute_url)

                                if parsed_abs.scheme not in ["http", "https"]:
                                    continue

                                if not is_allowed_domain(parsed_abs.netloc, canon_domain):
                                    continue

                                if is_asset(parsed_abs.path):
                                    continue

                                cleaned_discovered = clean_url(absolute_url, ignore_query_params)
                                if cleaned_discovered not in visited:
                                    visited.add(cleaned_discovered)
                                    discovered_set.add(cleaned_discovered)
                                    queue.append({"url": cleaned_discovered, "depth": depth + 1})
                            except Exception:
                                pass

                except Exception as err:
                    err_msg = "Request Timeout (15s)" if isinstance(err, httpx.TimeoutException) else str(err) or "Fetch failed"
                    entry = {
                        "loc": current_url,
                        "depth": depth,
                        "statusCode": 0,
                        "error": err_msg
                    }
                    crawled_payload = {
                        "type": "crawled",
                        "entry": entry,
                        "stats": {
                            "crawledCount": crawled_count,
                            "discoveredCount": len(discovered_set),
                            "queueLength": len(queue)
                        }
                    }
                    yield f"data: {json.dumps(crawled_payload)}\n\n"

                await asyncio.sleep(0.02)

        # Complete event
        duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)
        complete_payload = {
            "type": "complete",
            "stats": {
                "totalCrawled": crawled_count,
                "totalDiscovered": len(discovered_set),
                "durationMs": duration_ms
            }
        }
        yield f"data: {json.dumps(complete_payload)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# Mount static frontend files at root
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 5001))
    print(f"Python FastAPI Server running on http://localhost:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
