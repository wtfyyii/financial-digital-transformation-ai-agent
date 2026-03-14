# db.py
import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional

DB_PATH = "events.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # 價格資料表（可選，這裡做示範）
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            date TEXT NOT NULL,
            close REAL NOT NULL
        )
        """
    )

    # 事件表：你真正會用來展示的東西
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            event_time TEXT NOT NULL,
            event_type TEXT NOT NULL,     -- 例如 'PRICE_MOVE'
            severity TEXT NOT NULL,       -- 'HIGH' / 'MEDIUM' / 'LOW'
            description TEXT NOT NULL,    -- 給人看的文字
            extra JSON                     -- 可以存額外資訊（可為 NULL）
        )
        """
    )

    conn.commit()
    conn.close()


def insert_price(symbol: str, date: str, close: float):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO prices (symbol, date, close) VALUES (?, ?, ?)",
        (symbol, date, close),
    )
    conn.commit()
    conn.close()


def insert_event(
    symbol: str,
    event_type: str,
    severity: str,
    description: str,
    extra: Optional[str] = None,
):
    conn = get_conn()
    cur = conn.cursor()
    event_time = datetime.utcnow().isoformat()
    cur.execute(
        """
        INSERT INTO events (symbol, event_time, event_type, severity, description, extra)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (symbol, event_time, event_type, severity, description, extra),
    )
    conn.commit()
    conn.close()


def get_events(limit: int = 100) -> List[sqlite3.Row]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT *
        FROM events
        ORDER BY event_time DESC
        LIMIT ?
        """,
        (limit,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows
