import urllib.parse
import urllib.request
import ssl
import re

def fetch_and_analyze_meta_tags(target_input: str) -> dict:
    """
    Crawls URL or parses HTML string to extract and audit webpage Meta Tags.
    """
    if not target_input or not target_input.strip():
        return {'success': False, 'error': 'Please enter a webpage URL or paste HTML code to analyze.'}

    clean_text = target_input.strip()
    html_content = ""
    target_url = ""

    # Check if input is a URL
    if clean_text.startswith(('http://', 'https://')) or ('.' in clean_text and '<html' not in clean_text.lower() and '<title' not in clean_text.lower()):
        target_url = clean_text
        if not target_url.startswith(('http://', 'https://')):
            target_url = 'https://' + target_url

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        }
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
                html_content = resp.read().decode('utf-8', errors='ignore')
        except Exception as e:
            return {'success': False, 'error': f"Could not fetch URL ({target_url}): {str(e)}"}
    else:
        html_content = clean_text
        target_url = "Pasted HTML Snippet"

    # Extract Meta Tags
    title_match = re.search(r'<title[^>]*>(.*?)</title>', html_content, re.IGNORECASE | re.DOTALL)
    page_title = title_match.group(1).strip() if title_match else ""

    def get_meta(name_attr, val):
        m = re.search(rf'<meta[^>]*{name_attr}=["\']?{val}["\']?[^>]*content=["\']([^"\']*)["\']', html_content, re.IGNORECASE)
        if not m:
            m = re.search(rf'<meta[^>]*content=["\']([^"\']*)["\'][^>]*{name_attr}=["\']?{val}["\']?', html_content, re.IGNORECASE)
        return m.group(1).strip() if m else ""

    meta_desc = get_meta('name', 'description')
    meta_keywords = get_meta('name', 'keywords')
    meta_robots = get_meta('name', 'robots')
    meta_author = get_meta('name', 'author')
    meta_viewport = get_meta('name', 'viewport')

    og_title = get_meta('property', 'og:title')
    og_desc = get_meta('property', 'og:description')
    og_image = get_meta('property', 'og:image')
    og_type = get_meta('property', 'og:type')

    twitter_card = get_meta('name', 'twitter:card') or get_meta('property', 'twitter:card')
    twitter_title = get_meta('name', 'twitter:title') or get_meta('property', 'twitter:title')

    canonical_match = re.search(r'<link[^>]*rel=["\']?canonical["\']?[^>]*href=["\']([^"\']*)["\']', html_content, re.IGNORECASE)
    canonical_url = canonical_match.group(1).strip() if canonical_match else ""

    # Audit & Scoring
    audit_items = []
    score = 0
    max_score = 100

    # Title Audit
    title_len = len(page_title)
    if 30 <= title_len <= 60:
        audit_items.append({"tag": "Title Tag", "value": page_title, "len": f"{title_len} chars", "status": "Pass", "note": "Optimal length (30-60 chars)"})
        score += 25
    elif title_len > 0:
        audit_items.append({"tag": "Title Tag", "value": page_title, "len": f"{title_len} chars", "status": "Warning", "note": "Length should be between 30 and 60 chars"})
        score += 15
    else:
        audit_items.append({"tag": "Title Tag", "value": "Missing", "len": "0 chars", "status": "Fail", "note": "Title tag is missing!"})

    # Description Audit
    desc_len = len(meta_desc)
    if 120 <= desc_len <= 160:
        audit_items.append({"tag": "Meta Description", "value": meta_desc, "len": f"{desc_len} chars", "status": "Pass", "note": "Optimal length (120-160 chars)"})
        score += 25
    elif desc_len > 0:
        audit_items.append({"tag": "Meta Description", "value": meta_desc, "len": f"{desc_len} chars", "status": "Warning", "note": "Length should be between 120 and 160 chars"})
        score += 15
    else:
        audit_items.append({"tag": "Meta Description", "value": "Missing", "len": "0 chars", "status": "Fail", "note": "Meta description is missing!"})

    # Viewport Audit
    if meta_viewport:
        audit_items.append({"tag": "Viewport Meta", "value": meta_viewport, "len": "-", "status": "Pass", "note": "Mobile responsive tag present"})
        score += 15
    else:
        audit_items.append({"tag": "Viewport Meta", "value": "Missing", "len": "-", "status": "Fail", "note": "Viewport meta tag is missing!"})

    # OpenGraph Audit
    if og_title and og_image:
        audit_items.append({"tag": "OpenGraph Tags", "value": f"Title & Image found ({og_title})", "len": "-", "status": "Pass", "note": "Facebook / Social sharing tags configured"})
        score += 20
    elif og_title or og_image:
        audit_items.append({"tag": "OpenGraph Tags", "value": "Incomplete", "len": "-", "status": "Warning", "note": "Some OpenGraph tags are missing"})
        score += 10
    else:
        audit_items.append({"tag": "OpenGraph Tags", "value": "Missing", "len": "-", "status": "Warning", "note": "OpenGraph social tags not configured"})
        score += 5

    # Robots & Canonical Audit
    if canonical_url:
        audit_items.append({"tag": "Canonical Tag", "value": canonical_url, "len": "-", "status": "Pass", "note": "Canonical URL prevents duplicate content"})
        score += 15
    else:
        audit_items.append({"tag": "Canonical Tag", "value": "Missing", "len": "-", "status": "Warning", "note": "Canonical link tag not specified"})

    return {
        'success': True,
        'targetUrl': target_url,
        'seoScore': score,
        'auditTable': audit_items,
        'pageTitle': page_title,
        'metaDesc': meta_desc,
        'metaRobots': meta_robots or 'index, follow',
        'canonicalUrl': canonical_url
    }
