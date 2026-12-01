import os
import re
import math
import uuid
import mimetypes
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from werkzeug.utils import secure_filename

try:
    from PIL import Image
except ImportError:
    Image = None

from backend.config.settings import Config
from backend.services.database_service import database_service


class MediaService:
    """Enterprise Media Library Service: handles file storage, metadata indexing, taxonomy, and search."""

    ALLOWED_EXTENSIONS = {
        # Images
        "png", "jpg", "jpeg", "webp", "gif", "svg", "ico", "bmp", "avif",
        # Documents
        "pdf", "txt", "csv", "json", "md", "doc", "docx",
        # Video & Audio
        "mp4", "webm", "ogv", "mp3", "wav", "ogg"
    }

    MEDIA_TYPE_MAP = {
        "image": {"png", "jpg", "jpeg", "webp", "gif", "bmp", "avif", "ico"},
        "svg": {"svg"},
        "document": {"pdf", "txt", "csv", "json", "md", "doc", "docx"},
        "video": {"mp4", "webm", "ogv"},
        "audio": {"mp3", "wav", "ogg"}
    }

    def __init__(self, db_service=None):
        self.db = db_service
        self.base_dir = Config.BASE_DIR
        self.upload_dir = Path(Config.STATIC_FOLDER) / "uploads" / "media"
        self._ensure_directories()
        self._ensure_table()
        self._seed_default_media_if_empty()

    def _get_connection(self):
        if self.db:
            return self.db.get_connection()
        return database_service.get_connection()

    def _ensure_directories(self):
        """Ensure media upload destination folder exists."""
        try:
            self.upload_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def _ensure_table(self):
        """Ensure SQLite table for media library exists with search indexes."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS media_files (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        filename TEXT NOT NULL UNIQUE,
                        original_name TEXT NOT NULL,
                        file_url TEXT NOT NULL,
                        file_path TEXT NOT NULL,
                        file_size INTEGER DEFAULT 0,
                        formatted_size TEXT DEFAULT '0 KB',
                        mime_type TEXT DEFAULT 'application/octet-stream',
                        media_type TEXT DEFAULT 'image',
                        dimensions TEXT DEFAULT '',
                        alt_text TEXT DEFAULT '',
                        caption TEXT DEFAULT '',
                        folder TEXT DEFAULT 'General',
                        uploaded_by TEXT DEFAULT 'Admin',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_media_type ON media_files(media_type);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_media_folder ON media_files(folder);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_media_created_at ON media_files(created_at DESC);")
                conn.commit()
        except Exception:
            pass

    def _seed_default_media_if_empty(self):
        """Index existing system static assets if media library is empty."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as cnt FROM media_files")
                if cursor.fetchone()["cnt"] == 0:
                    static_img_dir = Path(Config.STATIC_FOLDER) / "images"
                    if static_img_dir.exists():
                        for img_path in static_img_dir.glob("*"):
                            if img_path.is_file() and img_path.suffix.lower().lstrip(".") in self.ALLOWED_EXTENSIONS:
                                try:
                                    ext = img_path.suffix.lower().lstrip(".")
                                    media_type = self._determine_media_type(ext)
                                    mime_type = mimetypes.guess_type(img_path.name)[0] or f"image/{ext}"
                                    file_size = img_path.stat().st_size
                                    formatted_size = self._format_size(file_size)
                                    dimensions = self._get_dimensions(img_path, ext)
                                    rel_url = f"/static/images/{img_path.name}"
                                    
                                    cursor.execute("""
                                        INSERT INTO media_files 
                                        (filename, original_name, file_url, file_path, file_size, formatted_size, mime_type, media_type, dimensions, alt_text, caption, folder, uploaded_by)
                                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                    """, (
                                        img_path.name,
                                        img_path.name,
                                        rel_url,
                                        str(img_path),
                                        file_size,
                                        formatted_size,
                                        mime_type,
                                        media_type,
                                        dimensions,
                                        f"System asset: {img_path.stem.replace('_', ' ').title()}",
                                        f"Default platform static resource in {img_path.name}",
                                        "Platform",
                                        "System"
                                    ))
                                except Exception:
                                    pass
                        conn.commit()
        except Exception:
            pass

    def _format_size(self, size_bytes: int) -> str:
        """Format raw byte counts to human readable strings (KB, MB)."""
        if not size_bytes or size_bytes == 0:
            return "0 KB"
        units = ["Bytes", "KB", "MB", "GB", "TB"]
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 1)
        if i == 0:
            return f"{int(s)} Bytes"
        return f"{s} {units[i]}"

    def _determine_media_type(self, extension: str) -> str:
        ext = extension.lower().lstrip(".")
        for m_type, ext_set in self.MEDIA_TYPE_MAP.items():
            if ext in ext_set:
                return m_type
        return "other"

    def _get_dimensions(self, file_path: Path, extension: str) -> str:
        """Inspect image pixel dimensions using PIL."""
        if extension in {"png", "jpg", "jpeg", "webp", "gif", "bmp", "avif"} and Image:
            try:
                with Image.open(file_path) as img:
                    return f"{img.width}x{img.height}"
            except Exception:
                return ""
        return ""

    def is_allowed_file(self, filename: str) -> bool:
        if not filename or "." not in filename:
            return False
        ext = filename.rsplit(".", 1)[1].lower()
        return ext in self.ALLOWED_EXTENSIONS

    def upload_file(
        self,
        file_obj,
        folder: str = "General",
        alt_text: str = "",
        caption: str = "",
        uploaded_by: str = "Admin"
    ) -> Dict[str, Any]:
        """Save an uploaded file securely to disk and register in SQLite."""
        if not file_obj or not file_obj.filename:
            return {"success": False, "error": "No file selected."}

        orig_name = file_obj.filename
        if not self.is_allowed_file(orig_name):
            return {"success": False, "error": f"File type not supported. Allowed formats: {', '.join(sorted(self.ALLOWED_EXTENSIONS))}"}

        try:
            self._ensure_directories()
            raw_ext = orig_name.rsplit(".", 1)[1].lower()
            clean_stem = secure_filename(orig_name.rsplit(".", 1)[0])
            if not clean_stem:
                clean_stem = "media_asset"

            # Create unique stored filename to prevent collisions and overwrites
            unique_suffix = f"{uuid.uuid4().hex[:8]}_{int(datetime.datetime.now().timestamp())}"
            unique_filename = f"{clean_stem}_{unique_suffix}.{raw_ext}"
            
            target_file_path = self.upload_dir / unique_filename
            file_obj.save(target_file_path)

            file_size = target_file_path.stat().st_size
            formatted_size = self._format_size(file_size)
            mime_type = mimetypes.guess_type(unique_filename)[0] or f"application/{raw_ext}"
            media_type = self._determine_media_type(raw_ext)
            dimensions = self._get_dimensions(target_file_path, raw_ext)
            file_url = f"/static/uploads/media/{unique_filename}"

            clean_folder = (folder or "General").strip().title()
            clean_alt = (alt_text or clean_stem.replace("_", " ").title()).strip()

            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO media_files 
                    (filename, original_name, file_url, file_path, file_size, formatted_size, mime_type, media_type, dimensions, alt_text, caption, folder, uploaded_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    unique_filename,
                    orig_name,
                    file_url,
                    str(target_file_path),
                    file_size,
                    formatted_size,
                    mime_type,
                    media_type,
                    dimensions,
                    clean_alt,
                    caption,
                    clean_folder,
                    uploaded_by
                ))
                new_id = cursor.lastrowid
                conn.commit()

            media_item = self.get_by_id(new_id)
            return {
                "success": True,
                "message": f"'{orig_name}' uploaded and indexed successfully.",
                "media": media_item
            }
        except Exception as e:
            return {"success": False, "error": f"Upload failed: {str(e)}"}

    def get_all(
        self,
        media_type: Optional[str] = None,
        folder: Optional[str] = None,
        search: Optional[str] = None,
        sort_by: str = "newest"
    ) -> List[Dict[str, Any]]:
        """Retrieve indexed media files with filtering, search, and sorting."""
        try:
            with self._get_connection() as conn:
                query = "SELECT * FROM media_files WHERE 1=1"
                params = []

                if media_type and media_type != "all":
                    query += " AND media_type = ?"
                    params.append(media_type.lower())

                if folder and folder != "all":
                    query += " AND folder = ?"
                    params.append(folder)

                if search:
                    s = f"%{search.strip().lower()}%"
                    query += " AND (LOWER(original_name) LIKE ? OR LOWER(alt_text) LIKE ? OR LOWER(caption) LIKE ? OR LOWER(filename) LIKE ?)"
                    params.extend([s, s, s, s])

                # Sorting
                if sort_by == "oldest":
                    query += " ORDER BY id ASC"
                elif sort_by == "name_asc":
                    query += " ORDER BY original_name ASC"
                elif sort_by == "name_desc":
                    query += " ORDER BY original_name DESC"
                elif sort_by == "size_desc":
                    query += " ORDER BY file_size DESC"
                elif sort_by == "size_asc":
                    query += " ORDER BY file_size ASC"
                else:
                    query += " ORDER BY id DESC"

                cursor = conn.cursor()
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception:
            return []

    def get_by_id(self, media_id: int) -> Optional[Dict[str, Any]]:
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM media_files WHERE id = ?", (media_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception:
            return None

    def update_metadata(
        self,
        media_id: int,
        alt_text: str,
        caption: str = "",
        folder: str = "General"
    ) -> Dict[str, Any]:
        """Update SEO alt text, caption, and folder category."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE media_files 
                    SET alt_text = ?, caption = ?, folder = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    (alt_text or "").strip(),
                    (caption or "").strip(),
                    (folder or "General").strip().title(),
                    media_id
                ))
                if cursor.rowcount == 0:
                    return {"success": False, "error": "Media item not found."}
                conn.commit()
            return {"success": True, "message": "Media metadata saved successfully."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_media(self, media_id: int) -> bool:
        """Permanently delete media file from database and disk storage."""
        try:
            item = self.get_by_id(media_id)
            if not item:
                return False

            # Delete physical file if inside upload folder
            file_path = item.get("file_path")
            if file_path and os.path.exists(file_path):
                # Don't delete system default images in static/images
                if "uploads" in file_path:
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass

            with self._get_connection() as conn:
                conn.execute("DELETE FROM media_files WHERE id = ?", (media_id,))
                conn.commit()
            return True
        except Exception:
            return False

    delete = delete_media

    def batch_delete(self, media_ids: List[int]) -> Dict[str, Any]:
        """Delete multiple media items in batch."""
        if not media_ids:
            return {"success": False, "error": "No items specified."}

        deleted_count = 0
        for mid in media_ids:
            if self.delete_media(int(mid)):
                deleted_count += 1

        return {
            "success": True,
            "deleted_count": deleted_count,
            "message": f"Successfully deleted {deleted_count} media file(s)."
        }

    def get_stats(self) -> Dict[str, Any]:
        """Compute live storage metrics, item counts, and filetype distribution."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_items,
                        COALESCE(SUM(file_size), 0) as total_size_bytes,
                        SUM(CASE WHEN media_type = 'image' THEN 1 ELSE 0 END) as count_images,
                        SUM(CASE WHEN media_type = 'svg' THEN 1 ELSE 0 END) as count_svg,
                        SUM(CASE WHEN media_type = 'document' THEN 1 ELSE 0 END) as count_documents,
                        SUM(CASE WHEN media_type = 'video' THEN 1 ELSE 0 END) as count_videos,
                        COUNT(DISTINCT folder) as total_folders
                    FROM media_files
                """)
                row = cursor.fetchone()
                total_items = row["total_items"] or 0
                total_size_bytes = row["total_size_bytes"] or 0
                
                # Folders list with counts
                cursor.execute("""
                    SELECT folder, COUNT(*) as cnt, COALESCE(SUM(file_size), 0) as folder_size
                    FROM media_files 
                    GROUP BY folder 
                    ORDER BY cnt DESC
                """)
                folders_data = [
                    {
                        "name": r["folder"],
                        "count": r["cnt"],
                        "size": self._format_size(r["folder_size"])
                    }
                    for r in cursor.fetchall()
                ]

                return {
                    "total_items": total_items,
                    "total_size_bytes": total_size_bytes,
                    "formatted_total_size": self._format_size(total_size_bytes),
                    "count_images": row["count_images"] or 0,
                    "count_svg": row["count_svg"] or 0,
                    "count_documents": row["count_documents"] or 0,
                    "count_videos": row["count_videos"] or 0,
                    "total_folders": row["total_folders"] or 0,
                    "folders": folders_data
                }
        except Exception:
            return {
                "total_items": 0,
                "total_size_bytes": 0,
                "formatted_total_size": "0 KB",
                "count_images": 0,
                "count_svg": 0,
                "count_documents": 0,
                "count_videos": 0,
                "total_folders": 0,
                "folders": []
            }


media_service = MediaService()
