# AI learner (`learnaiasia.com` + `learnaiasiaadmin`)

日本 `note.com` 極簡雜誌風格雙語（繁體中文 / English）AI 實用技巧、Prompt 與熱門筆記網站，涵蓋 **ChatGPT、Gemini、Google Antigravity 與 Claude**，並內建 **`learnaiasiaadmin`** 全權後台、首月 US\$1 試用 / 次月起 US\$4.99/月（Stripe + 香港 FPS/PayMe）訂閱系統、每日 08:00 HKT 自動收集待審批區、三合一會員提醒與每日 Threads 推廣工作室。

## 本機啟動

```bash
PORT=8787 python3 server.py
```

- **公開網站**：`http://127.0.0.1:8787`
- **管理後台 (`learnaiasiaadmin`)**：`http://127.0.0.1:8787/learnaiasiaadmin`（帳號 `admin`）
- **健康檢查**：`GET /healthz`

## 公開雲端 HTTPS 部署（3 選 1，均支援持久 SQLite 與自動 HTTPS）

### 方案 A（最簡單視覺化，推薦）：Render（新加坡節點 + 1GB 持久磁碟）
1. 將本專案推送至你的 GitHub Private/Public Repo。
2. 前往 [dashboard.render.com](https://dashboard.render.com) → **New + → Blueprint** → 連接該 GitHub Repo（系統會自動讀取 [render.yaml](render.yaml) 建立服務與 `/data` 持久磁碟）。
3. 部署完成後，在 Render 服務 → **Settings → Custom Domains** 新增：
   - `learnaiasia.com`
   - `www.learnaiasia.com`
   - `learnaiasiaadmin.learnaiasia.com`
4. 依照 Render 顯示的 `A` 與 `CNAME` 紀錄填進 GoDaddy DNS，數分鐘內即自動簽發免費 Let's Encrypt HTTPS 憑證！

### 方案 B（香港機房最低延遲）：Fly.io (`hkg` 香港節點)
```bash
brew install flyctl
fly auth login
fly volumes create learnaiasia_data --region hkg --size 1
fly deploy
fly certs add learnaiasia.com
fly certs add www.learnaiasia.com
fly certs add learnaiasiaadmin.learnaiasia.com
```

### 方案 C：Railway（1-Click Docker + Volume）
1. 前往 [railway.app](https://railway.app) → **New Project → Deploy from GitHub Repo**（自動使用 [Dockerfile](Dockerfile) 與 [railway.json](railway.json)）。
2. 新增一個 Volume 掛載到 `/data`，並設定環境變數 `LEARNAI_DB_PATH=/data/learnai.db`、`HOST=0.0.0.0`、`TZ=Asia/Hong_Kong`。
3. 在 Railway **Settings → Networking → Custom Domain** 綁定 `learnaiasia.com`、`www.learnaiasia.com` 與 `learnaiasiaadmin.learnaiasia.com`。
