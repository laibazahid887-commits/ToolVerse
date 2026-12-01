import os
import sqlite3
import datetime
import threading
import time
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

from backend.config.settings import Config
from backend.services.database_service import database_service


class BackupService:
    """
    Automated SQLite Live Backup & Disaster Recovery Engine:
    - Uses SQLite's native live online backup API (src.backup(dest))
    - Corruption-free, lock-free snapshots while WAL mode is active
    - Automated daily background backup scheduler
    - 14-day rolling retention policy (auto-prunes stale archives)
    - Pragma integrity validation on every snapshot
    """

    def __init__(self, backup_dir: Optional[Path] = None):
        self.backup_dir = backup_dir or (Config.BASE_DIR / "backend" / "database" / "backups")
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.max_backups_to_retain = 14
        self._scheduler_started = False
        self._lock = threading.Lock()

    def create_backup(self) -> Tuple[bool, str, Optional[str]]:
        """
        Creates an online, non-blocking atomic backup of the database.
        Returns: (success: bool, message: str, backup_path: Optional[str])
        """
        with self._lock:
            db_path = Config.DATABASE_PATH
            if not db_path.exists():
                return False, f"Database file not found at {db_path}", None

            timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp_str}.db"
            backup_file_path = self.backup_dir / backup_filename

            try:
                # Open source in read-only / shared WAL mode
                src_conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
                dest_conn = sqlite3.connect(str(backup_file_path))

                # SQLite online backup API
                src_conn.backup(dest_conn)
                dest_conn.close()
                src_conn.close()

                # Verify integrity of newly created backup
                test_conn = sqlite3.connect(str(backup_file_path))
                cursor = test_conn.cursor()
                cursor.execute("PRAGMA integrity_check;")
                result = cursor.fetchone()
                test_conn.close()

                if not result or result[0] != "ok":
                    if backup_file_path.exists():
                        backup_file_path.unlink()
                    return False, f"Integrity check failed: {result}", None

                # Rotate old backups
                self._prune_old_backups()

                file_size_kb = round(backup_file_path.stat().st_size / 1024, 2)
                
                # Log security event
                try:
                    with database_service.get_connection() as conn:
                        conn.execute("""
                            INSERT INTO security_events_log (event_type, client_ip, identifier, details)
                            VALUES (?, ?, ?, ?)
                        """, ("DATABASE_BACKUP_SUCCESS", "127.0.0.1", backup_filename, f"Size: {file_size_kb} KB"))
                        conn.commit()
                except Exception:
                    pass

                return True, f"Backup created successfully ({file_size_kb} KB)", str(backup_file_path)

            except Exception as e:
                if backup_file_path.exists():
                    try:
                        backup_file_path.unlink()
                    except Exception:
                        pass
                return False, f"Backup creation failed: {str(e)}", None

    def _prune_old_backups(self):
        """Retains only the latest N backups, removing older ones."""
        try:
            backups = sorted(self.backup_dir.glob("backup_*.db"), key=lambda p: p.stat().st_mtime, reverse=True)
            if len(backups) > self.max_backups_to_retain:
                for old_file in backups[self.max_backups_to_retain:]:
                    try:
                        old_file.unlink()
                    except Exception:
                        pass
        except Exception:
            pass

    def list_backups(self) -> List[Dict[str, Any]]:
        """Returns a list of existing backup files with metadata."""
        items = []
        try:
            for p in sorted(self.backup_dir.glob("backup_*.db"), key=lambda p: p.stat().st_mtime, reverse=True):
                stat = p.stat()
                items.append({
                    "filename": p.name,
                    "path": str(p),
                    "size_bytes": stat.st_size,
                    "size_kb": round(stat.st_size / 1024, 2),
                    "created_at": datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })
        except Exception:
            pass
        return items

    def start_scheduler(self):
        """Starts background daemon to execute daily backups automatically."""
        if self._scheduler_started:
            return
        self._scheduler_started = True

        def _worker():
            # Initial run check on startup
            time.sleep(5)
            self._check_and_run_daily()

            while True:
                # Sleep 3600 seconds (1 hour) between checks
                time.sleep(3600)
                self._check_and_run_daily()

        t = threading.Thread(target=_worker, daemon=True, name="ToolVerse-BackupScheduler")
        t.start()

    def _check_and_run_daily(self):
        """Runs backup if no backup exists within the last 24 hours."""
        try:
            backups = self.list_backups()
            should_run = False
            if not backups:
                should_run = True
            else:
                latest_mtime = Path(backups[0]["path"]).stat().st_mtime
                # If older than 23 hours
                if (time.time() - latest_mtime) > (23 * 3600):
                    should_run = True

            if should_run:
                success, msg, path = self.create_backup()
                if success:
                    print(f"[Auto-Backup] {msg} -> {path}")
                else:
                    print(f"[Auto-Backup Error] {msg}")
        except Exception as e:
            print(f"[Auto-Backup Check Error]: {e}")



    # --- AES-256-GCM BACKUP ENCRYPTION & DECRYPTION ENGINE ---
    MAGIC_HEADER = b"TVENC1"
    AAD = b"ToolVerse-Encrypted-Database-Backup-v1"

    @staticmethod
    def generate_encryption_key() -> str:
        """Generate a cryptographically secure 256-bit (32-byte) hex-encoded encryption key."""
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        return AESGCM.generate_key(bit_length=256).hex()

    def encrypt_snapshot(self, raw_backup_path: Path, key_hex: Optional[str] = None) -> Tuple[bool, str, Optional[Path]]:
        """
        Encrypts an existing verified SQLite backup file using AES-256-GCM AEAD.
        Generates <raw_backup_path>.enc with authenticated integrity verification.
        """
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            
            # Resolve 32-byte binary key from hex string or environment
            if not key_hex:
                key_hex = os.getenv("BACKUP_ENCRYPTION_KEY")
            
            if not key_hex:
                return False, "Encryption key required (set BACKUP_ENCRYPTION_KEY or provide key_hex).", None

            key_bytes = bytes.fromhex(key_hex.strip())
            if len(key_bytes) != 32:
                return False, "Invalid key length. AES-256 requires exactly 32 bytes (64 hex characters).", None

            aesgcm = AESGCM(key_bytes)
            nonce = os.urandom(12) # 96-bit standard GCM nonce
            
            raw_bytes = raw_backup_path.read_bytes()
            ciphertext = aesgcm.encrypt(nonce, raw_bytes, associated_data=self.AAD)
            
            enc_file_path = raw_backup_path.with_suffix(raw_backup_path.suffix + ".enc")
            with open(enc_file_path, "wb") as f:
                f.write(self.MAGIC_HEADER + nonce + ciphertext)
            
            return True, f"Snapshot encrypted successfully ({round(enc_file_path.stat().st_size / 1024, 2)} KB)", enc_file_path
        except Exception as e:
            return False, f"Encryption failed: {str(e)}", None

    def decrypt_snapshot(self, enc_file_path: Path, output_db_path: Path, key_hex: str) -> Tuple[bool, str]:
        """
        Decrypts an AES-256-GCM encrypted backup archive (.enc) back to raw SQLite database binary.
        Guarantees authenticity and detects any byte-level tampering.
        """
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            from cryptography.exceptions import InvalidTag

            key_bytes = bytes.fromhex(key_hex.strip())
            if len(key_bytes) != 32:
                return False, "Invalid key length. AES-256 requires exactly 32 bytes (64 hex characters)."

            file_bytes = enc_file_path.read_bytes()
            if not file_bytes.startswith(self.MAGIC_HEADER):
                return False, "Invalid file format: Missing TVENC1 magic header."

            nonce = file_bytes[6:18]
            ciphertext = file_bytes[18:]

            aesgcm = AESGCM(key_bytes)
            try:
                decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, associated_data=self.AAD)
            except InvalidTag:
                return False, "Decryption failed: Authentication tag mismatch (wrong key or corrupted/tampered file)."

            output_db_path.write_bytes(decrypted_bytes)

            # Integrity check on restored database
            conn = sqlite3.connect(str(output_db_path))
            result = conn.execute("PRAGMA integrity_check;").fetchone()
            conn.close()

            if not result or result[0] != "ok":
                return False, f"Restored database integrity check failed: {result}"

            return True, "Backup decrypted and verified successfully."
        except Exception as e:
            return False, f"Decryption process error: {str(e)}"


backup_service = BackupService()
