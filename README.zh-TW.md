[簡體中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

<div align="center">

# 🔗 WebhookForge

**輕量級 Webhook 測試、除錯與監控 CLI 工具**

在終端機中即時擷取、檢視、重播和匯出 Webhook 請求 —— 免註冊帳號，免雲端依賴，100% 本機運行。

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/WebhookForge)

</div>

---

## 🎉 專案介紹

開發 Webhook 整合時，你是否遇過這些困擾？

- 😫 每次除錯都得部署到線上才能收到回呼
- 🔍 想看請求內容卻只能翻日誌，資訊零散又難讀
- 🔄 測試時要反覆手動建構請求，效率低落
- 🛡️ 簽章驗證老是出問題，卻不知道實際收到了什麼

**WebhookForge** 正是為了解決這些痛點而誕生的。它是一款開箱即用的命令列工具，只需一行指令就能在本機啟動一個 Webhook 接收伺服器，即時擷取並美化顯示所有收到的 HTTP 請求。你還可以隨時重播請求、匯出為多種格式的程式碼片段、驗證簽章，甚至搜尋和篩選歷史紀錄。

**與同類工具的差異化亮點：**

- ⚡ **零設定啟動** —— `pip install` 後直接使用，無需任何組態
- 🎨 **終端機富文字展示** —— 以 Rich 函式庫實現語法高亮，JSON/Form 資料一目了然
- 📦 **純本機運行** —— 資料全部儲存在本機 SQLite，不經過任何第三方服務
- 🔧 **高度可自訂** —— 自訂連接埠、路徑、回應狀態碼、簽章驗證等
- 📤 **多格式匯出** —— 一鍵產生 cURL / Python / HTTPie / Fetch 程式碼

---

## ✨ 核心特性

### 🔗 一鍵建立 Webhook 接收伺服器
支援自訂連接埠和路徑，一條指令即可啟動。自動擷取所有到達的 HTTP 請求。

### 📡 即時擷取並美化展示
收到請求後立即在終端機中顯示，包含 **Headers**、**Body**、**Query 參數**，JSON 資料自動格式化並加上語法高亮。

### 🔄 請求重播
將擷取到的請求原封不動或修改後重新傳送到目標 URL，支援修改請求方法、新增自訂 Header。

### 📊 歷史紀錄管理
所有請求自動儲存到本機 SQLite 資料庫，支援按 HTTP 方法篩選、按關鍵字搜尋，隨時回顧。

### 🔍 搜尋與篩選
在歷史紀錄中快速定位目標請求，支援按方法（GET/POST/PUT...）和關鍵字組合篩選。

### 📤 多格式匯出
一鍵將請求匯出為 **cURL**、**Python requests**、**HTTPie**、**JavaScript fetch** 四種格式的可執行程式碼。

### 🛡️ 簽章驗證
內建 HMAC-SHA256 簽章驗證功能，即時驗證 Webhook 簽章的真實性，確保請求來源可信。

### 🎨 終端機富文字展示
以 [Rich](https://github.com/Textualize/rich) 函式庫為基礎，提供語法高亮的 JSON 顯示、彩色方法標籤、面板式排版，讓終端機輸出賞心悅目。

---

## 🚀 快速開始

### 環境需求

- **Python 3.8** 或更高版本
- pip（Python 套件管理器）

### 安裝

```bash
pip install webhookforge
```

### 本機啟動

安裝完成後，直接執行以下指令即可啟動 Webhook 接收伺服器：

```bash
# 以預設連接埠 8080 啟動
webhookforge listen
```

啟動後你會看到：

```
🔗 WebhookForge - Webhook Receiver Started
   Listening on:   http://0.0.0.0:8080/
   Response code:   200
   Save history:    Yes

   Press Ctrl+C to stop
```

此時，任何傳送至 `http://localhost:8080/` 的 HTTP 請求都會被即時擷取並顯示在終端機中。按 `Ctrl+C` 即可停止服務。

---

## 📖 詳細使用指南

### 🎧 `webhookforge listen` —— 啟動接收伺服器

啟動一個本機 HTTP 伺服器來接收和顯示 Webhook 請求。

```bash
# 以預設設定啟動（連接埠 8080，路徑 /）
webhookforge listen

# 自訂連接埠
webhookforge listen -p 3000

# 自訂連接埠和路徑
webhookforge listen -p 3000 --path /webhook

# 自訂回應狀態碼和回應內容
webhookforge listen --status-code 201 --response-body '{"success": true}'

# 啟用簽章驗證
webhookforge listen --signature-header X-Signature-256 --signature-secret mysecret

# 詳細模式（顯示完整 Headers）
webhookforge listen --verbose

# 不儲存到資料庫
webhookforge listen --no-save

# 限制歷史紀錄數量
webhookforge listen --max-history 50
```

**所有參數：**

| 參數 | 縮寫 | 預設值 | 說明 |
|------|------|--------|------|
| `--port` | `-p` | `8080` | 監聽連接埠 |
| `--host` | `-h` | `0.0.0.0` | 綁定位址 |
| `--path` | — | `/` | 接收路徑 |
| `--status-code` | — | `200` | 回應狀態碼 |
| `--response-body` | — | `{"status": "ok"}` | 回應內容 |
| `--save/--no-save` | — | `--save` | 是否儲存到資料庫 |
| `--max-history` | — | `100` | 最大歷史紀錄數 |
| `--signature-header` | — | — | 簽章驗證的 Header 名稱 |
| `--signature-secret` | — | — | 簽章驗證的密鑰 |
| `--verbose/--quiet` | — | `--quiet` | 是否顯示完整請求詳情 |

---

### 📋 `webhookforge history` —— 檢視歷史紀錄

瀏覽和搜尋之前擷取的 Webhook 請求。

```bash
# 檢視最近 20 筆紀錄
webhookforge history

# 檢視最近 50 筆紀錄
webhookforge history -l 50

# 只看 POST 請求
webhookforge history -m POST

# 搜尋包含 "github" 的請求
webhookforge history -s "github"

# 組合篩選：POST 方法 + 關鍵字搜尋
webhookforge history -m POST -s "github"

# 清空所有歷史紀錄
webhookforge history --clear
```

**所有參數：**

| 參數 | 縮寫 | 預設值 | 說明 |
|------|------|--------|------|
| `--limit` | `-l` | `20` | 顯示紀錄筆數 |
| `--method` | `-m` | — | 按 HTTP 方法篩選 |
| `--search` | `-s` | — | 搜尋關鍵字 |
| `--clear/--keep` | — | `--keep` | 清空歷史紀錄 |

---

### 🔍 `webhookforge show` —— 檢視請求詳情

顯示指定請求的完整資訊，包含所有 Headers、Body 和詮釋資料。

```bash
# 檢視第 1 號請求的詳情
webhookforge show 1

# 檢視第 42 號請求的詳情
webhookforge show 42
```

---

### 🔄 `webhookforge replay` —— 重播請求

將之前擷取的請求重新傳送，可修改目標 URL、請求方法或新增額外 Header。

```bash
# 原封不動重播第 1 號請求
webhookforge replay 1

# 重播到新的 URL
webhookforge replay 1 -u https://api.example.com/hook

# 修改請求方法並新增自訂 Header
webhookforge replay 1 -m PUT -H "Authorization: Bearer token"

# 延遲 2 秒後傳送
webhookforge replay 1 --delay 2
```

**所有參數：**

| 參數 | 縮寫 | 預設值 | 說明 |
|------|------|--------|------|
| `--url` | `-u` | 原始 URL | 重播目標位址 |
| `--method` | `-m` | 原始方法 | 覆寫 HTTP 方法 |
| `--header` | `-H` | — | 新增額外 Header（可多次使用） |
| `--delay` | — | `0` | 傳送前延遲（秒） |

---

### 📤 `webhookforge export` —— 匯出請求

將擷取的請求匯出為可直接使用的程式碼指令。

```bash
# 匯出為 cURL 指令（預設）
webhookforge export 1

# 匯出為 Python requests 程式碼
webhookforge export 1 -f python

# 匯出為 HTTPie 指令
webhookforge export 1 -f httpie

# 匯出為 JavaScript fetch 程式碼
webhookforge export 1 -f fetch
```

**支援的匯出格式：**

| 格式 | 參數值 | 說明 |
|------|--------|------|
| cURL | `curl` | 預設格式，產生 cURL 指令 |
| Python | `python` | 產生 requests 函式庫程式碼 |
| HTTPie | `httpie` | 產生 HTTPie 指令 |
| Fetch | `fetch` | 產生 JavaScript fetch 程式碼 |

---

### 🛡️ `webhookforge verify` —— 驗證簽章

驗證擷取請求的 HMAC-SHA256 簽章，確保 Webhook 來源可信。

```bash
# 使用預設 Header（X-Signature-256）驗證
webhookforge verify 1 my_secret_key

# 指定自訂簽章 Header
webhookforge verify 1 my_secret_key --header X-Hub-Signature-256
```

---

### 📌 其他指令

```bash
# 檢視版本號
webhookforge --version
webhookforge -v

# 檢視說明資訊
webhookforge --help
webhookforge listen --help
```

---

## 💡 設計思路與迭代規劃

### 技術選型

| 技術 | 選型理由 |
|------|----------|
| **Python** | 生態豐富、上手簡單，是開發者最熟悉的語言之一 |
| **aiohttp** | 高效能非同步 HTTP 框架，適合處理並發的 Webhook 請求 |
| **Click** | 優雅的 CLI 建構函式庫，提供參數解析、說明資訊自動產生 |
| **Rich** | 終端機富文字渲染引擎，讓輸出不再單調，提升開發體驗 |
| **SQLite** | 零設定的本機資料庫，無需額外安裝，資料完全在本機 |

### 後續迭代計畫

- [ ] 🌐 Web UI 控制台 —— 提供瀏覽器端的視覺化管理介面
- [ ] 📨 多通道通知 —— 支援 Slack、釘釘、電子郵件等通知方式
- [ ] 🔁 自動重播規則 —— 基於條件比對的自動請求轉發
- [ ] 📊 統計分析面板 —— 請求頻率、回應時間、成功率等指標
- [ ] 🔌 外掛系統 —— 支援自訂請求處理和轉換邏輯
- [ ] 🐳 Docker 映像檔 —— 提供開箱即用的容器化部署方案
- [ ] 🌍 ngrok 整合 —— 一鍵將本機服務暴露到公網

---

## 📦 打包與部署指南

### 透過 pip 安裝（推薦）

```bash
pip install webhookforge
```

### 從原始碼安裝

```bash
# 複製儲存庫
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# 安裝依賴並建置
pip install -e .

# 驗證安裝
webhookforge --version
```

### 開發環境設定

```bash
# 複製儲存庫
git clone https://github.com/gitstq/WebhookForge.git
cd WebhookForge

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 執行測試並產生覆蓋率報告
pytest --cov=webhookforge
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！無論是 Bug 回報、功能建議還是程式碼提交。

### 提交 Issue

- 🐛 **Bug 回報**：請描述重現步驟、預期行為和實際行為
- 💡 **功能建議**：請說明使用情境和期望效果
- 📝 **文件改進**：歡迎指出文件中的錯誤或不清楚之處

### 提交 Pull Request

1. **Fork** 本儲存庫到你的 GitHub 帳號
2. 從 `main` 分支建立新的特性分支：`git checkout -b feature/your-feature`
3. 撰寫程式碼並確保通過所有測試：`pytest`
4. 提交程式碼，使用清楚的 commit message
5. 推送到你的 Fork 並建立 **Pull Request**

**PR 規範：**

- 一個 PR 只做一件事，保持變更範圍最小化
- 新功能請附上對應的測試案例
- 遵循專案現有的程式碼風格
- PR 說明中描述變更內容和原因

---

## 📄 開源授權

本專案以 [MIT 授權條款](LICENSE) 開源。

```
MIT License

Copyright (c) 2026 WebhookForge Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

**如果 WebhookForge 對你有幫助，歡迎給個 ⭐ Star 支持一下！**

[GitHub](https://github.com/gitstq/WebhookForge) | [問題回報](https://github.com/gitstq/WebhookForge/issues)

</div>
