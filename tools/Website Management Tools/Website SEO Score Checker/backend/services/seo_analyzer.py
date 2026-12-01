import re
import time
from urllib.parse import urlparse
import requests
import urllib3
from bs4 import BeautifulSoup

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

STOP_WORDS = {
    'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not', 'on', 'with',
    'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her',
    'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up',
    'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me', 'when', 'make', 'can', 'like', 'time',
    'no', 'just', 'him', 'know', 'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could',
    'them', 'see', 'other', 'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
    'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way', 'even',
    'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us', 'is', 'are', 'was', 'were'
}

def extract_top_keywords(stripped_text, total_words):
    if not stripped_text or total_words == 0:
        return []
    
    clean_words = re.sub(r'[^a-z0-9\s]', '', stripped_text.lower()).split()
    words = [w for w in clean_words if len(w) > 2 and w not in STOP_WORDS]
    
    counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
        
    sorted_words = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]
    result = []
    for word, count in sorted_words:
        density = round((count / total_words) * 100, 1)
        result.append({
            'word': word,
            'count': count,
            'density': f"{density}%"
        })
    return result

def create_failed_audit(formatted_url, domain, error_message):
    clean_err = str(error_message)
    if 'timed out' in clean_err.lower() or 'timeout' in clean_err.lower():
        clean_err = f"Connection timed out while reaching target website ({domain}). Server took longer than expected to respond."
    elif 'connection refused' in clean_err.lower() or 'failed to establish' in clean_err.lower():
        clean_err = f"Could not connect to {domain}. Website server is unreachable or offline."

    return {
        "url": formatted_url,
        "domain": domain,
        "score": 0,
        "analyzedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "error": clean_err,
        "summary": {"total": 1, "passed": 0, "warnings": 0, "errors": 1, "responseTimeMs": 0, "pageSizeKb": 0},
        "details": {},
        "tests": [
            {
                "id": "test_0",
                "category": "Security & Tech",
                "title": "Connection Status",
                "status": "error",
                "description": clean_err,
                "scoreWeight": 100,
                "recommendation": "Check that the URL is spelled correctly and the web server is online."
            }
        ]
    }

def analyze_seo(target_url: str, target_keyword: str = ""):
    raw_input = target_url.strip()
    has_explicit_scheme = bool(re.match(r'^https?://', raw_input, re.IGNORECASE))
    
    formatted_url = raw_input if has_explicit_scheme else 'https://' + raw_input

    try:
        parsed_url = urlparse(formatted_url)
        domain = parsed_url.hostname or formatted_url
    except Exception:
        raise ValueError("Invalid URL provided. Please enter a valid website address.")

    clean_keyword = target_keyword.strip().lower() if target_keyword else ""

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept-Language': 'en-US,en;q=0.9'
    }

    start_time = time.time()
    response = None
    fetch_error = None

    # First attempt: Try initial formatted_url (HTTPS by default if no scheme)
    try:
        response = requests.get(formatted_url, headers=headers, timeout=(4, 10), allow_redirects=True, verify=False)
    except Exception as e:
        fetch_error = str(e) or "Could not connect to target URL"

    # Smart Fallback: If auto-prepended https:// failed, fallback to http://
    if (fetch_error or response is None) and not has_explicit_scheme and formatted_url.startswith('https://'):
        http_fallback_url = 'http://' + raw_input
        try:
            fallback_res = requests.get(http_fallback_url, headers=headers, timeout=(4, 10), allow_redirects=True, verify=False)
            if fallback_res is not None and fallback_res.status_code < 500:
                response = fallback_res
                formatted_url = http_fallback_url
                parsed_url = urlparse(formatted_url)
                fetch_error = None
        except Exception:
            pass

    response_time_ms = int((time.time() - start_time) * 1000)

    if fetch_error or response is None:
        return create_failed_audit(formatted_url, domain, fetch_error)

    is_https = parsed_url.scheme.lower() == 'https'

    status_code = response.status_code
    response_headers = {k.lower(): v for k, v in response.headers.items()}
    html_content = response.text or ""
    content_bytes = len(response.content)
    page_size_kb = round(content_bytes / 1024, 2)

    soup = BeautifulSoup(html_content, 'html.parser')

    tests = []

    def add_test(category, title, status, description, score_weight, recommendation=""):
        tests.append({
            "id": f"test_{len(tests)}",
            "category": category,
            "title": title,
            "status": status,
            "description": description,
            "scoreWeight": score_weight,
            "recommendation": recommendation
        })

    # --- CATEGORY 1: META & TITLE ---
    title_tag = soup.find('title')
    page_title = title_tag.get_text().strip() if title_tag else ""

    if not page_title:
        add_test('Meta & Title', 'Page Title', 'error', 'Page title tag is completely missing.', 10, 'Add a descriptive <title> tag between 30 and 60 characters long.')
    elif len(page_title) < 30:
        add_test('Meta & Title', 'Page Title', 'warning', f'Page title is too short ({len(page_title)} characters): "{page_title}"', 10, 'Expand title tag to 30-60 characters to include targeted keywords.')
    elif len(page_title) > 65:
        add_test('Meta & Title', 'Page Title', 'warning', f'Page title is too long ({len(page_title)} characters): "{page_title}"', 10, 'Shorten title tag to 30-60 characters to avoid truncation in Google Search.')
    else:
        add_test('Meta & Title', 'Page Title', 'passed', f'Optimal title length ({len(page_title)} characters): "{page_title}"', 10)

    # Meta Description
    meta_desc_tag = soup.find('meta', attrs={'name': re.compile(r'^description$', re.I)}) or \
                    soup.find('meta', attrs={'property': re.compile(r'^og:description$', re.I)})
    meta_description = meta_desc_tag.get('content', '').strip() if meta_desc_tag else ""

    if not meta_description:
        add_test('Meta & Title', 'Meta Description', 'error', 'Meta description is missing.', 10, 'Add a meta description summarizing page content between 120 and 160 characters.')
    elif len(meta_description) < 70:
        add_test('Meta & Title', 'Meta Description', 'warning', f'Meta description is too brief ({len(meta_description)} chars).', 10, 'Expand meta description to 120-160 characters for better search snippet CTR.')
    elif len(meta_description) > 165:
        add_test('Meta & Title', 'Meta Description', 'warning', f'Meta description is slightly long ({len(meta_description)} chars).', 10, 'Keep meta description within 120-160 characters.')
    else:
        add_test('Meta & Title', 'Meta Description', 'passed', f'Optimal meta description length ({len(meta_description)} characters).', 10)

    # Charset
    has_charset = bool(soup.find('meta', charset=True) or soup.find('meta', attrs={'http-equiv': re.compile(r'^content-type$', re.I)}))
    if has_charset:
        add_test('Meta & Title', 'Character Encoding', 'passed', 'HTML charset is specified.', 3)
    else:
        add_test('Meta & Title', 'Character Encoding', 'error', 'HTML character encoding is missing.', 3, 'Add <meta charset="UTF-8"> to avoid rendering glitches.')

    # Language Attribute
    html_tag = soup.find('html')
    html_lang = html_tag.get('lang', '').strip() if html_tag else ""
    if html_lang:
        add_test('Meta & Title', 'Language Declaration', 'passed', f'HTML lang attribute declared: "{html_lang}"', 3)
    else:
        add_test('Meta & Title', 'Language Declaration', 'error', 'Language attribute missing on <html> tag.', 3, 'Add lang attribute to <html> tag, e.g. <html lang="en">.')

    # --- CATEGORY 2: CONTENT & HEADINGS ---
    h1_tags = [h.get_text().strip() for h in soup.find_all('h1')]
    h1_count = len(h1_tags)
    if h1_count == 0:
        add_test('Content & Headings', 'H1 Heading Tag', 'error', 'No H1 main heading found on page.', 8, 'Add exactly one <h1> heading tag representing the main topic.')
    elif h1_count > 1:
        add_test('Content & Headings', 'H1 Heading Tag', 'warning', f'Multiple H1 tags found ({h1_count} H1 tags).', 8, 'Use only one <h1> tag per page to maintain clear document hierarchy.')
    else:
        h1_text = h1_tags[0]
        preview = (h1_text[:50] + '...') if len(h1_text) > 50 else h1_text
        add_test('Content & Headings', 'H1 Heading Tag', 'passed', f'Proper single H1 tag found: "{preview}"', 8)

    h2_count = len(soup.find_all('h2'))
    h3_count = len(soup.find_all('h3'))
    if h2_count + h3_count > 0:
        add_test('Content & Headings', 'Subheadings (H2-H4)', 'passed', f'Structured headings found: H2 ({h2_count}), H3 ({h3_count}).', 5)
    else:
        add_test('Content & Headings', 'Subheadings (H2-H4)', 'warning', 'No H2 or H3 subheadings found on page.', 5, 'Use H2 and H3 tags to organize content sections for search crawlers.')

    # Word Count & Text-to-HTML Ratio
    stripped_text = ' '.join(soup.stripped_strings)
    word_count = len([w for w in stripped_text.split() if len(w) > 1])
    text_bytes = len(stripped_text.encode('utf-8'))
    total_html_bytes = max(1, len(html_content.encode('utf-8')))
    text_to_html_ratio = round((text_bytes / total_html_bytes) * 100, 2)

    if word_count < 250:
        add_test('Content & Headings', 'Word Count & Thin Content', 'warning', f'Low word count ({word_count} words detected).', 5, 'Aim for at least 300-500 words of informative content.')
    else:
        add_test('Content & Headings', 'Word Count & Thin Content', 'passed', f'Good content length ({word_count} words detected).', 5)

    if text_to_html_ratio >= 15:
        add_test('Content & Headings', 'Text-to-HTML Code Ratio', 'passed', f'Optimal Text-to-HTML ratio: {text_to_html_ratio}%', 6)
    elif text_to_html_ratio >= 8:
        add_test('Content & Headings', 'Text-to-HTML Code Ratio', 'warning', f'Low Text-to-HTML ratio ({text_to_html_ratio}%). Page has heavy HTML markup relative to text.', 6, 'Increase text content or clean up inline CSS/JS.')
    else:
        add_test('Content & Headings', 'Text-to-HTML Code Ratio', 'error', f'Poor Text-to-HTML ratio ({text_to_html_ratio}%).', 6, 'Reduce heavy HTML code overhead and add content.')

    top_keywords = extract_top_keywords(stripped_text, word_count)

    # --- CATEGORY 3: TARGET KEYWORD AUDIT ---
    keyword_audit_result = None
    if clean_keyword:
        kw_in_title = clean_keyword in page_title.lower()
        kw_in_meta_desc = clean_keyword in meta_description.lower()
        kw_in_h1 = any(clean_keyword in h.lower() for h in h1_tags)
        url_lower = formatted_url.lower()
        kw_slug_dash = clean_keyword.replace(' ', '-')
        kw_slug_nodash = clean_keyword.replace(' ', '')
        kw_in_url = (kw_slug_dash in url_lower) or (kw_slug_nodash in url_lower)

        kw_matches = re.findall(re.escape(clean_keyword), stripped_text.lower())
        kw_occurrences = len(kw_matches)
        kw_density_val = round((kw_occurrences / word_count * 100), 2) if word_count > 0 else 0.0

        if kw_in_title:
            add_test('Target Keyword Audit', 'Keyword in Page Title', 'passed', f'Target keyword "{clean_keyword}" found in <title> tag.', 10)
        else:
            add_test('Target Keyword Audit', 'Keyword in Page Title', 'error', f'Target keyword "{clean_keyword}" is missing from <title> tag.', 10, f'Include "{clean_keyword}" naturally near the beginning of your title tag.')

        if kw_in_meta_desc:
            add_test('Target Keyword Audit', 'Keyword in Meta Description', 'passed', f'Target keyword "{clean_keyword}" found in Meta Description.', 8)
        else:
            add_test('Target Keyword Audit', 'Keyword in Meta Description', 'warning', f'Target keyword "{clean_keyword}" is missing from Meta Description.', 8, f'Include "{clean_keyword}" in your meta description snippet.')

        if kw_in_h1:
            add_test('Target Keyword Audit', 'Keyword in H1 Main Heading', 'passed', f'Target keyword "{clean_keyword}" found in H1 heading.', 8)
        else:
            add_test('Target Keyword Audit', 'Keyword in H1 Main Heading', 'error', f'Target keyword "{clean_keyword}" missing from main <h1> heading.', 8, f'Add "{clean_keyword}" to your <h1> main heading.')

        if kw_in_url:
            add_test('Target Keyword Audit', 'Keyword in URL Permalink', 'passed', f'Target keyword "{clean_keyword}" present in URL address.', 5)
        else:
            add_test('Target Keyword Audit', 'Keyword in URL Permalink', 'warning', f'Target keyword "{clean_keyword}" not found in URL permalink.', 5, f'Consider including "{clean_keyword.replace(" ", "-")}" in the page URL slug.')

        if 0.8 <= kw_density_val <= 3.5:
            add_test('Target Keyword Audit', 'Keyword Density & Frequency', 'passed', f'Optimal keyword density ({kw_density_val}% - {kw_occurrences} occurrences).', 7)
        elif kw_density_val > 3.5:
            add_test('Target Keyword Audit', 'Keyword Density & Frequency', 'warning', f'High keyword density ({kw_density_val}% - {kw_occurrences} occurrences). Risk of Keyword Stuffing penalty.', 7, 'Reduce keyword frequency to stay between 1% and 3% density.')
        else:
            add_test('Target Keyword Audit', 'Keyword Density & Frequency', 'warning', f'Low keyword density ({kw_density_val}% - {kw_occurrences} occurrences).', 7, f'Mention "{clean_keyword}" more frequently in page paragraphs.')

        keyword_audit_result = {
            "keyword": clean_keyword,
            "occurrences": kw_occurrences,
            "density": f"{kw_density_val}%",
            "inTitle": kw_in_title,
            "inMetaDescription": kw_in_meta_desc,
            "inH1": kw_in_h1,
            "inUrl": kw_in_url
        }

    # --- CATEGORY 4: MEDIA & IMAGE OPTIMIZATION ---
    images = soup.find_all('img')
    total_images = len(images)
    missing_alt_count = sum(1 for img in images if not img.get('alt'))

    if total_images == 0:
        add_test('Images & Media', 'Image Alt Tags', 'passed', 'No images present on this page.', 6)
    elif missing_alt_count == 0:
        add_test('Images & Media', 'Image Alt Tags', 'passed', f'All {total_images} images have proper alt attributes.', 6)
    else:
        add_test('Images & Media', 'Image Alt Tags', 'error', f'{missing_alt_count} out of {total_images} images are missing alt text attributes.', 6, 'Add informative alt="" tags to all <img> elements.')

    favicon = soup.find('link', attrs={'rel': re.compile(r'^(shortcut )?icon$', re.I)})
    if favicon or 'favicon' in html_content.lower():
        add_test('Images & Media', 'Favicon Presence', 'passed', 'Favicon icon element declared.', 3)
    else:
        add_test('Images & Media', 'Favicon Presence', 'warning', 'No explicit favicon link declared in HTML head.', 3, 'Include <link rel="icon" href="/favicon.ico">.')

    # --- CATEGORY 5: TECHNICAL & SECURITY ---
    if is_https:
        add_test('Security & Tech', 'HTTPS / SSL Protocol', 'passed', 'Website uses secure HTTPS connection.', 10)
    else:
        add_test('Security & Tech', 'HTTPS / SSL Protocol', 'error', 'Website is serving over insecure HTTP.', 10, 'Install an SSL certificate and redirect HTTP traffic to HTTPS.')

    hsts_header = response_headers.get('strict-transport-security')
    csp_header = response_headers.get('content-security-policy')
    x_frame_header = response_headers.get('x-frame-options')

    if hsts_header:
        add_test('Security & Tech', 'HSTS Security Header', 'passed', 'HTTP Strict Transport Security (HSTS) header enabled.', 5)
    else:
        add_test('Security & Tech', 'HSTS Security Header', 'warning', 'HSTS security header missing.', 5, 'Enable Strict-Transport-Security header.')

    if csp_header or x_frame_header:
        add_test('Security & Tech', 'Content Security Headers', 'passed', 'Security headers present (X-Frame-Options or CSP).', 4)
    else:
        add_test('Security & Tech', 'Content Security Headers', 'warning', 'Security headers (CSP / X-Frame-Options) missing.', 4, 'Set X-Frame-Options and Content-Security-Policy.')

    has_json_ld = bool(soup.find('script', attrs={'type': re.compile(r'^application/ld\+json$', re.I)}))
    has_microdata = bool(soup.find(attrs={'itemscope': True}) or soup.find(attrs={'itemtype': True}))

    if has_json_ld or has_microdata:
        add_test('Security & Tech', 'Structured Data (Schema.org)', 'passed', 'Schema.org structured data (JSON-LD / Microdata) detected.', 6)
    else:
        add_test('Security & Tech', 'Structured Data (Schema.org)', 'warning', 'No JSON-LD Schema.org structured data detected.', 6, 'Add JSON-LD schema markup to help Google understand page entity.')

    canonical_tag = soup.find('link', attrs={'rel': re.compile(r'^canonical$', re.I)})
    canonical_url = canonical_tag.get('href', '').strip() if canonical_tag else ""
    if canonical_url:
        add_test('Security & Tech', 'Canonical URL Tag', 'passed', f'Canonical URL tag present: "{canonical_url}"', 7)
    else:
        add_test('Security & Tech', 'Canonical URL Tag', 'warning', 'No canonical URL tag specified.', 7, 'Add <link rel="canonical" href="...">.')

    viewport_tag = soup.find('meta', attrs={'name': re.compile(r'^viewport$', re.I)})
    viewport_content = viewport_tag.get('content', '').strip() if viewport_tag else ""
    if viewport_content:
        add_test('Security & Tech', 'Mobile Viewport Meta', 'passed', f'Viewport tag specified: "{viewport_content}"', 7)
    else:
        add_test('Security & Tech', 'Mobile Viewport Meta', 'error', 'Viewport meta tag missing for mobile responsiveness.', 7, 'Add <meta name="viewport" content="width=device-width, initial-scale=1.0">.')

    robots_meta_tag = soup.find('meta', attrs={'name': re.compile(r'^robots$', re.I)})
    robots_meta = robots_meta_tag.get('content', '').strip() if robots_meta_tag else ""
    if robots_meta and ('noindex' in robots_meta.lower() or 'none' in robots_meta.lower()):
        add_test('Security & Tech', 'Robots Meta Tag', 'error', f'Robots meta tag restricts indexing: "{robots_meta}"', 8, 'Remove noindex directive.')
    else:
        add_test('Security & Tech', 'Robots Meta Tag', 'passed', f'Robots meta tag configured: "{robots_meta}"' if robots_meta else 'No restrictive robots noindex meta tag found.', 8)

    robots_txt_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    sitemap_url = f"{parsed_url.scheme}://{parsed_url.netloc}/sitemap.xml"

    has_robots_txt = False
    has_sitemap = False

    try:
        r_res = requests.get(robots_txt_url, headers=headers, timeout=3, verify=False)
        has_robots_txt = (r_res.status_code == 200 and len(r_res.text) > 5)
    except Exception:
        pass

    try:
        s_res = requests.get(sitemap_url, headers=headers, timeout=3, verify=False)
        has_sitemap = (s_res.status_code == 200)
    except Exception:
        pass

    if has_robots_txt:
        add_test('Security & Tech', 'robots.txt File', 'passed', 'robots.txt file is publicly accessible.', 4)
    else:
        add_test('Security & Tech', 'robots.txt File', 'warning', 'robots.txt file not found or inaccessible.', 4, 'Create a robots.txt file at domain root.')

    if has_sitemap:
        add_test('Security & Tech', 'XML Sitemap', 'passed', 'sitemap.xml file found at domain root.', 4)
    else:
        add_test('Security & Tech', 'XML Sitemap', 'warning', 'XML Sitemap not found at default /sitemap.xml location.', 4, 'Generate an XML sitemap.')

    url_path = parsed_url.path or ""
    if '_' in url_path:
        add_test('Security & Tech', 'URL Friendly Permalinks', 'warning', 'URL contains underscores instead of hyphens.', 3, 'Use hyphens (-) instead of underscores (_).')
    elif len(parsed_url.query) > 30:
        add_test('Security & Tech', 'URL Friendly Permalinks', 'warning', 'URL contains dynamic parameters.', 3, 'Use static, descriptive URLs.')
    else:
        add_test('Security & Tech', 'URL Friendly Permalinks', 'passed', 'URL structure is clean and SEO-friendly.', 3)

    # --- CATEGORY 6: SOCIAL & OPEN GRAPH ---
    og_title_tag = soup.find('meta', attrs={'property': 'og:title'}) or soup.find('meta', attrs={'name': 'og:title'})
    og_title = og_title_tag.get('content', '') if og_title_tag else ""

    og_desc_tag = soup.find('meta', attrs={'property': 'og:description'}) or soup.find('meta', attrs={'name': 'og:description'})
    og_desc = og_desc_tag.get('content', '') if og_desc_tag else ""

    og_image_tag = soup.find('meta', attrs={'property': 'og:image'}) or soup.find('meta', attrs={'name': 'og:image'})
    og_image = og_image_tag.get('content', '') if og_image_tag else ""

    if og_title and og_desc and og_image:
        add_test('Social & OpenGraph', 'OpenGraph Meta Tags', 'passed', 'Complete OpenGraph tags found (og:title, og:description, og:image).', 5)
    elif og_title or og_image:
        add_test('Social & OpenGraph', 'OpenGraph Meta Tags', 'warning', 'Partial OpenGraph tags found.', 5, 'Include all primary OpenGraph tags.')
    else:
        add_test('Social & OpenGraph', 'OpenGraph Meta Tags', 'error', 'No OpenGraph meta tags found for social sharing.', 5, 'Add OpenGraph tags to customize social previews.')

    twitter_card_tag = soup.find('meta', attrs={'name': re.compile(r'^(twitter:card)$', re.I)}) or soup.find('meta', attrs={'property': re.compile(r'^(twitter:card)$', re.I)})
    twitter_card = twitter_card_tag.get('content', '') if twitter_card_tag else ""
    if twitter_card:
        add_test('Social & OpenGraph', 'Twitter Card Tags', 'passed', f'Twitter card meta tag present: "{twitter_card}"', 3)
    else:
        add_test('Social & OpenGraph', 'Twitter Card Tags', 'warning', 'Twitter Card meta tags not found.', 3, 'Add twitter:card meta tags.')

    # --- CATEGORY 7: LINKS & PERFORMANCE ---
    content_encoding = response_headers.get('content-encoding', '')
    is_compressed = bool(re.search(r'gzip|deflate|br', content_encoding, re.I))

    if is_compressed:
        add_test('Links & Speed', 'GZIP / Brotli Compression', 'passed', f'Server response compression active: "{content_encoding}"', 6)
    else:
        add_test('Links & Speed', 'GZIP / Brotli Compression', 'warning', 'Server response is not compressed (GZIP / Brotli).', 6, 'Enable GZIP or Brotli compression.')

    cache_control = response_headers.get('cache-control') or response_headers.get('expires', '')
    if cache_control and 'no-cache' not in cache_control.lower():
        add_test('Links & Speed', 'Browser Caching Headers', 'passed', f'Cache-Control header configured: "{cache_control[:40]}"', 4)
    else:
        add_test('Links & Speed', 'Browser Caching Headers', 'warning', 'Browser Cache-Control header not configured.', 4, 'Set Cache-Control headers.')

    links = soup.find_all('a', href=True)
    internal_links = 0
    external_links = 0
    for a in links:
        href = a['href'].strip()
        if href.startswith('/') or domain in href:
            internal_links += 1
        elif href.startswith('http'):
            external_links += 1

    add_test('Links & Speed', 'Internal & External Links', 'passed', f'Link Profile: {internal_links} internal, {external_links} external links.', 5)

    if status_code == 200:
        add_test('Links & Speed', 'HTTP Status Code', 'passed', 'Server returned HTTP 200 OK.', 5)
    else:
        add_test('Links & Speed', 'HTTP Status Code', 'error', f'Server returned HTTP status code {status_code}', 5, 'Ensure page returns HTTP 200 status code.')

    if response_time_ms < 800:
        add_test('Links & Speed', 'Server Response Time (TTFB)', 'passed', f'Fast response time: {response_time_ms} ms', 5)
    elif response_time_ms < 2000:
        add_test('Links & Speed', 'Server Response Time (TTFB)', 'warning', f'Moderate response time: {response_time_ms} ms', 5, 'Optimize server caching.')
    else:
        add_test('Links & Speed', 'Server Response Time (TTFB)', 'error', f'Slow response time: {response_time_ms} ms', 5, 'Investigate web host resources.')

    add_test('Links & Speed', 'HTML Page Size', 'passed' if page_size_kb < 100 else 'warning', f'Page size is {page_size_kb} KB', 3, 'Minify HTML, CSS, and JS.' if page_size_kb >= 100 else '')

    # --- CALCULATE SCORE & SUMMARY ---
    max_score = 0
    earned_score = 0
    passed_count = 0
    warning_count = 0
    error_count = 0

    for t in tests:
        weight = t['scoreWeight']
        max_score += weight
        if t['status'] == 'passed':
            earned_score += weight
            passed_count += 1
        elif t['status'] == 'warning':
            earned_score += (weight * 0.5)
            warning_count += 1
        else:
            error_count += 1

    overall_score = min(100, max(0, round((earned_score / max_score) * 100))) if max_score > 0 else 0

    return {
        "url": formatted_url,
        "domain": domain,
        "targetKeyword": clean_keyword,
        "score": overall_score,
        "analyzedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": {
            "total": len(tests),
            "passed": passed_count,
            "warnings": warning_count,
            "errors": error_count,
            "responseTimeMs": response_time_ms,
            "pageSizeKb": page_size_kb
        },
        "details": {
            "title": page_title,
            "metaDescription": meta_description,
            "h1Count": h1_count,
            "h2Count": h2_count,
            "wordCount": word_count,
            "textToHtmlRatio": text_to_html_ratio,
            "totalImages": total_images,
            "missingAltCount": missing_alt_count,
            "isHttps": is_https,
            "isCompressed": is_compressed,
            "hasJsonLd": has_json_ld,
            "hasRobotsTxt": has_robots_txt,
            "hasSitemap": has_sitemap,
            "internalLinks": internal_links,
            "externalLinks": external_links,
            "topKeywords": top_keywords,
            "keywordAudit": keyword_audit_result
        },
        "tests": tests
    }
