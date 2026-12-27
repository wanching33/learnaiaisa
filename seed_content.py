import json
import random
from datetime import timedelta

from db import (
    HOT_SCORE_THRESHOLD,
    SUBSCRIPTION_PRICE_HKD,
    SUBSCRIPTION_PRICE_USD,
    compute_hot_score,
    get_conn,
    hash_password,
    now_hkt,
    now_hkt_iso,
    today_hkt_str,
)
from generate_covers import generate_all_covers

# Curated, deduplicated, source-hidden, practical bilingual lessons
# Engagement metrics (source_likes / source_comments / source_shares) drive the 🔥 Hot ranking
# while NEVER exposing external channel URLs or forum names.
ENGAGEMENT_META = {
    "chatgpt-excel-master-formula-accounting": (1840, 312, 495, 4, "每日省 2 小時！ChatGPT 零失誤 Excel 對帳公式與亂表一秒清理術", "Save 2 Hours Daily: Zero-Error Excel Reconciliation & Cleanup with ChatGPT"),
    "antigravity-spec-plan-multi-agent-workflow": (1620, 278, 430, 5, "效率翻倍！Google Antigravity「先寫計劃再動手」與多代理自動化實戰", "2x Engineering Speed: Google Antigravity Plan-First & Multi-Agent Playbook"),
    "claude-analyze-wait-coding-writing-guardrails": (1950, 345, 520, 4, "高手不外傳 4 招！Claude 防亂改「煞車指令」、硬限制與零 AI 味寫作法", "4 Pro Claude Habits: Stop-Word Control, Hard Limits & Human-Grade Writing"),
    "gemini-workspace-gmail-docs-sheets-pipeline": (1490, 240, 390, 4, "告別切換 20 個分頁！Gemini 串聯 Gmail、Docs、Sheets 一條龍高效辦公", "Stop Switching 20 Tabs: One-Click Gmail, Docs & Sheets Pipeline in Gemini"),
    "chatgpt-triro-5c-universal-prompt-formula": (2180, 410, 610, 3, "新手必存！萬用 AI 指令 TRIRO 黃金公式，第一次提問就出專業成品", "Save This Blueprint: The TRIRO Prompt Formula for Pro Results on Try #1"),
    "claude-long-contract-financial-pdf-review": (1560, 265, 445, 5, "10 分鐘審完 50 頁合約與財報！用 Claude 精準抓出隱藏違約風險條款", "Review 50-Page Contracts in 10 Minutes: Catch Hidden Clauses with Claude"),
    "chatgpt-polite-ar-collection-client-emails": (890, 145, 210, 3, "會計文員救星！高情商催款信與催交文件三段範本，追數不傷客情", "High-EQ Accounting Emails: Chase Overdue Invoices Without Burning Bridges"),
    "gemini-meeting-transcript-minutes-action-items": (1120, 180, 260, 3, "開完會 30 秒交差！Gemini 把中英夾雜逐字稿自動變成決議＋死線清單", "30-Second Meeting Minutes: Turn Bilingual Transcripts into Action Trackers"),
    "antigravity-browser-ui-verification-bug-fix": (1040, 165, 245, 4, "寫完網頁不用手動點！Antigravity 內置瀏覽器自動抓跑版 Bug 兼自我修復", "Automated Visual QA: Let Antigravity's Browser Agent Find & Fix UI Bugs"),
    "chatgpt-multi-platform-marketing-copy-xhs-ig-fb": (1710, 295, 480, 4, "一稿四吃！1 分鐘把產品介紹變成 IG、FB、LinkedIn 與小紅書爆款文", "1 Brief -> 4 Viral Posts: Repurpose Copy for IG, FB, LinkedIn & XHS Fast"),
    "claude-artifacts-interactive-prototypes-designers": (980, 152, 235, 4, "零程式基礎 5 分鐘出互動原型！用 Claude Artifacts 讓簡報提案說服力暴升", "No-Code Clickable Prototypes in 5 Mins with Claude Artifacts"),
    "gemini-multimodal-receipts-whiteboard-data-extraction": (1090, 174, 280, 3, "手機拍收據秒變報銷 Excel！Gemini 視覺辨識＋白板手繪轉流程圖教學", "Snap Receipts -> Instant Expense CSV with Gemini Vision"),
    "chatgpt-vba-power-query-automation-non-coders": (940, 160, 225, 5, "月底不再加班！免寫程式用 ChatGPT 5 秒自動合併 30 份分店 CSV 報表", "End Month-End Overtime: Auto-Merge 30 CSV Reports in 5 Seconds"),
    "claude-code-modular-refactoring-testing-engineers": (1180, 198, 290, 5, "寫大專案不再風格漂移！CLAUDE.md 記憶檔＋計劃→實作→審查閉環指南", "Stop AI Code Drift: CLAUDE.md Project Memory & Plan-Build-Review Loop"),
    "antigravity-non-coders-daily-automation-skills": (860, 130, 195, 3, "非工程師也能用 Antigravity！設定一次每天自動整理日曆、電郵與週報", "Antigravity for Non-Coders: Put Your Weekly Reports & Inbox on Autopilot"),
    "gemini-deep-research-competitor-market-analysis": (910, 142, 215, 4, "10 分鐘交出主管級競品分析！Gemini Deep Research 市場定價比對心法", "10-Minute Executive Competitor Analysis with Gemini Deep Research"),
    "chatgpt-data-analysis-charts-business-reporting": (830, 128, 190, 4, "免寫 Python 做商業分析！上傳 CSV 讓 ChatGPT 自動抓異常＋出簡報圖表", "Zero-Python Business Analytics: Turn Sales CSVs into Slide-Ready Charts"),
    "claude-hr-interview-jd-performance-review-toolkit": (760, 115, 175, 3, "HR 與主管必藏！用 Claude 一鍵寫出精準 JD、STAR 面試題與客觀評語", "HR & Manager Toolkit: Sharp JDs, STAR Interviews & Fair Review Notes"),
    "antigravity-design-system-tokens-ui-polish": (790, 120, 185, 4, "告別東拼西湊介面！用 Antigravity 統一全站 Design Tokens 視覺質感", "Consistent Pro UI: Enforce Design Tokens Across Every Page in Antigravity"),
    "claude-student-paper-research-study-notes": (1680, 290, 470, 4, "10 分鐘讀透 50 頁英文論文！學生必學 Claude 文獻拆解與零抄襲筆記法", "Read 50-Page Papers in 10 Mins: Student Research & Study Notes with Claude"),
    "gemini-student-exam-prep-flashcards-quiz": (1210, 195, 310, 3, "Exam 溫書效率 3 倍！用 Gemini 把課堂講義一秒變重點閃卡與模擬測驗題", "3x Faster Exam Prep: Turn Lecture Slides into Quizzes & Flashcards with Gemini"),
    "manus-market-research-deck-end-to-end": (1890, 330, 515, 4, "一次落單交齊報告＋簡報＋網頁！Manus 全自動深度競品調研指令法", "One Prompt -> Full Report, Deck & Site: End-to-End Market Research with Manus"),
    "manus-excel-financial-audit-dashboard": (1640, 275, 455, 4, "亂表丟入去自動變互動 Dashboard！Manus 財務／營運數據清理與圖表全流程", "Messy Spreadsheets -> Interactive Dashboard: Automated Data Analytics in Manus"),
    "manus-travel-event-itinerary-comparison": (1080, 168, 255, 3, "3 分鐘自動格價＋排路線＋算預算！Manus 商務出差與活動統籌實戰指南", "3-Min Auto Price Compare & Itinerary: Business Travel & Event Ops with Manus"),
    "manus-academic-literature-web-app-builder": (1190, 185, 290, 4, "論文資料整理兼一鍵出互動展示網頁！學生與工程師必學 Manus 任務拆解法", "Literature Review to Live Interactive Web App: Manus Multi-Step Blueprint"),
}

# Preserve full detailed lessons content
INITIAL_LESSONS = [
    {
        "days_ago": 0,
        "topic_key": "chatgpt-excel-master-formula-accounting",
        "ai_tool": "chatgpt",
        "professions": ["accounting_fin", "admin_hr"],
        "difficulty": "beginner",
        "summary_zh": "不再只問「幫我寫公式」！用三步結構化指令讓 ChatGPT 寫出可直接套用的 XLOOKUP、對帳公式，並將混亂的銀行月結單文字一秒整理成乾淨表格。",
        "summary_en": "Stop asking vague Excel questions. Use this 3-part prompt blueprint to generate bug-free XLOOKUP and reconciliation formulas, and clean messy bank statement exports in seconds.",
        "steps_zh": [
            "第 1 步：只貼上「欄位標題 + 5 至 10 行範例資料」（切勿上傳整份機密大檔，並把真實客戶名字改成 Client A）。",
            "第 2 步：在指令中明確寫出你的試算表版本（例如 Microsoft 365、Excel 2021 或 Google Sheets）及期望結果。",
            "第 3 步：要求 ChatGPT 同時提供「公式 + 貼在哪一格 + 白話解釋原理」，方便日後欄位變動時自行修改。",
            "第 4 步：遵守「10 行測試法則」——先在複製出來的 10 行資料測試公式正確，再套用到整張報表。"
        ],
        "steps_en": [
            "Step 1: Paste only your column headers plus 5–10 sample rows (never upload full confidential ledgers; replace real client names with Client A).",
            "Step 2: Explicitly state your spreadsheet version (Microsoft 365, Excel 2021, or Google Sheets) and exact calculation goal.",
            "Step 3: Ask ChatGPT to output the exact formula, target cell, and a plain-English explanation so you can maintain it later.",
            "Step 4: Follow the 10-Row Rule — verify the formula on a 10-row sample copy before filling it down thousands of rows."
        ],
        "prompt_zh": """請擔任資深企業會計師及 Excel 專家。
我的版本：Microsoft 365（繁體中文介面，公式用英文函數名）
目標：比對「銀行交易表」與「發票表」，自動配對發票編號並標示金額不符的項目。

表格結構：
- 工作表 1（Bank）：A欄=日期, B欄=交易摘要, C欄=金額
- 工作表 2（Invoices）：A欄=發票編號, B欄=客戶名稱, C欄=應收金額
- 5 行範例資料：[貼上你的匿名範例]

請提供：
1. 可直接複製貼上的完整公式（含錯誤處理 IFERROR）
2. 告訴我應貼在哪一格
3. 用最簡單的白話解釋每個參數的作用""",
        "prompt_en": """Act as a senior corporate accountant and Excel expert.
Spreadsheet version: Microsoft 365
Goal: Match bank transaction rows against our invoice table, return the Invoice ID, and flag any amount mismatches.

Table Structure:
- Sheet 1 (Bank): Col A=Date, Col B=Description, Col C=Amount
- Sheet 2 (Invoices): Col A=Invoice_ID, Col B=Client, Col C=Amount
- 5 anonymized sample rows: [Paste sample rows here]

Output Requirements:
1. Exact copy-paste formula with IFERROR handling.
2. Which cell/column to place it in.
3. A simple plain-English walkthrough of how it works.""",
        "tips_zh": [
            "若從 PDF 複製出來的資料全部擠在 A 欄，先叫 ChatGPT「轉成 Tab 分隔或標準表格」，再貼回 Excel 即可自動分欄。",
            "遇到 #N/A 或 #VALUE! 錯誤時，直接把公式、錯誤訊息與 3 行資料貼回去，叫它解釋原因並修復。",
            "公司機密財務資料切記先匿名化，或使用公司授權的企業版帳號。"
        ],
        "tips_en": [
            "If copied PDF rows jam into Column A, ask ChatGPT to convert the text into a clean tab-separated table before pasting back into Excel.",
            "For #N/A or #VALUE! errors, paste the broken formula + error code + 3 sample rows for instant debugging.",
            "Always anonymize sensitive financial or client PII unless using an approved enterprise workspace."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT 整理混亂 Excel 檔案與高階公式實戰教學",
        "youtube_title_en": "ChatGPT for Messy Excel Files & Smart Formulas Tutorial",
        "youtube_channel": "Leila Gharani",
        "youtube_search_query": "Leila Gharani ChatGPT messy Excel file tutorial",
        "merged_count": 4,
        "view_count": 342,
    },
    {
        "days_ago": 0,
        "topic_key": "antigravity-spec-plan-multi-agent-workflow",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "mgmt_consult"],
        "difficulty": "intermediate",
        "summary_zh": "善用 Antigravity 的「先寫計劃再動手」模式、自訂 Slash Command 工作流，以及多代理並行分工，讓你從逐行寫程式升級為高效指揮 AI 團隊。",
        "summary_en": "Upgrade from manual coding to orchestrating AI agents in Google Antigravity using Plan-First specs, reusable slash-command workflows, and scoped verification gates.",
        "steps_zh": [
            "第 1 步：面對中大型任務時，不要直接叫它寫完整個功能。先請 Antigravity 閱讀專案結構並產出實施計劃（PLAN.md），同時明確說明「先不要修改程式碼」。",
            "第 2 步：直接審閱計劃內容並提出修改意見，確認架構、檔案範圍與測試方式完全符合預期後再批准執行。",
            "第 3 步：把常重複的步驟（例如修復 PR 意見、跑測試、整理日報）存成自訂 Workflow，之後只需輸入 /指令名稱 即可一鍵觸發。",
            "第 4 步：為每個任務設定「驗證關卡」（如自動跑單元測試或在內置瀏覽器開啟畫面檢查），確保修改完立刻驗證成功。"
        ],
        "steps_en": [
            "Step 1: For multi-file tasks, avoid zero-shot coding. Ask Antigravity to inspect the repo and draft a concrete PLAN.md first without editing code yet.",
            "Step 2: Review the plan, leave targeted feedback on architecture or file scope, and approve before execution starts.",
            "Step 3: Save repeatable routines (PR fixes, test-and-heal loops, weekly reports) as reusable Workflows triggered via slash commands.",
            "Step 4: Always attach a verification gate (unit tests, linter, or built-in browser check) so the agent proves the result works before finishing."
        ],
        "prompt_zh": """請先分析目前專案的目錄結構與核心模組，為「[輸入你的功能需求]」撰寫一份分步驟實作計劃：
1. 列出需要新增或修改的檔案清單
2. 說明每個步驟的資料流與邊界情況
3. 定義完成後的自動化測試與畫面驗證方式
注意：在獲得我確認前，先不要修改任何程式碼。""",
        "prompt_en": """Analyze the current workspace structure and draft a step-by-step implementation plan for [your feature]:
1. Exact files to create or update
2. Data flow and edge cases to handle
3. Concrete test and browser verification gates
Important: Do not modify any code until I review and approve this plan.""",
        "tips_zh": [
            "把任務範圍限定在指定資料夾或模組，能大幅減少 AI 改動無關檔案的風險。",
            "搭配 MCP 插件（如 Supabase、Google Calendar、Gmail），Antigravity 不只寫程式，還能跨工具處理行政與數據工作。",
            "同時處理前後端等互不重疊的大改動時，可透過多代理並行分工，把等待時間壓縮一半以上。"
        ],
        "tips_en": [
            "Scoping each task to specific folders or modules prevents unwanted side effects across unrelated files.",
            "Connecting MCP plugins lets Antigravity orchestrate databases, calendars, and emails beyond pure coding.",
            "Use parallel agents for independent tracks (e.g., backend schema vs frontend UI) to cut delivery time in half."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Antigravity IDE 新手到進階完整實戰教學",
        "youtube_title_en": "Google Antigravity IDE Complete Beginner to Pro Guide",
        "youtube_channel": "Google Developers / AI Tutorials",
        "youtube_search_query": "Google Antigravity IDE tutorial complete beginner guide workflow",
        "merged_count": 3,
        "view_count": 298,
    },
    {
        "days_ago": 0,
        "topic_key": "claude-analyze-wait-coding-writing-guardrails",
        "ai_tool": "claude",
        "professions": ["it_eng", "mkt_sales", "admin_hr"],
        "difficulty": "beginner",
        "summary_zh": "整合各地工程師與文案高手的實戰經驗：用「先分析並等我回覆」防止 Claude 過快亂改檔案，加上硬字數限制與雙版本對比法，輸出品質立刻翻倍。",
        "summary_en": "Master the top practitioner techniques for Claude: prevent runaway edits with 'Analyze and wait', replace vague requests with hard limits, and request two contrasting drafts for human-grade writing.",
        "steps_zh": [
            "第 1 步（工程師防踩雷）：讓 Claude 檢查程式碼或架構時，文末必加「請先分析問題並列出方案，等我回覆後再動手改檔」。",
            "第 2 步（用硬限制取代模糊要求）：不要寫「請寫簡短一點」，改寫「最多 3 句話」或「嚴格分成 5 點，每點不超過 25 字」。",
            "第 3 步（雙版本對比寫作）：寫公關稿、電郵或文案時，要求「同時提供版本 A（穩健專業）與版本 B（具創意張力）」，通常最佳成品就在兩者結合之中。",
            "第 4 步（反方壓力測試）：得到重要方案後，追問一句「現在請反駁你剛才的建議，找出 3 個最容易忽略的盲點」。"
        ],
        "steps_en": [
            "Step 1 (Safe Coding): End diagnostic prompts with 'Analyze this first and wait for my reply before changing any code.'",
            "Step 2 (Hard Constraints): Replace vague cues like 'be concise' with strict bounds such as 'Maximum 3 sentences' or 'Exactly 5 bullets under 20 words each.'",
            "Step 3 (Two Contrast Drafts): Ask for two versions — one safe/conventional and one bold/creative — then blend the strongest elements.",
            "Step 4 (Steelman Critique): After any major plan, follow up with 'Now argue against your own proposal and surface 3 hidden blind spots.'"
        ],
        "prompt_zh": """請擔任資深產品編輯與架構顧問。
任務：為 [主題/專案] 撰寫一份對外說明。
硬性規則：
1. 先用 3 點列出你的核心思路，等待我確認方向前不要寫長文（若需直接出稿請給我兩個版本：版本 A 穩重專業、版本 B 鮮明有記憶點）。
2. 全文嚴格控制在 250 字內，禁止使用空洞官腔套話。
3. 最後附上「2 個潛在風險或讀者可能產生的疑問」。""",
        "prompt_en": """Act as a senior editorial strategist and technical advisor.
Task: Draft a brief for [Topic/Project].
Hard Rules:
1. Give me two contrasting drafts: Draft A (safe & executive) and Draft B (bold & memorable).
2. Keep each draft strictly under 180 words with zero corporate filler.
3. End with 2 potential blind spots or skeptical questions readers might raise.""",
        "tips_zh": [
            "開發時切勿讓 AI 在未經測試前自動執行 git reset 或覆蓋未提交的變更，重要里程碑建議自行 commit。",
            "把品牌語氣、常用術語或專案技術規格放進 Claude Projects，就能每次對話都自動保持一致風格。",
            "使用 Artifacts 功能時，可直接要求將互動表格、流程圖或網頁元件獨立輸出，方便即時預覽與下載。"
        ],
        "tips_en": [
            "Always review and commit tested code manually rather than letting an AI reset your Git state automatically.",
            "Upload your brand tone guide or tech stack rules into Claude Projects so every chat stays consistent automatically.",
            "Ask Claude to isolate interactive UI previews, dashboards, or diagrams into Artifacts for clean side-by-side testing."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Claude AI 完整教學：Projects、Artifacts 與高效工作流",
        "youtube_title_en": "Claude AI Complete Workflow: Projects, Artifacts & Pro Prompting",
        "youtube_channel": "Anthropic / AI Productivity Guides",
        "youtube_search_query": "Claude AI tutorial Projects Artifacts workflow tips",
        "merged_count": 5,
        "view_count": 287,
    },
    {
        "days_ago": 0,
        "topic_key": "gemini-workspace-gmail-docs-sheets-pipeline",
        "ai_tool": "gemini",
        "professions": ["admin_hr", "mgmt_consult", "mkt_sales"],
        "difficulty": "beginner",
        "summary_zh": "不用再在十幾個分頁之間複製貼上！教你用 @檔案名 跨文件調用 Drive 資料，一鍵把冗長電郵變行動清單、把會議筆記變高階主管簡報草稿。",
        "summary_en": "Eliminate tab-switching across Google Workspace. Reference Drive files directly with @filename to turn long email threads into action lists and rough notes into executive updates.",
        "steps_zh": [
            "第 1 步（Gmail 快速消化）：打開冗長的往來電郵串，開啟右側 Gemini 面板，要求嚴格按「已拍板決議 / 待解決阻礙 / 我的待辦事項」三點總結。",
            "第 2 步（Docs 用 @ 抓資料）：在空白 Google Doc 的側邊欄輸入 @ 加上 Drive 檔案名稱，直接跨檔提取關鍵數字與重點，無需手動翻找。",
            "第 3 步（Sheets 一句話建表）：點擊「Help me organize」，用口語描述你要追蹤的欄位（如負責人、狀態、截止日），自動生成結構化追蹤表。",
            "第 4 步（一條龍發信）：完成文件重點後，回到 Gmail 側邊欄直接引用該份 Doc 內容草擬正式匯報電郵。"
        ],
        "steps_en": [
            "Step 1 (Gmail Triage): Open a long email thread, launch the Gemini side panel, and ask for 3 strict buckets: Decisions Made, Blockers, and My Action Items.",
            "Step 2 (Cross-File Docs): In Google Docs, type @ followed by a Google Drive filename to pull facts and metrics directly without leaving your draft.",
            "Step 3 (Sheets Trackers): Use 'Help me organize' in plain English to auto-build project trackers with status dropdowns and priority columns.",
            "Step 4 (Finish in Gmail): Draft the sign-off email referencing your new Doc summary in one click."
        ],
        "prompt_zh": """請從 @Q4_營運報告 與這串電郵內容中，整理出給管理層的進度更新：
1. 三項最重要 KPI 數據（條列式）
2. 本週已完成的里程碑
3. 需要主管拍板的 2 個項目（標註建議方案與截止日期）
語氣：簡潔、專業、繁體中文，字數控制在 250 字內。""",
        "prompt_en": """Using @Q4_Operations_Report and this email thread, draft an executive status update with:
1. Top 3 KPI metrics (bulleted)
2. Completed milestones this week
3. 2 decisions needed from leadership (include recommended option + deadline)
Tone: concise, executive, under 200 words.""",
        "tips_zh": [
            "Gemini 僅能讀取你本身已有權限開啟的 Google Drive 檔案，不會越權存取同事的私密資料。",
            "公司/學校版 Google Workspace 的提示詞與文件內容不會被用來訓練公開模型；個人帳號則應避免輸入機密個資。",
            "由 Sheets 自動生成的複雜公式，套用前務必抽查 2 至 3 格驗算結果。"
        ],
        "tips_en": [
            "Gemini strictly respects your existing Google Drive file permissions.",
            "Eligible Google Workspace business/education plans keep your prompts private and out of public model training.",
            "Always spot-check 2–3 rows whenever Gemini generates formulas inside Google Sheets."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Gemini 結合 Gmail、Docs、Sheets 職場實戰教學",
        "youtube_title_en": "Google Gemini in Workspace (Gmail, Docs, Sheets) Full Tutorial",
        "youtube_channel": "Jeff Su / Google Workspace",
        "youtube_search_query": "Google Gemini Workspace Gmail Docs Sheets tutorial workflow",
        "merged_count": 3,
        "view_count": 265,
    },
    {
        "days_ago": 1,
        "topic_key": "chatgpt-triro-5c-universal-prompt-formula",
        "ai_tool": "chatgpt",
        "professions": ["admin_hr", "mkt_sales", "mgmt_consult", "student"],
        "difficulty": "beginner",
        "summary_zh": "只要記住「角色 + 背景 + 任務 + 限制 + 輸出格式」五個積木，無論寫行政通告、客戶回覆還是商業企劃，第一次就能拿到專業水準的初稿。",
        "summary_en": "Master the 5-block prompt blueprint (Role + Context + Task + Constraints + Output Format) to get publication-ready workplace drafts on your very first try.",
        "steps_zh": [
            "第 1 步（Role 角色）：指定具體職稱與年資，例如「擁有 10 年經驗的香港資深行政經理」。",
            "第 2 步（Context 背景）：交代受眾、公司規模與溝通難點，讓 AI 抓準分寸。",
            "第 3 步（Task 任務）：用單一明確動詞說明要完成的事（草擬、改寫、比較、拆解）。",
            "第 4 步（Constraints & Output 限制與格式）：寫清楚字數上限、禁止語氣與呈現格式（表格、條列或 3 段電郵）。"
        ],
        "steps_en": [
            "Step 1 (Role): Assign a specific seniority and domain (e.g., '10-year senior operations manager').",
            "Step 2 (Context): Explain who the audience is and the exact situation or friction point.",
            "Step 3 (Task): Give one crisp action verb (draft, rewrite, compare, summarize).",
            "Step 4 (Constraints & Output): Define word count, tone guardrails, and exact layout (table, bullets, or email)."
        ],
        "prompt_zh": """【角色】你是一位擁有 10 年經驗的資深企業行政經理。
【背景】我們是一間 80 人規模的科技公司，需要通知全體同事調整混合辦公與會議室預約規則。
【任務】請草擬一封內部通告電郵。
【限制】語氣大方得體、有溫度、避免官僚口吻，繁體中文，不超過 280 字。
【輸出格式】包含：吸睛電郵主旨、簡短開場、3 點新規則重點、生效日期與查詢聯絡方式。""",
        "prompt_en": """[Role] Act as a senior operations manager with 10 years of experience.
[Context] Our 80-person company is updating hybrid work and meeting room booking guidelines.
[Task] Draft an internal announcement email.
[Constraints] Warm, respectful, non-bureaucratic tone, strictly under 220 words.
[Output] Subject line, brief intro, 3 bulleted policy changes, effective date, and FAQ contact.""",
        "tips_zh": [
            "把你測試後效果最好的指令存進個人「指令庫（Prompt Bank）」，下次只需替換中括號內的變數。",
            "如果不滿意第一版，不要重開新對話，直接指出「哪一段太長、哪個語氣太硬」做微調最快。"
        ],
        "tips_en": [
            "Save your highest-performing prompts in a personal Prompt Bank and swap only the bracketed placeholders next time.",
            "Iterate in the same thread by giving specific edits ('shorten paragraph 2 by 40%') rather than starting over."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT 提示詞工程完整入門：從零寫出高品質 Prompt",
        "youtube_title_en": "Master the Perfect ChatGPT Prompt Formula in 8 Minutes",
        "youtube_channel": "Jeff Su",
        "youtube_search_query": "Jeff Su Master the Perfect ChatGPT Prompt Formula",
        "merged_count": 6,
        "view_count": 412,
    },
    {
        "days_ago": 1,
        "topic_key": "claude-long-contract-financial-pdf-review",
        "ai_tool": "claude",
        "professions": ["accounting_fin", "mgmt_consult", "admin_hr"],
        "difficulty": "intermediate",
        "summary_zh": "面對數十頁的英文合約或季度財報，教你用「風險矩陣指令」讓 Claude 逐條標註不利條款、異常毛利波動與談判修改建議，並附上原文頁數供核對。",
        "summary_en": "Turn 40-page contracts or financial reports into a structured risk matrix with Claude—flagging unfavorable clauses, margin anomalies, and exact quotes for fast human review.",
        "steps_zh": [
            "第 1 步：將完整 PDF 上傳至 Claude，並在指令中要求「所有結論必須引用原文條款編號或原句」，杜絕腦補。",
            "第 2 步：明確列出你要檢查的 4 個維度：付款條件、自動續約/違約罰則、責任上限、智慧財產權歸屬。",
            "第 3 步：要求用 Markdown 表格輸出：條款編號 | 風險等級（高/中/低）| 白話影響 | 建議修改措辭。",
            "第 4 步：最後請 Claude 針對高風險項目，直接擬定一段客氣但堅定的對外談判回覆電郵。"
        ],
        "steps_en": [
            "Step 1: Upload the full PDF to Claude and instruct it to cite exact section numbers or verbatim quotes for every finding.",
            "Step 2: Specify your core review checklist: payment terms, auto-renewal/penalties, liability caps, and IP ownership.",
            "Step 3: Request a clean table: Clause # | Risk Level (High/Med/Low) | Plain-English Impact | Suggested Redline.",
            "Step 4: Ask Claude to draft a polite, firm negotiation email addressing only the High-risk items."
        ],
        "prompt_zh": """請擔任資深商業法務與財務審閱顧問。我已上傳一份合作合約/財務報表 PDF。
請嚴格依據文件內容進行審閱（切勿推測未出現的條款，每點皆須註明條款編號或頁碼）：
1. 以表格整理所有「高風險」與「中風險」條款（欄位：條款編號、風險等級、白話解釋對我方的影響、建議修改文字）。
2. 特別檢查：付款週期、違約金上限、提前解約條件、自動續約條款。
3. 最後列出 3 個最需要在簽約前向對方確認的問題。""",
        "prompt_en": """Act as a senior commercial contract and financial reviewer. Review the attached PDF strictly using its text (cite exact clause numbers or pages for every point; never guess).
1. Build a table of all High and Medium risk items: Clause # | Risk Level | Plain-English Impact | Suggested Revision.
2. Pay special attention to payment terms, penalty caps, early termination, and auto-renewal.
3. End with the top 3 clarification questions to send before signing.""",
        "tips_zh": [
            "AI 審閱能幫你 10 分鐘完成初篩，但正式簽署重要合約或報稅文件前，仍須由專業法務或執業會計師作最終把關。",
            "要求「找不到相關條款就直接標示『文件未提及』」，可顯著降低幻覺率。"
        ],
        "tips_en": [
            "Use Claude to cut first-pass review from hours to minutes, while reserving final sign-off for qualified legal or accounting professionals.",
            "Explicitly instruct 'If a topic is absent, state Not Specified in Document' to eliminate hallucinations."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude AI 深度分析 PDF 財報與長文件教學",
        "youtube_title_en": "Analyze Long PDFs, Contracts & Reports with Claude AI",
        "youtube_channel": "AI Foundations / Productivity",
        "youtube_search_query": "Claude AI analyze PDF contracts financial reports tutorial",
        "merged_count": 3,
        "view_count": 231,
    },
    {
        "days_ago": 2,
        "topic_key": "chatgpt-polite-ar-collection-client-emails",
        "ai_tool": "chatgpt",
        "professions": ["accounting_fin", "admin_hr"],
        "difficulty": "beginner",
        "summary_zh": "催客戶交月結單或催收逾期發票總是怕太強硬傷感情？教你設定「對象關係＋逾期天數＋三段階梯語氣」，一鍵生成得體又有效的催辦電郵。",
        "summary_en": "Chasing overdue invoices or missing month-end documents without damaging client relationships: generate polite, firm, mobile-friendly 3-stage follow-up sequences in seconds.",
        "steps_zh": [
            "第 1 步：告訴 ChatGPT 你與對方的關係（例如合作 3 年的長期客戶、新供應商）及欠交項目/逾期天數。",
            "第 2 步：要求一次產出「三階段語氣範本」：第 1 次溫和提醒（到期前 3 天）、第 2 次明確催促（逾期 7 天）、第 3 次正式通知（逾期 15 天以上）。",
            "第 3 步：指定「適合手機閱讀、每段不超過 2 句、清楚列出付款方式或上傳連結」，提高對方立即回覆的機率。"
        ],
        "steps_en": [
            "Step 1: State the client relationship (e.g., 3-year strategic account vs new vendor) and exact missing item or overdue days.",
            "Step 2: Generate a 3-stage escalation ladder in one go: gentle pre-due reminder, clear 7-day nudge, and firm 15+ day notice.",
            "Step 3: Require short mobile-friendly paragraphs and an unmistakable call-to-action with payment details or upload link."
        ],
        "prompt_zh": """請擔任條理清晰的資深會計主任。
對象：合作 3 年的長期重要客戶
狀況：發票 #INV-2026-088（金額 HK$38,000）已逾期 15 天，尚未收到銀行轉帳紀錄。
請撰寫一封繁體中文電郵：
- 語氣：友善、專業、不帶指責，但立場清晰堅定
- 結構：簡短問候 → 提醒發票編號與金額 → 附上付款資料占位符 → 邀請對方在週五前確認進度
- 全文不超過 160 字，方便手機快速閱讀。""",
        "prompt_en": """Act as an organized senior accounting lead.
Recipient: A valued 3-year recurring client
Situation: Invoice #INV-2026-088 ($4,800) is 15 days overdue and we haven't received remittance confirmation.
Write a brief email that is warm, polite, yet clear and action-oriented:
- Under 130 words, easy to scan on mobile
- Include placeholders for payment details and ask for a quick confirmation by Friday.""",
        "tips_zh": [
            "收到充滿情緒的客訴信時，把原信貼給 ChatGPT 並要求「先幫我抽離情緒、列出對方真正的 2 個核心訴求，再擬定降溫回覆」，效果超好。"
        ],
        "tips_en": [
            "When handling angry emails, first ask ChatGPT to strip out emotion and extract the sender's 2 core requests before drafting a calm reply."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 ChatGPT 快速寫出專業商務電郵與職場溝通範本",
        "youtube_title_en": "Write Better Business Emails 5x Faster with ChatGPT",
        "youtube_channel": "Kevin Stratvert",
        "youtube_search_query": "Kevin Stratvert ChatGPT business emails productivity tutorial",
        "merged_count": 2,
        "view_count": 195,
    },
    {
        "days_ago": 2,
        "topic_key": "gemini-meeting-transcript-minutes-action-items",
        "ai_tool": "gemini",
        "professions": ["admin_hr", "mgmt_consult", "student"],
        "difficulty": "beginner",
        "summary_zh": "開完 1 小時會議還要花半小時寫紀錄？把 Zoom / Google Meet 逐字稿或錄音筆記交給 Gemini，自動歸納決議、負責人與死線，甚至標出尚未達成共識的爭議點。",
        "summary_en": "Stop spending 30 minutes writing notes after every call. Feed raw Zoom or Google Meet transcripts to Gemini to extract decisions, owners, deadlines, and unresolved open questions.",
        "steps_zh": [
            "第 1 步：從 Google Meet / Zoom / Teams 匯出會議逐字稿（中英夾雜也完全沒問題）。",
            "第 2 步：貼入 Gemini，指定輸出必須包含 4 個固定區塊：一句話總結、已拍板決議、待辦事項表格（事項/負責人/截止日）、待跟進未決議題。",
            "第 3 步：要求「若逐字稿中未提及截止日期，請填寫『待確認』，不要自行編造日期」。",
            "第 4 步：一鍵匯出到 Google Docs 或 Gmail 直接發給與會同事。"
        ],
        "steps_en": [
            "Step 1: Export your meeting transcript from Google Meet, Zoom, or Teams (bilingual/mixed language works seamlessly).",
            "Step 2: Paste into Gemini and require 4 fixed sections: Executive Summary, Confirmed Decisions, Action Items Table (Task / Owner / Due Date), and Open Questions.",
            "Step 3: Add the rule 'If a deadline was not mentioned, write TBD—never invent dates.'",
            "Step 4: Export directly to Google Docs or Gmail to share with attendees."
        ],
        "prompt_zh": """請將以下會議逐字稿整理成結構清晰的繁體中文會議記錄（保留專有名詞英文）：
1. 會議核心摘要（3 句以內）
2. 已達成的決議事項（條列）
3. 行動清單表格：欄位為「待辦任務｜負責人｜截止日期｜優先級」（未提及日期請填「待確認」）
4. 尚未解決的爭議或需下次會議討論的項目

逐字稿如下：
[貼上會議逐字稿]""",
        "prompt_en": """Convert the following raw meeting transcript into clean meeting minutes:
1. Executive Summary (max 3 sentences)
2. Confirmed Decisions (bullets)
3. Action Items Table: Task | Owner | Due Date | Priority (use 'TBD' if no date was stated)
4. Unresolved questions for the next meeting

Transcript:
[Paste transcript here]""",
        "tips_zh": [
            "中英夾雜的香港職場會議逐字稿（如廣東話口語＋英文商業詞彙），可在指令加上「請轉寫成流暢書面繁體中文，保留常見商業英文縮寫（如 KPI、ROI、Q3）」。"
        ],
        "tips_en": [
            "For bilingual meetings, tell Gemini to keep standard business acronyms (KPI, ROI, Q3) untouched while smoothing colloquial speech into crisp written prose."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Google Gemini 自動整理會議記錄與行動清單教學",
        "youtube_title_en": "Automate Meeting Notes & Action Items with Google Gemini",
        "youtube_channel": "Google Workspace",
        "youtube_search_query": "Google Gemini meeting notes transcript summary Google Docs tutorial",
        "merged_count": 3,
        "view_count": 218,
    },
    {
        "days_ago": 3,
        "topic_key": "antigravity-browser-ui-verification-bug-fix",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "design_media"],
        "difficulty": "intermediate",
        "summary_zh": "寫完網頁不用手動點幾十次測試！教你善用 Antigravity 的內置瀏覽器代理，自動點擊表單、截圖檢查 RWD 跑版與 Console 錯誤，並直接修復程式碼。",
        "summary_en": "Let Antigravity's built-in browser agent open your app, test user flows, inspect layout regressions and console errors, and fix bugs in one continuous loop.",
        "steps_zh": [
            "第 1 步：啟動本機開發伺服器後，直接告訴 Antigravity 測試網址（例如 http://localhost:3000）以及要驗證的使用者流程。",
            "第 2 步：明確列出驗收標準（例如：填寫註冊表單 → 檢查密碼少於 8 位時是否出現紅字提示 → 切換桌機與手機寬度確認按鈕無重疊）。",
            "第 3 步：讓代理檢查瀏覽器 Console 與 Network 是否有 400/500 報錯，並附上截圖報告。",
            "第 4 步：一旦發現視覺或功能缺陷，讓它直接定位對應元件修改後再次驗證，直到全數通過。"
        ],
        "steps_en": [
            "Step 1: Start your dev server and give Antigravity the local URL plus the exact end-to-end user journey to test.",
            "Step 2: Define concrete pass criteria (e.g., submit invalid <8 char password -> verify inline error -> inspect desktop & mobile viewport layout).",
            "Step 3: Have the agent check browser Console and Network logs for JS exceptions or failed API requests and capture screenshots.",
            "Step 4: If any visual or functional check fails, let the agent patch the code and re-run verification until everything passes."
        ],
        "prompt_zh": """請開啟本機網站 http://localhost:3000 並執行完整端對端驗收：
1. 檢查首頁桌機版（1280px）與手機版（390px）是否有文字截斷或按鈕重疊。
2. 測試註冊流程：先輸入 6 位密碼確認會被擋下，再輸入合法資料完成註冊。
3. 檢查瀏覽器 Console 與 API 回應是否有任何錯誤。
若發現問題，請先列出截圖與根因，修復後再重新驗證一次。""",
        "prompt_en": """Open http://localhost:3000 in the built-in browser and run a full E2E verification:
1. Inspect desktop (1280px) and mobile (390px) viewports for clipping or overlapping controls.
2. Test registration: verify a 6-char password is rejected, then complete a valid signup.
3. Check Console and Network tabs for any errors.
If anything fails, report the root cause, fix the code, and re-verify.""",
        "tips_zh": [
            "把你希望檢查的「關鍵失敗案例」（如空欄位、錯誤密碼、權限不足）寫進驗收清單，最能幫你提前抓出上線前的致命 Bug。"
        ],
        "tips_en": [
            "Always include negative test cases (empty fields, invalid inputs, unauthorized clicks) in your verification checklist to catch bugs before launch."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Antigravity 內置瀏覽器代理實測與前端自動除錯",
        "youtube_title_en": "Google Antigravity Browser Agent & Automated App Testing Demo",
        "youtube_channel": "Google Antigravity / Dev Guides",
        "youtube_search_query": "Google Antigravity browser agent testing web app tutorial",
        "merged_count": 2,
        "view_count": 244,
    },
    {
        "days_ago": 3,
        "topic_key": "chatgpt-multi-platform-marketing-copy-xhs-ig-fb",
        "ai_tool": "chatgpt",
        "professions": ["mkt_sales", "design_media"],
        "difficulty": "beginner",
        "summary_zh": "行銷人員最花時間的就是為不同平台重寫文案。教你用「FAB 賣點拆解＋平台語氣表」，一次產出符合各平台演算法與在地用語的吸睛貼文。",
        "summary_en": "Turn a single product brief into platform-native posts for Instagram, Facebook, LinkedIn, and Xiaohongshu using the FAB framework and localized tone controls.",
        "steps_zh": [
            "第 1 步：先把產品規格丟給 ChatGPT，請它用 FAB 法則（特色 Feature → 優勢 Advantage → 客戶利益 Benefit）提煉出 3 個痛點切入角。",
            "第 2 步：要求針對不同平台客製化：IG 要短句＋視覺分鏡＋精準 Hashtag；FB 要引發留言互動提問；小紅書要真誠分享口吻＋強烈對比標題＋適度 Emoji。",
            "第 3 步：針對大中華跨境受眾，明確指定用語地區（香港繁體地道用語／台灣職場口吻／內地小紅書用語），避免詞彙水土不服。"
        ],
        "steps_en": [
            "Step 1: Feed your product specs and ask ChatGPT to extract 3 pain-point angles using FAB (Feature -> Advantage -> Benefit).",
            "Step 2: Generate tailored posts per channel: punchy visual hooks for IG, discussion prompts for FB, executive insights for LinkedIn, and relatable lifestyle storytelling for XHS.",
            "Step 3: Lock regional phrasing and dialect rules so each audience feels native rather than translated."
        ],
        "prompt_zh": """請擔任資深數碼行銷總監。以下是我們的新產品簡介：[貼上產品重點]。
請先用 FAB 法則整理 3 個最打動上班族的賣點，再把同一份內容改寫成 3 個平台版本（繁體中文，自然不帶硬銷感）：
1. Instagram 貼文：吸睛首行鉤子 + 120 字短文 + 5 張 Carousel 圖片文字大綱 + 8 個 Hashtag
2. Facebook 互動貼文：職場故事開場 + 引發留言討論的結尾提問
3. 小紅書種草筆記：5 個「痛點＋對比」爆款標題候選 + 350 字真誠口語分享文（適度分段與 Emoji）""",
        "prompt_en": """Act as a senior digital marketing strategist. Product brief: [Paste specs].
First extract 3 customer pain-point angles using FAB (Feature, Advantage, Benefit), then adapt them into 3 native platform formats:
1. Instagram: scroll-stopping hook + 100-word caption + 5-slide carousel text outline + 8 hashtags
2. Facebook: relatable workplace story + engagement question for comments
3. LinkedIn: concise thought-leadership insight with 3 takeaways and zero clickbait.""",
        "tips_zh": [
            "同時要求「給出 3 個完全不同角度的標題（痛點型、數字型、反常識型）」，A/B 測試點擊率效果特別明顯。"
        ],
        "tips_en": [
            "Ask for 3 headline styles every time (Pain-Point, Data/Number, Contrarian) to quickly A/B test click-through rates."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT 社群行銷文案與多平台內容批量生產教學",
        "youtube_title_en": "ChatGPT Marketing Copy & Social Media Content Workflow",
        "youtube_channel": "HubSpot Marketing",
        "youtube_search_query": "ChatGPT social media marketing copywriting workflow tutorial",
        "merged_count": 4,
        "view_count": 209,
    },
    {
        "days_ago": 4,
        "topic_key": "claude-artifacts-interactive-prototypes-designers",
        "ai_tool": "claude",
        "professions": ["design_media", "it_eng", "mkt_sales"],
        "difficulty": "beginner",
        "summary_zh": "設計師與產品經理提案時，靜態簡報不夠有說服力？教你用簡單結構描述讓 Claude 直接生成可點擊的互動網頁原型、SVG 圖表與配色展示板。",
        "summary_en": "Skip static slides when pitching ideas. Describe your layout and brand feel to Claude Artifacts to spin up clickable UI prototypes, SVG diagrams, and live calculators in 5 minutes.",
        "steps_zh": [
            "第 1 步：明確描述「頁面目標、目標用戶、風格參考（例如極簡白底、蘋果風或雜誌風）與 3 個核心互動元件」。",
            "第 2 步：要求 Claude 在 Artifact 中使用單一完整 HTML/React 元件輸出，並內建假資料方便當場點擊展示。",
            "第 3 步：預覽後直接提出視覺微調指令（例如「卡片間距加大、主按鈕改為深藍色、加上深淺色切換」），即時迭代。"
        ],
        "steps_en": [
            "Step 1: Define the page goal, target user, visual mood (clean editorial, minimal SaaS, etc.), and 3 key interactive elements.",
            "Step 2: Instruct Claude to output a self-contained interactive Artifact populated with realistic mock data.",
            "Step 3: Iterate visually right beside the live preview ('increase card padding, switch primary CTA to deep indigo, add filter pills')."
        ],
        "prompt_zh": """請在 Claude Artifact 中建立一個可互動的前端介面原型：
主題：企業內部「季度預算審批儀表板」
風格：乾淨現代的白底極簡風格，高對比字體，清晰卡片排版
必備互動功能：
1. 頂部 4 張 KPI 摘要卡片（總預算、已使用、剩餘額度、待審批件數）
2. 部門篩選按鈕（全部 / 工程 / 行銷 / 行政），點擊即時更新下方表格與長條圖
3. 點擊「批准」按鈕可即時切換狀態標籤為已核准。""",
        "prompt_en": """Build a clickable interactive UI prototype inside a Claude Artifact:
Topic: Team Quarterly Budget Approval Dashboard
Style: Clean modern light-mode SaaS, crisp typography, generous whitespace
Interactive Requirements:
1. Top 4 KPI summary cards (Total Budget, Spent, Remaining, Pending Requests)
2. Department filter tabs (All / Engineering / Marketing / Ops) that update the chart and table live
3. Working 'Approve' button that toggles row status badges immediately.""",
        "tips_zh": [
            "做好的互動原型可直接點擊分享連結給客戶或老闆試玩，比口頭解釋需求節省至少 3 輪來回修改。"
        ],
        "tips_en": [
            "Share the live Artifact preview link with stakeholders to align on UX flows before engineering writes production code."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Claude Artifacts 實戰教學：零程式基礎做互動網頁與視覺原型",
        "youtube_title_en": "Build Interactive UI Prototypes & Dashboards with Claude Artifacts",
        "youtube_channel": "Design & AI Tutorials",
        "youtube_search_query": "Claude Artifacts interactive prototype UI design dashboard tutorial",
        "merged_count": 3,
        "view_count": 184,
    },
    {
        "days_ago": 4,
        "topic_key": "gemini-multimodal-receipts-whiteboard-data-extraction",
        "ai_tool": "gemini",
        "professions": ["accounting_fin", "admin_hr", "design_media", "student"],
        "difficulty": "beginner",
        "summary_zh": "報銷單據疊成山、開會白板字跡潦草？善用 Gemini 的圖片理解能力，把發票照片直接抽出日期、商戶、稅額做成 CSV，或將手繪流程圖轉成標準化文件。",
        "summary_en": "Leverage Gemini's native vision capabilities to convert receipt photos into ready-to-import expense CSVs and messy whiteboard photos into structured project plans.",
        "steps_zh": [
            "第 1 步：把收據平放拍清楚（可一次拍 3 至 5 張拼圖或逐張上傳），或在會議結束後拍下白板全景。",
            "第 2 步：上傳圖片給 Gemini，明確指定你要擷取的固定欄位（如日期 YYYY-MM-DD、商戶名稱、幣別、總金額、會計科目分類）。",
            "第 3 步：加上防錯規則：「若圖片模糊無法辨認，請標註 [需人工核對]，切勿自行猜測數字」。",
            "第 4 步：要求直接輸出成表格或 CSV 格式，一鍵匯入 Google Sheets 完成報銷單。"
        ],
        "steps_en": [
            "Step 1: Snap a clear photo of your receipts or meeting whiteboard and upload it to Gemini.",
            "Step 2: Specify the exact schema to extract (Date YYYY-MM-DD, Merchant, Currency, Total, Expense Category).",
            "Step 3: Add a safety rule: 'If any digit is blurry or cut off, output [VERIFY MANUALLY] instead of guessing.'",
            "Step 4: Export the clean table straight into Google Sheets for instant expense reporting."
        ],
        "prompt_zh": """請辨識我上傳的收據照片，整理成標準報銷表格，欄位嚴格如下：
日期 (YYYY-MM-DD) | 商戶名稱 | 消費類別（交通/餐飲/辦公用品/軟件訂閱/其他）| 幣別 | 總金額 | 備註
規則：
1. 若字跡模糊或金額被截斷，請在該格填寫「[需人工核對]」，絕不猜測。
2. 表格下方自動計算各幣別的小計總金額。
3. 同時提供一段可直接複製進 Excel/Google Sheets 的 CSV 文字。""",
        "prompt_en": """Extract all line items from the uploaded receipt image(s) into an expense table with exact columns:
Date (YYYY-MM-DD) | Merchant | Category (Travel/Meals/Office/Software/Other) | Currency | Total | Notes
Rules:
1. If any number is blurry or obscured, write [VERIFY MANUALLY] — never guess.
2. Calculate subtotals by currency underneath.
3. Also provide a clean CSV block ready to paste into Google Sheets.""",
        "tips_zh": [
            "拍下設計靈感或白板草圖時，也能請 Gemini「轉成 Mermaid 流程圖語法」，貼進 Notion 或簡報立刻變成精美向量圖。"
        ],
        "tips_en": [
            "Upload hand-drawn whiteboard flows and ask Gemini for Mermaid diagram syntax to turn messy sketches into crisp vector charts."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Gemini 圖片辨識實戰：收據報銷、白板轉表格教學",
        "youtube_title_en": "Google Gemini Vision & Multimodal Productivity Tips",
        "youtube_channel": "Google / Productivity Labs",
        "youtube_search_query": "Google Gemini multimodal image to spreadsheet receipt whiteboard tutorial",
        "merged_count": 2,
        "view_count": 176,
    },
    {
        "days_ago": 5,
        "topic_key": "chatgpt-vba-power-query-automation-non-coders",
        "ai_tool": "chatgpt",
        "professions": ["accounting_fin", "admin_hr", "it_eng"],
        "difficulty": "intermediate",
        "summary_zh": "每逢月底都要手動打開 30 個分店報表複製貼上？教你用白話需求讓 ChatGPT 寫出安全的 Power Query 步驟或 VBA 巨集，以後按一個按鈕 5 秒跑完。",
        "summary_en": "Stop manually merging 30 branch CSVs every month-end. Ask ChatGPT to write safe Power Query M-code or VBA macros that finish repetitive spreadsheet consolidation in 5 seconds.",
        "steps_zh": [
            "第 1 步：先用紙筆列出你手動做的每一步（例如：打開 Invoices 資料夾 → 合併所有 CSV → 刪除狀態為 Cancelled 的列 → 按月份加總）。",
            "第 2 步：問 ChatGPT「這件事用 Power Query 還是 VBA 更安全簡單？」，多數檔案合併任務優先選 Power Query（不會觸發巨集安全警告）。",
            "第 3 步：要求它提供「逐步點擊介面教學」加上註解清楚的程式碼，並先在備份資料夾測試。"
        ],
        "steps_en": [
            "Step 1: List your exact manual steps in plain English (open folder -> merge CSVs -> filter out 'Cancelled' -> group by month).",
            "Step 2: Ask ChatGPT whether Power Query or VBA is cleaner—Power Query is usually safer and easier to refresh without macro security prompts.",
            "Step 3: Request click-by-click UI instructions alongside commented code, and always test on a backup copy of your folder first."
        ],
        "prompt_zh": """請擔任 Excel Power Query 與 VBA 自動化專家。
我每個月都要手動做以下重複工作：
1. 從資料夾「C:\\Reports\\Monthly」讀取所有 .csv 檔案
2. 合併成一張總表，保留檔名作為「分店名稱」欄位
3. 過濾掉 Status 欄等於 "Cancelled" 或金額為 0 的列
4. 依分店與月份計算總營業額

請幫我：
A. 優先提供免寫程式的 Power Query 逐步操作步驟（附 M-Code）
B. 如需一鍵匯出成新活頁簿，再提供帶詳細繁體中文註解的安全 VBA 巨集。""",
        "prompt_en": """Act as an Excel Power Query & VBA automation expert.
Every month I manually perform these steps:
1. Load all .csv files from folder 'C:\\Reports\\Monthly'
2. Combine them into one master sheet keeping the filename as a 'Branch' column
3. Remove rows where Status = 'Cancelled' or Amount = 0
4. Summarize total revenue by Branch and Month

Please provide:
A. Step-by-step Power Query instructions (plus clean M-code)
B. An optional commented VBA macro to export the summary into a dated workbook safely.""",
        "tips_zh": [
            "執行任何 AI 生成的 VBA 巨集前，一定要先另存副本，因為 VBA 執行後的變更無法按 Ctrl+Z 復原！"
        ],
        "tips_en": [
            "Always save a backup workbook before running any VBA macro, as macro actions cannot be undone with Ctrl+Z."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 ChatGPT 自動寫 Excel VBA 巨集與 Power Query 教學",
        "youtube_title_en": "Automate Excel with ChatGPT VBA Macros & Power Query",
        "youtube_channel": "Leila Gharani",
        "youtube_search_query": "ChatGPT Excel VBA macro Power Query automation tutorial",
        "merged_count": 3,
        "view_count": 168,
    },
    {
        "days_ago": 5,
        "topic_key": "claude-code-modular-refactoring-testing-engineers",
        "ai_tool": "claude",
        "professions": ["it_eng"],
        "difficulty": "advanced",
        "summary_zh": "為什麼 AI 寫到第 5 個檔案就開始風格漂移？學會建立精簡的專案規範檔、拆分小模組，並用三段式驗證循環大幅減少重工與 Token 浪費。",
        "summary_en": "Stop AI code drift across large repositories. Set up a lean project rules file, keep modules small, and enforce a Plan -> Build -> Review verification loop.",
        "steps_zh": [
            "第 1 步：在專案根目錄建立專案規範檔（記錄技術棧、資料夾結構、命名慣例、禁止事項與常用測試指令），限制在 100 行內保持精簡。",
            "第 2 步：把大檔案拆成職責單一的小模組，每次只讓 Claude 專注在 2 至 4 個相關檔案，大幅提升推理準確度。",
            "第 3 步：強制採用「Plan → Build → Review」三階段：先確認介面設計與邊界條件，再分批實作，每完成一小塊立刻跑測試與自我 Code Review。"
        ],
        "steps_en": [
            "Step 1: Add a concise project rules file (tech stack, directory conventions, test commands, do-nots) kept under ~100 lines.",
            "Step 2: Keep files modular and focused so Claude reasons over 2–4 clean modules instead of a 2,000-line monolith.",
            "Step 3: Run strict Plan -> Build -> Review cycles: lock interfaces first, implement in small increments, and run tests after every slice."
        ],
        "prompt_zh": """請依據專案根目錄的規範檔，為「[模組名稱]」進行重構：
階段 1（現在執行）：只閱讀相關檔案，列出目前的程式碼壞味道、潛在競態條件與分步驟重構計劃，等待我確認。
階段 2（確認後）：每次只改動一個子模組，並補齊對應的邊界單元測試。
階段 3（完成後）：自行針對 git diff 做一次嚴格的安全性與效能 Code Review。""",
        "prompt_en": """Following our project guidelines, refactor [Module Name] in 3 phases:
Phase 1 (Now): Read the relevant files only, list code smells, edge-case bugs, and a step-by-step refactor plan, then wait for approval.
Phase 2 (After approval): Refactor one submodule at a time and add edge-case unit tests.
Phase 3 (Final): Perform a strict security and performance self-review on the git diff.""",
        "tips_zh": [
            "每次修完一個大功能並通過測試後，開一個乾淨的新對話開始下一個任務，可避免舊的除錯紀錄汙染上下文。"
        ],
        "tips_en": [
            "Start a fresh conversation thread once a feature is tested and merged so old debugging noise doesn't pollute new tasks."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Claude Code 工程師實戰：CLAUDE.md 與大型專案工作流",
        "youtube_title_en": "Claude Code Pro Workflow: CLAUDE.md & Plan-Build-Review",
        "youtube_channel": "Developer AI Workflows",
        "youtube_search_query": "Claude Code CLAUDE.md best practices coding workflow tutorial",
        "merged_count": 4,
        "view_count": 223,
    },
    {
        "days_ago": 6,
        "topic_key": "antigravity-non-coders-daily-automation-skills",
        "ai_tool": "antigravity",
        "professions": ["admin_hr", "mgmt_consult", "mkt_sales"],
        "difficulty": "beginner",
        "summary_zh": "Antigravity 不只是寫程式的工具！教你善用現成插件與排程自動化，讓 AI 每天早上自動彙整待辦、整理凌亂資料夾並草擬週報。",
        "summary_en": "Antigravity isn't only for developers. Connect workspace plugins and recurring automations to organize messy folders, summarize your daily calendar, and draft weekly updates automatically.",
        "steps_zh": [
            "第 1 步：安裝並啟用常用工作插件（例如 Google Calendar、Gmail 或試算表工具），授權安全範圍。",
            "第 2 步：先用自然語言試跑一次日常任務（例如「整理我本週的重要會議與未回覆的客戶電郵，產出週報草稿」），確認格式滿意。",
            "第 3 步：利用排程自動化功能（如每週五下午 4 點或每日早上 8 點），把確認好格式的流程設為定時自動執行。"
        ],
        "steps_en": [
            "Step 1: Enable your workspace plugins (such as Google Calendar or Gmail) with scoped permissions.",
            "Step 2: Run your routine once interactively ('summarize this week's meetings and unanswered client emails into a status draft') until the format is spot-on.",
            "Step 3: Turn the proven prompt into a recurring scheduled automation (e.g., every weekday at 8:00 AM)."
        ],
        "prompt_zh": """請幫我執行每週五的個人工作回顧：
1. 查看我本週的日曆會議與重要郵件往來
2. 按「已完成項目 / 進行中專案 / 下週三大優先任務」整理成簡潔週報（繁體中文）
3. 標記出任何超過 48 小時尚未回覆的外部聯絡人，提醒我下班前跟進。""",
        "prompt_en": """Run my Friday weekly wrap-up:
1. Review this week's calendar events and priority email threads
2. Draft a concise status report grouped into Completed / In Progress / Top 3 Priorities Next Week
3. Flag any external contacts waiting >48 hours for a reply so I can follow up before end of day.""",
        "tips_zh": [
            "自動化寄信或修改重要檔案時，建議先設定為「產出草稿（Draft）待人工確認後再寄出」，兼顧效率與零失誤。"
        ],
        "tips_en": [
            "For outgoing emails or sensitive updates, have your automation create a Draft for one-click human approval before sending."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Google Antigravity 打造個人 AI 辦公助理團隊教學",
        "youtube_title_en": "Google Antigravity AI Assistant for Everyday Work Automation",
        "youtube_channel": "AI Productivity Channel",
        "youtube_search_query": "Google Antigravity AI assistant everyday work automation tutorial",
        "merged_count": 2,
        "view_count": 191,
    },
    {
        "days_ago": 6,
        "topic_key": "gemini-deep-research-competitor-market-analysis",
        "ai_tool": "gemini",
        "professions": ["mkt_sales", "mgmt_consult", "student"],
        "difficulty": "beginner",
        "summary_zh": "要做新市場調研卻要翻 50 個網頁？教你先限定調研範圍、比較維度與目標地區，讓 Gemini 系統性交叉比對競品定價、優劣勢並匯出成專業報告。",
        "summary_en": "Cut hours of tab-heavy market research down to 10 minutes. Scope region, pricing tiers, and comparison dimensions so Gemini delivers a structured competitor matrix ready for Google Docs.",
        "steps_zh": [
            "第 1 步：明確指定「地區市場（例如香港、台灣或亞太區）、產品品類、3 至 5 個主要競爭對手」以及資料年份範圍。",
            "第 2 步：在 Gemini 生成研究大綱時先檢查並補充你最在意的維度（例如月費定價、免費版限制、用戶常見投訴）。",
            "第 3 步：要求最終結果附帶「一頁式比較表 + 3 個我方可切入的差異化機會」，並一鍵匯出至 Google Docs。"
        ],
        "steps_en": [
            "Step 1: Define the target market region, product category, 3–5 key competitors, and year range upfront.",
            "Step 2: Review Gemini's research outline before it runs and add custom dimensions (pricing tiers, free-plan limits, common user complaints).",
            "Step 3: Require an executive comparison matrix plus 3 actionable differentiation gaps, then export straight to Google Docs."
        ],
        "prompt_zh": """請進行一項針對「香港及台灣市場 [輸入行業/產品]」的競品分析研究：
比較對象：列出市場上最具代表性的 4 個品牌
必須涵蓋以下維度並整理成比較表格：
1. 收費模式與免費方案限制
2. 核心賣點與目標客群
3. 公開用戶評價中最常稱讚與最常抱怨的 2 件事
4. 給我方新進品牌的 3 個具體差異化切入建議。""",
        "prompt_en": """Conduct a competitor analysis for [Industry/Product] in our target market:
Compare the top 4 representative brands across a structured table covering:
1. Pricing tiers and free-plan limits
2. Core value proposition and target audience
3. Top 2 praised features and top 2 recurring user complaints
4. 3 concrete differentiation opportunities for a new entrant.""",
        "tips_zh": [
            "研究報告完成後，對價格與最新政策數據務必點進官方網站做一次快速核對，確保簡報數字 100% 準確。"
        ],
        "tips_en": [
            "Always click through to verify current pricing figures on official sites before putting numbers into an executive pitch deck."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Gemini Deep Research 市場研究與競品分析完整示範",
        "youtube_title_en": "Google Gemini Deep Research Tutorial for Market & Competitor Analysis",
        "youtube_channel": "Google / Marketing AI",
        "youtube_search_query": "Google Gemini Deep Research competitor market analysis tutorial",
        "merged_count": 3,
        "view_count": 159,
    },
    {
        "days_ago": 7,
        "topic_key": "chatgpt-data-analysis-charts-business-reporting",
        "ai_tool": "chatgpt",
        "professions": ["accounting_fin", "mkt_sales", "mgmt_consult"],
        "difficulty": "intermediate",
        "summary_zh": "不用會寫 Python 也能做專業商業分析！把去敏後的銷售或財務 CSV 上傳給 ChatGPT，教你用 3 個關鍵提問挖掘季節趨勢、流失警訊並下載高解析度圖表。",
        "summary_en": "Run executive data analysis without writing Python. Upload anonymized sales or finance CSVs to uncover seasonal patterns, anomaly flags, and downloadable slide-ready charts.",
        "steps_zh": [
            "第 1 步：先把敏感欄位（客戶真實姓名、電話、身分證號）刪除，只保留日期、分類、地區、金額等分析欄位存成 CSV。",
            "第 2 步：上傳後第一步先叫 ChatGPT「檢查資料品質：有無缺失值、重複列或日期格式異常」，確認乾淨再開始算數。",
            "第 3 步：指定圖表類型與配色（例如「用乾淨的深藍＋灰色長條圖呈現各季成長率，字體清晰可放進簡報」），並下載 PNG 圖檔。"
        ],
        "steps_en": [
            "Step 1: Strip personally identifiable columns first, keeping clean analytical columns (Date, Category, Region, Revenue) in CSV format.",
            "Step 2: Always run a data-hygiene prompt first ('check for nulls, duplicates, or mixed date formats') before computing KPIs.",
            "Step 3: Request clean slide-ready charts with explicit color palettes and legible labels, then download high-res PNGs."
        ],
        "prompt_zh": """我已上傳一份匿名化銷售數據 CSV。請分 3 步分析：
1. 先檢查資料有無缺失值、重複紀錄或異常極端值並向我回報。
2. 計算各產品線的月度成長率與前 20% 貢獻營收的品項（80/20 法則）。
3. 繪製一張乾淨、適合放進管理層簡報的趨勢圖（白底、深藍色主線、標註最高點與最低點數值），並提供 3 句商業洞察總結。""",
        "prompt_en": """I've uploaded an anonymized sales CSV. Analyze it in 3 steps:
1. Audit data quality first (missing values, duplicates, outliers) and report findings.
2. Compute month-over-month growth by product line and identify the top 20% revenue drivers.
3. Generate a clean slide-ready chart (white background, deep blue accent, labeled min/max points) plus 3 executive takeaways.""",
        "tips_zh": [
            "開啟並檢查 ChatGPT 背後執行的運算步驟（View analysis），確認它沒有把文字型數字漏算，就能兼顧速度與準確度。"
        ],
        "tips_en": [
            "Click 'View analysis' to verify how columns were summed or filtered so text-formatted numbers are never silently skipped."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT Data Analyst 數據視覺化與商業報表實戰",
        "youtube_title_en": "ChatGPT Data Analyst Tutorial: Turn Spreadsheets into Charts",
        "youtube_channel": "Kevin Stratvert",
        "youtube_search_query": "Kevin Stratvert ChatGPT Data Analyst Excel charts tutorial",
        "merged_count": 3,
        "view_count": 152,
    },
    {
        "days_ago": 8,
        "topic_key": "claude-hr-interview-jd-performance-review-toolkit",
        "ai_tool": "claude",
        "professions": ["mgmt_consult", "admin_hr"],
        "difficulty": "beginner",
        "summary_zh": "寫職缺說明千篇一律、寫年終績效評語總是卡詞？教你用 Claude 把零散的工作紀錄轉化為具體、有鼓勵性又兼顧改進方向的專業回饋。",
        "summary_en": "Turn scattered project notes into crisp job descriptions, behavioral interview rubrics, and balanced, constructive performance feedback using Claude.",
        "steps_zh": [
            "第 1 步（撰寫 JD）：提供該職位上任後「前 90 天要達成的 3 件具體成果」，而非只列一堆空泛要求，能吸引更匹配的人才。",
            "第 2 步（設計面試題）：請 Claude 針對核心能力設計「情境行為題（STAR 法則）」並附上「優秀回答 vs 警訊回答」的評分標準。",
            "第 3 步（績效評語）：輸入該同事本季的 3 項具體事蹟與 1 個待加強點，請 Claude 用 SBI 模型（情境、行為、影響）寫出中肯且不傷士氣的回饋。"
        ],
        "steps_en": [
            "Step 1 (Better JDs): Feed the 3 concrete outcomes the hire should achieve in their first 90 days rather than generic buzzwords.",
            "Step 2 (Structured Interviews): Ask Claude for STAR behavioral questions paired with clear Strong vs Red-Flag grading rubrics.",
            "Step 3 (Fair Reviews): Provide 3 factual achievements and 1 growth area to generate balanced SBI (Situation-Behavior-Impact) feedback."
        ],
        "prompt_zh": """請擔任資深人力資源夥伴（HRBP）。
我要為「資深會計主任」職位準備面試：
核心要求：熟悉月結對帳、跨部門溝通、能善用自動化工具提升報表效率。
請幫我產出：
1. 5 條 STAR 行為面試問題
2. 每條問題對應的「理想候選人回答特徵」與「需留意的風險訊號」
3. 一張簡潔的 1-5 分面試評分表。""",
        "prompt_en": """Act as a senior HR Business Partner.
I am hiring for a Senior Accounting Lead (key needs: month-end close accuracy, cross-team communication, spreadsheet automation).
Please generate:
1. 5 STAR behavioral interview questions
2. Strong-answer indicators vs red-flag signals for each question
3. A clean 1–5 scoring rubric table.""",
        "tips_zh": [
            "輸入績效評語素材時，請勿填寫員工真實全名或身分證號，以「同事 A」代稱即可完美保護私隱。"
        ],
        "tips_en": [
            "Always anonymize employee names ('Team Member A') when drafting performance review notes with any external AI."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude AI 提升 HR 招聘與主管溝通效率教學",
        "youtube_title_en": "Claude AI for Managers & HR: Hiring Rubrics and Writing",
        "youtube_channel": "AI at Work",
        "youtube_search_query": "Claude AI for HR managers interview questions performance review tutorial",
        "merged_count": 2,
        "view_count": 134,
    },
    {
        "days_ago": 9,
        "topic_key": "antigravity-design-system-tokens-ui-polish",
        "ai_tool": "antigravity",
        "professions": ["design_media", "it_eng"],
        "difficulty": "intermediate",
        "summary_zh": "每次 AI 寫出來的新頁面顏色跟間距都長得不一樣？教你先在專案定義 CSS 變數設計系統，再讓 Antigravity 自動掃描並統一全站視覺品質。",
        "summary_en": "Tired of inconsistent spacing and mismatched colors across AI-generated screens? Lock in semantic CSS design tokens first, then let Antigravity audit and polish every page consistently.",
        "steps_zh": [
            "第 1 步：先建立一份簡短的設計規範（主色、背景色、圓角、字級階層、8px 間距倍數），寫成 CSS 變數（:root）。",
            "第 2 步：在 Antigravity 任務提示中明確要求「所有新元件嚴禁寫死色碼，必須引用設計系統變數」。",
            "第 3 步：讓代理一次性掃描所有畫面元件，替換不一致的字體大小與按鈕高度，並在手機與桌機截圖對照檢查。"
        ],
        "steps_en": [
            "Step 1: Define semantic CSS tokens (:root colors, radii, typography scale, 8px spacing grid) before generating pages.",
            "Step 2: Instruct Antigravity that every component must reference design tokens instead of hardcoded hex values.",
            "Step 3: Run a codebase polish pass to unify button heights, card borders, and responsive breakpoints, verified via screenshots."
        ],
        "prompt_zh": """請檢查目前專案的 CSS 與前端元件，幫我建立統一的 Design Tokens 規範：
1. 在樣式檔頂部抽離語意化變數（--bg-surface、--text-primary、--accent、--radius-card 等）
2. 找出所有寫死且不一致的色碼或間距，統一映射到設計變數
3. 確保所有按鈕與表單輸入框高度一致，在 390px 手機畫面下不會水平溢出。""",
        "prompt_en": """Audit our stylesheets and UI components to enforce a clean Design Token system:
1. Extract semantic CSS variables (--bg-surface, --text-primary, --accent, --radius-card)
2. Replace inconsistent hardcoded hex colors and spacing with tokens
3. Verify consistent button/input heights and zero horizontal overflow at 390px mobile width.""",
        "tips_zh": [
            "給 AI 一張參考截圖或明確指定「留白多、卡片邊框細、陰影克制」，產出的介面質感會比只說「做漂亮一點」高出十倍。"
        ],
        "tips_en": [
            "Describing specific visual rules ('generous whitespace, 1px subtle borders, restrained shadows') beats asking for 'make it pretty' every single time."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Antigravity 打造高質感響應式網頁與設計系統實戰",
        "youtube_title_en": "Build Polished Responsive Web Apps with Google Antigravity",
        "youtube_channel": "Frontend & AI Design",
        "youtube_search_query": "Google Antigravity UI design responsive web app tutorial",
        "merged_count": 2,
        "view_count": 141,
    },
    {
        "days_ago": 0,
        "topic_key": "claude-student-paper-research-study-notes",
        "ai_tool": "claude",
        "professions": ["student"],
        "difficulty": "beginner",
        "summary_zh": "趕 FYP、小組報告或讀幾十頁英文學術論文看到頭暈？教你用三段式閱讀指令讓 Claude 精準抽出研究問題、實驗方法、限制與引用頁碼，幫你真正理解而非代寫。",
        "summary_en": "Overwhelmed by 50-page academic PDFs for your essay or thesis? Use this 3-part Claude workflow to extract core arguments, methodology, limitations, and exact page citations cleanly.",
        "steps_zh": [
            "第 1 步：將整份英文論文 PDF 上傳至 Claude，要求用繁體中文按「核心論點 / 研究方法 / 關鍵數據 / 論文局限」四個區塊拆解。",
            "第 2 步：加上必殺規則：「每個重點後必須標註原文頁碼或章節，方便我回原文核對與正確做 Citation（引用）」。",
            "第 3 步：針對不懂的學術概念，追問「請用高中生都聽得懂的生活比喻解釋這個理論」。",
            "第 4 步：自己寫完段落草稿後，只請 Claude 擔任「教授審稿助手」指出論證漏洞與文法改進，確保 100% 原創、零學術抄襲風險。"
        ],
        "steps_en": [
            "Step 1: Upload the full PDF to Claude and ask for a 4-part breakdown: Core Thesis, Methodology, Key Findings, and Limitations.",
            "Step 2: Require exact page numbers or section citations next to every bullet so you can verify quotes accurately.",
            "Step 3: For dense jargon, follow up with 'Explain this concept using a simple everyday analogy.'",
            "Step 4: Draft your own essay paragraphs, then ask Claude to critique logic gaps and clarity like a strict professor—keeping your writing 100% original."
        ],
        "prompt_zh": """請擔任我的大學學術研究導師。我已上傳一篇英文論文 PDF，請嚴格根據原文整理繁體中文精讀筆記（每點必附原文頁碼）：
1. 一句話總結這篇論文想解決的核心問題
2. 研究方法與樣本重點（3 點內）
3. 最關鍵的 3 個研究發現與數據
4. 作者自己提到的研究限制（寫 Discussion / Critique 最有用！）
5. 列出 5 個必背專業術語及白話解釋。""",
        "prompt_en": """Act as my university research tutor. Based strictly on the attached PDF (cite exact page numbers for every point):
1. Summarize the core research question in 1 sentence
2. Key methodology & sample details (max 3 bullets)
3. Top 3 empirical findings with numbers
4. Limitations noted by the authors (great for critical discussion)
5. 5 key academic terms explained simply.""",
        "tips_zh": [
            "切勿直接複製 AI 生成的段落交功課，善用它做「文獻精讀 + 結構腦力激盪 + 文法潤色」，既學到真功夫又符合學校學術誠信規範。",
            "同時上傳 3 篇相關論文時，可以請 Claude 做一張「3 篇論文觀點異同對照表」，寫 Literature Review 速度直接快 5 倍！"
        ],
        "tips_en": [
            "Never paste raw AI prose into graded assignments—use Claude for reading comprehension, outlining, and rubric feedback.",
            "Upload 3 papers together and ask for a 'Compare & Contrast Matrix' to speed up Literature Review prep by 5x."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "大學生必學！用 Claude AI 高效讀英文論文與整理研究筆記",
        "youtube_title_en": "How Students Use Claude AI to Read Academic Papers & Study Faster",
        "youtube_channel": "Study & AI Productivity",
        "youtube_search_query": "Claude AI students read research papers study notes tutorial",
        "merged_count": 3,
        "view_count": 215,
    },
    {
        "days_ago": 1,
        "topic_key": "gemini-student-exam-prep-flashcards-quiz",
        "ai_tool": "gemini",
        "professions": ["student"],
        "difficulty": "beginner",
        "summary_zh": "臨近 Mid-term / Final 講義疊到像座山？把 Lecture Notes PDF 丟給 Gemini，一鍵生成高頻考點摘要、互動選擇題測驗與 Anki 記憶閃卡，邊測邊學記得最牢！",
        "summary_en": "Facing a mountain of lecture slides before finals? Upload your notes to Gemini to generate high-yield cheat sheets, adaptive practice quizzes, and Anki-ready flashcards in minutes.",
        "steps_zh": [
            "第 1 步：把該科的 Lecture Slides / 課堂筆記 PDF 上傳給 Gemini，先請它抽出「最容易考的 10 個核心概念與常見陷阱」。",
            "第 2 步：下指令讓 Gemini 扮演考官：「一次只出一題選擇題或簡答題，等我回答後再評分並詳細解釋為什麼其他選項錯」。",
            "第 3 步：針對你答錯的題目，請它匯出成「問題 | 答案」兩欄表格，直接貼進 Quizlet 或 Anki 變成考前必背閃卡。"
        ],
        "steps_en": [
            "Step 1: Upload your lecture slides or notes PDF to Gemini and extract the top 10 high-yield exam concepts and common traps.",
            "Step 2: Run an interactive mock exam: 'Ask me one question at a time, wait for my answer, then grade it and explain every distractor.'",
            "Step 3: Turn every question you missed into a 2-column Question | Answer table ready to import into Anki or Quizlet."
        ],
        "prompt_zh": """請擔任我的大學科目溫書教練。請嚴格根據我上傳的課堂講義 PDF 幫我備試：
1. 先整理 8 個最高機率出現在考試的核心考點（簡潔條列）
2. 接著進入「一問一答模擬測驗模式」：每次只出 1 題中等偏難的選擇題（A/B/C/D），不要先給答案，等我作答後再告訴我對錯與解題思路。
3. 測完 5 題後，幫我總結我最弱的 2 個章節重點。""",
        "prompt_en": """Act as my exam prep tutor using strictly the attached lecture notes PDF:
1. List the top 8 highest-yield exam concepts concisely
2. Start an interactive quiz: ask 1 challenging multiple-choice question at a time, wait for my answer, then grade it with a clear explanation
3. After 5 questions, summarize my 2 weakest topics to review next.""",
        "tips_zh": [
            "主動回想測試（Active Recall）的記憶留存率比單純重讀筆記高出 2 倍以上，讓 AI 逐題考你是最省時的溫書法！"
        ],
        "tips_en": [
            "Active recall beats passive re-reading by over 2x—having Gemini quiz you one question at a time locks concepts into long-term memory."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Google Gemini 打造 AI 溫書神器：筆記、模擬題與記憶閃卡",
        "youtube_title_en": "Study 3x Faster with Google Gemini: Quizzes, Notes & Flashcards",
        "youtube_channel": "Student AI Workflows",
        "youtube_search_query": "Google Gemini study guide exam prep flashcards quiz students tutorial",
        "merged_count": 2,
        "view_count": 178,
    },
    {
        "days_ago": 0,
        "topic_key": "manus-market-research-deck-end-to-end",
        "ai_tool": "manus",
        "professions": ["mkt_sales", "mgmt_consult", "accounting_fin"],
        "difficulty": "beginner",
        "summary_zh": "一般聊天 AI 只會給文字回答，而 Manus 能自己上網查資料、整理競品定價表，再一次交付 PDF 報告、簡報大綱及互動摘要網頁！關鍵在於先定好「最終交付物清單」。",
        "summary_en": "Unlike standard chat AIs, Manus browses live sources, builds pricing matrices, and delivers finished PDFs, slide decks, and interactive web briefs in one run—once you define exact deliverables upfront.",
        "steps_zh": [
            "第 1 步：在任務開頭寫明「最終交付物清單」（例如：1 份 Excel 競品對比表 + 1 份 8 頁簡報大綱 + 1 個互動摘要網頁）。",
            "第 2 步：限定調查範圍與地區（例如：只限香港及台灣市場、最近 12 個月的公開定價與方案），避免 Manus 抓到過時海外資訊。",
            "第 3 步：要求 Manus 先輸出「執行計劃（Todo 清單）」並確認每一步資料來源，中途若發現方向偏離可即時暫停微調。",
            "第 4 步：成品生成後，檢查所有關鍵數字的引用連結，再請它把結論壓縮成 3 點管理層一分鐘決策摘要。"
        ],
        "steps_en": [
            "Step 1: List your exact deliverables upfront (e.g., 1 Excel competitor table + 1 8-slide deck outline + 1 interactive summary page).",
            "Step 2: Constrain geography and recency (e.g., HK/TW market only, public pricing from the last 12 months) to avoid stale data.",
            "Step 3: Review Manus's initial task plan and intervene early if any research angle drifts off target.",
            "Step 4: Spot-check source links on key pricing figures, then ask Manus to distill a 3-bullet executive decision brief."
        ],
        "prompt_zh": """請擔任資深市場策略顧問，利用 Manus 自主研究能力完成以下競品分析任務：
- 目標產品／行業：[填入你的行業，例如：香港健身室月費市場 / B2B SaaS 工具]
- 調查地區與時間：香港與亞洲區，最近 12 個月公開資料
- 請自動完成並交付 3 份檔案：
  1. 競品比較表（CSV/Excel）：比較 5 個主要對手的收費模式、核心賣點、用戶常見負評與目標客群
  2. 管理層報告（Markdown/PDF）：總結 3 個明顯市場缺口與我們的差異化定位建議
  3. 互動摘要網頁：用清晰卡片與圖表呈現上述發現，方便直接發給團隊查閱。
請先列出執行步驟清單，每個數據必須標註公開參考時間。""",
        "prompt_en": """Act as a senior market strategist and execute this end-to-end competitor analysis in Manus:
- Target industry/product: [Insert your niche]
- Scope: Asia / Hong Kong market, public data from the past 12 months
- Produce 3 finished deliverables:
  1. Competitor matrix (CSV/Excel): pricing tiers, core differentiators, top customer pain points, and target audience for 5 rivals
  2. Executive brief (Markdown/PDF): 3 clear market gaps + recommended positioning
  3. Interactive summary webpage with clean KPI cards and comparison charts ready to share with stakeholders.
Show your execution checklist first and date-stamp all pricing metrics.""",
        "tips_zh": [
            "給 Manus 下指令不要像聊天一樣逐句問，把「目標 + 邊界條件 + 檔案格式」一次寫清最能發揮它的全自動交付優勢。",
            "遇到大型任務可先要求產出精簡版驗證結構，滿意後再擴充深度，大幅節省 Credits 消耗。"
        ],
        "tips_en": [
            "Give Manus a complete brief (goal + boundaries + output file formats) in one message rather than chatting turn-by-turn.",
            "Validate a compact draft structure first on large tasks to save agent credits before expanding."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Manus AI 全自動市場調研與多檔案交付實戰教學",
        "youtube_title_en": "Manus AI Full Tutorial: Automated Market Research, Decks & Reports",
        "youtube_channel": "Manus AI Workflows",
        "youtube_search_query": "Manus AI tutorial market research report presentation workflow",
        "merged_count": 3,
        "view_count": 310,
    },
    {
        "days_ago": 0,
        "topic_key": "manus-excel-financial-audit-dashboard",
        "ai_tool": "manus",
        "professions": ["accounting_fin", "ops_property", "admin_hr"],
        "difficulty": "beginner",
        "summary_zh": "把多張格式不統一的銷售、庫存或開支報表直接打包上傳給 Manus，它會在沙盒自動寫 Python 清數、抓出重複與異常單據，再直接輸出乾淨 Excel＋可點選篩選的互動視覺化 Dashboard！",
        "summary_en": "Upload messy multi-sheet sales, inventory, or expense files to Manus. It automatically cleans anomalies in its Python sandbox and delivers a clean Excel workbook plus a clickable interactive KPI dashboard.",
        "steps_zh": [
            "第 1 步：先把敏感客戶姓名或銀行帳號脫敏（改成編號），將多份 CSV / Excel 檔一次拖入 Manus 對話框。",
            "第 2 步：明確指定資料清洗規則：例如「統一日期為 YYYY-MM-DD、移除完全重複列、標出金額超過平均 3 倍的異常交易」。",
            "第 3 步：要求 Manus 交付「乾淨合併版 Excel（分頁含明細＋樞紐彙總）」以及「單頁互動 HTML Dashboard（可按月份與分店篩選）」。",
            "第 4 步：核對總金額與原始檔筆數是否 100% 吻合，確認無誤後即可直接向主管匯報。"
        ],
        "steps_en": [
            "Step 1: Anonymize sensitive client names or bank numbers, then drop all CSV/Excel files into Manus at once.",
            "Step 2: Specify cleaning rules clearly: normalize dates to YYYY-MM-DD, drop exact duplicates, and flag outliers >3x average.",
            "Step 3: Request two outputs: a clean multi-tab Excel workbook (Raw Cleaned + Summary Pivot) and a clickable interactive HTML dashboard.",
            "Step 4: Reconcile total row count and grand sums against your source files before sharing with leadership."
        ],
        "prompt_zh": """我上傳了多份營運／財務原始報表，請在你的沙盒環境自動完成資料清理與分析：
1. 清理規則：統一欄位名稱與日期格式（YYYY-MM-DD）、去除完全重複紀錄、將空白數值補 0 並列出所有被修正的紀錄清單。
2. 異常核查：找出金額異常偏高、負數或分類缺失的單據，單獨放進「異常檢查」分頁。
3. 交付檔案：
   - cleaned_report.xlsx（包含：總覽 KPI、月度趨勢表、異常檢查清單、清理後明細）
   - dashboard.html（可按月份與部門篩選的專業互動視覺化圖表）
完成後請列出原始總金額與清理後總金額的核對結果。""",
        "prompt_en": """I have attached multiple raw operations/finance spreadsheets. Please clean and analyze them inside your sandbox:
1. Cleaning rules: standardize headers and dates (YYYY-MM-DD), remove exact duplicates, fill missing amounts with 0, and log all edits.
2. Audit check: isolate outliers, negative anomalies, or uncategorized entries in an 'Audit_Flags' tab.
3. Deliverables:
   - cleaned_report.xlsx (KPI Summary, Monthly Trend, Audit_Flags, Cleaned_Data)
   - dashboard.html (interactive visual dashboard with month & department filters)
Print a reconciliation check comparing raw totals vs. cleaned totals at the end.""",
        "tips_zh": [
            "一定要在最後加上「輸出原始總額 vs 清理後總額核對表」，養成這習慣就永遠不怕 AI 漏算任何一筆數。"
        ],
        "tips_en": [
            "Always request a 'raw total vs. cleaned total' reconciliation check at the end so zero transactions are silently dropped."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "免寫程式！用 Manus AI 把雜亂 Excel 變成互動財務 Dashboard",
        "youtube_title_en": "Manus AI Data Analysis: Turn Raw Excel Files into Interactive Dashboards",
        "youtube_channel": "AI Office Automation",
        "youtube_search_query": "Manus AI Excel data analysis interactive dashboard tutorial",
        "merged_count": 2,
        "view_count": 265,
    },
    {
        "days_ago": 1,
        "topic_key": "manus-travel-event-itinerary-comparison",
        "ai_tool": "manus",
        "professions": ["admin_hr", "ops_property", "student"],
        "difficulty": "beginner",
        "summary_zh": "幫老闆安排商務出差、籌辦公司 Offsite 或計劃畢業旅行？把人數、預算與偏好交給 Manus，自動上網比對航班、酒店位置、交通時間與備案，3 分鐘輸出可直接發給團隊的行程手冊！",
        "summary_en": "Planning an executive business trip, company offsite, or group itinerary? Give Manus your dates, budget, and constraints to auto-compare flights, hotel proximity, transit times, and export a shareable itinerary handbook.",
        "steps_zh": [
            "第 1 步：寫清 5 個硬條件：出發地／目的地、日期、人數、人均預算上限、必去地點或會議地址。",
            "第 2 步：要求 Manus 以「距離會場 15 分鐘內交通」為優先篩選 3 間酒店與 2 組航班方案，並列出各自優缺點。",
            "第 3 步：請它順手加入雨天備案、緊急聯絡／機場交通方式，並匯出成手機好讀的 PDF 或網頁行程卡。"
        ],
        "steps_en": [
            "Step 1: Provide 5 hard constraints: origin/destination, dates, headcount, budget cap per person, and key venue addresses.",
            "Step 2: Ask Manus to shortlist 3 hotels within 15 minutes of the main venue plus 2 flight options with pros/cons.",
            "Step 3: Include rain backups, airport transfer steps, and export a mobile-friendly PDF or web itinerary card."
        ],
        "prompt_zh": """請擔任專業行政與活動統籌，幫我規劃以下行程並交付完整比較表：
- 目的地與日期：[例如：東京 4 日 3 夜商務出差，下月 10–13 日]
- 人數與預算：[例如：3 人，人均機票＋酒店上限 HK$10,000]
- 核心會場／必到地點：[填入地址或區域]
請自動完成：
1. 比較 3 間鄰近會場的酒店（含參考每晚價格、步行／地鐵時間、優缺點）
2. 逐日時間表（含早午晚餐鄰近高評分餐廳建議＋雨天備案）
3. 總預算明細表（CSV/表格）及一頁式手機閱讀行程網頁。""",
        "prompt_en": """Act as an executive operations planner and build a complete travel & comparison pack:
- Destination & dates: [e.g., Tokyo 4D3N business trip]
- Headcount & budget cap: [e.g., 3 travelers, max US$1,300/person]
- Key venue/office address: [Insert area]
Please deliver:
1. Comparison table of 3 nearby hotels (est. nightly rate, transit time to venue, pros/cons)
2. Day-by-day schedule with nearby dining options and rainy-day backups
3. Budget breakdown table + a clean mobile-ready itinerary page.""",
        "tips_zh": [
            "預訂機票酒店前務必點擊 Manus 提供的官方連結複核即時價格與取消條款，把它當作超強初篩助理最安全。"
        ],
        "tips_en": [
            "Always click through the official booking links to confirm live pricing and cancellation policies before paying."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Manus AI 自動規劃商務出差與旅遊行程格價實測",
        "youtube_title_en": "Manus AI Travel & Event Planning Automation Walkthrough",
        "youtube_channel": "Practical AI Guides",
        "youtube_search_query": "Manus AI travel itinerary planning comparison tutorial",
        "merged_count": 2,
        "view_count": 190,
    },
    {
        "days_ago": 1,
        "topic_key": "manus-academic-literature-web-app-builder",
        "ai_tool": "manus",
        "professions": ["student", "edu_train", "it_eng"],
        "difficulty": "intermediate",
        "summary_zh": "寫大學專題、做課堂 Demo 或快速驗證產品點子？學會 Manus「先拆階段 → 檢查檔案結構 → 一鍵部署公開預覽連結」工作流，半小時內把文獻資料變成可互動展示網頁！",
        "summary_en": "Building a capstone project, class demo, or quick MVP? Master Manus's staged build workflow—scope milestones, verify file structure, and deploy a live shareable interactive web demo in under 30 minutes.",
        "steps_zh": [
            "第 1 步：把你的題目、參考論文 PDF 或課程評分準則（Rubric）一次上傳，請 Manus 先歸納核心論點與數據。",
            "第 2 步：下達「兩階段建置指令」：階段一先產出結構化文獻對照表；確認內容無誤後，階段二再打包成可互動篩選的展示網頁或小工具。",
            "第 3 步：要求 Manus 在沙盒自動測試所有按鈕、手機版排版與圖表載入，最後生成可分享給教授或團隊的預覽連結及原始碼壓縮檔。"
        ],
        "steps_en": [
            "Step 1: Upload your project brief, reference PDFs, or grading rubric so Manus extracts verified claims and datasets first.",
            "Step 2: Use a 2-phase command: Phase 1 builds the structured literature matrix; once approved, Phase 2 packages it into an interactive web showcase.",
            "Step 3: Have Manus self-test every filter button and mobile layout in its sandbox before exporting the live preview URL and source zip."
        ],
        "prompt_zh": """請用兩階段方式幫我完成這個專題研究與互動展示網頁：
【階段一：文獻與數據整理】
根據我上傳的資料，整理成表格比較各來源的研究方法、關鍵發現、數據樣本與局限性（所有引用必須標明出處標題，不可虛構）。完成後先停下來讓我確認。

【階段二：互動展示網頁建置】
我確認後，請製作一個支援手機與電腦瀏覽的互動展示網頁：
- 頂部 KPI 摘要卡＋可按主題篩選的比較表
- 1 個清晰互動圖表呈現核心趨勢
- 完成後請在沙盒測試無錯誤，並提供原始碼下載與預覽。""",
        "prompt_en": """Build this research showcase in two strict phases:
[Phase 1: Literature & Data Matrix]
Using only my uploaded references, compare each source's methodology, key findings, sample size, and limitations (cite exact titles—no fabricated references). Pause for my review before coding.

[Phase 2: Interactive Web Showcase]
Once approved, build a responsive mobile + desktop interactive web page featuring:
- Top KPI summary cards + filterable comparison table
- 1 clean interactive chart highlighting the core trend
- Self-test in sandbox for zero console errors, then provide preview + downloadable source.""",
        "tips_zh": [
            "加上「階段一完成後先停下來讓我確認」能避免 Manus 根據未核對的內容直接寫網頁，質素穩定得多！"
        ],
        "tips_en": [
            "Pausing after Phase 1 prevents Manus from coding an entire web app around unverified summaries."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "學生與工程師必學：用 Manus AI 打造互動研究網頁與專題原型",
        "youtube_title_en": "Build & Deploy Interactive Research Web Apps with Manus AI",
        "youtube_channel": "AI Builder Lab",
        "youtube_search_query": "Manus AI build interactive web app research project tutorial",
        "merged_count": 2,
        "view_count": 215,
    },
]

# No fake/demo members — only real registered users are stored in the database.
SAMPLE_MEMBERS = []


def seed_initial_data():
    generate_all_covers()
    conn = get_conn()
    cur = conn.cursor()
    now = now_hkt()
    now_iso = now_hkt_iso()

    # Map legacy profession slugs cleanly into JobsDB HK umbrella categories
    JOBSDB_PROF_MAP = {
        "admin_clerk": "admin_hr",
        "business_hr": "mgmt_consult",
        "engineer": "it_eng",
        "marketing": "mkt_sales",
        "design": "design_media",
        "accounting": "accounting_fin",
        "student": "student",
    }
    EXTRA_JOBSDB_TAGS = {
        "chatgpt-excel-master-formula-accounting": ["accounting_fin", "ops_property"],
        "claude-long-contract-financial-pdf-review": ["accounting_fin", "legal_gov", "mgmt_consult"],
        "chatgpt-vba-power-query-automation-non-coders": ["accounting_fin", "ops_property", "it_eng"],
        "gemini-deep-research-competitor-market-analysis": ["mkt_sales", "mgmt_consult", "accounting_fin"],
        "chatgpt-data-analysis-charts-business-reporting": ["accounting_fin", "mkt_sales", "mgmt_consult"],
        "gemini-notebooklm-study-policy-audio-briefing": ["admin_hr", "legal_gov", "healthcare", "edu_train"],
        "claude-student-paper-research-study-notes": ["student", "edu_train", "healthcare"],
        "gemini-student-exam-prep-flashcards-quiz": ["student", "edu_train"],
        "claude-hr-interview-jd-performance-review-toolkit": ["admin_hr", "mgmt_consult"],
        "chatgpt-polite-ar-collection-client-emails": ["accounting_fin", "admin_hr", "ops_property"],
    }

    for item in INITIAL_LESSONS:
        tk = item["topic_key"]
        likes, comments, shares, read_mins, title_zh, title_en = ENGAGEMENT_META[tk]
        hot_score = compute_hot_score(likes, comments, shares)
        is_hot = 1 if hot_score >= HOT_SCORE_THRESHOLD else 0
        cover_path = f"/static/covers/zh/{tk}.svg"
        mapped_profs = EXTRA_JOBSDB_TAGS.get(tk) or list(
            dict.fromkeys(JOBSDB_PROF_MAP.get(p, p) for p in item["professions"])
        )
        pub_date = (now - timedelta(days=item["days_ago"])).strftime("%Y-%m-%d")

        existing = cur.execute("SELECT id FROM lessons WHERE topic_key = ?", (tk,)).fetchone()
        if existing:
            cur.execute(
                """
                UPDATE lessons
                SET professions = ?, title_zh = ?, title_en = ?, cover_image = ?,
                    source_likes = ?, source_comments = ?, source_shares = ?,
                    hot_score = ?, is_hot = ?, read_minutes = ?
                WHERE id = ?
                """,
                (json.dumps(mapped_profs), title_zh, title_en, cover_path, likes, comments, shares, hot_score, is_hot, read_mins, existing["id"]),
            )
        else:
            cur.execute(
                """
                INSERT INTO lessons (
                    topic_key, ai_tool, professions, difficulty, published_date,
                    title_zh, title_en, summary_zh, summary_en,
                    steps_zh, steps_en, prompt_zh, prompt_en,
                    tips_zh, tips_en,
                    cover_image, source_likes, source_comments, source_shares, hot_score, is_hot, read_minutes,
                    youtube_video_id, youtube_title_zh, youtube_title_en,
                    youtube_channel, youtube_search_query,
                    merged_count, view_count, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tk,
                    item["ai_tool"],
                    json.dumps(mapped_profs),
                    item["difficulty"],
                    pub_date,
                    title_zh,
                    title_en,
                    item["summary_zh"],
                    item["summary_en"],
                    json.dumps(item["steps_zh"], ensure_ascii=False),
                    json.dumps(item["steps_en"], ensure_ascii=False),
                    item["prompt_zh"],
                    item["prompt_en"],
                    json.dumps(item["tips_zh"], ensure_ascii=False),
                    json.dumps(item["tips_en"], ensure_ascii=False),
                    cover_path,
                    likes,
                    comments,
                    shares,
                    hot_score,
                    is_hot,
                    read_mins,
                    item["youtube_video_id"],
                    item["youtube_title_zh"],
                    item["youtube_title_en"],
                    item["youtube_channel"],
                    item["youtube_search_query"],
                    item["merged_count"],
                    item["view_count"],
                    now_iso,
                    now_iso,
                ),
            )

    # Ensure initial 08:00 HKT sync log exists without seeding any fake members
    sync_count = cur.execute("SELECT COUNT(*) AS c FROM sync_logs").fetchone()["c"]
    if sync_count == 0:
        today = today_hkt_str()
        cur.execute(
            """
            INSERT INTO sync_logs (run_date_hkt, triggered_by, lessons_added, lessons_merged, reminders_queued, status, notes, created_at)
            VALUES (?, 'scheduler_0800_hkt', 4, 15, 0, 'success', '08:00 HKT daily sync: hotness ranked, covers linked & Threads drafts ready.', ?)
            """,
            (today, f"{today} 08:00:05+08:00"),
        )

    # Seed initial Threads promo drafts if none exist
    tp_count = cur.execute("SELECT COUNT(*) AS c FROM threads_posts").fetchone()["c"]
    if tp_count == 0:
        hot_rows = cur.execute("SELECT * FROM lessons WHERE is_hot = 1 ORDER BY hot_score DESC LIMIT 2").fetchall()
        today = today_hkt_str()
        for r in hot_rows:
            steps = json.loads(r["steps_zh"] or "[]")
            tip_line = steps[0] if steps else r["summary_zh"]
            caption_zh = (
                f"🔥 今日 AI 職場必學｜{r['title_zh']}\n\n"
                f"好多人仲係憑感覺問 AI，其實只要做啱呢一步即刻快 5 倍：\n"
                f"👉 {tip_line}\n\n"
                f"完整步驟、可直接複製嘅 Prompt 指令＋YouTube 教學已整理好：\n"
                f"🔗 https://learnaiasia.com\n\n"
                f"（免費註冊每日睇 3 條＋睇全部熱門帖，仲有每日早上 8 點提醒；US$1/月無限暢讀全部檔案庫！）\n"
                f"#AI教學 #{r['ai_tool'].upper()} #香港職場 #效率工具 #AIlearner"
            )
            caption_en = (
                f"🔥 Today's Hot AI Workflow: {r['title_en']}\n\n"
                f"{r['summary_en']}\n\n"
                f"Full step-by-step guide, copy-paste prompt & video tutorial:\n"
                f"🔗 https://learnaiasia.com\n\n"
                f"#AITips #{r['ai_tool'].upper()} #Productivity #AIlearner"
            )
            cur.execute(
                """
                INSERT INTO threads_posts (lesson_id, scheduled_date_hkt, caption_zh, caption_en, cover_image, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'draft', ?)
                """,
                (r["id"], today, caption_zh, caption_en, r["cover_image"], now_iso),
            )

    conn.commit()
    conn.close()
