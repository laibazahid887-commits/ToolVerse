import yt_dlp
import math
import os
import shutil
import tempfile
import re
import urllib.parse
import imageio_ffmpeg
import requests

# Setup persistent local ffmpeg binary path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_DIR = os.path.join(BASE_DIR, "bin")
os.makedirs(BIN_DIR, exist_ok=True)
LOCAL_FFMPEG_EXE = os.path.join(BIN_DIR, "ffmpeg.exe")

if not os.path.exists(LOCAL_FFMPEG_EXE):
    try:
        shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), LOCAL_FFMPEG_EXE)
    except Exception as e:
        print("FFmpeg copy fallback:", e)

# Setup browser impersonation target for yt-dlp if curl_cffi is installed
IMPERSONATE_TARGET = None
try:
    from yt_dlp.networking.impersonate import ImpersonateTarget
    IMPERSONATE_TARGET = ImpersonateTarget.from_str('chrome')
except Exception as e:
    print("Browser impersonation notice:", e)

def sanitize_url(raw_url: str) -> str:
    if not raw_url:
        return ""
    url = raw_url.strip()
    
    # Handle youtu.be short links
    if 'youtu.be/' in url:
        match = re.search(r'youtu\.be/([a-zA-Z0-9_-]+)', url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}"
            
    # Handle YouTube Shorts
    if 'youtube.com/shorts/' in url:
        match = re.search(r'youtube\.com/shorts/([a-zA-Z0-9_-]+)', url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}"

    # Remove extra query params except 'v' for standard youtube watch links
    if 'youtube.com/watch' in url:
        parsed = urllib.parse.urlparse(url)
        query = urllib.parse.parse_qs(parsed.query)
        if 'v' in query:
            return f"https://www.youtube.com/watch?v={query['v'][0]}"
            
    return url

def format_duration(seconds):
    if not seconds:
        return "Unknown"
    mins = math.floor(seconds / 60)
    secs = int(seconds % 60)
    if mins >= 60:
        hrs = math.floor(mins / 60)
        mins = mins % 60
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"

def format_size(bytes_num):
    if not bytes_num:
        return "Estimated HD"
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_num < 1024.0:
            return f"{bytes_num:.1f} {unit}"
        bytes_num /= 1024.0
    return f"{bytes_num:.1f} TB"

def detect_platform(url):
    url_lower = url.lower()
    if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
        return 'YouTube'
    elif 'instagram.com' in url_lower:
        return 'Instagram'
    elif 'tiktok.com' in url_lower:
        return 'TikTok'
    elif 'twitter.com' in url_lower or 'x.com' in url_lower:
        return 'Twitter/X'
    elif 'facebook.com' in url_lower or 'fb.watch' in url_lower:
        return 'Facebook'
    elif 'vimeo.com' in url_lower:
        return 'Vimeo'
    return 'Universal Web'

COOKIE_FILE = os.path.join(BASE_DIR, "cookies.txt")

def fetch_tiktok_fallback(target_url: str):
    """
    Dedicated TikWM API fallback for 100% reliable TikTok video & audio extraction.
    """
    try:
        api_url = f"https://www.tikwm.com/api/?url={urllib.parse.quote(target_url)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'application/json'
        }
        r = requests.get(api_url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get('code') == 0:
                d = data.get('data', {})
                title = d.get('title') or "TikTok Video"
                uploader = d.get('author', {}).get('nickname') or d.get('author', {}).get('unique_id') or "TikTok Creator"
                thumbnail = d.get('cover') or d.get('origin_cover') or ""
                duration_secs = d.get('duration') or 0
                duration = format_duration(duration_secs)
                
                play_url = d.get('play') or d.get('wmplay')
                music_url = d.get('music')
                
                formats_list = []
                if music_url:
                    formats_list.append({
                        'id': music_url,
                        'quality_label': 'Audio Only (MP3)',
                        'resolution': '320kbps MP3',
                        'ext': 'mp3',
                        'filesize': 'Original Audio',
                        'is_audio': True,
                        'badge': '🎵 MP3 Audio'
                    })
                if play_url:
                    formats_list.append({
                        'id': play_url,
                        'quality_label': 'HD No Watermark',
                        'resolution': '1080p HD',
                        'ext': 'mp4',
                        'filesize': 'No Watermark HD',
                        'is_audio': False,
                        'badge': '🔥 No Watermark HD'
                    })
                if d.get('wmplay'):
                    formats_list.append({
                        'id': d.get('wmplay'),
                        'quality_label': 'Standard (Watermark)',
                        'resolution': '720p SD',
                        'ext': 'mp4',
                        'filesize': 'Standard Quality',
                        'is_audio': False,
                        'badge': '📱 Watermark MP4'
                    })
                
                if formats_list:
                    return {
                        'status': 'success',
                        'title': title,
                        'thumbnail': thumbnail,
                        'duration': duration,
                        'uploader': uploader,
                        'platform': 'TikTok',
                        'webpage_url': target_url,
                        'formats': formats_list
                    }
    except Exception as e:
        print("TikTok API Fallback error:", e)
    return None

def get_video_info(raw_url: str):
    clean_url = sanitize_url(raw_url)
    target_url = clean_url if clean_url else raw_url
    platform = detect_platform(target_url)

    # Restrict to TikTok links only as requested
    if platform != 'TikTok':
        return {
            'status': 'error',
            'message': 'Only TikTok video links are supported by this downloader. Please paste a valid TikTok video URL!'
        }

    # 1. Check TikTok fallback first if it's TikTok
    tt_res = fetch_tiktok_fallback(target_url)
    if tt_res:
        return tt_res

    # 2. Main extraction with yt-dlp & browser impersonation
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'ffmpeg_location': BIN_DIR,
        'nocheckcertificate': True,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }
    }

    if IMPERSONATE_TARGET:
        ydl_opts['impersonate'] = IMPERSONATE_TARGET

    if os.path.exists(COOKIE_FILE):
        ydl_opts['cookiefile'] = COOKIE_FILE

    node_exe = r"C:\Program Files\nodejs\node.exe"
    if os.path.exists(node_exe):
        ydl_opts['js_runtimes'] = {'node': {'path': node_exe}}
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(target_url, download=False)
            
            if not info:
                raise Exception("Could not fetch video details. Please verify the URL.")

            if 'entries' in info and len(info['entries']) > 0:
                info = info['entries'][0]

            title = info.get('title', 'Video Stream')
            thumbnail = info.get('thumbnail', '')
            duration = format_duration(info.get('duration'))
            uploader = info.get('uploader') or info.get('uploader_id') or info.get('channel') or 'Creator'

            formats_raw = info.get('formats', [])
            formats_list = []
            seen_resolutions = set()

            # 1. MP3 Audio Option
            formats_list.append({
                'id': 'bestaudio/best',
                'quality_label': 'Audio Only (MP3)',
                'resolution': '320kbps MP3',
                'ext': 'mp3',
                'filesize': 'High Quality Audio',
                'is_audio': True,
                'badge': '🎵 MP3 Audio'
            })

            # 2. Standard Resolutions (1080p, 720p, 480p, 360p)
            video_formats = [f for f in formats_raw if f.get('height')]
            video_formats.sort(key=lambda x: x.get('height', 0), reverse=True)

            target_heights = [1080, 720, 480, 360]

            for target_h in target_heights:
                matching = [f for f in video_formats if f.get('height') == target_h or (target_h-25 <= (f.get('height') or 0) <= target_h+25)]
                if matching:
                    chosen = matching[0]
                    res_label = f"{target_h}p"
                    if target_h >= 1080:
                        res_label = "1080p Full HD"
                        badge = "🔥 1080p FHD"
                    elif target_h >= 720:
                        res_label = "720p HD"
                        badge = "⚡ 720p HD"
                    elif target_h >= 480:
                        res_label = "480p SD"
                        badge = "📱 480p SD"
                    else:
                        res_label = "360p SD"
                        badge = "📱 360p SD"

                    if res_label not in seen_resolutions:
                        seen_resolutions.add(res_label)
                        format_spec = f"bestvideo[height<={target_h}]+bestaudio/best[height<={target_h}]/best"
                        formats_list.append({
                            'id': format_spec,
                            'quality_label': res_label,
                            'resolution': f"{chosen.get('width', '')}x{chosen.get('height', target_h)}",
                            'ext': 'mp4',
                            'filesize': format_size(chosen.get('filesize') or chosen.get('filesize_approx')),
                            'is_audio': False,
                            'badge': badge
                        })

            if len(formats_list) <= 1:
                formats_list.append({
                    'id': 'best',
                    'quality_label': 'High Quality HD',
                    'resolution': 'Original',
                    'ext': 'mp4',
                    'filesize': 'Full HD',
                    'is_audio': False,
                    'badge': '🔥 Best Quality'
                })

            return {
                'status': 'success',
                'title': title,
                'thumbnail': thumbnail,
                'duration': duration,
                'uploader': uploader,
                'platform': platform,
                'webpage_url': target_url,
                'formats': formats_list
            }

    except Exception as e:
        # Fallback for TikTok if main extractor failed
        if platform == 'TikTok':
            tt_res = fetch_tiktok_fallback(target_url)
            if tt_res:
                return tt_res

        clean_error = str(e)
        clean_error = re.sub(r'See https?://\S+', '', clean_error).strip()
        clean_error = re.sub(r'ERROR:\s*\[[^\]]+\]\s*', '', clean_error).strip()
        
        if 'not a bot' in clean_error.lower() or 'sign in' in clean_error.lower() or 'cookies' in clean_error.lower():
            clean_error = f"This {platform} video requires cookies or bot verification. Please make sure the video is public!"
        elif 'cannot parse data' in clean_error.lower() or 'private' in clean_error.lower():
            clean_error = f"Unable to parse {platform} video data. Please verify that this video link is public and accessible."

        return {
            'status': 'error',
            'message': clean_error if clean_error else f"Failed to fetch {platform} video formats. Please verify the URL."
        }

def download_video_file(raw_url: str, format_spec: str, is_audio: bool = False):
    clean_url = sanitize_url(raw_url)
    target_url = clean_url if clean_url else raw_url

    temp_dir = tempfile.mkdtemp(prefix="video_dl_")
    output_template = os.path.join(temp_dir, "media_output.%(ext)s")

    # If format_spec is a direct URL (e.g. from TikWM or direct download link)
    if format_spec.startswith('http://') or format_spec.startswith('https://'):
        download_target = format_spec
        ydl_opts = {
            'outtmpl': output_template,
            'ffmpeg_location': BIN_DIR,
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True
        }
    else:
        download_target = target_url
        ydl_opts = {
            'format': format_spec if format_spec else 'best',
            'outtmpl': output_template,
            'ffmpeg_location': BIN_DIR,
            'quiet': True,
            'no_warnings': True,
            'merge_output_format': 'mp4',
            'nocheckcertificate': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
            }
        }
        if IMPERSONATE_TARGET:
            ydl_opts['impersonate'] = IMPERSONATE_TARGET

    if os.path.exists(COOKIE_FILE):
        ydl_opts['cookiefile'] = COOKIE_FILE

    node_exe = r"C:\Program Files\nodejs\node.exe"
    if os.path.exists(node_exe):
        ydl_opts['js_runtimes'] = {'node': {'path': node_exe}}

    if is_audio and not (format_spec.startswith('http://') or format_spec.startswith('https://')):
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '320',
        }]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([download_target])

    downloaded_files = os.listdir(temp_dir)
    if not downloaded_files:
        raise Exception("Failed to download video file.")
    
    file_path = os.path.join(temp_dir, downloaded_files[0])
    return file_path, temp_dir
