# api.py
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

from db import init_db, get_events
from logic import save_prices_to_db, detect_events_for_symbol, generate_ai_summary_for_events

app = FastAPI(title="AI Agent Event API")


class DetectRequest(BaseModel):
    symbol: str = "2330.TW"
    threshold: float = 0.03  # 3%


class EventItem(BaseModel):
    id: int
    symbol: str
    event_time: str
    event_type: str
    severity: str
    description: str


class DetectResponse(BaseModel):
    symbol: str
    new_events: int
    ai_summary: str


@app.on_event("startup")
def startup_event():
    # 初始化資料庫
    init_db()


@app.post("/detect", response_model=DetectResponse)
def detect_events(req: DetectRequest):
    # 1) 更新價格（示範：每次 detect 都順便抓最新幾天）
    save_prices_to_db(req.symbol)

    # 2) 跑事件偵測
    events = detect_events_for_symbol(req.symbol, req.threshold)

    # 3) 產生 AI Summary（目前是 rule-based 的字串）
    summary = generate_ai_summary_for_events(events)

    return DetectResponse(
        symbol=req.symbol,
        new_events=len(events),
        ai_summary=summary,
    )


@app.get("/events", response_model=List[EventItem])
def list_events(limit: int = 100):
    rows = get_events(limit)
    result = []
    for r in rows:
        result.append(
            EventItem(
                id=r["id"],
                symbol=r["symbol"],
                event_time=r["event_time"],
                event_type=r["event_type"],
                severity=r["severity"],
                description=r["description"],
            )
        )
    return result
