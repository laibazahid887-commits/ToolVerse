import os
import time
import math
import random
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse, urljoin
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

USER_AGENTS = {
    "browser": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
    "facebook": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "twitter": "Twitterbot/1.0",
    "google": "Googlebot/2.1 (+http://www.google.com/bot.html)",
    "linkedin": "LinkedInBot/1.0 (http://www.linkedin.com)"
}

# Supabase setup (optional fallback)
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
supabase_client = None

if SUPABASE_URL and SUPABASE_ANON_KEY and SUPABASE_URL.startswith("http"):
    try:
        from supabase import create_client
        supabase_client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        print("✅ Supabase client successfully initialized")
    except Exception as e:
        print(f"⚠️ Supabase initialization skipped: {e}")

# In-memory storage database fallback
memory_db: List[Dict[str, Any]] = []

app = FastAPI(
    title="Open Graph Checker API",
    description="Python FastAPI backend for real-time Open Graph analysis, score evaluation, and metadata generation.",
    version="2.0.0"
)

# Enable CORS for frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CheckOgRequest(BaseModel):
    url: str
    userAgent: Optional[str] = "browser"


def resolve_url(base_url: str, relative_url: Optional[str]) -> str:
    if not relative_url:
        return ""
    try:
        return urljoin(base_url, relative_url.strip())
    except Exception:
        return relative_url.strip()


def inspect_image_header(image_url: str) -> Dict[str, Any]:
    if not image_url:
        return {
            "imageUrl": "",
            "isAccessible": False,
            "error": "No image URL provided",
            "contentType": "unknown",
            "contentLengthBytes": None
        }
    try:
        headers = {"User-Agent": USER_AGENTS["browser"]}
        res = requests.head(image_url, headers=headers, timeout=4, allow_redirects=True)
        content_type = res.headers.get("content-type", "unknown")
        content_length_str = res.headers.get("content-length")
        content_length = int(content_length_str) if content_length_str and content_length_str.isdigit() else None
        is_accessible = 200 <= res.status_code < 400

        return {
            "imageUrl": image_url,
            "isAccessible": is_accessible,
            "statusCode": res.status_code,
            "contentType": content_type,
            "contentLengthBytes": content_length,
            "contentLengthKb": round(content_length / 1024, 1) if content_length else None
        }
    except Exception as err:
        return {
            "imageUrl": image_url,
            "isAccessible": False,
            "error": str(err),
            "contentType": "unknown",
            "contentLengthBytes": None
        }


def scrape_og_data(target_url: str, user_agent_key: str = "browser") -> Dict[str, Any]:
    url = target_url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    selected_ua = USER_AGENTS.get(user_agent_key, USER_AGENTS["browser"])
    start_time = time.time()

    try:
        headers = {
            "User-Agent": selected_ua,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9"
        }
        res = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        response_time = int((time.time() - start_time) * 1000)
        status_code = res.status_code
        final_url = res.url

        soup = BeautifulSoup(res.text, "html.parser")

        # Extract Standard HTML Meta
        title_el = soup.find("title")
        desc_el = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "description"})
        keywords_el = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "keywords"})
        author_el = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "author"})
        robots_el = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "robots"})
        viewport_el = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "viewport"})
        canonical_el = soup.find("link", attrs={"rel": lambda x: x and "canonical" in x.lower()})
        favicon_el = soup.find("link", attrs={"rel": lambda x: x and "icon" in x.lower()})

        favicon_href = favicon_el.get("href", "/favicon.ico") if favicon_el else "/favicon.ico"

        standard_meta = {
            "title": title_el.get_text().strip() if title_el else "",
            "description": desc_el.get("content", "").strip() if desc_el else "",
            "keywords": keywords_el.get("content", "").strip() if keywords_el else "",
            "author": author_el.get("content", "").strip() if author_el else "",
            "robots": robots_el.get("content", "").strip() if robots_el else "",
            "viewport": viewport_el.get("content", "").strip() if viewport_el else "",
            "canonical": resolve_url(final_url, canonical_el.get("href", "").strip()) if canonical_el else "",
            "favicon": resolve_url(final_url, favicon_href)
        }

        # Open Graph Meta Tags
        og_meta = {}
        for tag in soup.find_all("meta"):
            prop = tag.get("property") or tag.get("name") or ""
            content = tag.get("content", "")
            if prop.lower().startswith("og:") and content:
                og_meta[prop.lower().strip()] = content.strip()

        # Twitter Meta Tags
        twitter_meta = {}
        for tag in soup.find_all("meta"):
            name = tag.get("name") or tag.get("property") or ""
            content = tag.get("content", "")
            if name.lower().startswith("twitter:") and content:
                twitter_meta[name.lower().strip()] = content.strip()

        # Article Meta Tags
        article_meta = {}
        for tag in soup.find_all("meta"):
            prop = tag.get("property") or ""
            content = tag.get("content", "")
            if prop.lower().startswith("article:") and content:
                article_meta[prop.lower().strip()] = content.strip()

        # JSON-LD Types
        json_ld_types = []
        for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
            try:
                import json
                data = json.loads(script.string or "{}")
                if isinstance(data, dict) and "@type" in data:
                    json_ld_types.append(data["@type"])
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and "@type" in item:
                            json_ld_types.append(item["@type"])
            except Exception:
                pass

        # Resolve relative URLs
        if "og:image" in og_meta:
            og_meta["og:image"] = resolve_url(final_url, og_meta["og:image"])
        if "twitter:image" in twitter_meta:
            twitter_meta["twitter:image"] = resolve_url(final_url, twitter_meta["twitter:image"])

        # Inspect main image
        image_info = None
        target_img = og_meta.get("og:image") or twitter_meta.get("twitter:image")
        if target_img:
            image_info = inspect_image_header(target_img)

        return {
            "success": True,
            "url": url,
            "finalUrl": final_url,
            "statusCode": status_code,
            "responseTime": response_time,
            "userAgentUsed": user_agent_key,
            "standardMeta": standard_meta,
            "ogMeta": og_meta,
            "twitterMeta": twitter_meta,
            "articleMeta": article_meta,
            "jsonLdTypes": json_ld_types,
            "imageInfo": image_info
        }

    except Exception as err:
        return {
            "success": False,
            "url": url,
            "error": str(err),
            "responseTime": int((time.time() - start_time) * 1000)
        }


def analyze_og_score(scraped_data: Dict[str, Any]) -> Dict[str, Any]:
    if not scraped_data.get("success"):
        return {
            "score": 0,
            "grade": "F",
            "passed": [],
            "warnings": [],
            "errors": [{"tag": "Fetch Error", "message": f"Failed to scrape website: {scraped_data.get('error')}"}]
        }

    url = scraped_data.get("url", "")
    og_meta = scraped_data.get("ogMeta", {})
    twitter_meta = scraped_data.get("twitterMeta", {})
    standard_meta = scraped_data.get("standardMeta", {})
    image_info = scraped_data.get("imageInfo")
    response_time = scraped_data.get("responseTime", 0)
    status_code = scraped_data.get("statusCode", 200)

    passed = []
    warnings = []
    errors = []
    score_points = 100

    # 1. HTTP Status check
    if 200 <= status_code < 300:
        passed.append({"tag": "HTTP Status", "message": f"Website returned status code {status_code} (OK)"})
    else:
        score_points -= 25
        errors.append({"tag": "HTTP Status", "message": f"Website returned error status code {status_code}"})

    # 2. HTTPS Check
    if url.startswith("https://"):
        passed.append({"tag": "SSL Security", "message": "Website uses secure HTTPS protocol"})
    else:
        score_points -= 10
        warnings.append({"tag": "SSL Security", "message": "Website is using insecure HTTP protocol"})

    # 3. og:title Check
    og_title = og_meta.get("og:title")
    html_title = standard_meta.get("title")
    if og_title:
        length = len(og_title)
        if 30 <= length <= 60:
            passed.append({"tag": "og:title", "message": f"og:title is optimal length ({length} characters)"})
        elif length < 30:
            score_points -= 5
            warnings.append({"tag": "og:title", "message": f"og:title is short ({length} chars). Recommended: 30-60 characters."})
        else:
            score_points -= 5
            warnings.append({"tag": "og:title", "message": f"og:title is long ({length} chars). Recommended: 30-60 characters."})
    elif html_title:
        score_points -= 10
        warnings.append({"tag": "og:title", "message": "Missing explicit og:title tag (fallback to HTML <title> will be used)"})
    else:
        score_points -= 20
        errors.append({"tag": "og:title", "message": "Missing og:title tag and HTML <title> tag!"})

    # 4. og:description Check
    og_desc = og_meta.get("og:description")
    html_desc = standard_meta.get("description")
    if og_desc:
        length = len(og_desc)
        if 55 <= length <= 200:
            passed.append({"tag": "og:description", "message": f"og:description is optimal length ({length} characters)"})
        elif length < 55:
            score_points -= 5
            warnings.append({"tag": "og:description", "message": f"og:description is concise ({length} chars). Recommended: 55-200 characters."})
        else:
            score_points -= 5
            warnings.append({"tag": "og:description", "message": f"og:description is long ({length} chars). May truncate on social feeds."})
    elif html_desc:
        score_points -= 10
        warnings.append({"tag": "og:description", "message": "Missing explicit og:description tag (fallback to meta description will be used)"})
    else:
        score_points -= 15
        errors.append({"tag": "og:description", "message": "Missing og:description tag and HTML meta description!"})

    # 5. og:image Check
    og_image = og_meta.get("og:image")
    if og_image:
        passed.append({"tag": "og:image", "message": "og:image tag is defined"})
        if image_info:
            if image_info.get("isAccessible"):
                passed.append({"tag": "Image Access", "message": f"og:image URL is accessible ({image_info.get('contentType')}, {image_info.get('contentLengthKb') or 'N/A'} KB)"})
            else:
                score_points -= 15
                errors.append({"tag": "Image Access", "message": f"og:image URL is unreachable or returned error (HTTP {image_info.get('statusCode', 'Failed')})"})

        if og_meta.get("og:image:width") and og_meta.get("og:image:height"):
            passed.append({"tag": "Image Dimensions", "message": f"Image dimensions specified ({og_meta.get('og:image:width')}x{og_meta.get('og:image:height')}px)"})
        else:
            score_points -= 5
            warnings.append({"tag": "Image Dimensions", "message": "Missing og:image:width and og:image:height tags (recommended for faster layout render)"})
    else:
        score_points -= 25
        errors.append({"tag": "og:image", "message": "Missing og:image tag! Social shares will lack visual thumbnail preview."})

    # 6. og:url Check
    if og_meta.get("og:url"):
        passed.append({"tag": "og:url", "message": "og:url tag is defined"})
    else:
        score_points -= 5
        warnings.append({"tag": "og:url", "message": "Missing og:url tag (recommended to set canonical URL for social graph)"})

    # 7. og:type Check
    if og_meta.get("og:type"):
        passed.append({"tag": "og:type", "message": f"og:type is set to '{og_meta.get('og:type')}'"})
    else:
        score_points -= 5
        warnings.append({"tag": "og:type", "message": "Missing og:type tag (defaults to 'website')"})

    # 8. og:site_name Check
    if og_meta.get("og:site_name"):
        passed.append({"tag": "og:site_name", "message": f"og:site_name is set to '{og_meta.get('og:site_name')}'"})
    else:
        warnings.append({"tag": "og:site_name", "message": "Missing og:site_name tag (recommended for brand consistency)"})

    # 9. Twitter Card Check
    tw_card = twitter_meta.get("twitter:card")
    if tw_card:
        passed.append({"tag": "twitter:card", "message": f"twitter:card tag is defined ('{tw_card}')"})
    else:
        score_points -= 10
        warnings.append({"tag": "twitter:card", "message": "Missing twitter:card tag (e.g. summary_large_image or summary)"})

    if twitter_meta.get("twitter:title"):
        passed.append({"tag": "twitter:title", "message": "twitter:title tag is defined"})
    if twitter_meta.get("twitter:description"):
        passed.append({"tag": "twitter:description", "message": "twitter:description tag is defined"})
    if twitter_meta.get("twitter:image"):
        passed.append({"tag": "twitter:image", "message": "twitter:image tag is defined"})

    # 10. Response Speed
    if response_time < 1500:
        passed.append({"tag": "Response Speed", "message": f"Fast website response time ({response_time}ms)"})
    elif response_time < 3000:
        warnings.append({"tag": "Response Speed", "message": f"Moderate response time ({response_time}ms)"})
    else:
        score_points -= 5
        warnings.append({"tag": "Response Speed", "message": f"Slow response time ({response_time}ms). Social crawlers may timeout."})

    score = max(0, min(100, score_points))
    if score < 50:
        grade = "F"
    elif score < 70:
        grade = "C"
    elif score < 85:
        grade = "B"
    elif score < 95:
        grade = "A"
    else:
        grade = "A+"

    return {
        "score": score,
        "grade": grade,
        "passed": passed,
        "warnings": warnings,
        "errors": errors
    }


def save_og_record(check_result: Dict[str, Any]) -> Dict[str, Any]:
    url = check_result.get("url", "")
    domain = urlparse(url).netloc.replace("www.", "")

    standard_meta = check_result.get("standardMeta", {})
    og_meta = check_result.get("ogMeta", {})
    twitter_meta = check_result.get("twitterMeta", {})
    score_data = check_result.get("scoreData", {})

    record_id = f"loc_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"
    record = {
        "id": record_id,
        "url": url,
        "domain": domain or "example.com",
        "title": standard_meta.get("title", ""),
        "description": standard_meta.get("description", ""),
        "og_title": og_meta.get("og:title", ""),
        "og_description": og_meta.get("og:description", ""),
        "og_image": og_meta.get("og:image", ""),
        "og_url": og_meta.get("og:url", ""),
        "og_type": og_meta.get("og:type", ""),
        "og_site_name": og_meta.get("og:site_name", ""),
        "twitter_card": twitter_meta.get("twitter:card", ""),
        "score": score_data.get("score", 0),
        "warnings_count": len(score_data.get("warnings", [])),
        "passed_count": len(score_data.get("passed", [])),
        "meta_data": check_result,
        "created_at": datetime.utcnow().isoformat() + "Z"
    }

    memory_db.insert(0, record)
    if len(memory_db) > 200:
        memory_db.pop()

    if supabase_client:
        try:
            res = supabase_client.table("og_checks").insert([{
                "url": record["url"],
                "domain": record["domain"],
                "title": record["title"],
                "description": record["description"],
                "og_title": record["og_title"],
                "og_description": record["og_description"],
                "og_image": record["og_image"],
                "og_url": record["og_url"],
                "og_type": record["og_type"],
                "og_site_name": record["og_site_name"],
                "twitter_card": record["twitter_card"],
                "score": record["score"],
                "warnings_count": record["warnings_count"],
                "passed_count": record["passed_count"],
                "meta_data": record["meta_data"]
            }]).execute()
            if res.data and len(res.data) > 0:
                record["id"] = res.data[0].get("id", record_id)
        except Exception as e:
            print(f"⚠️ Supabase save record warning: {e}")

    return record


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "Open Graph Checker API (Python FastAPI)",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "database": "Supabase" if supabase_client else "In-Memory Store"
    }


@app.get("/api/user-agents")
def get_user_agents():
    return {"userAgents": list(USER_AGENTS.keys())}


@app.post("/api/check-og")
def check_og(payload: CheckOgRequest):
    if not payload.url or not isinstance(payload.url, str):
        raise HTTPException(status_code=400, detail="URL parameter is required")

    scraped_data = scrape_og_data(payload.url, payload.userAgent or "browser")

    if not scraped_data.get("success"):
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": scraped_data.get("error", "Could not fetch website metadata"),
                "url": scraped_data.get("url")
            }
        )

    score_data = analyze_og_score(scraped_data)
    check_result = {
        **scraped_data,
        "scoreData": score_data
    }

    saved_record = save_og_record(check_result)

    return {
        "success": True,
        "id": saved_record["id"],
        "created_at": saved_record["created_at"],
        **check_result
    }


@app.get("/api/history")
def get_history(limit: int = Query(20, ge=1, le=100)):
    if supabase_client:
        try:
            res = supabase_client.table("og_checks").select("*").order("created_at", desc=True).limit(limit).execute()
            if res.data and len(res.data) > 0:
                return {"history": res.data}
        except Exception as e:
            print(f"⚠️ Supabase history query fallback: {e}")

    return {"history": memory_db[:limit]}


# Serve static files for frontend at root "/"
frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
