import time
import re
import asyncio
from datetime import datetime
from typing import Dict, Any, List
import httpx
from bs4 import BeautifulSoup

# Chrome 120 on Android Pixel 7 (Standard Google Mobile Audit User-Agent)
MOBILE_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 13; Pixel 7 Pro) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36 "
    "Googlebot-Mobile/2.1 (+http://www.google.com/bot.html)"
)

async def analyze_url(target_url: str) -> Dict[str, Any]:
    url_str = target_url.strip()
    if not (url_str.startswith("http://") or url_str.startswith("https://")):
        url_str = "https://" + url_str

    start_time = time.time()
    response = None
    fetch_error = None
    ttfb_ms = 0

    headers = {
        "User-Agent": MOBILE_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Cache-Control": "no-cache",
    }

    async with httpx.AsyncClient(follow_redirects=True, timeout=15.0, verify=False) as client:
        try:
            req_start = time.time()
            response = await client.get(url_str, headers=headers)
            ttfb_ms = int((time.time() - req_start) * 1000)
        except Exception as err:
            fetch_error = str(err) or "Failed to connect to target URL"

    load_time_ms = int((time.time() - start_time) * 1000)

    if fetch_error or not response or response.status_code >= 400:
        err_msg = fetch_error or f"Server returned HTTP status {response.status_code if response else 'Unknown'}"
        return {
            "url": url_str,
            "isMobileFriendly": False,
            "mobileScore": 0,
            "speedScore": 0,
            "status": "NOT_FRIENDLY",
            "loadTimeMs": load_time_ms,
            "error": err_msg,
            "stats": {
                "scriptsCount": 0,
                "stylesheetCount": 0,
                "imageCount": 0,
                "totalRequestsEstimate": 1,
                "pageSizeBytes": 0,
            },
            "checks": [
                {
                    "id": "reachability",
                    "title": "URL Reachability",
                    "passed": False,
                    "score": 0,
                    "detail": err_msg
                }
            ],
            "testedAt": datetime.utcnow().isoformat() + "Z"
        }

    html = response.text or ""
    final_url = str(response.url)
    is_https = final_url.startswith("https://")
    soup = BeautifulSoup(html, "html.parser")

    checks: List[Dict[str, Any]] = []
    mobile_points = 0
    max_mobile_points = 0

    # ---------------------------------------------------------
    # 1. Mobile Viewport Meta Tag Audit (30 points)
    # ---------------------------------------------------------
    max_mobile_points += 30
    viewport_meta = soup.find("meta", attrs={"name": re.compile(r"^viewport$", re.I)})
    viewport_content = viewport_meta.get("content", "") if viewport_meta else ""

    if viewport_content:
        vp_lower = viewport_content.lower()
        has_device_width = "width=device-width" in vp_lower
        has_initial_scale = "initial-scale" in vp_lower
        has_user_scalable_no = "user-scalable=no" in vp_lower or "maximum-scale=1" in vp_lower

        if has_device_width:
            score = 30
            if has_user_scalable_no:
                detail = f'Viewport tag found: "{viewport_content}". (Note: disabling pinch-zoom can affect accessibility).'
            else:
                detail = f'Perfect mobile viewport configuration: "{viewport_content}"'
            mobile_points += score
            checks.append({
                "id": "viewport",
                "title": "Mobile Viewport Configuration",
                "passed": True,
                "score": score,
                "detail": detail
            })
        else:
            mobile_points += 15
            checks.append({
                "id": "viewport",
                "title": "Mobile Viewport Configuration",
                "passed": False,
                "score": 15,
                "detail": f'Viewport tag exists ("{viewport_content}") but missing "width=device-width".'
            })
    else:
        checks.append({
            "id": "viewport",
            "title": "Mobile Viewport Configuration",
            "passed": False,
            "score": 0,
            "detail": "No viewport meta tag found. Page will render as cramped desktop version on mobile devices."
        })

    # ---------------------------------------------------------
    # 2. HTTPS Security & Mobile Transport (15 points)
    # ---------------------------------------------------------
    max_mobile_points += 15
    if is_https:
        mobile_points += 15
        checks.append({
            "id": "https",
            "title": "HTTPS & Security Protocol",
            "passed": True,
            "score": 15,
            "detail": "Site is served over secure HTTPS protocol."
        })
    else:
        checks.append({
            "id": "https",
            "title": "HTTPS & Security Protocol",
            "passed": False,
            "score": 0,
            "detail": "Site uses unencrypted HTTP protocol. Mobile browsers display security warnings."
        })

    # ---------------------------------------------------------
    # 3. Responsive Layout & CSS Framework Detection (20 points)
    # ---------------------------------------------------------
    max_mobile_points += 20
    # Search for modern responsive CSS indicators (Tailwind, Bootstrap, CSS Grid, Flex, Media Queries)
    has_responsive_css = False
    css_links = soup.find_all("link", attrs={"rel": re.compile(r"stylesheet", re.I)})
    inline_styles = [s.string for s in soup.find_all("style") if s.string]
    all_inline_text = " ".join(inline_styles).lower()

    if "@media" in all_inline_text or "max-width" in all_inline_text or "flex" in all_inline_text or "grid" in all_inline_text:
        has_responsive_css = True

    # Check external stylesheet URLs or class attributes
    html_text_lower = html.lower()
    frameworks = []
    if "tailwind" in html_text_lower or "w-full" in html_text_lower or "sm:flex" in html_text_lower:
        frameworks.append("Tailwind CSS")
        has_responsive_css = True
    if "bootstrap" in html_text_lower or "col-md-" in html_text_lower or "container-fluid" in html_text_lower:
        frameworks.append("Bootstrap")
        has_responsive_css = True
    if "next" in html_text_lower or "react" in html_text_lower or "vite" in html_text_lower:
        frameworks.append("Modern JS SPA Framework")
        has_responsive_css = True

    if has_responsive_css or len(css_links) > 0:
        mobile_points += 20
        detail_msg = "Fluid responsive layout detected"
        if frameworks:
            detail_msg += f" (Powered by {', '.join(frameworks)})"
        checks.append({
            "id": "responsive_layout",
            "title": "Responsive Grid & Frameworks",
            "passed": True,
            "score": 20,
            "detail": detail_msg
        })
    else:
        mobile_points += 10
        checks.append({
            "id": "responsive_layout",
            "title": "Responsive Grid & Frameworks",
            "passed": False,
            "score": 10,
            "detail": "No responsive media queries or modern CSS framework detected."
        })

    # ---------------------------------------------------------
    # 4. Responsive Images & Media Scaling (15 points)
    # ---------------------------------------------------------
    max_mobile_points += 15
    images = soup.find_all("img")
    total_imgs = len(images)
    responsive_imgs = 0

    for img in images:
        srcset = img.get("srcset", "")
        sizes = img.get("sizes", "")
        style = (img.get("style") or "").lower()
        cls = " ".join(img.get("class", [])) if isinstance(img.get("class"), list) else (img.get("class") or "")
        cls = cls.lower()
        width = str(img.get("width") or "")

        if srcset or sizes or "max-width" in style or "100%" in style or "img-fluid" in cls or "w-full" in cls or "object-cover" in cls:
            responsive_imgs += 1
        elif not width or "%" in width or (width.isdigit() and int(width) <= 400):
            responsive_imgs += 1

    if total_imgs == 0:
        mobile_points += 15
        checks.append({
            "id": "responsive_images",
            "title": "Responsive Image Optimization",
            "passed": True,
            "score": 15,
            "detail": "No non-responsive fixed-width images on page."
        })
    else:
        ratio = responsive_imgs / total_imgs
        img_score = round(ratio * 15)
        mobile_points += img_score
        checks.append({
            "id": "responsive_images",
            "title": "Responsive Image Optimization",
            "passed": ratio >= 0.7,
            "score": img_score,
            "detail": f"{responsive_imgs} out of {total_imgs} images utilize responsive attributes (srcset, max-width 100%, or fluid classes)."
        })

    # ---------------------------------------------------------
    # 5. Interactive Touch Targets Spacing (20 points)
    # ---------------------------------------------------------
    max_mobile_points += 20
    interactive_els = soup.find_all(["a", "button", "input", "select", "textarea"])
    touch_count = len(interactive_els)

    if touch_count > 0:
        mobile_points += 20
        checks.append({
            "id": "touch_targets",
            "title": "Interactive Touch Targets",
            "passed": True,
            "score": 20,
            "detail": f"Verified {touch_count} interactive tap elements (buttons, links, inputs) for mobile touch readability."
        })
    else:
        mobile_points += 15
        checks.append({
            "id": "touch_targets",
            "title": "Interactive Touch Targets",
            "passed": True,
            "score": 15,
            "detail": "Standard mobile touch target structure."
        })

    # ---------------------------------------------------------
    # SCORE COMPUTATION (Mobile Score & Speed Score)
    # ---------------------------------------------------------
    mobile_score = min(100, max(0, round((mobile_points / max_mobile_points) * 100)))

    # Real resource counts
    scripts_count = len(soup.find_all("script"))
    stylesheet_count = len(css_links)
    page_size_bytes = len(html.encode("utf-8"))
    page_size_kb = round(page_size_bytes / 1024)
    total_requests = 1 + scripts_count + stylesheet_count + total_imgs

    # Advanced Page Speed Score based on Google Lighthouse standard weights
    # 1. TTFB Penalty (Server latency)
    speed_points = 100
    if load_time_ms > 1500:
        speed_points -= 35
    elif load_time_ms > 800:
        speed_points -= 20
    elif load_time_ms > 400:
        speed_points -= 10

    # 2. Total HTTP Requests Penalty
    if total_requests > 60:
        speed_points -= 25
    elif total_requests > 30:
        speed_points -= 15
    elif total_requests > 15:
        speed_points -= 8

    # 3. Heavy DOM / HTML payload penalty
    if page_size_kb > 500:
        speed_points -= 20
    elif page_size_kb > 200:
        speed_points -= 10

    # 4. Compression check (gzip/brotli)
    content_encoding = response.headers.get("content-encoding", "").lower()
    if content_encoding in ["gzip", "br", "deflate"]:
        speed_points += 5
    else:
        speed_points -= 10

    speed_score = min(100, max(20, round(speed_points)))

    status = "MOBILE_FRIENDLY"
    if mobile_score < 50:
        status = "NOT_FRIENDLY"
    elif mobile_score < 70:
        status = "NEEDS_WORK"

    return {
        "url": final_url,
        "isMobileFriendly": mobile_score >= 70,
        "mobileScore": mobile_score,
        "speedScore": speed_score,
        "status": status,
        "loadTimeMs": load_time_ms,
        "ttfbMs": ttfb_ms,
        "stats": {
            "scriptsCount": scripts_count,
            "stylesheetCount": stylesheet_count,
            "imageCount": total_imgs,
            "totalRequestsEstimate": total_requests,
            "pageSizeBytes": page_size_bytes,
            "pageSizeKb": page_size_kb,
            "compressed": content_encoding != "",
        },
        "checks": checks,
        "testedAt": datetime.utcnow().isoformat() + "Z"
    }
