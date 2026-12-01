import os
import time
import datetime
from urllib.parse import urljoin, urlparse
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

PORT = int(os.getenv('PORT', 5000))
SUPABASE_URL = os.getenv('SUPABASE_URL', '')
SUPABASE_KEY = os.getenv('SUPABASE_ANON_KEY', '')

# Initialize Supabase client if valid credentials are present
supabase = None
if SUPABASE_URL and SUPABASE_KEY and 'xyzcompany' not in SUPABASE_URL and 'your-supabase' not in SUPABASE_URL:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print("Supabase init fallback:", e)

# In-memory cards store fallback
in_memory_cards = []

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "ok",
        "service": "Twitter Card Generator Python API",
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    })

@app.route('/api/scrape', methods=['POST'])
def scrape_url():
    data = request.get_json() or {}
    url = data.get('url', '').strip()
    if not url:
        return jsonify({"success": False, "error": "URL is required"}), 400

    if not (url.startswith('http://') or url.startswith('https://')):
        url = 'https://' + url

    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Compatible; Twitterbot/1.0)'
        }
        resp = requests.get(url, headers=headers, timeout=8)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, 'html.parser')

        def get_meta(names):
            for name in names:
                tag = soup.find('meta', attrs={'name': name}) or soup.find('meta', attrs={'property': name})
                if tag and tag.get('content'):
                    return tag.get('content').strip()
            return ''

        card_type = get_meta(['twitter:card', 'og:type']) or 'summary_large_image'
        site = get_meta(['twitter:site', 'twitter:site:id'])
        creator = get_meta(['twitter:creator', 'twitter:creator:id'])
        title = get_meta(['twitter:title', 'og:title']) or (soup.title.string.strip() if soup.title and soup.title.string else '')
        description = get_meta(['twitter:description', 'og:description', 'description'])
        image = get_meta(['twitter:image', 'twitter:image:src', 'og:image'])
        image_alt = get_meta(['twitter:image:alt', 'og:image:alt'])

        app_country = get_meta(['twitter:app:country'])
        app_iphone_id = get_meta(['twitter:app:id:iphone'])
        app_iphone_name = get_meta(['twitter:app:name:iphone'])
        app_ipad_id = get_meta(['twitter:app:id:ipad'])
        app_googleplay_id = get_meta(['twitter:app:id:googleplay'])
        app_googleplay_name = get_meta(['twitter:app:name:googleplay'])

        player_url = get_meta(['twitter:player'])
        player_width = get_meta(['twitter:player:width'])
        player_height = get_meta(['twitter:player:height'])
        player_stream = get_meta(['twitter:player:stream'])

        # Normalize card type
        normalized_card = 'summary_large_image'
        if 'app' in card_type.lower():
            normalized_card = 'app'
        elif 'player' in card_type.lower():
            normalized_card = 'player'
        elif 'summary' in card_type.lower() and 'large' not in card_type.lower():
            normalized_card = 'summary'

        # Resolve relative image URL
        resolved_image = image
        if image and not (image.startswith('http://') or image.startswith('https://')):
            resolved_image = urljoin(url, image)

        return jsonify({
            "success": True,
            "data": {
                "cardType": normalized_card,
                "site": site if site.startswith('@') else (f"@{site}" if site else ''),
                "creator": creator if creator.startswith('@') else (f"@{creator}" if creator else ''),
                "title": title,
                "description": description,
                "image": resolved_image,
                "imageAlt": image_alt,
                "appCountry": app_country,
                "appIphoneId": app_iphone_id,
                "appIphoneName": app_iphone_name,
                "appIpadId": app_ipad_id,
                "appGoogleplayId": app_googleplay_id,
                "appGoogleplayName": app_googleplay_name,
                "playerUrl": player_url,
                "playerWidth": player_width,
                "playerHeight": player_height,
                "playerStream": player_stream,
                "scrapedUrl": url
            }
        })

    except Exception as e:
        print("Error scraping URL:", str(e))
        return jsonify({
            "success": False,
            "error": "Failed to scrape metadata from URL. Please check the web address and try again."
        }), 500

@app.route('/api/cards', methods=['GET'])
def get_cards():
    if supabase:
        try:
            res = supabase.table('twitter_cards').select('*').order('created_at', desc=True).execute()
            if res.data is not None:
                return jsonify({"success": True, "data": res.data})
        except Exception as e:
            print("Supabase get cards error:", e)

    return jsonify({"success": True, "data": in_memory_cards})

@app.route('/api/cards', methods=['POST'])
def save_card():
    card = request.get_json() or {}
    title = card.get('title') or card.get('appName')
    if not title and card.get('cardType') != 'summary':
        return jsonify({"error": "Title is required"}), 400

    new_card = {
        "id": str(int(time.time() * 1000)),
        "card_type": card.get('cardType', 'summary_large_image'),
        "site": card.get('site', ''),
        "creator": card.get('creator', ''),
        "title": title or '',
        "description": card.get('description', ''),
        "image": card.get('image', ''),
        "image_alt": card.get('imageAlt', ''),
        "app_country": card.get('appCountry', ''),
        "app_iphone_id": card.get('appIphoneId', ''),
        "app_iphone_name": card.get('appName', card.get('appIphoneName', '')),
        "app_ipad_id": card.get('appIpadId', ''),
        "app_googleplay_id": card.get('appGoogleplayId', ''),
        "app_googleplay_name": card.get('appName', card.get('appGoogleplayName', '')),
        "player_url": card.get('playerUrl', ''),
        "player_width": card.get('playerWidth', ''),
        "player_height": card.get('playerHeight', ''),
        "player_stream": card.get('playerStream', ''),
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    if supabase:
        try:
            res = supabase.table('twitter_cards').insert(new_card).execute()
            if res.data and len(res.data) > 0:
                return jsonify({"success": True, "data": res.data[0]})
        except Exception as e:
            print("Supabase save card error:", e)

    in_memory_cards.insert(0, new_card)
    return jsonify({"success": True, "data": new_card})

@app.route('/api/cards/<card_id>', methods=['DELETE'])
def delete_card(card_id):
    global in_memory_cards
    if supabase:
        try:
            res = supabase.table('twitter_cards').delete().eq('id', card_id).execute()
            return jsonify({"success": True, "id": card_id})
        except Exception as e:
            print("Supabase delete card error:", e)

    in_memory_cards = [c for c in in_memory_cards if c.get('id') != card_id]
    return jsonify({"success": True, "id": card_id})

if __name__ == '__main__':
    print(f"Starting Twitter Card Generator Python Backend on port {PORT}...")
    app.run(host='0.0.0.0', port=PORT, debug=True)
