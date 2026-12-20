
import sqlite3
from datetime import datetime, timezone

DB_NAME = "smartpulse.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_db():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                plan TEXT DEFAULT 'free',
                daily_requests INTEGER DEFAULT 0,
                last_request_date TEXT,
                subscription_expiry TEXT
            )
        """)
        conn.commit()


def register_user(user_id, username=None):
    with connect_db() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO users (user_id, username)
            VALUES (?, ?)
        """, (user_id, username))
        conn.commit()


def get_user(user_id):
    with connect_db() as conn:
        cursor = conn.execute("""
            SELECT user_id, username, plan, daily_requests,
                   last_request_date, subscription_expiry
            FROM users
            WHERE user_id = ?
        """, (user_id,))
        return cursor.fetchone()


def can_make_request(user_id, daily_limit=10):
    user = get_user(user_id)

    if not user:
        return False

    today = datetime.now(timezone.utc).date().isoformat()
    last_date = user[4]
    requests = user[3]

    if last_date != today:
        return True

    return requests < daily_limit


def record_request(user_id):
    today = datetime.now(timezone.utc).date().isoformat()

    with connect_db() as conn:
        conn.execute("""
            UPDATE users
            SET daily_requests = CASE
                WHEN last_request_date = ? THEN daily_requests + 1
                ELSE 1
            END,
            last_request_date = ?
            WHERE user_id = ?
        """, (today, today, user_id))
        conn.commit()


def set_subscription(user_id, plan, expiry=None):
    with connect_db() as conn:
        conn.execute("""
            UPDATE users
            SET plan = ?, subscription_expiry = ?
            WHERE user_id = ?
        """, (plan, expiry, user_id))
        conn.commit()
