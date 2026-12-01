import os
import time
import uuid
import random
import string
from datetime import datetime
from urllib.parse import urljoin, urlparse

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

PORT = int(os.getenv('PORT', 5005))

# In-memory storage for saved OG tag records
memory_storage = []

USER_AGENT = (
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
    'AppleWebKit/537.36 (KHTML, like Gecko) '
    'Chrome/120.0.0.0 Safari/537.36'
)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': 'Open Graph Generator Python Backend is running',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'records_count': len(memory_storage)
    })

@app.route('/api/scrape-og', methods=['POST'])
def scrape_og():
    data = request.get_json() or {}
    raw_url = data.get('url', '').strip()

    if not raw_url:
        return jsonify({'error': 'URL is required'}), 400

    if not raw_url.startswith(('http://', 'https://')):
        url = 'https://' + raw_url
    else:
        url = raw_url

    try:
        headers = {'User-Agent': USER_AGENT, 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'}
        response = requests.get(url, headers=headers, timeout=8)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        def get_meta(property_or_name):
            # Check property attribute
            meta_tag = soup.find('meta', attrs={'property': property_or_name})
            if meta_tag and meta_tag.get('content'):
                return meta_tag['content'].strip()
            # Check name attribute
            meta_tag = soup.find('meta', attrs={'name': property_or_name})
            if meta_tag and meta_tag.get('content'):
                return meta_tag['content'].strip()
            return ''

        # Title extraction
        title = get_meta('og:title') or get_meta('twitter:title')
        if not title:
            title_tag = soup.find('title')
            title = title_tag.text.strip() if title_tag else ''

        # Description extraction
        description = (
            get_meta('og:description') or
            get_meta('twitter:description') or
            get_meta('description')
        )

        # Image extraction
        image = (
            get_meta('og:image') or
            get_meta('twitter:image') or
            get_meta('twitter:image:src')
        )
        if image:
            image = urljoin(url, image)

        # Canonical URL extraction
        canonical_link = soup.find('link', attrs={'rel': 'canonical'})
        canonical = canonical_link.get('href').strip() if canonical_link and canonical_link.get('href') else get_meta('og:url') or url
        if canonical:
            canonical = urljoin(url, canonical)

        site_name = get_meta('og:site_name')
        og_type = get_meta('og:type') or 'website'
        twitter_card = get_meta('twitter:card') or 'summary_large_image'
        twitter_handle = get_meta('twitter:site') or get_meta('twitter:creator')
        fb_app_id = get_meta('fb:app_id')
        locale = get_meta('og:locale') or 'en_US'

        return jsonify({
            'success': True,
            'url': url,
            'data': {
                'title': title,
                'description': description,
                'image': image,
                'canonical': canonical,
                'siteName': site_name,
                'type': og_type,
                'twitterCard': twitter_card,
                'twitterHandle': twitter_handle,
                'fbAppId': fb_app_id,
                'locale': locale
            }
        })

    except requests.RequestException as err:
        print(f"Error scraping OG tags for {url}: {err}")
        return jsonify({
            'error': 'Failed to scrape website metadata',
            'details': str(err)
        }), 500
    except Exception as err:
        print(f"Unexpected error scraping {url}: {err}")
        return jsonify({
            'error': 'An unexpected error occurred while parsing metadata',
            'details': str(err)
        }), 500

@app.route('/api/og-tags', methods=['POST'])
def save_og_tags():
    og_data = request.get_json() or {}

    title = og_data.get('title', '')
    canonical = og_data.get('canonical') or og_data.get('canonical_url', '')

    if not title and not canonical:
        return jsonify({'error': 'Title or URL is required to save metadata'}), 400

    random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    record_id = og_data.get('id') or f"og_{int(time.time()*1000)}_{random_suffix}"

    record = {
        'id': record_id,
        'title': title,
        'description': og_data.get('description', ''),
        'image_url': og_data.get('image') or og_data.get('image_url', ''),
        'canonical_url': canonical,
        'site_name': og_data.get('siteName') or og_data.get('site_name', ''),
        'og_type': og_data.get('type') or og_data.get('og_type', 'website'),
        'twitter_card': og_data.get('twitterCard') or og_data.get('twitter_card', 'summary_large_image'),
        'twitter_handle': og_data.get('twitterHandle') or og_data.get('twitter_handle', ''),
        'fb_app_id': og_data.get('fbAppId') or og_data.get('fb_app_id', ''),
        'locale': og_data.get('locale', 'en_US'),
        'created_at': datetime.utcnow().isoformat() + 'Z'
    }

    # Prepend record to memory storage
    memory_storage.insert(0, record)

    return jsonify({
        'success': True,
        'record': record,
        'storage': 'memory'
    })

@app.route('/api/og-tags', methods=['GET'])
def get_og_tags():
    return jsonify({
        'success': True,
        'records': memory_storage,
        'storage': 'memory'
    })

@app.route('/api/og-tags/<record_id>', methods=['DELETE'])
def delete_og_tag(record_id):
    global memory_storage
    initial_length = len(memory_storage)
    memory_storage = [item for item in memory_storage if item.get('id') != record_id]

    if len(memory_storage) < initial_length:
        return jsonify({'success': True, 'message': 'Record deleted successfully'})
    else:
        return jsonify({'success': True, 'message': 'Record not found or already deleted'})

if __name__ == '__main__':
    print(f"Python Flask Backend Server running on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT, debug=True)
