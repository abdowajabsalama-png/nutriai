"""
NutriAI - SQLite Database Layer
Handles persistent storage for Users, Diet Sessions, Meal Plans, and Chat History.
"""

import os
import hmac
import hashlib
import secrets
import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

logger = logging.getLogger("nutriai.database")

# Database path in the data/ directory under workspace root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH  = os.path.join(DATA_DIR, "nutriai.db")

PBKDF2_ITERATIONS = 100_000
HASH_PREFIX = "pbkdf2_sha256$"


def hash_password(password: str) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
    return f"{HASH_PREFIX}{salt}${dk.hex()}"


def verify_password(plain_password: str, stored_password: str) -> bool:
    """Verify a password against PBKDF2 hash (or legacy plaintext for existing demo records)."""
    if stored_password.startswith(HASH_PREFIX):
        try:
            rest = stored_password[len(HASH_PREFIX):]
            salt, expected_hex = rest.split("$", 1)
            dk = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), PBKDF2_ITERATIONS)
            return hmac.compare_digest(dk.hex(), expected_hex)
        except Exception:
            return False
    return hmac.compare_digest(plain_password, stored_password)


def get_connection() -> sqlite3.Connection:
    """Return a connection with Row factory and foreign keys enabled."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def _ensure_column(cursor: sqlite3.Cursor, table: str, column: str, definition: str) -> None:
    """Add a column safely if an existing SQLite database lacks it."""
    cols = {row[1] for row in cursor.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition};")


def init_db():
    """Initialize database tables, migrations, indexes, and default admin."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                email TEXT NOT NULL,
                is_verified INTEGER NOT NULL DEFAULT 1,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL
            );
        """)
        _ensure_column(cursor, "users", "is_verified", "INTEGER NOT NULL DEFAULT 1")
        _ensure_column(cursor, "users", "role", "TEXT NOT NULL DEFAULT 'user'")

        # 2. Email OTP Verification Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS email_otps (
                username TEXT PRIMARY KEY,
                email TEXT NOT NULL,
                otp_code TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
            );
        """)

        # 3. Sessions Table (Stores 15-day plans and metadata)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                diet_plan_json TEXT,
                language TEXT DEFAULT 'ar',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
            );
        """)

        # 4. Messages Table (Chat conversation memory per session)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
            );
        """)

        # Indexes for fast lookup
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(username);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);")

        conn.commit()

    seed_default_admin()
    logger.info("NutriAI SQLite database initialized at: %s", DB_PATH)


def seed_default_admin() -> None:
    """Ensure a default admin account exists for the Admin Dashboard."""
    admin_user = os.getenv("ADMIN_USERNAME", "admin")
    admin_pass = os.getenv("ADMIN_PASSWORD", "admin1234")
    admin_email = os.getenv("ADMIN_EMAIL", "admin@nutriai.local")
    existing = get_user(admin_user)
    if not existing:
        create_user(admin_user, admin_pass, admin_email, is_verified=True, role="admin")
    elif existing.get("role") != "admin":
        with get_connection() as conn:
            conn.execute("UPDATE users SET role = 'admin', is_verified = 1 WHERE username = ?", (admin_user,))
            conn.commit()


# ══════════════════════════════════════════════════════════════════════════════
# USER & OTP OPERATIONS
# ══════════════════════════════════════════════════════════════════════════════

def get_user(username: str) -> Optional[Dict[str, Any]]:
    """Retrieve user record by username."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row:
            return dict(row)
        return None


def create_user(
    username: str,
    password: str,
    email: str,
    is_verified: bool = False,
    role: str = "user",
) -> bool:
    """Create a new user with a hashed password. Returns False if username already exists."""
    now = datetime.utcnow().isoformat()
    hashed = hash_password(password)
    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users (username, password, email, is_verified, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (username, hashed, email, 1 if is_verified else 0, role, now),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def upgrade_legacy_password(username: str, plain_password: str) -> None:
    """Upgrade a legacy plaintext password to PBKDF2 hash upon successful login."""
    hashed = hash_password(plain_password)
    with get_connection() as conn:
        conn.execute("UPDATE users SET password = ? WHERE username = ?", (hashed, username))
        conn.commit()


def set_user_verified(username: str, verified: bool = True) -> None:
    """Mark a user account as email-verified."""
    with get_connection() as conn:
        conn.execute("UPDATE users SET is_verified = ? WHERE username = ?", (1 if verified else 0, username))
        conn.commit()


def save_otp(username: str, email: str, otp_code: str, ttl_minutes: int = 10) -> None:
    """Store or replace an active OTP code for a user."""
    now = datetime.utcnow()
    expires_at = (now + timedelta(minutes=ttl_minutes)).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO email_otps (username, email, otp_code, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                email = excluded.email,
                otp_code = excluded.otp_code,
                expires_at = excluded.expires_at,
                created_at = excluded.created_at
            """,
            (username, email, otp_code, expires_at, now.isoformat()),
        )
        conn.commit()


def verify_and_consume_otp(username: str, otp_code: str) -> tuple[bool, str]:
    """Verify OTP code, mark user verified, and delete consumed OTP. Returns (ok, reason)."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM email_otps WHERE username = ?", (username,)).fetchone()
        if not row:
            return False, "No pending verification code found for this user"

        expires_at = datetime.fromisoformat(row["expires_at"])
        if datetime.utcnow() > expires_at:
            conn.execute("DELETE FROM email_otps WHERE username = ?", (username,))
            conn.commit()
            return False, "Verification code has expired. Please request a new code."

        if not hmac.compare_digest(row["otp_code"].strip(), otp_code.strip()):
            return False, "Invalid verification code"

        conn.execute("UPDATE users SET is_verified = 1 WHERE username = ?", (username,))
        conn.execute("DELETE FROM email_otps WHERE username = ?", (username,))
        conn.commit()
        return True, "Account verified successfully"


def get_all_users() -> List[Dict[str, Any]]:
    """Return all registered users (excluding password) for admin/defense review."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT u.username, u.email, u.is_verified, u.role, u.created_at,
                   COUNT(s.session_id) AS session_count
            FROM users u
            LEFT JOIN sessions s ON u.username = s.username
            GROUP BY u.username
            ORDER BY u.created_at DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]


def get_admin_stats() -> Dict[str, Any]:
    """Aggregate system-wide statistics for the standalone Admin Dashboard."""
    with get_connection() as conn:
        total_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        verified_users = conn.execute("SELECT COUNT(*) FROM users WHERE is_verified = 1").fetchone()[0]
        total_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        plans_generated = conn.execute("SELECT COUNT(*) FROM sessions WHERE diet_plan_json IS NOT NULL").fetchone()[0]
        total_messages = conn.execute("SELECT COUNT(*) FROM messages WHERE role != 'system'").fetchone()[0]

        lang_rows = conn.execute(
            "SELECT COALESCE(language, 'ar') AS language, COUNT(*) AS cnt FROM sessions GROUP BY COALESCE(language, 'ar')"
        ).fetchall()
        language_breakdown = {row["language"]: row["cnt"] for row in lang_rows}

        recent_rows = conn.execute(
            """
            SELECT s.session_id, s.username, s.language,
                   (s.diet_plan_json IS NOT NULL) AS has_plan,
                   s.created_at, s.updated_at,
                   COUNT(m.id) AS message_count
            FROM sessions s
            LEFT JOIN messages m ON s.session_id = m.session_id AND m.role != 'system'
            GROUP BY s.session_id
            ORDER BY s.updated_at DESC
            LIMIT 25
            """
        ).fetchall()

    return {
        "total_users": total_users,
        "verified_users": verified_users,
        "total_sessions": total_sessions,
        "plans_generated": plans_generated,
        "total_messages": total_messages,
        "language_breakdown": language_breakdown,
        "recent_sessions": [dict(r) for r in recent_rows],
    }


# ══════════════════════════════════════════════════════════════════════════════
# SESSION OPERATIONS
# ══════════════════════════════════════════════════════════════════════════════

def create_session(session_id: str, username: str, language: str = "ar") -> None:
    """Create a new session record."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO sessions (session_id, username, diet_plan_json, language, created_at, updated_at)
            VALUES (?, ?, NULL, ?, ?, ?)
            """,
            (session_id, username, language, now, now),
        )
        conn.commit()


def get_session(session_id: str, username: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve full session data including parsed diet plan and history."""
    with get_connection() as conn:
        if username:
            row = conn.execute(
                "SELECT * FROM sessions WHERE session_id = ? AND username = ?",
                (session_id, username)
            ).fetchone()
        else:
            row = conn.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,)).fetchone()

        if not row:
            return None

        data = dict(row)
        if data.get("diet_plan_json"):
            try:
                data["diet_plan"] = json.loads(data["diet_plan_json"])
            except Exception:
                data["diet_plan"] = None
        else:
            data["diet_plan"] = None

        # Fetch chat history for this session
        msg_rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,)
        ).fetchall()
        data["history"] = [dict(m) for m in msg_rows]

        return data


def list_user_sessions(username: str) -> List[Dict[str, Any]]:
    """List all sessions for a user, with summary indicators."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT s.session_id, s.language, s.created_at, s.updated_at,
                   (s.diet_plan_json IS NOT NULL) AS has_plan,
                   COUNT(m.id) AS message_count
            FROM sessions s
            LEFT JOIN messages m ON s.session_id = m.session_id
            WHERE s.username = ?
            GROUP BY s.session_id
            ORDER BY s.created_at DESC
            """,
            (username,)
        ).fetchall()
        return [dict(r) for r in rows]


def save_session_plan(session_id: str, diet_plan: Dict[str, Any], language: str = "ar") -> None:
    """Save or update generated diet plan JSON in session."""
    now = datetime.utcnow().isoformat()
    plan_json = json.dumps(diet_plan, ensure_ascii=False)
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE sessions
            SET diet_plan_json = ?, language = ?, updated_at = ?
            WHERE session_id = ?
            """,
            (plan_json, language, now, session_id),
        )
        conn.commit()


def delete_session(session_id: str, username: str) -> bool:
    """Delete a session belonging to user (cascades to messages)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sessions WHERE session_id = ? AND username = ?", (session_id, username))
        conn.commit()
        return cursor.rowcount > 0


# ══════════════════════════════════════════════════════════════════════════════
# MESSAGE OPERATIONS
# ══════════════════════════════════════════════════════════════════════════════

def add_message(session_id: str, role: str, content: str) -> None:
    """Append a single message (system, user, assistant) to session history."""
    now = datetime.utcnow().isoformat()
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (session_id, role, content, now),
        )
        conn.commit()


def get_messages(session_id: str) -> List[Dict[str, Any]]:
    """Fetch messages for a session."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,)
        ).fetchall()
        return [dict(r) for r in rows]


def clear_messages(session_id: str) -> None:
    """Clear messages for a session except initial system welcome."""
    with get_connection() as conn:
        conn.execute("DELETE FROM messages WHERE session_id = ? AND role != 'system'", (session_id,))
        conn.commit()


# Auto-initialize tables upon module import
init_db()
