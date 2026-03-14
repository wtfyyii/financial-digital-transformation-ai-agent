# dashboard.py
import requests
import streamlit as st
import pandas as pd

API_BASE = "http://127.0.0.1:8000"


def call_detect(symbol: str, threshold: float):
    resp = requests.post(
        f"{API_BASE}/detect",
        json={"symbol": symbol, "threshold": threshold},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def fetch_events(limit: int = 100):
    resp = requests.get(f"{API_BASE}/events", params={"limit": limit}, timeout=30)
    resp.raise_for_status()
    return resp.json()


def main():
    st.title("AI Agent 事件預處理＋風險通知（本地 Demo）")

    st.sidebar.header("偵測設定")
    symbol = st.sidebar.text_input("股票代碼（Yahoo 格式）", "2330.TW")
    threshold = st.sidebar.slider("日漲跌超過幾 % 算事件？", 1.0, 10.0, 3.0, 0.5)
    threshold_decimal = threshold / 100.0

    if st.sidebar.button("手動觸發事件偵測"):
        with st.spinner("偵測中..."):
            result = call_detect(symbol, threshold_decimal)
        st.success(
            f"偵測完成：{result['symbol']}，新事件數量 = {result['new_events']}"
        )
        st.text_area("AI Summary（目前是 rule-based）", result["ai_summary"], height=150)

    st.header("事件列表")
    events = fetch_events(limit=200)
    if not events:
        st.info("目前尚無事件紀錄。")
    else:
        df = pd.DataFrame(events)
        st.dataframe(df)


if __name__ == "__main__":
    main()
