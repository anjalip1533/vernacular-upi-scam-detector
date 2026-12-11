import sqlite3
from datetime import datetime

DB_PATH = "scam_detector.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_text TEXT NOT NULL,
            input_type TEXT DEFAULT 'SMS',
            is_scam INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            confidence_score REAL NOT NULL,
            matched_keywords TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_scan_log(message_text: str, input_type: str, is_scam: bool, risk_level: str, confidence_score: float, matched_keywords: list):
    conn = get_connection()
    cursor = conn.cursor()
    kw_str = ", ".join(matched_keywords) if matched_keywords else "None"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO scan_logs (message_text, input_type, is_scam, risk_level, confidence_score, matched_keywords, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (message_text, input_type, int(is_scam), risk_level, confidence_score, kw_str, now_str))
    conn.commit()
    log_id = cursor.lastrowid
    conn.close()
    return log_id

def update_scan_log(log_id: int, message_text: str, input_type: str, is_scam: bool, risk_level: str, confidence_score: float, matched_keywords: list):
    conn = get_connection()
    cursor = conn.cursor()
    kw_str = ", ".join(matched_keywords) if matched_keywords else "None"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        UPDATE scan_logs
        SET message_text = ?, input_type = ?, is_scam = ?, risk_level = ?, confidence_score = ?, matched_keywords = ?, created_at = ?
        WHERE id = ?
    """, (message_text, input_type, int(is_scam), risk_level, confidence_score, kw_str, now_str, log_id))
    conn.commit()
    conn.close()

def fetch_recent_logs(limit: int = 25):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scan_logs ORDER BY id DESC LIMIT ?", (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def fetch_stats():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) as total FROM scan_logs")
    total = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) as scams FROM scan_logs WHERE is_scam = 1")
    scams = cursor.fetchone()["scams"]
    conn.close()
    return {"total_scanned": total, "scams_detected": scams, "safe_messages": total - scams}