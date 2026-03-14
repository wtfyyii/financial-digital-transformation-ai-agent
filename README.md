# AI Agent 事件預處理＋風險通知（金融數位轉型課程專案）

## 專案簡介
本專案是一個以金融數位轉型為背景的本地 Demo，目的是示範如何結合資料擷取、事件偵測、API 服務與互動式儀表板，建立一個可運作的「事件預處理＋風險通知」流程。

目前系統會：
1. 使用 `yfinance` 擷取指定股票代碼的近期價格資料
2. 依照設定門檻偵測單日漲跌幅是否超過門檻
3. 將符合條件的事件寫入 SQLite 資料庫
4. 透過 FastAPI 提供事件偵測與事件查詢 API
5. 透過 Streamlit 儀表板顯示事件列表與摘要結果

這個專案符合課程所強調的「描述型分析（Descriptive Analytics）＋可執行系統原型」方向，也具備後續延伸成 AI Agent / RAG / 風險通知系統的基礎。

---

## 專案目標
- 建立一個簡單、可重現的金融事件偵測原型
- 示範資料擷取 → 規則判斷 → 事件寫入 → API 服務 → Dashboard 展示的完整流程
- 作為後續擴充 AI Summary、LLM 分析、通知推播與自動化決策的基礎架構

---

## 系統架構
```text
yfinance
   ↓
logic.py（抓取價格、偵測事件、產生摘要）
   ↓
db.py（SQLite 資料庫初始化 / 事件寫入 / 查詢）
   ↓
api.py（FastAPI 提供 /detect 與 /events）
   ↓
dashboard.py（Streamlit 前端展示）
```

---

## 專案檔案說明

### `api.py`
FastAPI 後端主程式，提供兩個主要 API：
- `POST /detect`：手動觸發某個股票代碼的事件偵測
- `GET /events`：查詢近期事件列表

### `db.py`
負責 SQLite 資料庫操作：
- 初始化 `prices` 與 `events` 資料表
- 插入事件資料
- 查詢事件資料

### `logic.py`
核心邏輯模組：
- 從 `yfinance` 抓取近期收盤價
- 計算日報酬率
- 偵測是否超過門檻
- 產生簡單的 rule-based 摘要文字

### `dashboard.py`
Streamlit 前端介面：
- 可手動輸入股票代碼
- 可設定事件門檻百分比
- 顯示 AI Summary 與事件列表

---

## 使用技術
- Python
- FastAPI
- Streamlit
- SQLite
- pandas
- yfinance
- requests
- pydantic

---

## 安裝方式

### 1. 先安裝 Python
建議使用 **Python 3.10 以上版本**。

### 2. 安裝套件
在專案資料夾打開終端機後，輸入：

```bash
pip install -r requirements.txt
```

---

## 執行方式

### 步驟 1：啟動 FastAPI
在終端機輸入：

```bash
uvicorn api:app --reload
```

看到類似下面訊息就代表成功：
```text
Uvicorn running on http://127.0.0.1:8000
```

### 步驟 2：啟動 Streamlit Dashboard
另開一個終端機，輸入：

```bash
streamlit run dashboard.py
```

啟動後瀏覽器通常會自動打開儀表板頁面。

---

## API 說明

### `POST /detect`
手動觸發事件偵測

#### Request body 範例
```json
{
  "symbol": "2330.TW",
  "threshold": 0.03
}
```

#### Response 範例
```json
{
  "symbol": "2330.TW",
  "new_events": 1,
  "ai_summary": "近期重要波動事件：\n2026-03-10 上漲 3.52%"
}
```

---

### `GET /events`
查詢事件列表

#### 範例
```bash
GET /events?limit=100
```

---

## 資料庫說明
本專案使用 SQLite，本地執行時會自動建立：

- `events.db`

其中主要使用的資料表為：
- `events`：儲存事件紀錄
- `prices`：示範用價格表，目前流程中未實際寫入

---

## 目前已完成功能
- 指定股票代碼價格抓取
- 日漲跌幅事件偵測
- 事件寫入資料庫
- API 對外提供查詢與偵測
- Streamlit 儀表板展示

---

## 可延伸方向
1. **AI Summary 升級**
   - 目前摘要為 rule-based 字串
   - 後續可改為串接 LLM，自動生成更自然的事件說明

2. **通知機制**
   - 加入 Email、LINE Notify、Telegram 或 Discord 推播

3. **更多事件種類**
   - 不只價格波動，也可加入：
   - 成交量異常
   - 均線突破
   - 波動率異常
   - 新聞事件偵測

4. **資料治理與模型治理**
   - 增加資料字典
   - 增加規則版本控制
   - 增加模型/規則卡（model card / rule card）

5. **部署**
   - 可部署到 Render、Railway、Docker 或雲端服務平台

---

## 專案限制
- 目前為本地 Demo，未正式部署上雲
- 事件偵測邏輯目前採用簡單門檻規則
- AI Summary 尚未接入真正的 LLM
- 價格資料來源依賴 `yfinance`，資料品質與可用性受第三方來源影響

---

## 課程對應價值
依照本課程期末專案要求，本專案已具備：
- 明確金融應用場景
- 可執行的原型系統
- API-based ingestion（資料擷取）
- 分析邏輯與事件規則
- 互動式 dashboard
- 基本可重現執行流程

若要進一步更完整符合課程要求，建議再補：
- `requirements.txt`
- `.gitignore`
- data dictionary
- model card / rule card
- 系統架構圖
- KPI 與風險治理說明

---

## 作者
課程：金融數位轉型  
專案主題：AI Agent 事件預處理＋風險通知

