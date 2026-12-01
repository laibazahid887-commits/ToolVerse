def generate_meta_tags(data: dict) -> dict:
    """
    Generates clean, SEO-optimized HTML Meta Tags for search engines, OpenGraph, and Twitter.
    """
    site_title = data.get('siteTitle', '').strip()
    meta_desc = data.get('metaDesc', '').strip()
    meta_keywords = data.get('metaKeywords', '').strip()
    author = data.get('author', '').strip()
    site_url = data.get('siteUrl', 'https://example.com').strip()
    robots_index = data.get('robotsIndex', 'index')
    robots_follow = data.get('robotsFollow', 'follow')
    og_image = data.get('ogImage', '').strip()
    twitter_handle = data.get('twitterHandle', '').strip()
    char_set = data.get('charSet', 'UTF-8')

    if not site_title:
        return {'success': False, 'error': 'Please enter a Site Title to generate meta tags.'}

    tags = []
    tags.append('<!-- Primary Meta Tags -->')
    tags.append(f'<title>{site_title}</title>')
    tags.append(f'<meta name="title" content="{site_title}">')

    if meta_desc:
        tags.append(f'<meta name="description" content="{meta_desc}">')

    if meta_keywords:
        tags.append(f'<meta name="keywords" content="{meta_keywords}">')

    if author:
        tags.append(f'<meta name="author" content="{author}">')

    tags.append(f'<meta name="robots" content="{robots_index}, {robots_follow}">')
    tags.append(f'<meta http-equiv="Content-Type" content="text/html; charset={char_set}">')
    tags.append('<meta name="viewport" content="width=device-width, initial-scale=1.0">')

    tags.append('\n<!-- Open Graph / Facebook / LinkedIn -->')
    tags.append('<meta property="og:type" content="website">')
    tags.append(f'<meta property="og:url" content="{site_url}">')
    tags.append(f'<meta property="og:title" content="{site_title}">')
    if meta_desc:
        tags.append(f'<meta property="og:description" content="{meta_desc}">')
    if og_image:
        tags.append(f'<meta property="og:image" content="{og_image}">')

    tags.append('\n<!-- Twitter Cards -->')
    tags.append('<meta property="twitter:card" content="summary_large_image">')
    tags.append(f'<meta property="twitter:url" content="{site_url}">')
    tags.append(f'<meta property="twitter:title" content="{site_title}">')
    if meta_desc:
        tags.append(f'<meta property="twitter:description" content="{meta_desc}">')
    if og_image:
        tags.append(f'<meta property="twitter:image" content="{og_image}">')
    if twitter_handle:
        tags.append(f'<meta property="twitter:site" content="{twitter_handle}">')

    generated_code = "\n".join(tags)

    return {
        'success': True,
        'siteTitle': site_title,
        'metaDesc': meta_desc,
        'siteUrl': site_url,
        'generatedTags': generated_code
    }
