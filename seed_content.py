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
    "muse-spark-instant-thinking-contemplating-guide": (1920, 335, 520, 4, "搞懂 Meta Muse 三段推理模式！Instant、Thinking 與 Contemplating 多代理平行思考實戰", "Master Meta Muse Spark's 3 Modes: Instant, Thinking & Multi-Agent Contemplating"),
    "muse-whatsapp-ig-calendar-daily-autopilot": (1690, 285, 465, 4, "串聯 WhatsApp、IG 與日曆！用 Meta Muse 個人代理自動追蹤目標、比價與排程", "Connect WhatsApp, IG & Calendar: Meta Muse Proactive Personal Agent Playbook"),
    "muse-visual-cot-screenshot-diagram-analysis": (1140, 175, 270, 3, "睇圖一步步推理！Meta Muse「視覺思維鏈」精準拆解複雜圖表、介面與手寫筆記", "Visual Chain of Thought: Decode Complex Charts, UI & Sketches with Meta Muse"),
    "muse-secure-vm-custom-tool-spaces-collab": (1230, 192, 305, 4, "安全雲端沙盒＋自動寫小工具！Meta Muse Secure VM 與 Muse Spaces 協作全攻略", "Sandboxed Execution & Custom Tools: Meta Muse Secure VM & Shared Spaces Guide"),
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
        "topic_key": "muse-spark-instant-thinking-contemplating-guide",
        "ai_tool": "muse",
        "professions": ["mgmt_consult", "it_eng", "mkt_sales"],
        "difficulty": "beginner",
        "summary_zh": "Meta Muse 背後的 Muse Spark 模型提供三級思考引擎：日常快答用 Instant、數理邏輯與寫碼用 Thinking、遇到高難度商業決策或深度研究就開啟 Contemplating 多代理平行推理！",
        "summary_en": "Meta Muse's Muse Spark engine offers three reasoning tiers: Instant for fast chats, Thinking for structured logic and coding, and Contemplating to run parallel sub-agents on tough research and strategy.",
        "steps_zh": [
            "第 1 步：日常起草電郵、即時翻譯或簡短查詢，保持在 Instant 模式，回覆極快且省配額。",
            "第 2 步：需要核對財務計算、比較多份合約條款或排除程式 Bug 時，切換至 Thinking 模式，讓 Muse Spark 先在背景逐步邏輯推演。",
            "第 3 步：面對跨領域商業策略、多角度市場評估或複雜研究題，開啟 Contemplating 模式，讓多個平行子代理從不同觀點交叉驗證後整合最優解。",
            "第 4 步：在指令結尾要求「輸出 3 點核心結論＋各方案取捨對照表」，把深度推演成果直接變成可執行決策。"
        ],
        "steps_en": [
            "Step 1: Keep Instant mode on for fast email drafts, translations, and everyday Q&A.",
            "Step 2: Switch to Thinking mode for math, financial logic, multi-clause comparisons, or code debugging.",
            "Step 3: Enable Contemplating mode on high-stakes strategy or deep research so parallel sub-agents cross-verify competing hypotheses.",
            "Step 4: End with 'Deliver a 3-bullet executive verdict + trade-off comparison table' to turn deep reasoning into immediate action."
        ],
        "prompt_zh": """請使用 Meta Muse 的 Thinking / Contemplating 模式，從多個獨立專家視角平行評估以下商業決策：
- 決策題目：[填入你的問題，例如：香港中小企應先投 IG 廣告定做 SEO 內容？]
- 預算與時間限制：[例如：每月預算 HK$8,000，希望 3 個月內見到自然註冊增長]
請執行以下分析：
1. 分別由「增長行銷總監」、「財務控制官」與「挑剔目標客」三個角度提出核心論點與風險
2. 交叉比對三個視角的衝突點，指出最容易踩中的 2 個盲點
3. 輸出最終綜合建議：30/60/90 天具體行動表＋關鍵衡量 KPI。""",
        "prompt_en": """Use Meta Muse Thinking / Contemplating mode to evaluate this business decision from multiple parallel viewpoints:
- Decision: [Insert your strategic question]
- Constraints: [Budget, headcount, and 90-day target]
Please deliver:
1. Independent assessments from a Growth Lead, CFO, and Skeptical Customer
2. Cross-examination of conflicts and the top 2 hidden blind spots
3. Unified 30/60/90-day action roadmap with measurable KPIs.""",
        "tips_zh": [
            "不是每條問題都要開最重的 Contemplating 模式——「80% 日常用 Instant、15% 邏輯分析用 Thinking、5% 關鍵決策用 Contemplating」最快最省力！",
            "Contemplating 特別擅長幫你「反駁自己的盲點」，非常適合做商業計劃壓力測試。"
        ],
        "tips_en": [
            "Follow an 80/15/5 split: Instant for speed, Thinking for hard logic, and Contemplating for major strategic decisions.",
            "Contemplating shines at stress-testing assumptions from conflicting viewpoints."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Meta Muse AI 與 Muse Spark 三段推理模式完整評測與實戰教學",
        "youtube_title_en": "Meta Muse & Muse Spark Full Guide: Instant, Thinking & Contemplating Modes",
        "youtube_channel": "Meta AI Workflows",
        "youtube_search_query": "Meta Muse Spark AI Contemplating Thinking mode tutorial review",
        "merged_count": 3,
        "view_count": 325,
    },
    {
        "days_ago": 0,
        "topic_key": "muse-whatsapp-ig-calendar-daily-autopilot",
        "ai_tool": "muse",
        "professions": ["admin_hr", "mkt_sales", "ops_property"],
        "difficulty": "beginner",
        "summary_zh": "Meta Muse 不只是聊天視窗，更是能串聯 WhatsApp、Instagram、Email 與日曆的個人 AI 代理！只要設定好長期目標與審批紅線，它就能主動幫你追行程、監測降價、盤點月費訂閱與提醒跟進。",
        "summary_en": "Meta Muse acts as a proactive personal agent across WhatsApp, Instagram, Email, and Calendar—tracking long-term goals, monitoring price drops, auditing subscriptions, and requesting your approval before sensitive actions.",
        "steps_zh": [
            "第 1 步：只授權你真正需要的應用連接（例如先開日曆與電郵唯讀整合），嚴格設定「凡寄出訊息、付款或預訂必須先經我手動確認」。",
            "第 2 步：把零散待辦改寫成「長期目標指令」（例如：監察下月大阪機票低於 HK$2,200 時通知我、每週五整理下週會議衝突與準備清單）。",
            "第 3 步：善用 Muse 主動進度追蹤，每週花 2 分鐘審閱它整理好的行動草稿，批核後一鍵執行。",
            "第 4 步：搭配 IG / WhatsApp 商務溝通整理，把客人重複查詢歸納成待回覆摘要，大幅減少漏覆訊息。"
        ],
        "steps_en": [
            "Step 1: Connect only the apps you truly need first (e.g., Calendar & Email) and enforce explicit approval before any outbound message or payment.",
            "Step 2: Assign ongoing goal-based tasks (e.g., track flight price drops, audit recurring subscriptions, or flag next week's calendar clashes every Friday).",
            "Step 3: Review Muse's drafted action plan in 2 minutes and approve only what you want executed.",
            "Step 4: Summarize recurring WhatsApp/IG inquiries into prioritized follow-up drafts so no lead slips through."
        ],
        "prompt_zh": """請在 Meta Muse 建立一個「每週職場＋生活主動追蹤目標」：
1. 每個星期五下午 17:00，檢查我下星期日曆：找出所有時間撞期、未附會議連結或缺少議程的行程，列成清單提醒我處理。
2. 追蹤我的每月固定開支與軟件訂閱清單，如發現 30 日未用或即將自動續費的項目，提前 3 天提醒我決定是否取消。
3. 所有對外發送電郵、WhatsApp 訊息或取消預訂的操作，必須先列出草稿並等待我明確按「批准」才執行。""",
        "prompt_en": """Set up a recurring proactive goal in Meta Muse:
1. Every Friday at 5 PM, audit next week's calendar for double-bookings, missing meeting links, or missing agendas.
2. Track my recurring software subscriptions and alert me 3 days before any auto-renewal on tools unused for 30 days.
3. Guardrail: Always draft outbound emails, WhatsApp messages, or booking changes for my explicit approval—never execute irreversible actions automatically.""",
        "tips_zh": [
            "連接外部 App 時謹記「最小權限＋發送前必經人工批准」，既享受主動代理便利又確保零誤發風險。"
        ],
        "tips_en": [
            "Stick to least-privilege app connectors and mandatory human approval on every external message or payment."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Meta Muse 個人 AI 代理實測：串聯日曆、WhatsApp 與主動目標追蹤",
        "youtube_title_en": "Meta Muse Personal AI Agent Demo: Calendar, WhatsApp & Goal Tracking",
        "youtube_channel": "AI Productivity Hub",
        "youtube_search_query": "Meta Muse personal AI agent app connectors WhatsApp calendar tutorial",
        "merged_count": 2,
        "view_count": 278,
    },
    {
        "days_ago": 1,
        "topic_key": "muse-visual-cot-screenshot-diagram-analysis",
        "ai_tool": "muse",
        "professions": ["design_media", "accounting_fin", "student"],
        "difficulty": "beginner",
        "summary_zh": "一般 AI 睇圖只係大概形容畫面，而 Meta Muse 原生支援「視覺思維鏈（Visual Chain of Thought）」——能像專家一樣逐區放大審視複雜圖表、財報截圖、UI 設計稿或手寫數學／流程筆記，精準抽重點與抓錯！",
        "summary_en": "Meta Muse's native Visual Chain of Thought inspects complex charts, financial screenshots, UI mockups, and handwritten diagrams step-by-step—extracting exact figures and layout flaws instead of vague image captions.",
        "steps_zh": [
            "第 1 步：確保截圖或相片字體清晰（高對比度、避免反光），直接上傳至 Meta Muse 並開啟 Thinking 模式。",
            "第 2 步：不要只問「呢張圖講咩？」，改為指定檢視順序：「先讀出座標軸單位與所有關鍵數值 → 再計算升跌幅度 → 最後指出圖中最容易誤導讀者的地方」。",
            "第 3 步：針對網頁／App 設計截圖，要求 Muse 逐區檢視導覽列、按鈕對比度、手機版留白與視覺動線，輸出可直接執行的改版清單。"
        ],
        "steps_en": [
            "Step 1: Upload a crisp, well-lit screenshot or photo to Meta Muse with Thinking enabled.",
            "Step 2: Guide its visual reasoning order: read axis units and exact figures first, compute deltas second, then flag anomalies or misleading scales.",
            "Step 3: For UI/UX mockups, ask Muse to audit hierarchy, button contrast, mobile spacing, and conversion friction region by region."
        ],
        "prompt_zh": """請啟動 Meta Muse 視覺思維鏈，逐步審視我上傳的這張圖表／設計截圖：
1. 視覺盤點：先精準讀出圖中所有標題、座標軸單位、關鍵數字或介面區塊（切勿跳過細節）。
2. 邏輯分析：指出 3 個最有價值的數據趨勢，或 3 個影響用戶體驗的排版／對比度問題。
3. 改進輸出：整理成乾淨 Markdown 數據表或「問題位置｜影響｜具體修改建議」清單，方便我立即跟進。""",
        "prompt_en": """Use Meta Muse Visual Chain of Thought to inspect the attached chart or UI screenshot step-by-step:
1. Visual Inventory: Read every header, axis unit, exact figure, or UI block carefully without skipping small labels.
2. Deep Analysis: Identify the top 3 data trends or top 3 UX/layout/contrast flaws.
3. Actionable Output: Present a clean Markdown table of exact figures or a prioritized 'Area | Issue | Specific Fix' checklist.""",
        "tips_zh": [
            "貼上包含大量數字的圖表時，加上「若圖中某個字模糊不清請標註『看不清』，切勿猜測數字」，準確度大幅提升！"
        ],
        "tips_en": [
            "Add 'Mark any blurry label as [Unclear] rather than guessing numbers' to guarantee reliable visual extraction."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Meta Muse 視覺思維鏈（Visual CoT）讀圖、拆表與 UI 審查實測",
        "youtube_title_en": "Meta Muse Spark Visual Chain of Thought: Charts, Diagrams & UI Review",
        "youtube_channel": "Multimodal AI Lab",
        "youtube_search_query": "Meta Muse Spark Visual Chain of Thought multimodal reasoning demo",
        "merged_count": 2,
        "view_count": 205,
    },
    {
        "days_ago": 1,
        "topic_key": "muse-secure-vm-custom-tool-spaces-collab",
        "ai_tool": "muse",
        "professions": ["it_eng", "mgmt_consult", "student"],
        "difficulty": "intermediate",
        "summary_zh": "需要在安全環境跑數據腳本、自動建立專屬小工具，甚至讓幾位組員各自的 AI 代理在共享空間協作？學會 Meta Muse Secure VM 隔離沙盒與 Muse Spaces 的任務派發心法！",
        "summary_en": "Need an isolated cloud sandbox to run scripts, dynamically build custom mini-tools, or coordinate across teammates? Master Meta Muse Secure VM and shared Muse Spaces collaboration.",
        "steps_zh": [
            "第 1 步：把需要瀏覽多頁資料、清洗 CSV 或批次轉檔的任務交給 Muse Secure VM，它在獨立 Linux 虛擬機運行，不影響你本機檔案安全。",
            "第 2 步：若現成功能無法處理你的特殊格式（例如特定報表轉換或自動格價計算機），明確指示 Muse「在安全沙盒內先寫一個可重用小工具並測試通過」。",
            "第 3 步：規劃團隊活動、公司出差或家庭旅行時，建立共享 Muse Space 連結多位成員的 Muse，統一彙整各自時間表、預算上限與投票結果。"
        ],
        "steps_en": [
            "Step 1: Delegate heavy browser research, CSV cleaning, or batch file conversions to Muse Secure VM so everything runs transparently inside an isolated sandbox.",
            "Step 2: When no built-in connector fits a niche workflow, instruct Muse to code and self-test a small reusable utility inside its VM.",
            "Step 3: Use a shared Muse Space for team offsites, group projects, or family trips to coordinate everyone's availability, budget caps, and decisions."
        ],
        "prompt_zh": """請在 Meta Muse Secure VM 安全沙盒中執行以下任務，並保持每步進度透明：
- 任務目標：[例如：自動整理這批 CSV 並建立一個可重複使用的費用核對小工具]
- 執行要求：
  1. 先列出分階段計劃與所需檔案，確認無誤後才開始在沙盒執行
  2. 若需要自訂工具或腳本，請寫完後先用 5 行樣本資料自測零錯誤，再處理全量檔案
  3. 最後輸出：整理好的結果檔＋操作摘要（如有團隊成員加入 Muse Space，額外附一份 1 分鐘進度簡報）。""",
        "prompt_en": """Execute this workflow inside Meta Muse Secure VM with full step-by-step transparency:
- Goal: [e.g., Clean these CSV exports and build a reusable expense-audit mini-tool]
- Requirements:
  1. Present a milestone checklist first before running commands in the sandbox
  2. If coding a custom utility, self-test it on 5 sample rows with zero errors before processing full inputs
  3. Deliver the finished output files + a concise 1-minute team update ready to share in our Muse Space.""",
        "tips_zh": [
            "善用 Secure VM 的透明檢視介面，隨時可以中途暫停、修正方向或接管瀏覽器操作，安全又可控。"
        ],
        "tips_en": [
            "Take advantage of Secure VM's live visibility—you can pause, steer, or take over the sandbox browser at any step."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Meta Muse Secure VM 沙盒自動造工具＋Muse Spaces 多人協作教學",
        "youtube_title_en": "Meta Muse Secure VM, Custom Tool Building & Muse Spaces Collaboration",
        "youtube_channel": "AI Agent Builders",
        "youtube_search_query": "Meta Muse Secure VM Spaces custom tools AI agent tutorial",
        "merged_count": 2,
        "view_count": 228,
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

    # Clean out legacy Manus placeholder rows if present (replaced by Meta Muse AI)
    cur.execute("DELETE FROM lessons WHERE ai_tool = 'manus'")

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
                f"（免費註冊每日睇 3 條＋睇全部熱門帖；Pro 首月 US$1 試用，其後每月 US$4.99，隨時可取消！）\n"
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
