import sys
import os
import shutil
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException, Response, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import urllib.parse
import re

from services.downloader import get_video_info, download_video_file

app = FastAPI(
    title="YouTube Video Downloader API",
    description="High-performance YouTube video metadata and download API.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoUrlRequest(BaseModel):
    url: str

def cleanup_temp_dir(temp_dir: str):
    try:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
    except Exception as e:
        print("Temp cleanup error:", e)

@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "service": "YouTube Video Downloader Engine",
        "version": "1.0.0",
        "supported_platforms": ["YouTube", "YouTube Shorts"]
    }

@app.post("/api/info")
def fetch_video_info(payload: VideoUrlRequest):
    if not payload.url or not payload.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty.")
    
    url = payload.url.strip()
    result = get_video_info(url)
    
    if result.get("status") == "error":
        raise HTTPException(status_code=422, detail=result.get("message", "Failed to extract video information."))
    
    return result

@app.get("/api/download_stream")
def download_stream(
    url: str, 
    format_spec: str = "best", 
    is_audio: bool = False, 
    filename: str = "video.mp4",
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Downloads and merges the requested video/audio resolution using ffmpeg,
    and returns a clean, 100% playable MP4/MP3 file to the user's browser.
    """
    try:
        decoded_url = urllib.parse.unquote(url)
        decoded_filename = urllib.parse.unquote(filename)
        
        file_path, temp_dir = download_video_file(decoded_url, format_spec, is_audio)
        
        # Schedule cleanup after file streaming finishes
        background_tasks.add_task(cleanup_temp_dir, temp_dir)

        ext = "mp3" if is_audio else "mp4"
        clean_name = re.sub(r'[^\w\s\.-]', '', decoded_filename).strip()
        if not clean_name:
            clean_name = f"youtube_download.{ext}"
        if not clean_name.endswith(f".{ext}"):
            clean_name = f"{clean_name}.{ext}"

        encoded_filename = urllib.parse.quote(clean_name)
        headers = {
            "Content-Disposition": f'attachment; filename="{clean_name}"; filename*=UTF-8\'\'{encoded_filename}'
        }

        return FileResponse(
            path=file_path,
            headers=headers,
            media_type="application/octet-stream"
        )

    except Exception as e:
        print(f"Download error details: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process download: {str(e)}")

frontend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
