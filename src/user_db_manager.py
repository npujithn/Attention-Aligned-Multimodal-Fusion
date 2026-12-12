"""
Multi-Tenant Isolated User Database & Authentication Manager
Provisions and manages:
  1. Master Authentication Database (data/auth/master_auth.db)
  2. Physically isolated Per-User Databases (data/users/{user_id}/user.db)
  3. Per-User Private Upload Storage (data/users/{user_id}/uploads/)
"""

import os
import json
import shutil
import sqlite3
import hashlib
import secrets
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
AUTH_DIR = os.path.join(DATA_DIR, "auth")
USERS_DIR = os.path.join(DATA_DIR, "users")

MASTER_DB_PATH = os.path.join(AUTH_DIR, "master_auth.db")

os.makedirs(AUTH_DIR, exist_ok=True)
os.makedirs(USERS_DIR, exist_ok=True)


def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """Generates a secure salted PBKDF2-HMAC-SHA256 password hash."""
    if not salt:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return key.hex(), salt


def verify_password(stored_hash: str, salt: str, provided_password: str) -> bool:
    """Verifies a password against the stored PBKDF2 hash and salt."""
    key = hashlib.pbkdf2_hmac(
        'sha256',
        provided_password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return hmac_compare(stored_hash, key.hex())


def hmac_compare(val1: str, val2: str) -> bool:
    """Constant-time string comparison."""
    return secrets.compare_digest(val1, val2)


class UserDBManager:
    def __init__(self):
        self._init_master_db()
        self._ensure_demo_user()
        self._migrate_all_user_dbs()

    def _migrate_all_user_dbs(self):
        """Ensures all existing user databases have the latest schema tables."""
        if os.path.exists(USERS_DIR):
            for uid in os.listdir(USERS_DIR):
                user_folder = os.path.join(USERS_DIR, uid)
                if os.path.isdir(user_folder):
                    try:
                        self.init_user_db(uid)
                    except Exception as e:
                        pass

    def _init_master_db(self):
        """Initializes the master authentication database schema."""
        conn = sqlite3.connect(MASTER_DB_PATH)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                full_name TEXT NOT NULL,
                organization TEXT DEFAULT 'Health Analytics Lab',
                role TEXT DEFAULT 'Epidemiological Analyst',
                created_at TEXT NOT NULL,
                last_login_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        conn.close()

    def _ensure_demo_user(self):
        """Provisions a default demo user for instant evaluation."""
        demo_email = "demo@antigravity.ai"
        existing = self.get_user_by_email(demo_email)
        if not existing:
            self.register_user(
                email=demo_email,
                password="demopassword123",
                full_name="Dr. Elena Vance",
                organization="National Institute of Health Informatics",
                role="Lead AI Epidemiologist"
            )

    def _get_user_db_path(self, user_id: str) -> str:
        """Returns the isolated database file path for a user."""
        user_dir = os.path.join(USERS_DIR, user_id)
        os.makedirs(user_dir, exist_ok=True)
        return os.path.join(user_dir, "user.db")

    def get_user_upload_dir(self, user_id: str) -> str:
        """Returns the private uploaded files folder for a user."""
        upload_dir = os.path.join(USERS_DIR, user_id, "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        return upload_dir

    def init_user_db(self, user_id: str):
        """Initializes the dedicated schema in the user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        # Files table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS files (
                file_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                original_name TEXT NOT NULL,
                modality TEXT NOT NULL,
                label TEXT,
                file_size INTEGER,
                rows_count INTEGER,
                columns_json TEXT,
                quality_score REAL,
                uploaded_at TEXT NOT NULL
            )
        """)

        # Live streaming telemetry records
        cur.execute("""
            CREATE TABLE IF NOT EXISTS live_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                source TEXT NOT NULL,
                state TEXT NOT NULL,
                temperature REAL,
                humidity REAL,
                active_cases INTEGER,
                search_interest INTEGER,
                anomaly_flag INTEGER DEFAULT 0
            )
        """)

        # Analyses snapshot history
        cur.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                analysis_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                confidence REAL NOT NULL,
                records_analyzed INTEGER,
                files_count INTEGER,
                correlations_json TEXT,
                key_findings_json TEXT,
                recommendations_json TEXT,
                payload_json TEXT NOT NULL
            )
        """)

        # Watched local file paths table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS watched_file_paths (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL UNIQUE,
                filename TEXT NOT NULL,
                modality TEXT NOT NULL,
                last_modified_timestamp REAL,
                last_file_size INTEGER,
                status TEXT DEFAULT 'ACTIVE',
                added_at TEXT NOT NULL,
                last_analyzed_at TEXT
            )
        """)

        # Activity logs
        cur.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()
        conn.close()

    # -------------------------------------------------------------
    # User Registration & Authentication
    # -------------------------------------------------------------

    def register_user(
        self, 
        email: str, 
        password: str, 
        full_name: str, 
        organization: str = "Analytics Research Unit",
        role: str = "Research Analyst"
    ) -> Dict[str, Any]:
        """Registers a new user and provisions their isolated database."""
        clean_email = email.strip().lower()
        if not clean_email or "@" not in clean_email:
            raise ValueError("A valid email address is required.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")

        conn = sqlite3.connect(MASTER_DB_PATH)
        cur = conn.cursor()

        cur.execute("SELECT user_id FROM users WHERE email = ?", (clean_email,))
        if cur.fetchone():
            conn.close()
            raise ValueError(f"An account with email '{clean_email}' already exists.")

        user_id = str(uuid.uuid4())
        pwd_hash, salt = hash_password(password)
        now_str = datetime.now(timezone.utc).isoformat()

        cur.execute("""
            INSERT INTO users (user_id, email, password_hash, salt, full_name, organization, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, clean_email, pwd_hash, salt, full_name.strip(), organization, role, now_str))

        conn.commit()
        conn.close()

        # Provision per-user database and private folders
        self.init_user_db(user_id)
        self.get_user_upload_dir(user_id)

        # Generate active session
        token = self.create_session(user_id)

        return {
            "userId": user_id,
            "email": clean_email,
            "fullName": full_name.strip(),
            "organization": organization,
            "role": role,
            "databasePath": f"sqlite:///data/users/{user_id}/user.db",
            "databaseName": f"user_{user_id[:8]}.db",
            "token": token
        }

    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticates user with email and password."""
        clean_email = email.strip().lower()
        conn = sqlite3.connect(MASTER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("SELECT * FROM users WHERE email = ?", (clean_email,))
        row = cur.fetchone()

        if not row:
            conn.close()
            raise ValueError("Invalid email or password.")

        if not verify_password(row["password_hash"], row["salt"], password):
            conn.close()
            raise ValueError("Invalid email or password.")

        user_id = row["user_id"]
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("UPDATE users SET last_login_at = ? WHERE user_id = ?", (now_str, user_id))
        conn.commit()
        conn.close()

        # Ensure user database exists
        self.init_user_db(user_id)

        token = self.create_session(user_id)

        return {
            "userId": user_id,
            "email": row["email"],
            "fullName": row["full_name"],
            "organization": row["organization"],
            "role": row["role"],
            "databasePath": f"sqlite:///data/users/{user_id}/user.db",
            "databaseName": f"user_{user_id[:8]}.db",
            "token": token
        }

    def create_session(self, user_id: str) -> str:
        """Creates a secure session token."""
        token = f"sess_{secrets.token_urlsafe(32)}"
        conn = sqlite3.connect(MASTER_DB_PATH)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("""
            INSERT INTO sessions (token, user_id, created_at)
            VALUES (?, ?, ?)
        """, (token, user_id, now_str))
        conn.commit()
        conn.close()
        return token

    def get_user_by_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Retrieves user profile from session token."""
        if not token:
            return None
        conn = sqlite3.connect(MASTER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT u.*, s.created_at AS session_created_at
            FROM sessions s
            JOIN users u ON s.user_id = u.user_id
            WHERE s.token = ?
        """, (token,))
        row = cur.fetchone()
        conn.close()

        if not row:
            return None

        user_id = row["user_id"]
        return {
            "userId": user_id,
            "email": row["email"],
            "fullName": row["full_name"],
            "organization": row["organization"],
            "role": row["role"],
            "databasePath": f"sqlite:///data/users/{user_id}/user.db",
            "databaseName": f"user_{user_id[:8]}.db",
            "token": token
        }

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieves user profile by email."""
        conn = sqlite3.connect(MASTER_DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        user_id = row["user_id"]
        return {
            "userId": user_id,
            "email": row["email"],
            "fullName": row["full_name"],
            "organization": row["organization"],
            "role": row["role"],
            "databasePath": f"sqlite:///data/users/{user_id}/user.db",
            "databaseName": f"user_{user_id[:8]}.db"
        }

    def invalidate_token(self, token: str):
        """Logs out user by removing session token."""
        conn = sqlite3.connect(MASTER_DB_PATH)
        cur = conn.cursor()
        cur.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        conn.close()

    # -------------------------------------------------------------
    # Per-User Isolated Database Operations
    # -------------------------------------------------------------

    def save_user_file_record(self, user_id: str, metadata: Dict[str, Any]):
        """Records file upload inside the user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        file_id = metadata.get("file_id") or str(uuid.uuid4())

        cur.execute("""
            INSERT OR REPLACE INTO files 
            (file_id, filename, original_name, modality, label, file_size, rows_count, columns_json, quality_score, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            file_id,
            metadata.get("filename", ""),
            metadata.get("original_name", metadata.get("filename", "")),
            metadata.get("modality", "tabular"),
            metadata.get("label", "Dataset"),
            metadata.get("size", 0),
            metadata.get("rows", 0),
            json.dumps(metadata.get("columns", [])),
            metadata.get("quality", 99.0),
            now_str
        ))
        conn.commit()
        conn.close()

    def get_user_files(self, user_id: str) -> List[Dict[str, Any]]:
        """Returns all ingested files from user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return []
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM files ORDER BY uploaded_at DESC")
        rows = cur.fetchall()
        conn.close()

        result = []
        for r in rows:
            cols = []
            try:
                cols = json.loads(r["columns_json"]) if r["columns_json"] else []
            except Exception:
                pass
            result.append({
                "id": r["file_id"],
                "name": r["original_name"],
                "filename": r["filename"],
                "modality": r["modality"],
                "label": r["label"],
                "size": r["file_size"],
                "rows": r["rows_count"],
                "columns": cols,
                "quality": r["quality_score"],
                "uploadedAt": r["uploaded_at"]
            })
        return result

    def save_user_analysis(self, user_id: str, analysis: Dict[str, Any]) -> str:
        """Stores a complete multimodal analysis snapshot in user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        analysis_id = str(uuid.uuid4())
        now_str = datetime.now(timezone.utc).isoformat()
        risk_level = analysis.get("riskLevel", "UNKNOWN")
        confidence = float(analysis.get("confidence", 0))
        records_count = int(analysis.get("recordsAnalyzed", 0))
        files_count = int(analysis.get("filesCount", 0))

        corrs = analysis.get("connectedInformation", {}).get("correlations", {})
        findings = analysis.get("keyFindings", [])
        recs = analysis.get("recommendations", [])

        cur.execute("""
            INSERT INTO analyses 
            (analysis_id, timestamp, risk_level, confidence, records_analyzed, files_count, correlations_json, key_findings_json, recommendations_json, payload_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_id,
            now_str,
            risk_level,
            confidence,
            records_count,
            files_count,
            json.dumps(corrs),
            json.dumps(findings),
            json.dumps(recs),
            json.dumps(analysis)
        ))

        # Log activity
        cur.execute("""
            INSERT INTO activity_logs (action, details, created_at)
            VALUES (?, ?, ?)
        """, ("AUTOMATED_ANALYSIS", f"Processed {files_count} files ({records_count} records) with risk: {risk_level}", now_str))

        conn.commit()
        conn.close()
        return analysis_id

    def get_latest_user_analysis(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves user's most recent automated dashboard analysis."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return None
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT payload_json, timestamp FROM analyses ORDER BY timestamp DESC LIMIT 1")
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        try:
            data = json.loads(row["payload_json"])
            data["lastAnalyzedAt"] = row["timestamp"]
            return data
        except Exception:
            return None

    def clear_user_analyses(self, user_id: str):
        """Clears all stored analysis snapshots when no active data sources exist."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("DELETE FROM analyses")
        conn.commit()
        conn.close()

    def reset_user_database(self, user_id: str):
        """
        Completely resets all data in the user's isolated workspace:
        - Clears records from 'files', 'watched_file_paths', 'analyses', and 'live_telemetry'
        - Deletes physical files from the user's private upload folder
        - Records a USER_DATA_RESET entry in 'activity_logs'
        """
        db_path = self._get_user_db_path(user_id)
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute("DELETE FROM files")
            cur.execute("DELETE FROM watched_file_paths")
            cur.execute("DELETE FROM analyses")
            cur.execute("DELETE FROM live_telemetry")
            now_str = datetime.now(timezone.utc).isoformat()
            cur.execute("""
                INSERT INTO activity_logs (action, details, created_at)
                VALUES (?, ?, ?)
            """, ("USER_DATA_RESET", "All files, watched paths, telemetry, and analyses purged by user.", now_str))
            conn.commit()
            conn.close()

        # Delete physical files in user's private upload folder
        upload_dir = self.get_user_upload_dir(user_id)
        if os.path.exists(upload_dir):
            for fname in os.listdir(upload_dir):
                fpath = os.path.join(upload_dir, fname)
                try:
                    if os.path.isfile(fpath) or os.path.islink(fpath):
                        os.unlink(fpath)
                    elif os.path.isdir(fpath):
                        shutil.rmtree(fpath)
                except Exception:
                    pass


    def get_user_analyses_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieves list of past analysis snapshots."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return []
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("""
            SELECT analysis_id, timestamp, risk_level, confidence, records_analyzed, files_count
            FROM analyses 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        rows = cur.fetchall()
        conn.close()
        return [
            {
                "analysisId": r["analysis_id"],
                "timestamp": r["timestamp"],
                "riskLevel": r["risk_level"],
                "confidence": r["confidence"],
                "recordsAnalyzed": r["records_analyzed"],
                "filesCount": r["files_count"]
            }
            for r in rows
        ]

    def insert_live_telemetry(self, user_id: str, telemetry: Dict[str, Any]):
        """Injects a live telemetry packet into user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("""
            INSERT INTO live_telemetry 
            (timestamp, source, state, temperature, humidity, active_cases, search_interest, anomaly_flag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            now_str,
            telemetry.get("source", "IoT Sensor Station"),
            telemetry.get("state", "Maharashtra"),
            telemetry.get("temperature", 22.4),
            telemetry.get("humidity", 85.0),
            telemetry.get("active_cases", 450),
            telemetry.get("search_interest", 78),
            1 if telemetry.get("humidity", 0) > 80 else 0
        ))
        conn.commit()
        conn.close()

    # -------------------------------------------------------------
    # Watched Local File Paths & Real-Time Sync
    # -------------------------------------------------------------

    def add_watched_file_path(self, user_id: str, file_path: str, metadata: Dict[str, Any]) -> int:
        """Registers a local file path to be monitored for updates."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()

        norm_path = os.path.abspath(file_path)
        filename = os.path.basename(norm_path)
        modality = metadata.get("modality", "tabular")
        mtime = os.path.getmtime(norm_path) if os.path.exists(norm_path) else 0.0
        size = os.path.getsize(norm_path) if os.path.exists(norm_path) else 0

        cur.execute("""
            INSERT INTO watched_file_paths 
            (file_path, filename, modality, last_modified_timestamp, last_file_size, status, added_at, last_analyzed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(file_path) DO UPDATE SET
                filename = excluded.filename,
                modality = excluded.modality,
                last_modified_timestamp = excluded.last_modified_timestamp,
                last_file_size = excluded.last_file_size,
                status = 'ACTIVE'
        """, (norm_path, filename, modality, mtime, size, 'ACTIVE', now_str, now_str))

        path_id = cur.lastrowid
        conn.commit()
        conn.close()
        return path_id

    def get_watched_file_paths(self, user_id: str) -> List[Dict[str, Any]]:
        """Returns list of watched file paths for the user with live disk status."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return []
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM watched_file_paths ORDER BY id ASC")
        rows = cur.fetchall()
        conn.close()

        result = []
        for r in rows:
            p = r["file_path"]
            exists = os.path.exists(p)
            current_mtime = os.path.getmtime(p) if exists else 0.0
            current_size = os.path.getsize(p) if exists else 0
            is_updated = exists and (
                current_mtime > (r["last_modified_timestamp"] or 0) or 
                current_size != (r["last_file_size"] or 0)
            )

            result.append({
                "id": r["id"],
                "filePath": p,
                "filename": r["filename"],
                "modality": r["modality"],
                "exists": exists,
                "currentSize": current_size,
                "storedSize": r["last_file_size"],
                "lastModified": current_mtime,
                "status": "ONLINE" if exists else "NOT_FOUND",
                "isUpdated": is_updated,
                "addedAt": r["added_at"],
                "lastAnalyzedAt": r["last_analyzed_at"]
            })
        return result

    def remove_watched_file_path(self, user_id: str, path_id: int):
        """Removes a watched path from the user's database."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("DELETE FROM watched_file_paths WHERE id = ?", (path_id,))
        conn.commit()
        conn.close()

    def update_watched_file_status(self, user_id: str, file_path: str, mtime: float, size: int, status: str = "ACTIVE"):
        """Updates stored timestamp and size for a watched file after analysis."""
        db_path = self._get_user_db_path(user_id)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        now_str = datetime.now(timezone.utc).isoformat()
        cur.execute("""
            UPDATE watched_file_paths 
            SET last_modified_timestamp = ?, last_file_size = ?, status = ?, last_analyzed_at = ?
            WHERE file_path = ?
        """, (mtime, size, status, now_str, os.path.abspath(file_path)))
        conn.commit()
        conn.close()

    def get_user_db_stats(self, user_id: str) -> Dict[str, Any]:
        """Returns statistics of the user's isolated database."""
        db_path = self._get_user_db_path(user_id)
        if not os.path.exists(db_path):
            return {"connected": False, "sizeBytes": 0, "filesCount": 0, "analysesCount": 0, "watchedPathsCount": 0}

        size = os.path.getsize(db_path)
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM files")
        files_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM analyses")
        analyses_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM live_telemetry")
        telemetry_count = cur.fetchone()[0]
        
        watched_count = 0
        try:
            cur.execute("SELECT COUNT(*) FROM watched_file_paths")
            watched_count = cur.fetchone()[0]
        except Exception:
            pass
        conn.close()

        return {
            "connected": True,
            "dbName": f"user_{user_id[:8]}.db",
            "fullPath": db_path,
            "sizeBytes": size,
            "filesCount": files_count,
            "analysesCount": analyses_count,
            "telemetryPacketsCount": telemetry_count,
            "watchedPathsCount": watched_count
        }


# Singleton instance
user_db_manager = UserDBManager()
