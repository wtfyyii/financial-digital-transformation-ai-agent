# logic.py
from datetime import datetime, timedelta

import pandas as pd
import yfinance as yf

from db import insert_event


def fetch_latest_prices(symbol: str, days: int = 5) -> pd.DataFrame:
    """
    從 yfinance 抓最近幾天的收盤價，回傳欄位只有：
    - date: 字串 'YYYY-MM-DD'
    - close: float
    """
    end = datetime.today()
    start = end - timedelta(days=days * 2)  # 多抓一點以防沒開市

    df = yf.download(symbol, start=start, end=end)
    if df.empty:
        return df

    # 只留收盤價
    df = df[["Close"]].copy()
    df = df.rename(columns={"Close": "close"})
    df = df.reset_index()  # 把 Date 變成欄位
    df["date"] = df["Date"].dt.strftime("%Y-%m-%d")
    df = df[["date", "close"]]

    # 確保是 float
    df["close"] = df["close"].astype(float)
    return df


def save_prices_to_db(symbol: str):
    """
    目前 Demo 根本沒用到 prices 這張表，
    為了避免 SQLite 相關問題，暫時只抓資料、不寫進資料庫。
    之後如果你真的要用歷史價格再改就好。
    """
    df = fetch_latest_prices(symbol)
    return df


def detect_events_for_symbol(symbol: str, threshold: float = 0.03):
    """
    規則：若日報酬率 > +threshold 或 < -threshold，就寫入一筆事件。
    threshold 預設 0.03 = 3%。
    會回傳一個 list，裡面每個元素是 (date, ret, direction)
    """
    df = fetch_latest_prices(symbol)
    if df.empty or len(df) < 2:
        return []

    df = df.copy()
    df["return"] = df["close"].pct_change()

    events = []

    for _, row in df.iterrows():
        date = row["date"]
        ret = row["return"]

        # 先把奇怪的值全部略過（NaN、None、Series 都會被擋掉）
        try:
            ret = float(ret)
        except (TypeError, ValueError):
            continue

        if ret >= threshold:
            severity = "HIGH"
            desc = f"{symbol} 在 {date} 上漲 {ret:.2%}，超過 {threshold:.0%} 門檻"
            insert_event(symbol, "PRICE_MOVE_UP", severity, desc)
            events.append((date, ret, "UP"))

        elif ret <= -threshold:
            severity = "HIGH"
            desc = f"{symbol} 在 {date} 下跌 {ret:.2%}，超過 {threshold:.0%} 門檻"
            insert_event(symbol, "PRICE_MOVE_DOWN", severity, desc)
            events.append((date, ret, "DOWN"))

    return events



def generate_ai_summary_for_events(events):
    """
    目前先用 rule-based 文字，
    之後你要改成丟到 LLM 也可以在這裡改。
    """
    if not events:
        return "最近沒有超過門檻的重大價格波動事件。"

    lines = []
    for date, ret, direction in events:
        dir_text = "上漲" if direction == "UP" else "下跌"
        lines.append(f"{date} {dir_text} {ret:.2%}")

    return "近期重要波動事件：\n" + "\n".join(lines)
