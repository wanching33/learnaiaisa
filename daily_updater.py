#!/usr/bin/env python3
"""
Daily 08:00 HKT AI Knowledge Updater, Email Digest Sender & Threads Promo Generator.
- Collects curated bilingual tutorials for ChatGPT, Gemini, Antigravity, and Claude
- Computes Hotness Score from collected channel engagement (likes*1 + comments*3 + shares*5)
- Preserves ALL historical archive posts & strictly hides external source URLs
- Consolidates duplicate topics into a single guide
- Dispatches 08:00 HKT reminders (In-App + Web Push flag + Optional Resend Email Digest)
- Auto-generates daily Threads promotion drafts (+ optional Meta Threads API auto-publish)
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from db import (
    HOT_SCORE_THRESHOLD,
    classify_content_track,
    compute_hot_score,
    get_conn,
    get_settings,
    init_db,
    now_hkt,
    now_hkt_iso,
    today_hkt_str,
)
from generate_social_cards import generate_ig_carousel_for_lesson

DAILY_INCOMING_QUEUE = [
    {
        "topic_key": "chatgpt-voice-commute-brainstorming-outline",
        "ai_tool": "chatgpt",
        "professions": ["mkt_sales", "admin_hr", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 1480,
        "source_comments": 260,
        "source_shares": 410,
        "read_minutes": 3,
        "title_zh": "通勤 5 分鐘口述變企劃書！ChatGPT 語音模式高效整理靈感術",
        "title_en": "Turn a 5-Minute Commute Voice Note into a Structured Proposal with ChatGPT",
        "summary_zh": "沒空坐在電腦前打字？用手機語音隨口講出凌亂靈感，讓 ChatGPT 自動去蕪存菁，回到辦公室已有一份條理清晰的企劃大綱與行動清單。",
        "summary_en": "Capture messy ideas out loud on your commute and let ChatGPT turn your spoken ramble into a clean proposal outline and prioritized to-do list before you reach your desk.",
        "steps_zh": [
            "第 1 步：打開手機 ChatGPT 語音模式，先下開場規則：「接下來 3 分鐘我會隨口講想法，請先只聽不打斷，直到我說『整理開始』。」",
            "第 2 步：想到什麼講什麼，包含背景、擔心的地方與想達成的目標。",
            "第 3 步：說「整理開始」，請它輸出成：核心目標、3 大執行步驟、潛在風險與明天第一件要做的事。"
        ],
        "steps_en": [
            "Step 1: Open ChatGPT Voice and set the ground rule: 'Listen silently while I brainstorm for 3 minutes until I say Ready to organize.'",
            "Step 2: Speak naturally about goals, worries, and rough ideas without worrying about order.",
            "Step 3: Say 'Ready to organize' to receive a structured outline with goals, 3 steps, risks, and tomorrow's first action."
        ],
        "prompt_zh": """接下來我會口述一段關於 [專案名稱] 的零散想法。請先耐心聽完不要中途打斷。當我說「整理開始」時，請幫我把所有內容整理成繁體中文：
1. 一句話核心目標
2. 3 個執行階段與預計產出
3. 我剛才提到但尚未釐清的 2 個問題。""",
        "prompt_en": """I'm going to ramble through rough ideas for [Project]. Please listen without interrupting until I say 'Ready to organize.' Then structure my notes into:
1. One-sentence core goal
2. 3 execution phases with deliverables
3. 2 open questions I still need to clarify.""",
        "tips_zh": [
            "這招特別適合開完客戶會議離開大樓的 3 分鐘內使用，記憶最鮮明，回家完全不用熬夜回想細節。"
        ],
        "tips_en": [
            "Use this right after stepping out of a client meeting while details are still fresh to save hours of note reconstruction later."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT 語音模式職場實戰：口述變企劃與每日待辦",
        "youtube_title_en": "ChatGPT Voice Mode Productivity Workflow Tutorial",
        "youtube_channel": "AI Productivity Guides",
        "youtube_search_query": "ChatGPT voice mode brainstorming workflow productivity tutorial",
    },
    {
        "topic_key": "gemini-notebooklm-study-policy-audio-briefing",
        "ai_tool": "gemini",
        "professions": ["admin_hr", "accounting_fin", "legal_gov"],
        "difficulty": "beginner",
        "source_likes": 1320,
        "source_comments": 215,
        "source_shares": 380,
        "read_minutes": 4,
        "title_zh": "200 頁公司手冊變秒答知識庫！Gemini 精準引用頁碼防幻覺教學",
        "title_en": "Turn 200-Page Company Policies & Tax Guides into a Cited Q&A Bot with Gemini",
        "summary_zh": "新入職或跨部門接手新業務要讀幾百頁手冊？把 PDF 集中交給 Gemini 長上下文視窗，秒速定位條文出處，還能生成新人重點溫習卡。",
        "summary_en": "Onboarding or navigating 200-page compliance manuals? Load your PDFs into Gemini's long context window for cited instant answers and role-specific quick-reference cheat sheets.",
        "steps_zh": [
            "第 1 步：把公司 SOP、報銷規則或最新稅務指引 PDF 一次上傳至同一個對話。",
            "第 2 步：要求 Gemini「只根據上傳文件作答，每次回答末尾附上章節名稱」，確保零幻覺。",
            "第 3 步：輸入具體情境問題（例如「出差東京每日餐飲報銷上限是多少？需要附什麼單據？」），3 秒找到精準規則。"
        ],
        "steps_en": [
            "Step 1: Upload your company SOP, expense policy, or tax handbook PDFs together in one Gemini session.",
            "Step 2: Instruct Gemini to answer strictly from uploaded documents and cite the exact section header every time.",
            "Step 3: Ask real scenario questions (e.g., 'What is our daily meal cap for international travel and which receipts are mandatory?')."
        ],
        "prompt_zh": """請擔任我們的內部政策查核助理。請嚴格根據我上傳的規章 PDF 回答問題（禁止使用外部猜測）：
1. 先用 1 句話直接給出「可以 / 不可以 / 金額上限」的明確結論
2. 列出需要準備的表單或審批流程
3. 標註原文出自哪一章節或頁碼。""",
        "prompt_en": """Act as an internal policy lookup assistant. Answer strictly from the uploaded handbook PDFs with zero outside guessing:
1. Lead with a 1-sentence direct verdict (Allowed / Not Allowed / Exact Limit)
2. List required forms or approval steps
3. Cite the exact section title or page number.""",
        "tips_zh": [
            "也可以請它把 80 頁員工手冊濃縮成一張「新人第一週必知 10 條紅線」一頁懶人包，分享給整組同事。"
        ],
        "tips_en": [
            "Ask Gemini to distill an 80-page handbook into a 1-page 'First-Week Cheat Sheet' for new hires."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Gemini 長文件與 NotebookLM 知識庫實戰教學",
        "youtube_title_en": "Google Gemini Long Context & NotebookLM Document Q&A Tutorial",
        "youtube_channel": "Google / Learning AI",
        "youtube_search_query": "Google Gemini NotebookLM PDF policy knowledge base tutorial",
    },
    {
        "topic_key": "claude-sql-analytics-plain-english-queries",
        "ai_tool": "claude",
        "professions": ["it_eng", "accounting_fin", "mkt_sales"],
        "difficulty": "intermediate",
        "source_likes": 1190,
        "source_comments": 195,
        "source_shares": 310,
        "read_minutes": 4,
        "title_zh": "不會寫 SQL 也能自己撈數據！用 Claude 零失誤寫出安全報表查詢",
        "title_en": "Plain-English to Safe SQL: Generate & Optimize Analytical Queries with Claude",
        "summary_zh": "行銷和財務常要等工程師幫忙拉報表？只要貼上資料表 Schema（不含真實資料），Claude 就能寫出含防呆註解的 SQL，還能幫工程師檢查索引瓶頸。",
        "summary_en": "Paste only your table schema (no raw data) into Claude to generate clean, commented, read-only SQL queries and spot missing index bottlenecks before hitting production.",
        "steps_zh": [
            "第 1 步：只貼上資料表的 CREATE TABLE 結構與欄位說明（切勿貼上真實客戶數據）。",
            "第 2 步：用白話說清楚你要看的商業指標（例如「近 30 天首次下單後在 14 天內回購的會員比例」）。",
            "第 3 步：要求使用可讀性高的 CTE（WITH 語句）分段撰寫，並加上防除以零（NULLIF）保護。"
        ],
        "steps_en": [
            "Step 1: Paste only your CREATE TABLE definitions and column meanings (never raw customer rows).",
            "Step 2: Describe the business metric in plain English (e.g., '30-day first-time buyers who repeat within 14 days').",
            "Step 3: Require readable CTEs (WITH blocks), NULLIF divide-by-zero protection, and a plain-English explanation of each join."
        ],
        "prompt_zh": """請擔任資深數據工程師（PostgreSQL / SQLite）。
資料表結構如下：[貼上 CREATE TABLE Schema]
商業問題：計算過去 6 個月每個月的新註冊會員數、付費訂閱轉換率，以及按年齡層分組的平均留存。
要求：
1. 只寫唯讀 SELECT 查詢，使用清楚的 CTE 分層結構
2. 所有除法加上 NULLIF 防止除以零錯誤
3. 說明哪些欄位應加索引以加快查詢速度。""",
        "prompt_en": """Act as a senior analytics engineer (PostgreSQL / SQLite).
Table schema: [Paste CREATE TABLE DDL]
Business question: Calculate monthly new signups, paid subscription conversion rate, and retention by age group over the last 6 months.
Requirements:
1. Read-only SELECT using clean, modular CTEs
2. Guard all divisions with NULLIF
3. Suggest indexes to keep the query fast.""",
        "tips_zh": [
            "把生成的 SQL 丟進生產資料庫前，務必先加上 LIMIT 20 驗證欄位結果是否符合商業邏輯。"
        ],
        "tips_en": [
            "Always append LIMIT 20 on your first test run to confirm join logic doesn't duplicate rows."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude AI 撰寫與優化 SQL 數據分析查詢教學",
        "youtube_title_en": "Write & Optimize SQL Queries Using Claude AI",
        "youtube_channel": "Data Analytics AI",
        "youtube_search_query": "Claude AI SQL query data analysis tutorial beginners",
    },
    {
        "topic_key": "antigravity-skills-rules-team-standardization",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "design_media"],
        "difficulty": "intermediate",
        "source_likes": 1240,
        "source_comments": 210,
        "source_shares": 340,
        "read_minutes": 4,
        "title_zh": "團隊效率倍增！把公司規範寫成 Antigravity Skills 讓全隊自動共享",
        "title_en": "Scale Team Knowledge in Antigravity: Package Best Practices into Reusable Skills",
        "summary_zh": "每次新專案都要重複教 AI 同一套規範？學會把部署流程、視覺風格或測試準則打包成標準 Skill，以後只要在專案一提相關任務就會自動載入執行。",
        "summary_en": "Stop re-explaining the same team standards in every chat. Package recurring checklists, UI rules, or deploy flows into reusable Antigravity Skills that auto-activate when needed.",
        "steps_zh": [
            "第 1 步：挑出一個團隊每週都會重複做、且容易遺漏細節的流程（例如發布前檢查清單或 API 錯誤格式規範）。",
            "第 2 步：在工作區建立 SKILL.md，清楚寫上觸發情境描述、必做步驟與驗證標準。",
            "第 3 步：把 Skill 納入版本控制，全體成員都能立刻享有同一水準的自動化協助。"
        ],
        "steps_en": [
            "Step 1: Pick one repeatable team process where people often miss edge cases (release checklist, API conventions, UI QA).",
            "Step 2: Author a concise SKILL.md with clear trigger criteria, ordered steps, and verification checks.",
            "Step 3: Commit it to your repo so every teammate gets the exact same high-bar AI workflow automatically."
        ],
        "prompt_zh": """請幫我把以下團隊常用流程整理成一份精簡的 Antigravity SKILL.md：
流程主題：[例如：新功能上線前雙語與效能驗收]
請包含：
1. 清楚的觸發條件描述
2. 5 個以內的必查項目（含具體指令或檢查方式）
3. 常見踩雷與修復指引。""",
        "prompt_en": """Convert our recurring team process into a concise Antigravity SKILL.md:
Topic: [e.g., Pre-launch Bilingual & Performance QA Checklist]
Include:
1. Clear trigger description
2. Up to 5 concrete verification steps
3. Common pitfalls and quick fixes.""",
        "tips_zh": [
            "好的 Skill 重質不重量，重點寫「決策標準與必查清單」，避免把長篇無關理論全部塞進去。"
        ],
        "tips_en": [
            "Great Skills stay concise and actionable—focus on decision criteria and must-pass checks rather than lengthy theory."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Antigravity Skills 與客製化工作流完全指南",
        "youtube_title_en": "Google Antigravity Custom Skills & Workflows Explained",
        "youtube_channel": "Google Antigravity Guides",
        "youtube_search_query": "Google Antigravity custom skills workflows tutorial",
        "internal_origin": "Hacker News / Zenn.dev",
    },
    # Japan note.com & Taiwan Dcard / Xiaohongshu synthesized high-engagement candidates
    {
        "topic_key": "chatgpt-powerpoint-slide-deck-10min-structure",
        "ai_tool": "chatgpt",
        "professions": ["student", "mkt_sales", "admin_hr", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 1920,
        "source_comments": 335,
        "source_shares": 540,
        "read_minutes": 4,
        "title_zh": "10 分鐘做出主管點頭的簡報大綱！ChatGPT「頁頁分鏡＋講稿」指令術",
        "title_en": "Build Executive Slide Decks in 10 Mins: ChatGPT Slide-by-Slide Storyboard Prompt",
        "summary_zh": "做 Presentation 總是文字塞爆投影片？學會這套「每頁 1 結論 + 3 短點 + 視覺圖表建議 + 口語演講稿」指令，無論大學匯報或商業提案都即刻高級一倍。",
        "summary_en": "Stop crowding slides with walls of text. Generate a slide-by-slide deck blueprint with 1 key takeaway, 3 crisp bullets, chart layout cues, and natural speaker notes per slide.",
        "steps_zh": [
            "第 1 步：告訴 ChatGPT 你的簡報總頁數（例如 10 頁）、聽眾對象（教授／老闆／客戶）與報告時間（例如 8 分鐘）。",
            "第 2 步：要求它嚴格按照「結論先行（SCQA 結構）」設計每一頁，規定每頁投影片字數不超過 35 字，把詳細說明放進「演講者備忘錄」。",
            "第 3 步：同時要求每一頁都給出具體視覺建議（例如左圖右文、時間軸、對比表），貼進 Gamma / Canva / PowerPoint 立刻排版完成。"
        ],
        "steps_en": [
            "Step 1: Define slide count (e.g., 10 slides), audience (professor, execs, or clients), and speaking time.",
            "Step 2: Enforce '1 headline takeaway + max 30 words on slide' while putting full explanations in Speaker Notes.",
            "Step 3: Request a specific layout cue per slide (comparison table, timeline, 2-column chart) ready to drop into PowerPoint, Canva, or Gamma."
        ],
        "prompt_zh": """請擔任資深簡報企劃顧問。我要做一份 [10 頁 / 8 分鐘] 的簡報，主題為「[你的主題]」，聽眾是 [教授 / 管理層 / 客戶]。
請以表格形式產出逐頁分鏡（嚴格遵守每頁畫面不超過 35 字）：
欄位：頁數｜吸睛標題（一句話結論）｜畫面 3 個極簡重點｜建議視覺圖表類型｜口語演講稿（約 60 秒）""",
        "prompt_en": """Act as a senior presentation strategist. Build a 10-slide, 8-minute deck on [Topic] for [Audience].
Output a slide-by-slide storyboard table (max 30 words per slide canvas):
Columns: Slide # | Headline Takeaway | 3 Ultra-Short Bullets | Suggested Visual/Chart | Natural Speaker Notes.""",
        "tips_zh": [
            "做完大綱後，可追問「請幫我預測聽眾／教授在 Q&A 環節最可能問的 5 個尖銳問題，並附高情商標準答法」，上台零怯場！"
        ],
        "tips_en": [
            "Follow up with 'Predict the 5 toughest Q&A questions the audience will ask and draft concise answers' so you walk in prepared."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 ChatGPT 10 分鐘做出專業 PowerPoint 簡報與演講稿教學",
        "youtube_title_en": "Create Professional PowerPoint Presentations Fast with ChatGPT",
        "youtube_channel": "Kevin Stratvert / Presentation AI",
        "youtube_search_query": "ChatGPT PowerPoint presentation outline slides tutorial",
        "internal_origin": "note.com / Dcard / 小紅書",
    },
    {
        "topic_key": "claude-english-ielts-workplace-writing-coach",
        "ai_tool": "claude",
        "professions": ["student", "admin_hr", "mkt_sales"],
        "difficulty": "beginner",
        "source_likes": 1740,
        "source_comments": 288,
        "source_shares": 465,
        "read_minutes": 3,
        "title_zh": "英文寫作秒變 Native 水準！用 Claude 做「紅筆批改＋地道替換對照表」",
        "title_en": "Write Like a Native Speaker: Claude Red-Pen Feedback & Natural Phrasing Matrix",
        "summary_zh": "寫英文電郵、IELTS 作文或履歷總是中式英文味很重？不要只叫 AI 幫你重寫，學會這招對照批改法，每改一篇就真正吸收 5 個高階地道表達。",
        "summary_en": "Don't just let AI rewrite your English emails or IELTS essays silently. Use this side-by-side red-pen prompt to upgrade awkward phrasing and actually learn native expressions every time.",
        "steps_zh": [
            "第 1 步：把你自己寫的英文初稿貼給 Claude，說明場景（例如商務電郵／IELTS Academic／大學求職信）。",
            "第 2 步：要求它同時輸出三個版本：1) 僅修正文法錯字版、2) 地道自然母語版、3) 簡潔高級商務/學術版。",
            "第 3 步：要求附上一張「修改對照表」（你的原句｜改寫句｜為什麼這樣寫更地道），收藏起來考前或寫信前重溫超有效。"
        ],
        "steps_en": [
            "Step 1: Paste your draft English text into Claude and specify the context (business email, IELTS essay, or cover letter).",
            "Step 2: Request 3 tiers: Grammar-Only Fix, Natural Native Tone, and Concise Executive/Academic Polish.",
            "Step 3: Require a comparison table (Original | Upgraded | Why It Sounds More Natural) so you absorb lasting vocabulary."
        ],
        "prompt_zh": """請擔任母語為英語的資深商業與學術寫作教練。以下是我寫的英文草稿（場景：[商務電郵 / IELTS 作文 / 報告]）：
[貼上英文草稿]

請不要只直接重寫，請按以下結構回饋：
1. 自然地道母語改寫版（保留我的原意）
2. 表格對照最關鍵的 5 處修改：原句｜地道寫法｜中式英文問題點與記憶技巧（繁體中文解釋）
3. 針對整體語氣給予 1 個具體進步建議。""",
        "prompt_en": """Act as a native English executive & academic writing coach. Context: [Business Email / IELTS / Report].
Draft: [Paste draft]
Please provide:
1. A natural native-level rewrite preserving my intent
2. A table of the top 5 upgrades: Original | Natural Rewrite | Why It Works Better
3. One concrete habit to improve my next draft.""",
        "tips_zh": [
            "如果對象是香港或英國客戶，可在指令中加上「使用英式英語拼字（UK English, 如 organise / colour）」，細節專業度瞬間拉滿。"
        ],
        "tips_en": [
            "Specify UK vs US English spelling upfront to match your professor's rubric or client region."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude AI 練出地道英文寫作、IELTS 與商業電郵教學",
        "youtube_title_en": "Improve English Writing & Business Emails with Claude AI",
        "youtube_channel": "English & AI Study",
        "youtube_search_query": "Claude AI English writing email IELTS feedback tutorial",
        "internal_origin": "LIHKG / note.com / Dcard",
    },
    # Duplicate-topic consolidation test item
    {
        "topic_key": "chatgpt-excel-master-formula-accounting",
        "ai_tool": "chatgpt",
        "professions": ["accounting_fin", "admin_hr"],
        "difficulty": "beginner",
        "source_likes": 420,
        "source_comments": 68,
        "source_shares": 95,
        "title_zh": "ChatGPT 清理亂碼 Excel 與樞紐分析表技巧",
        "title_en": "ChatGPT Excel Pivot Table & Dirty Export Cleanup Tips",
        "summary_zh": "補充跨系統匯出日期亂碼處理與 Pivot Table 建議技巧。",
        "summary_en": "Additional tips for fixing cross-region Excel date formatting and instant Pivot Table setups.",
        "steps_zh": [
            "進階補充：跨區檔案常出現美式 MM/DD/YYYY 與港台 DD/MM/YYYY 混淆，請在指令明確指定「先檢查日期格式再統一轉換成 YYYY-MM-DD」。"
        ],
        "steps_en": [
            "Bonus Tip: When merging US (MM/DD/YYYY) and HK/UK (DD/MM/YYYY) exports, explicitly tell ChatGPT to normalize all dates to ISO YYYY-MM-DD before running formulas."
        ],
        "prompt_zh": "",
        "prompt_en": "",
        "tips_zh": [
            "若需要快速做樞紐分析表（Pivot Table），把欄位清單貼給 ChatGPT 並問「建議把哪欄放列、哪欄放欄、哪欄做加總」，新手也能 1 分鐘拉出高階報表。"
        ],
        "tips_en": [
            "Paste your column headers and ask ChatGPT which fields belong in Rows, Columns, and Values to build executive Pivot Tables in 60 seconds."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "",
        "youtube_title_en": "",
        "youtube_channel": "",
        "youtube_search_query": "",
    },
    {
        "topic_key": "claude-client-objection-proposal-negotiation-playbook",
        "ai_tool": "claude",
        "professions": ["mkt_sales", "mgmt_consult", "admin_hr"],
        "difficulty": "beginner",
        "source_likes": 1760,
        "source_comments": 285,
        "source_shares": 520,
        "title_zh": "客人壓價、已讀不回點拆局？用 Claude 3 分鐘生成「不失禮又保利潤」談判回覆術",
        "title_en": "Handle Tough Client Pushback & Price Objections Without Losing Margin Using Claude",
        "summary_zh": "面對客戶嫌貴、臨時加需求或報價後石沉大海？用「立場堅定＋選項錨定」指令，讓 Claude 一次寫出 3 種語氣（溫和／專業／果斷）嘅 WhatsApp 與電郵回覆範本。",
        "summary_en": "Client pushing back on price or ghosting after a quote? Use this Claude negotiation prompt to generate 3 tone-calibrated replies that protect your margin without sounding defensive.",
        "steps_zh": [
            "第 1 步：把客戶的原話（脫敏公司名與金額）連同你的底線條件貼入 Claude。",
            "第 2 步：套用下方指令，要求 Claude 先分析客戶背後真正的顧慮（預算不足／未見到 ROI／需要向老闆交代）。",
            "第 3 步：直接產出「保價不減料＋加贈低成本增值項」的電郵版與簡短 WhatsApp 跟進版，揀最啱語氣一鍵寄出。"
        ],
        "steps_en": [
            "Step 1: Paste the anonymized client message and your real floor price or scope boundary into Claude.",
            "Step 2: Run the prompt below to diagnose the true objection (budget, ROI proof, or internal approval).",
            "Step 3: Pick from the Email or concise WhatsApp follow-up versions with structured A/B scope options."
        ],
        "prompt_zh": """請擔任資深 B2B 銷售與客戶關係談判顧問（香港商業語境）。
客戶目前回覆／情況：[貼上客戶壓價、加需求或已讀不回的具體狀況]
我方底線與籌碼：[例如：不可降價超過 5%，但可分兩期付款或送 1 次培訓]

請提供：
1. 客戶真實顧慮拆解（2 句點破重點）
2. 兩個「不降價但給台階」的報價替代方案（方案 A 標準版 vs 方案 B 輕量版）
3. 兩款即用回覆文案：① 正式商務電郵版 ② 自然親切 WhatsApp 短訊版（絕不卑微、零官腔）。""",
        "prompt_en": """Act as a senior B2B commercial negotiation coach.
Client pushback / situation: [Paste anonymized objection or ghosting context]
My boundaries & levers: [e.g. Max 5% discount, can split payment or trim scope]

Deliver:
1. Two-sentence diagnosis of the client's real concern
2. Two margin-protecting option tiers (Option A Full Value vs Option B Lean Scope)
3. Ready-to-send replies: (1) crisp executive email and (2) natural short WhatsApp follow-up.""",
        "tips_zh": [
            "切忌一上來直接劈價，提供「縮減範圍＝減價」的 A/B 選項最能守住專業定價權。",
            "WhatsApp 跟進控制在 4 句以內，結尾用二選一問句（例如「星期三定星期四下午方便傾 5 分鐘？」）回覆率最高。"
        ],
        "tips_en": [
            "Never discount without trading scope—A/B options protect perceived value.",
            "Keep WhatsApp follow-ups under 4 lines ending with a simple either/or question."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude 處理客戶壓價與商務談判實戰",
        "youtube_title_en": "Client Negotiation & Objection Handling with Claude AI",
        "youtube_channel": "YouTube Sales AI Picks",
        "youtube_search_query": "Claude AI sales negotiation client objection email prompt",
        "internal_origin": "Substack / HK Sales Community",
    },
    {
        "topic_key": "gemini-google-sheets-kpi-dashboard-formula-builder",
        "ai_tool": "gemini",
        "professions": ["accounting_fin", "mkt_sales", "ops_property", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 1840,
        "source_comments": 265,
        "source_shares": 590,
        "title_zh": "唔使背公式！用 Gemini 3 分鐘把雜亂 Google Sheets 變成自動更新 KPI 儀表板",
        "title_en": "Turn Messy Google Sheets into an Auto-Updating KPI Dashboard in 3 Minutes with Gemini",
        "summary_zh": "每星期一都要手動複製貼上整週報表？教點樣把欄位名稱貼給 Gemini，一次生成 `QUERY`、`SUMIFS` 同異常標紅條件格式，以後填完原始數據即刻自動出圖表。",
        "summary_en": "Stop rebuilding Monday KPI decks by hand. Feed your Google Sheets column headers to Gemini to generate clean QUERY, SUMIFS, and conditional formatting rules in minutes.",
        "steps_zh": [
            "第 1 步：只複製你 Google Sheets 第一行的欄位名稱＋3 行假數據（切勿上傳真實機密數字）。",
            "第 2 步：貼入下方指令，講明你老闆最想睇的 3 個指標（例如：每月營業額、按地區排行、低於目標自動標紅）。",
            "第 3 步：直接把 Gemini 給出的 `QUERY` 公式貼入新分頁 A1 格，再一鍵插入折線圖／柱狀圖即完成自動儀表板。"
        ],
        "steps_en": [
            "Step 1: Copy only your Google Sheets header row plus 3 sample dummy rows.",
            "Step 2: Paste the prompt below specifying your top 3 KPIs (revenue trend, regional ranking, red-flag threshold).",
            "Step 3: Paste Gemini's QUERY formula into cell A1 of a new Dashboard tab and insert linked charts."
        ],
        "prompt_zh": """請擔任 Google Sheets 數據自動化專家。
我的原始工作表名稱為 `RawData`，欄位如下：
[貼上 A 欄到 H 欄的標題與 2 行範例數據]

請幫我設計一個全自動更新的 `Dashboard` 分頁：
1. 給出可直接貼入儲存格的 `QUERY` / `SUMIFS` 公式（涵蓋：月度總和、Top 5 類別、按月增長率 MoM%）
2. 給出 2 條條件格式（Conditional Formatting）自訂公式，當業績低於目標自動標紅
3. 說明邊 2 種圖表最適合管理層一眼睇明，並附防 `#DIV/0!` / `#N/A` 的 `IFERROR` 寫法。""",
        "prompt_en": """Act as a Google Sheets automation architect.
My source tab is named `RawData` with these columns:
[Paste column headers A-H and 2 dummy rows]

Design a self-updating `Dashboard` tab:
1. Copy-paste `QUERY` and `SUMIFS` formulas (monthly totals, Top 5 breakdown, MoM% growth) wrapped in `IFERROR`
2. Two conditional formatting formulas to highlight underperforming targets in red
3. Best 2 chart types for a quick executive review.""",
        "tips_zh": [
            "用 `QUERY(RawData!A:H, ...)` 寫開放整欄範圍，以後每日新增行數都會自動計入，唔使再改公式範圍！",
            "如果表格用香港日期格式 `DD/MM/YYYY`，記得先確認「檔案 → 設定 → 地區」設為香港或英國。"
        ],
        "tips_en": [
            "Use open-ended column ranges like `RawData!A:H` so new rows flow into charts automatically.",
            "Verify File > Settings > Locale matches your date format before writing date filters."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Gemini 與 Google Sheets QUERY 打造自動 KPI 儀表板",
        "youtube_title_en": "Build Automated KPI Dashboards in Google Sheets with Gemini",
        "youtube_channel": "YouTube Workspace AI Picks",
        "youtube_search_query": "Gemini Google Sheets QUERY dashboard KPI formula tutorial",
        "internal_origin": "Google Workspace Blog / Reddit",
    },
    {
        "topic_key": "chatgpt-interview-cv-star-story-mock-coach",
        "ai_tool": "chatgpt",
        "professions": ["student", "admin_hr", "mkt_sales", "it_eng", "accounting_fin"],
        "difficulty": "beginner",
        "source_likes": 1920,
        "source_comments": 310,
        "source_shares": 640,
        "title_zh": "轉工／搵 Grad Job 必學！用 ChatGPT 把平淡履歷改寫成高分 STAR 量化戰績＋模擬壓迫面試",
        "title_en": "Turn Plain CV Bullets into Quantified STAR Wins & Run a Live Mock Interview with ChatGPT",
        "summary_zh": "寄出幾十份 CV 都無回音？貼上職位招聘要求（JD）同你的舊履歷，讓 ChatGPT 逐句對齊關鍵字、把「負責行政」改寫成有數據嘅 STAR 戰績，仲可以開語音做一對一壓迫面試！",
        "summary_en": "Sending dozens of applications with no callbacks? Pair the job description with your resume in ChatGPT to rewrite duties into quantified STAR wins and rehearse tough follow-up questions.",
        "steps_zh": [
            "第 1 步：把心儀職位的 Job Description（JD）同你的現有 CV（先刪去電話與住址）貼入 ChatGPT。",
            "第 2 步：用下方指令要求「逐點對比 JD 缺失關鍵字＋用 STAR 法則把流水帳改成量化成果」。",
            "第 3 步：面試前一日，叫 ChatGPT 扮演嚴格部門主管，一次只問 1 條刁鑽問題並即時幫你評分改善。"
        ],
        "steps_en": [
            "Step 1: Paste the target Job Description and your anonymized resume into ChatGPT.",
            "Step 2: Run the prompt below to surface missing ATS keywords and rewrite plain duties into STAR metrics.",
            "Step 3: Switch to mock-interview mode where ChatGPT asks one tough question at a time and scores each answer."
        ],
        "prompt_zh": """請擔任熟悉香港及亞洲職場的資深招聘主管（Hiring Manager）。
目標職位 JD：[貼上招聘要求]
我的履歷經驗（已脫敏）：[貼上工作／實習／大學專題經歷]

請分 3 部分協助我：
1. 履歷健檢：列出 JD 最重視但我履歷未突顯的 5 個核心關鍵字
2. 逐句升級：把我的 4 條舊工作描述，改寫成「動詞開頭＋量化成果（STAR）」的精準英文＋中文亮點句（如缺數字請用 `[填寫數字%]` 提示我補充）
3. 壓力模擬面試：列出 3 條最容易被問倒的刁鑽問題＋高分回答框架。""",
        "prompt_en": """Act as a seasoned hiring manager for this role.
Target JD: [Paste Job Description]
My anonymized CV experience: [Paste bullets]

Provide 3 outputs:
1. Gap scan: Top 5 JD keywords missing from my CV
2. Bullet upgrade: Rewrite 4 plain duties into crisp action-verb + quantified STAR wins (flag missing metrics with `[insert %/HK$]`)
3. Tough interview drill: 3 hard questions I am likely to get plus winning answer frameworks.""",
        "tips_zh": [
            "千萬不要叫 AI 憑空捏造你沒做過的業績，用 `[填寫數字]` 留白再自己填入真實估算值最安全。",
            "手機版 ChatGPT 開啟語音模式直接練英文自我介紹，15 分鐘就明顯流暢好多！"
        ],
        "tips_en": [
            "Never let AI invent fake numbers—use placeholders and fill in your real estimates.",
            "Use ChatGPT Voice Mode on mobile to rehearse English self-introductions out loud."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 ChatGPT 優化 CV 履歷與模擬面試高分實戰",
        "youtube_title_en": "Upgrade Your Resume & Practice Mock Interviews with ChatGPT",
        "youtube_channel": "YouTube Career AI Picks",
        "youtube_search_query": "ChatGPT resume STAR method mock interview tips",
        "internal_origin": "Dcard / LIHKG / Career AI",
    },
    {
        "topic_key": "muse-ui-poster-visual-critique-conversion-audit",
        "ai_tool": "muse",
        "professions": ["design_media", "mkt_sales", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 1640,
        "source_comments": 240,
        "source_shares": 485,
        "title_zh": "出廣告圖前必做！影低海報／網站截圖用 Meta Muse 30 秒抓出「冇人撳」嘅視覺死穴",
        "title_en": "Catch Conversion Killers Before Launch: 30-Second Poster & Landing Page Critique with Meta Muse",
        "summary_zh": "自己整完 IG 貼文圖、商品 Banner 或網站首頁，總覺得唔夠吸睛但講唔出邊度怪？上傳截圖俾 Meta Muse 模擬「3 秒路人視線」，即刻指出主標題太細、CTA 唔明顯定配色撞死！",
        "summary_en": "Not sure why your ad creative or landing page isn't converting? Upload a screenshot to Meta Muse for a 3-second visual hierarchy audit covering headline contrast, CTA clarity, and mobile readability.",
        "steps_zh": [
            "第 1 步：把你的海報草圖、IG 封面或網頁首頁截圖上傳到 Meta Muse。",
            "第 2 步：貼入下方指令，指定目標受眾（例如「搭緊地鐵滑手機嘅香港 25–40 歲上班族」）。",
            "第 3 步：按 Meta Muse 給出的「Top 3 最高回報修改項」微調字級與留白，再放上線測試點擊率！"
        ],
        "steps_en": [
            "Step 1: Upload your draft poster, IG cover, or landing page screenshot to Meta Muse.",
            "Step 2: Run the critique prompt below defining your exact mobile audience.",
            "Step 3: Apply the top 3 high-impact hierarchy and CTA fixes before spending ad budget."
        ],
        "prompt_zh": """請擔任專攻高轉化率（CRO）的資深品牌視覺總監。
請檢視我上傳的這張設計截圖（用途：[IG 貼文 / 網站首頁 / 推廣海報]，目標對象：[例如：香港上班族手機瀏覽]）。

請模擬用戶「滑手機只停留 2 秒」的第一印象，嚴格給出：
1. 視覺動線診斷：第一眼會先看到哪裡？核心賣點夠不夠 2 秒看懂？
2. 抓出 3 個最拖低點擊率的問題（字級對比、資訊過載、CTA 按鈕位置、手機窄屏裁切風險）
3. 針對上述 3 點，給出「改動最少、效果最大」的具體調整指令（包含建議標題縮短版）。""",
        "prompt_en": """Act as a senior brand art director specializing in mobile conversion design.
Audit this uploaded screenshot (use case: [IG post / landing page / promo banner], audience: [busy mobile commuters]).

Simulate a 2-second scroll test and deliver:
1. Eye-path scan: What grabs attention first, and is the core offer clear in 2 seconds?
2. Top 3 conversion blockers (contrast, clutter, weak CTA, mobile crop risk)
3. Concrete minimal-effort fixes plus a tighter headline rewrite.""",
        "tips_zh": [
            "同時上傳「手機版」同「電腦版」兩張截圖對比，最易發現手機字太細或按鈕被遮住的問題。",
            "改完後再傳一次給 Meta Muse 做 A/B 評分，比自己憑感覺改快十倍。"
        ],
        "tips_en": [
            "Upload both desktop and 390px mobile screenshots to catch cramped type early.",
            "Upload your revised version for a quick A/B comparison score before publishing."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Meta Muse AI 做海報與網站 UI 視覺轉化診斷",
        "youtube_title_en": "Landing Page & Design Critique Workflow with Multimodal AI",
        "youtube_channel": "YouTube Design AI Picks",
        "youtube_search_query": "AI design critique landing page UI conversion audit",
        "internal_origin": "Design / Marketing AI Community",
    },
    {
        "topic_key": "antigravity-automated-pr-review-bug-triage-checklist",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "mgmt_consult"],
        "difficulty": "intermediate",
        "source_likes": 1710,
        "source_comments": 255,
        "source_shares": 495,
        "title_zh": "上線前唔再漏低低級 Bug！用 Antigravity 一鍵做全專案風險掃描＋自動補寫回歸測試",
        "title_en": "Catch Production Bugs Before Deploy: Automated Code Audit & Regression Tests with Antigravity",
        "summary_zh": "細團隊冇專職 QA，成日 Deploy 完先發現邊界條件爆錯？教你用 Antigravity「三層驗收指令」，每次改完 Code 自動查型別／空值／API 錯誤處理，順手寫埋驗證腳本跑一次！",
        "summary_en": "Shipping without a dedicated QA team? Use this 3-layer Antigravity pre-flight prompt to audit edge cases, API error handling, and automatically generate & run regression checks before pushing.",
        "steps_zh": [
            "第 1 步：完成功能修改後、按 Push 前，打開 Antigravity 並指定剛改動的檔案或 git diff。",
            "第 2 步：貼入下方「三層上線前掃描指令」，要求重點查空值處理、外部 API 異常、權限漏洞與重跑安全性。",
            "第 3 步：讓 Antigravity 直接撰寫並執行最小化單元驗證，全部綠燈先至正式 Commit 上線。"
        ],
        "steps_en": [
            "Step 1: Before pushing changes, open Antigravity focused on your modified files or git diff.",
            "Step 2: Paste the 3-layer pre-flight audit prompt targeting null/type guards, API error paths, and auth checks.",
            "Step 3: Let Antigravity run a minimal automated regression test and fix any failures before committing."
        ],
        "prompt_zh": """請對我剛才修改的程式碼（執行 `git diff` 檢視範圍）做一次嚴格的上線前安全與穩定性審查：
1. 【致命風險掃描】檢查有沒有未處理的型別錯誤（例如 list/None 當 string 用）、未捕捉的外部 API 4xx/5xx、SQL 注入或權限繞過風險。
2. 【冪等性檢查】如果排程任務或 Webhook 重複觸發兩次，會不會重複寫入或重複扣款？
3. 【實測驗證】針對這次改動寫一段快速可重複執行的單元測試並即場跑一次，確認全綠後再列出修改摘要。""",
        "prompt_en": """Run a strict pre-deploy reliability & security audit on my current `git diff`:
1. [Crash & Security Scan] Flag type mismatches (e.g. list/None passed where str expected), unhandled 4xx/5xx API errors, injection, or auth bypasses.
2. [Idempotency Check] Verify whether duplicate cron runs or webhooks could cause double writes or double charges.
3. [Live Verification] Write and execute a fast regression test covering the happy path and failure path, then report results.""",
        "tips_zh": [
            "把這套檢查存成專案的 Antigravity Workflow，每次大改完輸入一個指令就會自動跑完所有安全閘門。",
            "排程任務（Cron / Scheduler）一定要測「輸入異常＋重跑兩次」，最能避免半夜靜默掛機！"
        ],
        "tips_en": [
            "Save this checklist as a reusable project workflow so every release runs the same safety gates.",
            "Always test scheduled jobs for malformed inputs and duplicate re-runs."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Google Antigravity 自動化程式碼審查與回歸測試",
        "youtube_title_en": "Automated Pre-Deploy Audits & Testing with Google Antigravity",
        "youtube_channel": "YouTube Dev AI Picks",
        "youtube_search_query": "Google Antigravity agentic code review automated testing",
        "internal_origin": "Hacker News / Zenn.dev",
    },
    {
        "topic_key": "chatgpt-boss-executive-weekly-report-3min",
        "ai_tool": "chatgpt",
        "professions": ["admin_hr", "mgmt_consult", "ops_property", "accounting_fin", "it_eng"],
        "difficulty": "beginner",
        "source_likes": 1790,
        "source_comments": 275,
        "source_shares": 560,
        "title_zh": "星期五 5 分鐘收工！用 ChatGPT 把零碎工作紀錄變成老闆最愛睇嘅「結論先行」週報",
        "title_en": "Leave on Time Friday: Turn Messy Task Notes into a Crisp Executive Weekly Update with ChatGPT",
        "summary_zh": "週報寫成流水帳，辛苦做咗一星期結果老闆完全睇唔出功勞？把一週零碎 bullet point 丟給 ChatGPT，套用「亮點成果 → 風險阻塞 → 下週焦點」金字塔結構，3 分鐘交出高分匯報！",
        "summary_en": "Tired of writing Friday status reports nobody reads? Drop your rough task bullets into ChatGPT with this executive pyramid template—Highlights, Blockers + Proposed Fix, Next Week Priorities.",
        "steps_zh": [
            "第 1 步：把你這星期在筆記、Slack 或日曆留下的零碎完成事項直接貼出來（不用排順序）。",
            "第 2 步：貼入下方指令，要求用「管理層 30 秒掃讀版」格式，把每個任務轉成業務價值而非流水帳。",
            "第 3 步：針對卡住的項目，要求順手附帶「需要老闆拍板的 1 句具體請求」，直接加速審批！"
        ],
        "steps_en": [
            "Step 1: Dump your raw weekly bullets from notes, Slack, or calendar into ChatGPT.",
            "Step 2: Run the executive pyramid prompt to frame tasks as business impact instead of chores.",
            "Step 3: Highlight any blocker with a single clear decision request for your manager."
        ],
        "prompt_zh": """請擔任擅長向上管理（Managing Up）的企業營運總監。
以下是我這星期的零碎工作紀錄：
[貼上本週做過的事情、數據或遇到的阻滯]

請幫我改寫成一份「老闆 30 秒就能看完」的高質感週報（繁體中文＋精準商務語氣）：
1. 【本週核心成果（Top 3）】每點用「做了什麼 → 帶來什麼具體影響／節省時間」寫法，不超過 2 行
2. 【目前風險與需要協助】列出卡關點＋我已準備好的 2 個解決建議（等老闆二選一）
3. 【下週最優先 3 件事】標明預計交付日
4. 額外附一段 3 句以內的 Slack / Teams 快速貼上摘要版。""",
        "prompt_en": """Act as an executive operations lead skilled at concise managing-up updates.
Here are my raw weekly notes: [Paste messy bullets]

Rewrite into a 30-second scannable weekly update:
1. [Top 3 Wins] Action -> measurable business impact (max 2 lines each)
2. [Risks & Decisions Needed] Blocker + 2 concrete options so leadership can simply pick A or B
3. [Next Week Top 3] With target dates
4. Plus a 3-line Slack/Teams TL;DR version.""",
        "tips_zh": [
            "彙報困難時永遠附帶「建議方案 A / B」，老闆會覺得你係解決問題嘅人而唔係推卸問題。",
            "把每次寫好的週報存進同一份檔案，年底寫年度績效評估（Appraisal）5 分鐘就搞掂！"
        ],
        "tips_en": [
            "Always pair a blocker with Option A / Option B—leaders love decision-ready updates.",
            "Archive weekly updates in one doc so year-end performance reviews write themselves."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 ChatGPT 寫出高分向上管理週報與彙報技巧",
        "youtube_title_en": "Write Executive Weekly Status Updates Fast with ChatGPT",
        "youtube_channel": "YouTube Productivity AI",
        "youtube_search_query": "ChatGPT executive weekly status report managing up prompt",
        "internal_origin": "note.com / HK Workplace AI",
    },
]


def _tokenize(text: str) -> set:
    cleaned = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", (text or "").lower())
    return {t for t in cleaned.split() if len(t) >= 2}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def upsert_or_merge_lesson(conn, item: dict, pub_date: str) -> str:
    """
    Insert a new lesson OR consolidate it into an existing lesson if topic_key
    matches or title/topic similarity >= 0.55. Also updates engagement hotness score.
    """
    cur = conn.cursor()
    now_iso = now_hkt_iso()
    settings = get_settings(conn)
    hot_threshold = int(settings.get("hot_threshold") or HOT_SCORE_THRESHOLD)

    existing = cur.execute(
        "SELECT * FROM lessons WHERE topic_key = ?", (item["topic_key"],)
    ).fetchone()

    if not existing:
        incoming_tokens = _tokenize(f"{item['title_en']} {item['title_zh']} {item['topic_key']}")
        candidates = cur.execute(
            "SELECT * FROM lessons WHERE ai_tool = ?", (item["ai_tool"],)
        ).fetchall()
        for cand in candidates:
            cand_tokens = _tokenize(f"{cand['title_en']} {cand['title_zh']} {cand['topic_key']}")
            if _jaccard(incoming_tokens, cand_tokens) >= 0.55:
                existing = cand
                break

    if existing:
        steps_zh = json.loads(existing["steps_zh"]) if existing["steps_zh"] else []
        steps_en = json.loads(existing["steps_en"]) if existing["steps_en"] else []
        tips_zh = json.loads(existing["tips_zh"]) if existing["tips_zh"] else []
        tips_en = json.loads(existing["tips_en"]) if existing["tips_en"] else []
        profs = json.loads(existing["professions"]) if existing["professions"] else []

        changed = False
        for s in item.get("steps_zh", []):
            if s and s not in steps_zh:
                steps_zh.append(s)
                changed = True
        for s in item.get("steps_en", []):
            if s and s not in steps_en:
                steps_en.append(s)
                changed = True
        for t in item.get("tips_zh", []):
            if t and t not in tips_zh:
                tips_zh.append(t)
                changed = True
        for t in item.get("tips_en", []):
            if t and t not in tips_en:
                tips_en.append(t)
                changed = True
        for p in item.get("professions", []):
            if p and p not in profs:
                profs.append(p)
                changed = True

        likes = existing["source_likes"] + (int(item.get("source_likes", 0)) if changed else 0)
        comments = existing["source_comments"] + (int(item.get("source_comments", 0)) if changed else 0)
        shares = existing["source_shares"] + (int(item.get("source_shares", 0)) if changed else 0)
        hot_score = compute_hot_score(likes, comments, shares)
        is_hot = 1 if (existing["is_hot"] or hot_score >= hot_threshold) else 0
        new_merged_count = existing["merged_count"] + (1 if changed else 0)

        cur.execute(
            """
            UPDATE lessons
            SET professions = ?, steps_zh = ?, steps_en = ?, tips_zh = ?, tips_en = ?,
                source_likes = ?, source_comments = ?, source_shares = ?, hot_score = ?, is_hot = ?,
                merged_count = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                json.dumps(profs),
                json.dumps(steps_zh, ensure_ascii=False),
                json.dumps(steps_en, ensure_ascii=False),
                json.dumps(tips_zh, ensure_ascii=False),
                json.dumps(tips_en, ensure_ascii=False),
                likes,
                comments,
                shares,
                hot_score,
                is_hot,
                new_merged_count,
                now_iso,
                existing["id"],
            ),
        )
        return "merged" if changed else "already_consolidated"

    likes = int(item.get("source_likes", 650))
    comments = int(item.get("source_comments", 95))
    shares = int(item.get("source_shares", 140))
    hot_score = compute_hot_score(likes, comments, shares)
    is_hot = 1 if (item.get("is_hot") or hot_score >= hot_threshold) else 0
    cover_img = item.get("cover_image") or f"/static/covers/zh/{item['topic_key']}.svg"
    content_track = classify_content_track(
        item.get("topic_key", ""),
        item.get("title_zh", ""),
        item.get("summary_zh", ""),
        item.get("content_track", ""),
    )

    cur.execute(
        """
        INSERT INTO lessons (
            topic_key, ai_tool, content_track, professions, difficulty, published_date,
            title_zh, title_en, summary_zh, summary_en,
            steps_zh, steps_en, prompt_zh, prompt_en,
            tips_zh, tips_en,
            cover_image, source_likes, source_comments, source_shares, hot_score, is_hot, read_minutes,
            youtube_video_id, youtube_title_zh, youtube_title_en,
            youtube_channel, youtube_search_query,
            merged_count, view_count, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?, ?)
        """,
        (
            item["topic_key"],
            item["ai_tool"],
            content_track,
            json.dumps(item.get("professions", ["admin_hr"])),
            item.get("difficulty", "beginner"),
            pub_date,
            item["title_zh"],
            item["title_en"],
            item["summary_zh"],
            item["summary_en"],
            json.dumps(item.get("steps_zh", []), ensure_ascii=False),
            json.dumps(item.get("steps_en", []), ensure_ascii=False),
            item.get("prompt_zh", ""),
            item.get("prompt_en", ""),
            json.dumps(item.get("tips_zh", []), ensure_ascii=False),
            json.dumps(item.get("tips_en", []), ensure_ascii=False),
            cover_img,
            likes,
            comments,
            shares,
            hot_score,
            is_hot,
            int(item.get("read_minutes", 3)),
            item.get("youtube_video_id", ""),
            item.get("youtube_title_zh", ""),
            item.get("youtube_title_en", ""),
            item.get("youtube_channel", ""),
            item.get("youtube_search_query", ""),
            now_iso,
            now_iso,
        ),
    )
    return "added"


def _send_resend_email(api_key: str, from_addr: str, to_email: str, subject: str, html_body: str) -> str:
    if not api_key:
        return "queued_no_api_key"
    try:
        req = urllib.request.Request(
            "https://api.resend.com/emails",
            data=json.dumps(
                {"from": from_addr, "to": [to_email], "subject": subject, "html": html_body}
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            return "sent" if 200 <= resp.status < 300 else f"http_{resp.status}"
    except urllib.error.HTTPError as he:
        detail = ""
        try:
            err_json = json.loads(he.read().decode("utf-8", errors="ignore"))
            detail = err_json.get("message") or str(err_json)
        except Exception:
            detail = str(he)
        return f"http_{he.code}:{detail[:140]}"
    except Exception as exc:
        return f"error:{str(exc)[:100]}"


def _wait_threads_container_ready(container_id: str, token: str, max_wait_sec: int = 60) -> None:
    """Poll Threads video container status until FINISHED before calling threads_publish."""
    deadline = time.time() + max_wait_sec
    while time.time() < deadline:
        url = f"https://graph.threads.net/v1.0/{urllib.parse.quote(container_id)}?fields=status,error_message&access_token={urllib.parse.quote(token)}"
        req = urllib.request.Request(url, headers={"User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"})
        with urllib.request.urlopen(req, timeout=15) as r:
            info = json.loads(r.read().decode("utf-8", errors="replace") or "{}")
        st = (info.get("status") or "").upper()
        if st in ("FINISHED", "PUBLISHED", ""):
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Threads video container failed: {json.dumps(info, ensure_ascii=False)}")
        time.sleep(3)


def publish_threads_post_via_api(conn, post_id: int) -> dict:
    """
    Publish an anti-throttling 2-part Thread via Meta Threads Graph API v1.0 using
    Senior Marketing Hybrid Cadence:
      - Mon/Wed/Fri/Sun: Pure Text Hook + Question (maximizes comment debates)
      - Tue/Thu/Sat: Native 13s 9:16 Vertical Reel Video + Hook (maximizes saves/reposts)
      - ALWAYS 0 links in Main Post + Auto-Reply #1 carrying learnaiasia.com deep link!
    """
    post = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        return {"ok": False, "error": "Draft not found"}

    settings = get_settings(conn)
    user_id = (settings.get("threads_user_id") or "").strip()
    token = (settings.get("threads_access_token") or "").strip()
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    now_iso = now_hkt_iso()

    # Hybrid cadence: Tue(1)/Thu(3)/Sat(5) attach 9:16 Reel video when file exists; Mon/Wed/Fri/Sun stay pure text
    from db import now_hkt
    weekday = now_hkt().weekday()
    lid = post["lesson_id"] or 0
    base_dir = os.path.dirname(os.path.abspath(__file__))
    reel_rel = f"/static/social/reels/lesson-{lid}-reel.mp4"
    has_reel = bool(lid and os.path.isfile(os.path.join(base_dir, reel_rel.lstrip("/"))))
    use_video = has_reel and (weekday in (1, 3, 5))

    if user_id and token:
        try:
            topic_tag = (post["threads_topic_tag"] or "").strip().lstrip("#")
            used_format = "TEXT"
            container_id = ""

            if use_video:
                try:
                    payload_v = {
                        "media_type": "VIDEO",
                        "video_url": f"{site_url}{reel_rel}",
                        "text": post["caption_zh"],
                        "access_token": token,
                    }
                    if topic_tag:
                        payload_v["topic_tag"] = topic_tag[:50]
                    req_v = urllib.request.Request(
                        f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads",
                        data=urllib.parse.urlencode(payload_v).encode("utf-8"),
                        method="POST",
                    )
                    with urllib.request.urlopen(req_v, timeout=20) as rv:
                        dv = json.loads(rv.read().decode("utf-8"))
                    container_id = dv.get("id", "")
                    if container_id:
                        _wait_threads_container_ready(container_id, token, max_wait_sec=60)
                        used_format = "VIDEO"
                except Exception as v_exc:
                    print(f"[Threads Video Fallback to TEXT] post_id={post_id} err={v_exc}", flush=True)
                    container_id = ""

            if not container_id:
                payload1 = {"media_type": "TEXT", "text": post["caption_zh"], "access_token": token}
                if topic_tag:
                    payload1["topic_tag"] = topic_tag[:50]
                req1 = urllib.request.Request(
                    f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads",
                    data=urllib.parse.urlencode(payload1).encode("utf-8"),
                    method="POST",
                )
                with urllib.request.urlopen(req1, timeout=14) as r1:
                    d1 = json.loads(r1.read().decode("utf-8"))
                container_id = d1.get("id", "")
                if not container_id:
                    raise RuntimeError("Missing creation_id for main Thread post")
                used_format = "TEXT"

            req2 = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads_publish",
                data=urllib.parse.urlencode({"creation_id": container_id, "access_token": token}).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=14) as r2:
                d2 = json.loads(r2.read().decode("utf-8"))
            pub_id = d2.get("id", container_id)

            # Auto-Reply #1 with deep-link URL (avoids main-post reach suppression)
            reply_text = (post["threads_reply_zh"] or "").strip()
            reply_pub_id = ""
            if reply_text and pub_id:
                try:
                    req3 = urllib.request.Request(
                        f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads",
                        data=urllib.parse.urlencode(
                            {
                                "media_type": "TEXT",
                                "text": reply_text,
                                "reply_to_id": pub_id,
                                "access_token": token,
                            }
                        ).encode("utf-8"),
                        method="POST",
                    )
                    with urllib.request.urlopen(req3, timeout=14) as r3:
                        d3 = json.loads(r3.read().decode("utf-8"))
                    reply_cid = d3.get("id", "")
                    if reply_cid:
                        req4 = urllib.request.Request(
                            f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads_publish",
                            data=urllib.parse.urlencode({"creation_id": reply_cid, "access_token": token}).encode("utf-8"),
                            method="POST",
                        )
                        with urllib.request.urlopen(req4, timeout=14) as r4:
                            d4 = json.loads(r4.read().decode("utf-8"))
                        reply_pub_id = d4.get("id", reply_cid)
                except Exception:
                    pass

            permalink = f"https://www.threads.net/t/{pub_id}"
            conn.execute(
                "UPDATE threads_posts SET status = 'published', threads_container_id = ?, threads_permalink = ?, published_at = ? WHERE id = ?",
                (f"{pub_id}:{reply_pub_id}" if reply_pub_id else pub_id, permalink, now_iso, post_id),
            )
            conn.commit()
            return {"ok": True, "mode": f"meta_threads_api_{used_format.lower()}", "permalink": permalink, "reply_published": bool(reply_pub_id)}
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            print(f"[Meta Threads API Error] HTTP {exc.code}: {err_body}", flush=True)
            conn.execute("UPDATE threads_posts SET status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            return {"ok": False, "error": f"Meta Threads API HTTP {exc.code}: {err_body}"}
        except Exception as exc:
            conn.execute("UPDATE threads_posts SET status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            return {"ok": False, "error": f"Meta Threads API error: {exc}"}

    demo_permalink = f"https://www.threads.net/@learnaiasia/post/demo-{post_id}"
    conn.execute(
        "UPDATE threads_posts SET status = 'published', threads_container_id = ?, threads_permalink = ?, published_at = ? WHERE id = ?",
        (f"demo_{post_id}", demo_permalink, now_iso, post_id),
    )
    conn.commit()
    return {
        "ok": True,
        "mode": "preview_no_token",
        "permalink": demo_permalink,
        "message": "已標記 Threads 發佈（預覽模式；於「設定」填入 Meta Threads Token 即可真實自動直發！）",
    }


META_GRAPH_API_BASE = "https://graph.facebook.com/v27.0"


def _meta_graph_request(url: str, params: dict = None, method: str = "POST", step_label: str = "meta_api") -> dict:
    """Call Meta Graph API v27.0 (graph.facebook.com/v27.0) and log full JSON error body on HTTP 4xx/5xx."""
    data = urllib.parse.urlencode(params).encode("utf-8") if (params is not None and method == "POST") else None
    req_url = url
    if params is not None and method == "GET":
        sep = "&" if "?" in url else "?"
        req_url = f"{url}{sep}{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        req_url,
        data=data,
        headers={"User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            err_body = str(exc)
        print(
            f"[Meta IG API Error] step={step_label} HTTP {exc.code} url={url} body={err_body}",
            flush=True,
        )
        raise RuntimeError(f"HTTP {exc.code} ({step_label}): {err_body}") from exc


def _wait_ig_container_ready(container_id: str, ig_token: str, max_wait_sec: int = 75) -> None:
    """Poll container status_code on graph.facebook.com/v27.0 until FINISHED before calling media_publish."""
    deadline = time.time() + max_wait_sec
    while time.time() < deadline:
        info = _meta_graph_request(
            f"{META_GRAPH_API_BASE}/{urllib.parse.quote(container_id)}",
            params={"fields": "status_code,status", "access_token": ig_token},
            method="GET",
            step_label="check_container_status",
        )
        st = (info.get("status_code") or "").upper()
        if st in ("FINISHED", "PUBLISHED", ""):
            return
        if st in ("ERROR", "EXPIRED"):
            err_json = json.dumps(info, ensure_ascii=False)
            print(f"[Meta IG Container Error] container_id={container_id} body={err_json}", flush=True)
            raise RuntimeError(f"IG container failed ({container_id}): {err_json}")
        time.sleep(3)


def publish_ig_carousel_via_api(conn, post_id: int) -> dict:
    """
    Publish daily Instagram content via Meta Instagram Graph API v27.0
    (Unified endpoint: https://graph.facebook.com/v27.0/ for SUAT EABCV...):
      - PRIMARY (Senior Marketing Reach Engine): Native 9:16 (1080x1920) Vertical Reel
        (`media_type=REELS`, `share_to_feed=true`) + Full SEO Caption & Hashtags
      - FALLBACK (if a brand-new lesson has no 9:16 Reel MP4 yet): 3-Slide 4:5 JPEG Carousel
    """
    post = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        return {"ok": False, "error": "Draft not found"}

    settings = get_settings(conn)
    ig_user_id = (settings.get("ig_user_id") or "").strip()
    ig_token = (settings.get("ig_access_token") or "").strip()
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    now_iso = now_hkt_iso()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    lid = post["lesson_id"] or 0
    reel_rel = f"/static/social/reels/lesson-{lid}-reel.mp4"
    has_reel = bool(lid and os.path.isfile(os.path.join(base_dir, reel_rel.lstrip("/"))))

    if ig_user_id and ig_token and has_reel:
        try:
            reel_url = f"{site_url}{reel_rel}"
            reel_params = {
                "media_type": "REELS",
                "video_url": reel_url,
                "caption": (post["ig_caption_zh"] or "")[:2180],
                "share_to_feed": "true",
                "access_token": ig_token,
            }
            dr = _meta_graph_request(
                f"{META_GRAPH_API_BASE}/{urllib.parse.quote(ig_user_id)}/media",
                params=reel_params,
                method="POST",
                step_label="create_ig_reel",
            )
            reel_cid = dr.get("id", "")
            if not reel_cid:
                raise RuntimeError(f"Missing Reel container ID from Instagram API: {json.dumps(dr, ensure_ascii=False)}")

            _wait_ig_container_ready(reel_cid, ig_token, max_wait_sec=75)

            dpub = _meta_graph_request(
                f"{META_GRAPH_API_BASE}/{urllib.parse.quote(ig_user_id)}/media_publish",
                params={"creation_id": reel_cid, "access_token": ig_token},
                method="POST",
                step_label="publish_ig_reel",
            )
            media_id = dpub.get("id", reel_cid)
            permalink = "https://www.instagram.com/learnaiasia/"
            conn.execute(
                "UPDATE threads_posts SET ig_status = 'published', ig_media_id = ?, ig_permalink = ?, ig_published_at = ? WHERE id = ?",
                (media_id, permalink, now_iso, post_id),
            )
            conn.commit()
            return {
                "ok": True,
                "mode": "meta_ig_reel_v27",
                "media_id": media_id,
                "permalink": permalink,
                "message": "🎬 已透過 Instagram Graph API v27.0 成功發佈 9:16 豎屏 Reels 短片＋SEO 文案！",
            }
        except Exception as exc:
            err_msg = f"Meta Instagram Reel API error: {exc}"
            print(f"[IG Reel Publish Failed] post_id={post_id} {err_msg}", flush=True)
            conn.execute("UPDATE threads_posts SET ig_status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            return {"ok": False, "error": err_msg}

    slides = json.loads(post["ig_slides_json"] or "[]")

    # Ensure 1080x1350 JPEG files actually exist on this container (Meta IG Graph API requires JPEG, and Render container disk resets on redeploy!)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    def _slide_jpg_exists(sl_list):
        if len(sl_list) < 2:
            return False
        for s in sl_list:
            j = s.get("jpg") or ""
            if not j or not os.path.isfile(os.path.join(base_dir, j.lstrip("/"))):
                return False
        return True

    if not _slide_jpg_exists(slides):
        lesson_row = None
        if post["lesson_id"]:
            lesson_row = conn.execute("SELECT * FROM lessons WHERE id = ?", (post["lesson_id"],)).fetchone()
        if not lesson_row:
            lesson_row = conn.execute("SELECT * FROM lessons ORDER BY hot_score DESC LIMIT 1").fetchone()
        if lesson_row:
            slides = generate_ig_carousel_for_lesson(lesson_row)
            conn.execute(
                "UPDATE threads_posts SET ig_slides_json = ? WHERE id = ?",
                (json.dumps(slides, ensure_ascii=False), post_id),
            )
            conn.commit()

    img_urls = [f"{site_url}{s['jpg']}" for s in slides if s.get("jpg")]

    if ig_user_id and ig_token:
        if len(img_urls) < 2:
            return {
                "ok": False,
                "error": "IG Graph API 需要公開 HTTPS JPEG (.jpg) 輪播圖（請確認 Docker 已安裝 librsvg2-bin 與 python3-pil）。",
            }
        try:
            child_ids = []
            alt_text = (post["ig_alt_text_zh"] or "")[:950]
            for idx, img_url in enumerate(img_urls[:10], start=1):
                c_params = {
                    "image_url": img_url,
                    "is_carousel_item": "true",
                    "access_token": ig_token,
                }
                if alt_text:
                    c_params["alt_text"] = alt_text
                dc = _meta_graph_request(
                    f"{META_GRAPH_API_BASE}/{urllib.parse.quote(ig_user_id)}/media",
                    params=c_params,
                    method="POST",
                    step_label=f"create_child_{idx}",
                )
                cid = dc.get("id", "")
                if not cid:
                    raise RuntimeError(f"Missing child carousel container ID from Instagram API: {json.dumps(dc, ensure_ascii=False)}")
                child_ids.append(cid)

            parent_params = {
                "media_type": "CAROUSEL",
                "children": ",".join(child_ids),
                "caption": (post["ig_caption_zh"] or "")[:2180],
                "access_token": ig_token,
            }
            dp = _meta_graph_request(
                f"{META_GRAPH_API_BASE}/{urllib.parse.quote(ig_user_id)}/media",
                params=parent_params,
                method="POST",
                step_label="create_carousel_parent",
            )
            parent_id = dp.get("id", "")
            if not parent_id:
                raise RuntimeError(f"Missing parent carousel container ID from Instagram API: {json.dumps(dp, ensure_ascii=False)}")

            _wait_ig_container_ready(parent_id, ig_token)

            dpub = _meta_graph_request(
                f"{META_GRAPH_API_BASE}/{urllib.parse.quote(ig_user_id)}/media_publish",
                params={"creation_id": parent_id, "access_token": ig_token},
                method="POST",
                step_label="media_publish",
            )
            media_id = dpub.get("id", parent_id)
            permalink = "https://www.instagram.com/learnaiasia/"
            conn.execute(
                "UPDATE threads_posts SET ig_status = 'published', ig_media_id = ?, ig_permalink = ?, ig_published_at = ? WHERE id = ?",
                (media_id, permalink, now_iso, post_id),
            )
            conn.commit()
            return {"ok": True, "mode": "meta_ig_api_v27", "media_id": media_id, "permalink": permalink}
        except Exception as exc:
            err_msg = f"Meta Instagram API error: {exc}"
            print(f"[IG Publish Failed] post_id={post_id} {err_msg}", flush=True)
            conn.execute("UPDATE threads_posts SET ig_status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            return {"ok": False, "error": err_msg}

    demo_ig_link = "https://www.instagram.com/learnaiasia/"
    conn.execute(
        "UPDATE threads_posts SET ig_status = 'published', ig_media_id = ?, ig_permalink = ?, ig_published_at = ? WHERE id = ?",
        (f"demo_ig_{post_id}", demo_ig_link, now_iso, post_id),
    )
    conn.commit()
    return {
        "ok": True,
        "mode": "preview_no_token",
        "permalink": demo_ig_link,
        "message": "已標記 IG 發佈（預覽模式；於「設定」填入 Instagram Business Account ID 與 Access Token 即可 08:00 真實自動發 3 頁 PNG 輪播！）",
    }


def _preferred_promo_track_today() -> str:
    """
    Daily 1-post dual-track cadence (Hong Kong Time):
    - Mon (0), Wed (2), Fri (4): 'work' main dish + 'life' crossover bonus
    - Tue (1), Thu (3), Sat (5), Sun (6): 'life' main dish + 'work' crossover bonus
    """
    return "work" if now_hkt().weekday() in (0, 2, 4) else "life"


def _select_next_promo_lesson(conn, target_track: str = ""):
    """
    30-day non-repeating topic rotation across all AI tools with Mon/Wed/Fri Work & Tue/Thu/Sat/Sun Life cadence:
    - Prefers `target_track` ('work' or 'life')
    - Excludes lessons promoted within the last 30 days
    - Prefers a different AI tool than the most recent post for channel variety
    """
    preferred_track = target_track or _preferred_promo_track_today()
    recent_rows = conn.execute(
        """
        SELECT tp.lesson_id, l.ai_tool
        FROM threads_posts tp
        LEFT JOIN lessons l ON l.id = tp.lesson_id
        WHERE tp.scheduled_date_hkt >= date('now', '-30 days')
        ORDER BY tp.id DESC
        """
    ).fetchall()
    recent_ids = [r["lesson_id"] for r in recent_rows if r["lesson_id"]]
    last_tool = recent_rows[0]["ai_tool"] if recent_rows else ""

    if recent_ids:
        placeholders = ",".join("?" for _ in recent_ids)
        # 1) Preferred track + different tool + not promoted in 30d
        row = conn.execute(
            f"""
            SELECT * FROM lessons
            WHERE content_track = ? AND id NOT IN ({placeholders}) AND ai_tool != ?
            ORDER BY is_hot DESC, hot_score DESC, published_date DESC
            LIMIT 1
            """,
            (preferred_track, *recent_ids, last_tool),
        ).fetchone()
        if row:
            return row
        # 2) Preferred track + not promoted in 30d
        row = conn.execute(
            f"""
            SELECT * FROM lessons
            WHERE content_track = ? AND id NOT IN ({placeholders})
            ORDER BY is_hot DESC, hot_score DESC, published_date DESC
            LIMIT 1
            """,
            (preferred_track, *recent_ids),
        ).fetchone()
        if row:
            return row
        # 3) Any track + different tool + not promoted in 30d
        row = conn.execute(
            f"""
            SELECT * FROM lessons
            WHERE id NOT IN ({placeholders}) AND ai_tool != ?
            ORDER BY is_hot DESC, hot_score DESC, published_date DESC
            LIMIT 1
            """,
            (*recent_ids, last_tool),
        ).fetchone()
        if row:
            return row
        row = conn.execute(
            f"""
            SELECT * FROM lessons
            WHERE id NOT IN ({placeholders})
            ORDER BY is_hot DESC, hot_score DESC, published_date DESC
            LIMIT 1
            """,
            tuple(recent_ids),
        ).fetchone()
        if row:
            return row

    # Fallback: least recently promoted in preferred track, then overall
    row = conn.execute(
        """
        SELECT l.* FROM lessons l
        LEFT JOIN (
            SELECT lesson_id, MAX(id) AS last_tp_id FROM threads_posts GROUP BY lesson_id
        ) tp ON tp.lesson_id = l.id
        WHERE l.content_track = ?
        ORDER BY COALESCE(tp.last_tp_id, 0) ASC, l.hot_score DESC
        LIMIT 1
        """,
        (preferred_track,),
    ).fetchone()
    if row:
        return row

    return conn.execute(
        """
        SELECT l.* FROM lessons l
        LEFT JOIN (
            SELECT lesson_id, MAX(id) AS last_tp_id FROM threads_posts GROUP BY lesson_id
        ) tp ON tp.lesson_id = l.id
        ORDER BY COALESCE(tp.last_tp_id, 0) ASC, l.hot_score DESC
        LIMIT 1
        """
    ).fetchone()


def _select_crossover_bonus_lesson(conn, main_track: str, exclude_id: int):
    """Pick 1 high-appeal lesson from the opposite track ('life' <-> 'work') for the natural crossover teaser."""
    other_track = "life" if main_track == "work" else "work"
    return conn.execute(
        """
        SELECT id, title_zh, ai_tool, content_track
        FROM lessons
        WHERE content_track = ? AND id != ?
        ORDER BY is_hot DESC, hot_score DESC, published_date DESC
        LIMIT 1
        """,
        (other_track, exclude_id),
    ).fetchone()


def _clean_hk_step(step_text: str) -> str:
    """Strip redundant '第 1 步：' prefixes so numbered 01/02/03 lines read crisp and natural."""
    s = (step_text or "").strip()
    s = re.sub(r"^(?:第\s*[1-9一二三四五]\s*步|Step\s*\d+)[:：\.\s\-]*", "", s, flags=re.IGNORECASE)
    return s.strip()


def _build_social_package(lesson_row, site_url: str, bonus_lesson=None, include_pro_offer=None) -> dict:
    """
    Hong Kong Daily 08:00 Single-Post Dual-Track Copy Engine:
    - Voice: 70% authentic HK Cantonese colloquial + 30% clean written Chinese (smart colleague tone, zero corporate fluff)
    - Structure: 1 focused main dish (Mon/Wed/Fri Work, Tue/Thu/Sat/Sun Life) + 1 natural crossover bonus teaser
    - Conversion: 80% genuine actionable value in post + 20% copy-paste Prompt kept on learnaiasia.com
    - Dual-Track Offer Policy:
        * Mon–Sat (weekday 0–5): 100% pure-free CTA (zero price mention) to maximize reach, saves & CTR
        * Sunday (weekday 6): Transparent HK coffee-price trial CTA (1st month US$1 ~ HK$8, then US$4.99/mo, cancel anytime)
    - Threads: 2-part anti-throttling thread (Main post = 0 links; Reply #1 = direct UTM deep link)
    - Instagram: 9:16 Reels / Carousel HK Social SEO caption (first 125 chars keyword-rich + Save CTA + 5 HK hashtags) + SEO Alt Text
    """
    if include_pro_offer is None:
        include_pro_offer = now_hkt().weekday() == 6  # Sunday only
    lid = lesson_row["id"]
    tool = (lesson_row["ai_tool"] or "chatgpt").lower()
    tool_disp = {
        "chatgpt": "ChatGPT",
        "gemini": "Gemini",
        "claude": "Claude",
        "antigravity": "Antigravity",
        "muse": "Meta Muse",
    }.get(tool, tool.upper())
    track = (lesson_row["content_track"] if "content_track" in lesson_row.keys() else "") or "work"
    is_life = track == "life"

    profs = json.loads(lesson_row["professions"] or "[]")
    prof_zh_map = {
        "accounting_fin": "會計金融",
        "admin_hr": "行政HR",
        "mgmt_consult": "管理顧問",
        "it_eng": "IT工程師",
        "mkt_sales": "營銷銷售",
        "design_media": "設計媒體",
        "legal_gov": "法律公職",
        "edu_train": "教育培訓",
        "healthcare": "醫療保健",
        "ops_property": "地產物流",
        "student": "大學生",
    }
    audience_zh = "、".join([prof_zh_map.get(p, "香港打工仔") for p in profs[:2]]) or "香港打工仔"
    steps_zh = [_clean_hk_step(s) for s in json.loads(lesson_row["steps_zh"] or "[]") if (s or "").strip()]
    steps_en = [_clean_hk_step(s) for s in json.loads(lesson_row["steps_en"] or "[]") if (s or "").strip()]
    tips_zh = json.loads(lesson_row["tips_zh"] or "[]")

    threads_steps_zh = "\n".join([f"▸ 0{i}. {s}" for i, s in enumerate(steps_zh[:3], 1)]) or f"▸ 01. {lesson_row['summary_zh']}"
    ig_steps_zh = "\n".join([f"0{i}. {s}" for i, s in enumerate(steps_zh[:3], 1)]) or f"01. {lesson_row['summary_zh']}"
    bullets_en = "\n".join([f"0{i}. {s}" for i, s in enumerate(steps_en[:3], 1)]) or f"01. {lesson_row['summary_en']}"

    bonus_title = ""
    if bonus_lesson:
        try:
            raw_bt = (bonus_lesson["title_zh"] or "").strip()
            bonus_title = raw_bt if len(raw_bt) <= 36 else (raw_bt[:34].rstrip("！!，,：: ") + "…")
        except Exception:
            bonus_title = ""

    if is_life:
        open_hooks_hk = [
            f"平時搞呢啲生活瑣事係咪成日睇到眼花？其實用 {tool_disp} 3 分鐘就幫你拆掂。",
            f"唔好以為 AI 淨係返工先用得著，尋日試咗用 {tool_disp} 處理呢件生活煩惱，真係慳返唔少時間同冤枉錢。",
            f"講真，日常生活中好多煩嘢唔使自己逐個網頁慢慢格價或者估，用 {tool_disp} 咁問法快好多：",
        ]
        hook_hk = open_hooks_hk[lid % len(open_hooks_hk)]
        if bonus_title:
            crossover_hk = f"除咗日常生活煩惱，網站仲整理好晒香港打工仔返工用嘅 AI 技巧（好似《{bonus_title}》）。"
        else:
            crossover_hk = "除咗日常生活煩惱，網站入面仲整理好晒香港打工仔返工用嘅 Excel、電郵同簡報 AI 技巧。"
        engage_q = "你平時放工或者放假，最想用 AI 幫你搞掂邊件生活煩事（去旅行、理財定煮飯）？留言講下，下次幫你拆埋👇"
        ig_opener = f"{lesson_row['title_zh']}｜先 Save 低，遲下實用到 📌"
        ig_hashtags = f"#LearnAIAsia #香港AI教學 #AI生活應用 #香港打工仔 #{tool_disp}教學"
        topic_tag = "AI生活應用"
    else:
        open_hooks_hk = [
            f"講真，返工仲每日人手慢慢搞重複嘢，真係太蝕底。尋日試咗用 {tool_disp} 處理呢樣，原本半粒鐘而家 3 分鐘搞掂：",
            f"各位做{audience_zh}嘅同事，呢招 {tool_disp} 用法真係要記低，唔使再做到頭暈眼花先收工：",
            f"其實好多人用 {tool_disp} 覺得唔夠準，只係爭咗幾個關鍵步驟。試下咁樣同佢講，即刻似多咗個醒目助手：",
        ]
        hook_hk = open_hooks_hk[lid % len(open_hooks_hk)]
        if bonus_title:
            crossover_hk = f"其實 AI 唔止返工幫到手，放工生活都一樣用得著（網站仲有整理埋《{bonus_title}》）。"
        else:
            crossover_hk = "其實 AI 唔止返工幫到手，放工 plan 日本自由行、計信用卡回贈或者睇租約都一樣用得著。"
        work_questions = {
            "chatgpt": "你返工最想即刻外判俾 AI 搞掂邊樣重複嘢？留言講下，睇下邊樣最多人中伏👇",
            "claude": "你覺得 Claude 寫出嚟嘅文同分析係咪少啲「AI 味」？留言分享下你平時點用👇",
            "gemini": "返工成日用 Google Workspace 嘅同事舉手，呢招你試過未？留言傾下👇",
            "antigravity": "如果可以叫 AI 自動幫你跑晒每日重複步驟，你最想交邊項工作俾佢？留言講下👇",
            "muse": "你最想用 Meta Muse 幫你搞掂返工定放工邊件煩事？留言話我知👇",
        }
        engage_q = work_questions.get(tool, "你返工最想用 AI 幫你慳返邊段時間？留言話我知👇")
        ig_opener = f"返工慳時間必學｜{lesson_row['title_zh']}，先 Save 低遲下一定用得著 📌"
        ig_hashtags = f"#LearnAIAsia #香港打工仔 #香港AI教學 #{tool_disp}教學 #AI生活應用"
        topic_tag = f"{tool_disp}教學"

    deep_link_threads = f"{site_url.rstrip('/')}/?lesson={lid}&utm_source=threads&utm_medium=reply1"

    threads_main_zh = (
        f"{hook_hk}\n\n"
        f"今日重點｜{lesson_row['title_zh']}\n\n"
        f"{threads_steps_zh}\n\n"
        f"{crossover_hk}\n\n"
        f"{engage_q}"
    )

    if include_pro_offer:
        threads_reply_zh = (
            f"完整可以直接一鍵複製嘅中英文 Prompt 範本＋實操示範放晒喺呢度👇\n"
            f"{deep_link_threads}\n\n"
            f"網站免費註冊每日可以睇 3 條＋免費睇晒 AI 101問；想全站任睇＋朝早 8 點提你＋用客製 AI 問答，"
            f"Pro 首月 US$1（約 HK$8）試晒成個月，啱用先由次月按正價 US$4.99/月（一杯咖啡價錢）續訂，唔啱隨時一鍵取消。"
        )
        threads_reply_en = (
            f"Full copy-paste prompt template + walkthrough right here 👇\n"
            f"{deep_link_threads}\n\n"
            f"Free to browse (3 playbooks/day + all 101 AI guides for work & daily life). "
            f"Want unlimited access + 8 AM alerts + Custom AI Q&A? Try Pro for US$1 your first month, then US$4.99/mo (cancel anytime)."
        )
        ig_footer_zh = (
            f"👉 完整一鍵即抄 Prompt 指令＋示範短片，撳主頁 Bio 連結（learnaiasia.com）免費拎！\n"
            f"免費註冊每日睇 3 條＋免費 AI 101問；想全站任睇＋每日 08:00 提你＋用客製 AI 問答，"
            f"Pro 首月 US$1（約 HK$8）試晒成個月，啱用先由次月按正價 US$4.99/月（一杯咖啡價錢）續訂，唔啱隨時一鍵取消。\n\n"
        )
        ig_footer_en = (
            f"👉 Tap the link in bio (learnaiasia.com) for the full copy-paste prompt & walkthrough.\n"
            f"Updated daily 08:00 HKT · Free 3/day + AI 101 · Pro US$1 first month, then US$4.99/mo (cancel anytime).\n\n"
        )
    else:
        threads_reply_zh = (
            f"完整可以直接一鍵複製嘅中英文 Prompt 範本＋實操示範放晒喺呢度👇\n"
            f"{deep_link_threads}\n\n"
            f"網站免費入去就拎到（免費註冊每日睇 3 條＋免費睇晒 AI 101問，返工工具同生活攻略都有），快啲 Save 低備用！"
        )
        threads_reply_en = (
            f"Full copy-paste prompt template + walkthrough right here 👇\n"
            f"{deep_link_threads}\n\n"
            f"Free to grab on our site (free account gets 3 playbooks/day + all 101 AI guides for work & daily life) — bookmark it for later!"
        )
        ig_footer_zh = (
            f"👉 完整一鍵即抄 Prompt 指令＋示範短片，撳主頁 Bio 連結（learnaiasia.com）免費拎！\n"
            f"每日朝早 08:00 自動更新，免費註冊每日睇 3 條＋免費睇晒 AI 101問（返工工具同生活攻略都齊）。\n\n"
        )
        ig_footer_en = (
            f"👉 Tap the link in bio (learnaiasia.com) for the full copy-paste prompt & walkthrough.\n"
            f"Updated daily at 08:00 HKT · Free account gets 3 playbooks/day + all 101 AI guides for work & daily life.\n\n"
        )

    threads_main_en = (
        f"Still spending 30 minutes doing this manually? {tool_disp} handles it in 3 minutes.\n\n"
        f"{lesson_row['title_en']}\n\n"
        f"{bullets_en}\n\n"
        f"Works for both workday productivity and everyday life planning — which task would you hand off to AI first? 👇"
    )

    tip_line = f"\n避坑位：{tips_zh[0]}\n" if tips_zh else ""
    ig_caption_zh = (
        f"{ig_opener}\n\n"
        f"{lesson_row['summary_zh']}\n\n"
        f"3 分鐘實操重點：\n{ig_steps_zh}\n"
        f"{tip_line}\n"
        f"{crossover_hk}\n\n"
        f"{ig_footer_zh}"
        f"{ig_hashtags}"
    )
    ig_caption_en = (
        f"[{tool_disp}] {lesson_row['title_en']} — Save this for later 📌\n\n"
        f"{lesson_row['summary_en']}\n\n"
        f"3-minute workflow:\n{bullets_en}\n\n"
        f"{ig_footer_en}"
        f"#LearnAIAsia #{tool_disp}Tips #AIProductivity #EverydayAI #WorkSmarter"
    )

    ig_alt_zh = (
        f"Learn AI Asia 香港 {tool_disp} {'生活應用' if is_life else '職場實戰'}教學：{lesson_row['title_zh']}。"
        f"包含 3 步實操流程與一鍵複製 Prompt 示範，涵蓋返工工具與日常生活 AI 應用，來源網站 learnaiasia.com。"
    )
    ig_alt_en = (
        f"Learn AI Asia {tool_disp} guide: {lesson_row['title_en']}. "
        f"Step-by-step AI workflow and copy-paste prompt preview from learnaiasia.com."
    )

    return {
        "threads_main_zh": threads_main_zh,
        "threads_reply_zh": threads_reply_zh,
        "threads_main_en": threads_main_en,
        "threads_reply_en": threads_reply_en,
        "threads_topic_tag": topic_tag,
        "ig_caption_zh": ig_caption_zh,
        "ig_caption_en": ig_caption_en,
        "ig_alt_text_zh": ig_alt_zh,
        "ig_alt_text_en": ig_alt_en,
    }


def generate_daily_threads_draft(conn, lesson_row=None, auto_publish: bool = True) -> int:
    """
    Create the single daily 08:00 HKT Dual-Platform Social Package (strictly 1/day when auto_publish=True):
      - Mon/Wed/Fri: Work main dish + Life crossover teaser
      - Tue/Thu/Sat/Sun: Life main dish + Work crossover teaser
      - Threads 2-part Thread (0-link HK colloquial main post + deep-link Reply #1)
      - Instagram 9:16 Reels / 3-slide 4:5 Carousel + HK Social SEO Caption & Alt Text
    """
    today = today_hkt_str()
    now_iso = now_hkt_iso()
    settings = get_settings(conn)
    site_url = settings.get("site_domain") or "https://learnaiasia.com"

    # Enforce strictly 1 daily post per HKT date; if today's row already exists as 'draft',
    # still attempt auto-publish for whichever platform hasn't published yet (never re-publishing 'published' or spamming 'failed').
    if auto_publish and lesson_row is None:
        existing_today = conn.execute(
            "SELECT id, status, ig_status FROM threads_posts WHERE scheduled_date_hkt = ? ORDER BY id DESC LIMIT 1",
            (today,),
        ).fetchone()
        if existing_today:
            pid = existing_today["id"]
            if (
                existing_today["status"] == "draft"
                and settings.get("threads_auto_publish") == "1"
                and (settings.get("threads_user_id") or "").strip()
                and (settings.get("threads_access_token") or "").strip()
            ):
                publish_threads_post_via_api(conn, pid)
            if (
                existing_today["ig_status"] == "draft"
                and settings.get("ig_auto_publish") == "1"
                and (settings.get("ig_user_id") or "").strip()
                and (settings.get("ig_access_token") or "").strip()
            ):
                publish_ig_carousel_via_api(conn, pid)
            return pid

    if lesson_row is None:
        lesson_row = _select_next_promo_lesson(conn)
    if not lesson_row:
        return 0

    main_track = (lesson_row["content_track"] if "content_track" in lesson_row.keys() else "") or "work"
    bonus_lesson = _select_crossover_bonus_lesson(conn, main_track, lesson_row["id"])
    pkg = _build_social_package(lesson_row, site_url, bonus_lesson=bonus_lesson)
    slides = generate_ig_carousel_for_lesson(lesson_row)

    cur = conn.execute(
        """
        INSERT INTO threads_posts (
            lesson_id, scheduled_date_hkt, caption_zh, caption_en,
            threads_reply_zh, threads_reply_en, threads_topic_tag,
            ig_caption_zh, ig_caption_en, ig_alt_text_zh, ig_alt_text_en, ig_slides_json,
            ig_status, cover_image, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?, 'draft', ?)
        """,
        (
            lesson_row["id"],
            today,
            pkg["threads_main_zh"],
            pkg["threads_main_en"],
            pkg["threads_reply_zh"],
            pkg["threads_reply_en"],
            pkg["threads_topic_tag"],
            pkg["ig_caption_zh"],
            pkg["ig_caption_en"],
            pkg["ig_alt_text_zh"],
            pkg["ig_alt_text_en"],
            json.dumps(slides, ensure_ascii=False),
            lesson_row["cover_image"],
            now_iso,
        ),
    )
    post_id = cur.lastrowid
    conn.commit()

    if auto_publish:
        if settings.get("threads_auto_publish") == "1" and (settings.get("threads_user_id") or "").strip() and (settings.get("threads_access_token") or "").strip():
            publish_threads_post_via_api(conn, post_id)
        if settings.get("ig_auto_publish") == "1" and (settings.get("ig_user_id") or "").strip() and (settings.get("ig_access_token") or "").strip():
            publish_ig_carousel_via_api(conn, post_id)

    return post_id


def build_8am_digest_email(conn, display_name: str = "會員") -> tuple:
    """Build a crisp branded Learn AI Asia 08:00 HKT morning digest email (subject, html_body, plain_text)."""
    from html import escape as html_esc

    settings = get_settings(conn)
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    today = today_hkt_str()
    top_lessons = conn.execute(
        "SELECT id, ai_tool, title_zh, summary_zh, steps_zh, hot_score, is_hot FROM lessons ORDER BY is_hot DESC, hot_score DESC LIMIT 3"
    ).fetchall()
    top_hot = top_lessons[0] if top_lessons else None
    hot_title_zh = top_hot["title_zh"] if top_hot else "今日精選 AI 實戰教學"
    hot_url = f"{site_url}/?lesson={top_hot['id']}&utm_source=email_8am" if top_hot else site_url

    cards_html = []
    plain_lines = [
        f"早安 {display_name}！今日（{today}）香港時間 08:00 Learn AI Asia 每日 AI 精選已更新：",
        "",
    ]
    for idx, l in enumerate(top_lessons, 1):
        l_url = f"{site_url}/?lesson={l['id']}&utm_source=email_8am"
        badge = "🔥 熱門" if l["is_hot"] else "✨ 精選"
        cards_html.append(
            f'<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:14px;padding:16px 18px;margin-bottom:12px;">'
            f'<div style="font-size:12px;font-weight:700;color:#0f766e;margin-bottom:6px;">{badge} · {html_esc((l["ai_tool"] or "").upper())}</div>'
            f'<div style="font-size:16px;font-weight:800;color:#0f172a;margin-bottom:6px;">{idx}. {html_esc(l["title_zh"])}</div>'
            f'<div style="font-size:13.5px;color:#475569;line-height:1.6;margin-bottom:10px;">{html_esc(l["summary_zh"])}</div>'
            f'<a href="{html_esc(l_url)}" style="display:inline-block;background:#0f172a;color:#fef08a;font-size:12.5px;font-weight:700;padding:8px 14px;border-radius:999px;text-decoration:none;">立即閱讀＋複製 Prompt →</a>'
            f"</div>"
        )
        plain_lines.append(f"{idx}. [{(l['ai_tool'] or '').upper()}] {l['title_zh']}")
        plain_lines.append(f"   {l['summary_zh']}")
        plain_lines.append(f"   直達閱讀：{l_url}\n")

    plain_lines.append(f"立即前往網站：{site_url}")
    plain_lines.append("— Learn AI Asia（每日香港時間 08:00 自動更新）")

    subject = f"☀️ 早上 8 點 Learn AI Asia 每日精選｜{hot_title_zh}"
    html_body = f"""
    <div style="font-family:-apple-system,BlinkMacSystemFont,'Noto Sans TC',sans-serif;max-width:600px;margin:0 auto;background:#f6f5f0;padding:24px 18px;color:#0f172a;">
      <div style="background:#0f172a;color:#ffffff;border-radius:18px;padding:22px 24px;margin-bottom:18px;">
        <div style="font-size:12px;font-weight:800;color:#34d399;letter-spacing:0.06em;">LEARN AI ASIA · DAILY 08:00 HKT BRIEFING</div>
        <h2 style="margin:8px 0 6px;font-size:21px;line-height:1.35;">☀️ 早安 {html_esc(display_name)}！今日 08:00 AI 職場實戰已上架</h2>
        <p style="margin:0;font-size:13.5px;color:#cbd5e1;">今日（{html_esc(today)}）精選 3 篇高互動 AI 技巧、即抄 Prompt 與 YouTube 教學：</p>
      </div>
      {"".join(cards_html)}
      <div style="text-align:center;margin:22px 0 12px;">
        <a href="{html_esc(hot_url)}" style="display:inline-block;background:linear-gradient(135deg,#0f766e,#10b981);color:#ffffff;font-size:15px;font-weight:800;padding:13px 28px;border-radius:999px;text-decoration:none;">立即前往 Learn AI Asia 閱讀今日全部筆記</a>
      </div>
      <div style="text-align:center;font-size:12px;color:#64748b;margin-top:14px;">
        Learn AI Asia (learnaiasia.com) · 免費會員每日 3 條＋熱門 · Pro 首月 US$1 試用（其後每月 US$4.99，可隨時取消）
      </div>
    </div>
    """
    return subject, html_body, "\n".join(plain_lines)


def send_test_8am_email(conn, to_email: str, display_name: str = "Admin") -> dict:
    """Immediately send a simulated 08:00 HKT briefing email to `to_email` using Resend API."""
    settings = get_settings(conn)
    resend_key = (settings.get("resend_api_key") or "").strip()
    email_from = (settings.get("email_from") or "Learn AI Asia Daily <daily@learnaiasia.com>").strip()
    if not resend_key:
        return {
            "ok": False,
            "error": "尚未設定 Resend API Key！請先於「⚙️ 金流·AI·API設定」填入 Resend API Key（re_...，免費每月 3,000 封）並儲存後再試。",
        }
    subj, html_body, _ = build_8am_digest_email(conn, display_name)
    status = _send_resend_email(resend_key, email_from, to_email, subj, html_body)
    if status == "sent":
        return {"ok": True, "status": status, "to": to_email, "subject": subj}
    return {"ok": False, "error": f"Resend 寄送失敗（{status}），請檢查 Resend API Key 及寄件人網域設定（若未驗證網域可暫用 onboarding@resend.dev）。"}


def dispatch_daily_reminders(conn, lesson_count: int) -> int:
    """Queue & optionally email daily 08:00 HKT reminders for Pro Subscribed members only."""
    today = today_hkt_str()
    now_iso = now_hkt_iso()
    settings = get_settings(conn)
    resend_key = (settings.get("resend_api_key") or "").strip()
    email_from = settings.get("email_from") or "Learn AI Asia Daily <daily@learnaiasia.com>"

    users = conn.execute(
        "SELECT id, email, display_name, preferred_lang FROM users WHERE role = 'member' AND tier = 'subscribed' AND daily_reminder = 1"
    ).fetchall()
    queued = 0
    for u in users:
        exists = conn.execute(
            "SELECT id FROM reminder_logs WHERE user_id = ? AND reminder_date_hkt = ?",
            (u["id"], today),
        ).fetchone()
        if exists:
            continue

        email_status = "queued_in_app_and_push"
        if resend_key:
            subj, html_body, _ = build_8am_digest_email(conn, u["display_name"])
            email_status = _send_resend_email(resend_key, email_from, u["email"], subj, html_body)

        conn.execute(
            """
            INSERT OR IGNORE INTO reminder_logs (user_id, reminder_date_hkt, lesson_count, channel, email_status, is_read, created_at)
            VALUES (?, ?, ?, 'in_app_email_push', ?, 0, ?)
            """,
            (u["id"], today, max(lesson_count, 1), email_status, now_iso),
        )
        queued += 1
    return queued


def _strip_html(text: str) -> str:
    clean = re.sub(r"<[^>]+>", " ", text or "")
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def _parse_rss_or_atom(xml_bytes: bytes, max_items: int = 4) -> list:
    """Zero-dependency RSS 2.0 & Atom feed parser returning [{title, summary}]."""
    items = []
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return items

    # RSS 2.0 <item>
    for el in root.findall(".//item")[:max_items]:
        title = (el.findtext("title") or "").strip()
        desc = _strip_html(el.findtext("description") or "")
        if title:
            items.append({"title": title, "summary": desc[:400]})
    if items:
        return items

    # Atom <entry> (handles default namespaces)
    for el in root.iter():
        if el.tag.endswith("}entry") or el.tag == "entry":
            title = ""
            summary = ""
            for child in el:
                if child.tag.endswith("}title") or child.tag == "title":
                    title = (child.text or "").strip()
                elif child.tag.endswith("}summary") or child.tag == "summary" or child.tag.endswith("}content") or child.tag == "content":
                    if not summary:
                        summary = _strip_html(child.text or "")
            if title:
                items.append({"title": title, "summary": summary[:400]})
            if len(items) >= max_items:
                break
    return items


def _fetch_live_candidates_from_open_feeds(conn) -> list:
    """
    Pull fresh top candidates from ALL enabled public RSS/Atom & JSON API feeds
    (Substack One Useful Thing, Ben's Bites, Simon Willison, OpenAI, Japan note.com,
    Zenn.dev, Google Workspace Blog, Hacker News, Reddit). Gracefully skips any
    unreachable/offline feed.
    """
    rows = conn.execute("SELECT * FROM content_sources WHERE enabled = 1").fetchall()
    raw_items = []
    ai_keywords = ("ai", "gpt", "chatgpt", "claude", "gemini", "antigravity", "muse", "prompt", "agent", "llm", "excel", "workflow", "生成ai", "人工智慧", "人工智能")

    for src in rows:
        url = (src["feed_url"] or "").strip()
        ftype = src["feed_type"]
        if not url or ftype not in ("rss", "json_api"):
            continue
        if "youtube.com/results" in url:
            continue

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; AI-learner-Collector/1.0; +https://learnaiasia.com)"},
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                payload = resp.read()

            if ftype == "json_api":
                data = json.loads(payload.decode("utf-8", errors="ignore"))
                if "hits" in data:  # Hacker News Algolia
                    for hit in (data.get("hits") or [])[:4]:
                        title = hit.get("title") or ""
                        if title:
                            pts = int(hit.get("points") or 150)
                            raw_items.append(
                                {
                                    "raw_title": title,
                                    "raw_text": title,
                                    "likes": pts,
                                    "comments": int(hit.get("num_comments") or 30),
                                    "shares": pts // 3 + 40,
                                    "origin": src["name"],
                                }
                            )
                elif isinstance(data.get("data"), dict) and "children" in data["data"]:  # Reddit JSON
                    for child in (data["data"].get("children") or [])[:4]:
                        d = child.get("data") or {}
                        title = d.get("title") or ""
                        if title:
                            ups = int(d.get("ups") or 200)
                            raw_items.append(
                                {
                                    "raw_title": title,
                                    "raw_text": f"{title}\n{(d.get('selftext') or '')[:500]}",
                                    "likes": ups,
                                    "comments": int(d.get("num_comments") or 40),
                                    "shares": int(d.get("num_crossposts") or 10) * 5 + 60,
                                    "origin": src["name"],
                                }
                            )
            elif ftype == "rss":
                parsed_entries = _parse_rss_or_atom(payload, max_items=3)
                # Editorial newsletters & curated AI blogs carry strong baseline authority
                base_likes = 1350 if src["code"].startswith(("substack_", "blog_")) else 950
                for idx, entry in enumerate(parsed_entries):
                    combined = f"{entry['title']} {entry['summary']}".lower()
                    if not any(kw in combined for kw in ai_keywords):
                        continue
                    raw_items.append(
                        {
                            "raw_title": entry["title"],
                            "raw_text": f"{entry['title']}\n{entry['summary']}",
                            "likes": base_likes - idx * 120,
                            "comments": 180 - idx * 20,
                            "shares": 310 - idx * 35,
                            "origin": src["name"],
                        }
                    )
        except Exception:
            continue
    return raw_items


def _is_valid_zh_content(title_zh: str, summary_zh: str = "") -> bool:
    """Strictly verify Traditional Chinese content has real CJK characters and ZERO Japanese/Korean or untranslated raw English stubs."""
    t = (title_zh or "").strip()
    s = (summary_zh or "").strip()
    combined = f"{t} {s}"
    # Reject Japanese Hiragana/Katakana or Korean Hangul contamination
    if re.search(r"[\u3040-\u30ff\uac00-\ud7af]", combined):
        return False
    # Reject known broken offline stub prefix wrapping untranslated English
    t_body = re.sub(r"^實戰精選[！!：:\s]*", "", t)
    t_cjk = len(re.findall(r"[\u4e00-\u9fff]", t_body))
    t_ascii = len(re.findall(r"[A-Za-z]", t_body))
    if t_cjk < 4:
        return False
    if t_ascii > 16 and t_cjk < (t_ascii * 0.25):
        return False
    if s:
        s_cjk = len(re.findall(r"[\u4e00-\u9fff]", s))
        s_ascii = len(re.findall(r"[A-Za-z]", s))
        if s_cjk < 6 or (s_ascii > 30 and s_cjk < (s_ascii * 0.22)):
            return False
    return True


def _ensure_cover_files(item_row) -> str:
    """Guarantee bespoke publish-ready ZH/SC/EN cover SVGs exist on disk for any draft or lesson."""
    try:
        from generate_covers import COVERS_DIR, render_dynamic_cover_for_lesson

        item = dict(item_row)
        tk = (item.get("topic_key") or "").strip()
        if not tk:
            return "/static/covers/zh/chatgpt-triro-5c-universal-prompt-formula.svg"
        for lang in ("zh", "sc", "en"):
            lang_dir = os.path.join(COVERS_DIR, lang)
            os.makedirs(lang_dir, exist_ok=True)
            out_path = os.path.join(lang_dir, f"{tk}.svg")
            if not os.path.isfile(out_path):
                svg_text = render_dynamic_cover_for_lesson(item, lang)
                with open(out_path, "w", encoding="utf-8") as cf:
                    cf.write(svg_text)
        return f"/static/covers/zh/{tk}.svg"
    except Exception:
        tk = (dict(item_row).get("topic_key") or "chatgpt-triro-5c-universal-prompt-formula").strip()
        return f"/static/covers/zh/{tk}.svg"


def rewrite_raw_post_to_draft(raw_text: str, ai_tool: str, professions: list, likes: int, comments: int, shares: int, origin_label: str, gemini_key: str = "") -> dict:
    """
    Convert pasted or fetched social post text into a publish-ready, source-hidden,
    100% translated Traditional Chinese (+ English) draft lesson.
    Uses Gemini API when configured (with env GEMINI_API_KEY fallback).
    """
    raw_text = (raw_text or "").strip()
    api_key = (gemini_key or os.environ.get("GEMINI_API_KEY") or "").strip()
    if api_key and raw_text:
        prompt = (
            "You are the chief editor of Learn AI Asia (learnaiasia.com). "
            "Read and understand the following raw AI tip/post (which may be in English, Japanese, Simplified Chinese, or any language). "
            "COMPLETELY HIDE and remove any source name, author handle, forum name, or URL. "
            "Translate and rewrite it into a publish-ready, beginner-friendly Hong Kong/Taiwan Traditional Chinese (繁體中文) "
            "AND natural English tutorial in strict JSON with keys: "
            "title_zh (pure Traditional Chinese, natural & practical, NO Japanese/Korean, NO raw English sentences), "
            "title_en, summary_zh (pure Traditional Chinese, 60-120 chars), summary_en, "
            "steps_zh (array of 3-4 clear Traditional Chinese action steps), steps_en (array of 3-4 strings), "
            "prompt_zh (ready-to-copy Traditional Chinese prompt template), prompt_en, "
            "tips_zh (array of 1-2 Traditional Chinese practical tips), tips_en (array of 1-2 strings), "
            "youtube_search_query.\n\n"
            f"Raw text:\n{raw_text[:3500]}"
        )
        body = json.dumps(
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
        ).encode("utf-8")
        for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={urllib.parse.quote(api_key)}"
                req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=20) as resp:
                    out = json.loads(resp.read().decode("utf-8"))
                    txt = out["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(txt)
                    if not _is_valid_zh_content(parsed.get("title_zh", ""), parsed.get("summary_zh", "")):
                        continue
                    slug = re.sub(r"[^a-z0-9]+", "-", (parsed.get("title_en") or "ai-tip").lower()).strip("-")[:45]
                    parsed["topic_key"] = f"{ai_tool}-{slug or 'guide'}"
                    parsed["ai_tool"] = ai_tool
                    parsed["professions"] = professions or ["admin_hr"]
                    parsed["source_likes"] = likes
                    parsed["source_comments"] = comments
                    parsed["source_shares"] = shares
                    parsed["internal_origin"] = origin_label
                    parsed["cover_image"] = f"/static/covers/zh/{parsed['topic_key']}.svg"
                    return parsed
            except Exception:
                continue

    # Clean offline / zero-API-key structured fallback (only valid if source text is ALREADY Traditional Chinese!)
    cleaned = re.sub(r"https?://\S+", "", raw_text)
    cleaned = re.sub(r"(?i)(reddit|lihkg|dcard|小紅書|知乎|ptt|threads|note\.com|來源|出處|轉載自)[:：]?\s*", "", cleaned).strip()
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    first_line = (lines[0] if lines else "實用 AI 工作流技巧整理")[:64]
    summary_body = " ".join(lines[1:3])[:180] if len(lines) > 1 else first_line
    slug = re.sub(r"[^a-z0-9]+", "-", first_line.lower()).strip("-")[:32] or f"tip-{abs(hash(first_line)) % 100000}"

    title_zh = first_line if len(first_line) >= 12 else f"實用 AI 技巧：{first_line}"
    translation_failed = not _is_valid_zh_content(title_zh, summary_body)

    return {
        "topic_key": f"{ai_tool}-{slug}",
        "ai_tool": ai_tool,
        "professions": professions or ["admin_hr"],
        "difficulty": "beginner",
        "title_zh": title_zh,
        "title_en": f"Practical {ai_tool.upper()} Guide: {first_line[:52]}",
        "summary_zh": summary_body,
        "summary_en": f"Actionable step-by-step {ai_tool.upper()} workflow distilled for daily productivity.",
        "steps_zh": [
            f"第 1 步：打開 {ai_tool.upper()} 並先設定清楚你的工作角色與目標背景。",
            f"第 2 步：套用重點操作：{summary_body[:110]}",
            "第 3 步：要求輸出結構化表格或清單，快速檢查後直接應用於日常任務。"
        ],
        "steps_en": [
            f"Step 1: Open {ai_tool.upper()} and set your exact role and task context first.",
            "Step 2: Apply the core prompt structure below with 3–5 anonymized sample inputs.",
            "Step 3: Request structured output (table or bullet checklist) and review before use."
        ],
        "prompt_zh": f"請擔任資深領域專家，協助我完成以下任務：{first_line}\n背景資料：[貼上你的資料]\n請用最簡潔實用的步驟與結構化格式輸出。",
        "prompt_en": f"Act as a domain expert and help me execute: {first_line}\nContext: [Paste your anonymized context]\nRespond in a crisp, structured, actionable format.",
        "tips_zh": ["可於審批前在後台微調步驟細節，並貼上相關 YouTube 教學連結。"],
        "tips_en": ["Fine-tune the prompt placeholders before publishing to match your audience."],
        "source_likes": likes,
        "source_comments": comments,
        "source_shares": shares,
        "youtube_search_query": f"{ai_tool} tutorial workflow tips",
        "youtube_title_zh": f"{ai_tool.upper()} 相關實戰教學影片",
        "youtube_title_en": f"{ai_tool.upper()} Practical Workflow Tutorial",
        "youtube_channel": "YouTube Tutorial Picks",
        "internal_origin": origin_label,
        "_translation_failed": translation_failed,
    }


def enqueue_draft_lesson(conn, item: dict) -> tuple[int, str]:
    """
    Insert a candidate into `draft_lessons` (admin approval queue) instead of directly publishing.
    Detects whether approving it will merge into an existing lesson.
    """
    today = today_hkt_str()
    now_iso = now_hkt_iso()
    settings = get_settings(conn)
    hot_threshold = int(settings.get("hot_threshold") or HOT_SCORE_THRESHOLD)

    # Check if already pending in queue
    dup_pending = conn.execute(
        "SELECT id FROM draft_lessons WHERE topic_key = ? AND status = 'pending' LIMIT 1",
        (item["topic_key"],),
    ).fetchone()
    if dup_pending:
        return dup_pending["id"], "already_pending"

    # Check if similar/identical topic already exists in published lessons (merge notice for editor)
    will_merge = ""
    existing = conn.execute("SELECT title_zh FROM lessons WHERE topic_key = ?", (item["topic_key"],)).fetchone()
    if existing:
        will_merge = existing["title_zh"]
    else:
        incoming_tokens = _tokenize(f"{item['title_en']} {item['title_zh']} {item['topic_key']}")
        for cand in conn.execute("SELECT title_zh, title_en, topic_key FROM lessons WHERE ai_tool = ?", (item["ai_tool"],)).fetchall():
            if _jaccard(incoming_tokens, _tokenize(f"{cand['title_en']} {cand['title_zh']} {cand['topic_key']}")) >= 0.55:
                will_merge = cand["title_zh"]
                break

    likes = int(item.get("source_likes", 800))
    comments = int(item.get("source_comments", 120))
    shares = int(item.get("source_shares", 200))
    hot_score = compute_hot_score(likes, comments, shares)
    is_hot = 1 if hot_score >= hot_threshold else 0

    # Always give every draft its OWN unique publish-ready Traditional Chinese cover SVG on disk!
    content_track = item.get("content_track") or classify_content_track(
        item["topic_key"], item.get("title_zh", ""), item.get("summary_zh", ""), ""
    )
    cover_candidate = _ensure_cover_files(
        {
            "topic_key": item["topic_key"],
            "ai_tool": item["ai_tool"],
            "title_zh": item["title_zh"],
            "title_en": item.get("title_en", ""),
            "summary_zh": item.get("summary_zh", ""),
            "summary_en": item.get("summary_en", ""),
            "is_hot": is_hot,
        }
    )

    cur = conn.execute(
        """
        INSERT INTO draft_lessons (
            topic_key, ai_tool, professions, difficulty, content_track,
            title_zh, title_en, summary_zh, summary_en,
            steps_zh, steps_en, prompt_zh, prompt_en,
            tips_zh, tips_en, cover_image,
            source_likes, source_comments, source_shares, hot_score, is_hot,
            youtube_video_id, youtube_title_zh, youtube_title_en, youtube_channel, youtube_search_query,
            internal_origin, will_merge_with, status, collected_date_hkt, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
        """,
        (
            item["topic_key"],
            item["ai_tool"],
            json.dumps(item.get("professions", ["admin_hr"])),
            item.get("difficulty", "beginner"),
            content_track,
            item["title_zh"],
            item["title_en"],
            item.get("summary_zh", ""),
            item.get("summary_en", ""),
            json.dumps(item.get("steps_zh", []), ensure_ascii=False),
            json.dumps(item.get("steps_en", []), ensure_ascii=False),
            item.get("prompt_zh", ""),
            item.get("prompt_en", ""),
            json.dumps(item.get("tips_zh", []), ensure_ascii=False),
            json.dumps(item.get("tips_en", []), ensure_ascii=False),
            cover_candidate,
            likes,
            comments,
            shares,
            hot_score,
            is_hot,
            item.get("youtube_video_id", ""),
            item.get("youtube_title_zh", ""),
            item.get("youtube_title_en", ""),
            item.get("youtube_channel", ""),
            item.get("youtube_search_query", ""),
            item.get("internal_origin", "全區精選整理"),
            will_merge,
            today,
            now_iso,
        ),
    )
    conn.commit()
    return cur.lastrowid, "queued"


def approve_draft_lesson(conn, draft_id: int, trigger_side_effects: bool = True) -> dict:
    """Approve a pending draft -> publish (or merge) into public `lessons` WITHOUT any source attribution!"""
    d = conn.execute("SELECT * FROM draft_lessons WHERE id = ?", (draft_id,)).fetchone()
    if not d:
        return {"ok": False, "error": "Draft not found"}

    # Deliberately omit `internal_origin` so external sources stay 100% hidden!
    item = {
        "topic_key": d["topic_key"],
        "ai_tool": d["ai_tool"],
        "professions": json.loads(d["professions"] or '["admin_hr"]'),
        "difficulty": d["difficulty"],
        "content_track": (d["content_track"] if "content_track" in d.keys() else "") or classify_content_track(
            d["topic_key"], d["title_zh"], d["summary_zh"], ""
        ),
        "title_zh": d["title_zh"],
        "title_en": d["title_en"],
        "summary_zh": d["summary_zh"],
        "summary_en": d["summary_en"],
        "steps_zh": json.loads(d["steps_zh"] or "[]"),
        "steps_en": json.loads(d["steps_en"] or "[]"),
        "prompt_zh": d["prompt_zh"],
        "prompt_en": d["prompt_en"],
        "tips_zh": json.loads(d["tips_zh"] or "[]"),
        "tips_en": json.loads(d["tips_en"] or "[]"),
        "cover_image": d["cover_image"],
        "source_likes": d["source_likes"],
        "source_comments": d["source_comments"],
        "source_shares": d["source_shares"],
        "is_hot": bool(d["is_hot"]),
        "youtube_video_id": d["youtube_video_id"],
        "youtube_title_zh": d["youtube_title_zh"],
        "youtube_title_en": d["youtube_title_en"],
        "youtube_channel": d["youtube_channel"],
        "youtube_search_query": d["youtube_search_query"],
    }
    outcome = upsert_or_merge_lesson(conn, item, today_hkt_str())
    conn.execute(
        "UPDATE draft_lessons SET status = 'approved', reviewed_at = ? WHERE id = ?",
        (now_hkt_iso(), draft_id),
    )
    reminders_queued = 0
    threads_id = 0
    if trigger_side_effects:
        reminders_queued = dispatch_daily_reminders(conn, 1)
        lesson_row = conn.execute("SELECT * FROM lessons WHERE topic_key = ?", (d["topic_key"],)).fetchone()
        threads_id = generate_daily_threads_draft(conn, lesson_row) if lesson_row else 0
    conn.commit()
    return {"ok": True, "outcome": outcome, "reminders_queued": reminders_queued, "threads_id": threads_id}


def repair_untranslated_and_duplicate_lessons(conn) -> dict:
    """
    Automatic self-healing migration on boot:
    1) Detects and removes any untranslated English/Japanese RSS auto-stub lessons (e.g., 2026-12-28 broken stubs)
       and replaces them with authentic, 100% pure Traditional Chinese + English curated lessons.
    2) Fixes any duplicate/shared fallback cover_image so EVERY lesson uses its own unique topic-matched cover path.
    """
    removed_bad = 0
    replaced_dates = []
    rows = conn.execute("SELECT id, topic_key, title_zh, summary_zh, cover_image, published_date FROM lessons").fetchall()
    for r in rows:
        if not _is_valid_zh_content(r["title_zh"], r["summary_zh"]):
            replaced_dates.append(r["published_date"] or today_hkt_str())
            conn.execute("DELETE FROM lessons WHERE id = ?", (r["id"],))
            conn.execute("DELETE FROM draft_lessons WHERE topic_key = ?", (r["topic_key"],))
            removed_bad += 1

    # Also purge ANY untranslated drafts (pending, approved, or rejected) so Admin NEVER shows raw foreign-language drafts!
    fixed_covers = 0
    for dr in conn.execute("SELECT id, topic_key, ai_tool, title_zh, title_en, summary_zh, summary_en, is_hot, cover_image FROM draft_lessons").fetchall():
        if not _is_valid_zh_content(dr["title_zh"], dr["summary_zh"]):
            conn.execute("DELETE FROM draft_lessons WHERE id = ?", (dr["id"],))
            removed_bad += 1
        else:
            expected_dr_cover = _ensure_cover_files(dr)
            if dr["cover_image"] != expected_dr_cover:
                conn.execute("UPDATE draft_lessons SET cover_image = ? WHERE id = ?", (expected_dr_cover, dr["id"]))
                fixed_covers += 1

    # Ensure every remaining lesson points to its OWN unique topic cover (zero shared generic covers!)
    for r in conn.execute("SELECT id, topic_key, ai_tool, title_zh, title_en, summary_zh, summary_en, is_hot, cover_image FROM lessons").fetchall():
        expected = _ensure_cover_files(r)
        if r["cover_image"] != expected:
            conn.execute("UPDATE lessons SET cover_image = ? WHERE id = ?", (expected, r["id"]))
            fixed_covers += 1

    # Replace any removed bad lessons with authentic pure-ZH/EN lessons from DAILY_INCOMING_QUEUE
    restored = 0
    if removed_bad > 0:
        target_date = replaced_dates[0] if replaced_dates else today_hkt_str()
        for item in DAILY_INCOMING_QUEUE:
            if restored >= max(removed_bad, 3):
                break
            exists = conn.execute("SELECT id FROM lessons WHERE topic_key = ?", (item["topic_key"],)).fetchone()
            if exists:
                continue
            item_copy = dict(item)
            item_copy["cover_image"] = f"/static/covers/zh/{item['topic_key']}.svg"
            upsert_or_merge_lesson(conn, item_copy, target_date)
            restored += 1

    conn.commit()
    return {"removed_bad": removed_bad, "restored": restored, "fixed_covers": fixed_covers}


def run_daily_update(triggered_by: str = "scheduler_0800_hkt", max_new_per_run: int = 3) -> dict:
    """
    Daily 08:00 HKT Auto-Collector & Auto-Publisher:
    - Live foreign-language RSS feeds are ONLY used when GEMINI_API_KEY is configured AND pass strict
      Traditional Chinese translation validation (`_is_valid_zh_content`) — NEVER publishing raw English/Japanese!
    - Remaining daily slots pull from our 100% hand-crafted pure ZH + EN curated pool with unique topic covers.
    - When `auto_publish_daily_lessons == '1'` (DEFAULT ON), automatically publishes straight onto learnaiasia.com.
    """
    init_db()
    conn = get_conn()
    today = today_hkt_str()
    settings = get_settings(conn)
    draft_limit = int(settings.get("daily_draft_limit") or max_new_per_run or 3)
    auto_publish = (settings.get("auto_publish_daily_lessons") or "1") == "1"
    gemini_key = (settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()

    queued_count = 0
    queued_draft_ids = []
    merge_candidates = 0

    # 0. Harvest real everyday-life Threads questions -> synthesize & publish directly onto learnaiasia.com!
    threads_harvest_published = 0
    try:
        from threads_harvester import run_threads_question_harvest

        th_res = run_threads_question_harvest(conn, force_publish=False)
        threads_harvest_published = int(th_res.get("published") or 0)
    except Exception as th_exc:
        print(f"[daily_updater] threads_harvester warning: {th_exc}", flush=True)

    # 1. Fetch live open RSS/Atom & JSON feeds ONLY when Gemini API key can genuinely translate into pure ZH + EN!
    if gemini_key:
        try:
            live_raw = _fetch_live_candidates_from_open_feeds(conn)
            if live_raw:
                live_raw.sort(key=lambda x: compute_hot_score(x["likes"], x["comments"], x["shares"]), reverse=True)
                for r in live_raw:
                    if queued_count >= draft_limit:
                        break
                    low = r["raw_title"].lower()
                    ai_guess = "muse" if "muse" in low else "claude" if "claude" in low else "gemini" if "gemini" in low else "antigravity" if "antigravity" in low else "chatgpt"
                    prof_guess = ["it_eng"] if any(w in low for w in ("code", "sql", "agent", "mcp", "cli", "github", "python")) else ["student", "admin_hr"]
                    draft_item = rewrite_raw_post_to_draft(
                        r.get("raw_text") or r["raw_title"], ai_guess, prof_guess, r["likes"], r["comments"], r["shares"], r["origin"], gemini_key
                    )
                    # Strict translation purity gate: NEVER accept untranslated English/Japanese into ZH!
                    if not _is_valid_zh_content(draft_item.get("title_zh", ""), draft_item.get("summary_zh", "")):
                        continue
                    already_handled = conn.execute(
                        "SELECT id FROM draft_lessons WHERE topic_key = ? AND status IN ('pending', 'approved')",
                        (draft_item["topic_key"],),
                    ).fetchone()
                    if already_handled:
                        continue
                    did, st = enqueue_draft_lesson(conn, draft_item)
                    if st == "queued":
                        queued_count += 1
                        queued_draft_ids.append(did)
        except Exception as live_exc:
            print(f"[daily_updater] live RSS collector warning: {live_exc}", flush=True)

    # 2. Fill remaining slots up to top 2-3 hottest picks from curated multi-region pool
    try:
        ranked_pool = sorted(
            DAILY_INCOMING_QUEUE,
            key=lambda x: compute_hot_score(x.get("source_likes", 0), x.get("source_comments", 0), x.get("source_shares", 0)),
            reverse=True,
        )
        for item in ranked_pool:
            if queued_count >= draft_limit:
                break
            already_published = conn.execute(
                "SELECT id FROM lessons WHERE topic_key = ?", (item["topic_key"],)
            ).fetchone()
            already_handled = conn.execute(
                "SELECT id FROM draft_lessons WHERE topic_key = ? AND status IN ('pending', 'approved')",
                (item["topic_key"],),
            ).fetchone()
            if already_handled:
                continue
            if already_published and merge_candidates >= 1:
                continue
            did, st = enqueue_draft_lesson(conn, item)
            if st == "queued":
                queued_count += 1
                queued_draft_ids.append(did)
                if already_published:
                    merge_candidates += 1
    except Exception as pool_exc:
        print(f"[daily_updater] curated pool warning: {pool_exc}", flush=True)

    # 3. Auto-publish directly to the live website (`lessons`) when auto_publish_daily_lessons is ON
    published_added = 0
    published_merged = 0
    if auto_publish:
        pending_ids = [
            r["id"]
            for r in conn.execute("SELECT id FROM draft_lessons WHERE status = 'pending' ORDER BY id ASC").fetchall()
        ]
        for did in pending_ids:
            res = approve_draft_lesson(conn, did, trigger_side_effects=False)
            if res.get("ok"):
                if res.get("outcome") == "merged":
                    published_merged += 1
                else:
                    published_added += 1

    reminders_queued = dispatch_daily_reminders(conn, max(published_added + published_merged + threads_harvest_published, queued_count, 1))
    threads_draft_id = generate_daily_threads_draft(conn)

    total_new_pub = published_added + threads_harvest_published
    if auto_publish:
        notes = (
            f"08:00 HKT 已自動發佈 {total_new_pub} 篇新教學（含 {threads_harvest_published} 篇 Threads 生活提問）＋ 合併 {published_merged} 篇至 learnaiasia.com，"
            f"派發 {reminders_queued} 則 Pro 提醒，並生成社群推廣 #{threads_draft_id}。"
        )
    else:
        notes = (
            f"08:00 HKT 已發佈 {threads_harvest_published} 篇 Threads 生活提問 ＋ 送入 {queued_count} 篇高熱度待審批草稿"
            f"（合併候選 {merge_candidates} 篇），派發 {reminders_queued} 則 Pro 提醒，並生成社群推廣 #{threads_draft_id}。"
        )
    conn.execute(
        """
        INSERT INTO sync_logs (run_date_hkt, triggered_by, lessons_added, lessons_merged, reminders_queued, status, notes, created_at)
        VALUES (?, ?, ?, ?, ?, 'success', ?, ?)
        """,
        (today, triggered_by, total_new_pub if auto_publish else queued_count, published_merged if auto_publish else merge_candidates, reminders_queued, notes, now_hkt_iso()),
    )
    conn.commit()
    conn.close()
    return {
        "run_date_hkt": today,
        "triggered_by": triggered_by,
        "auto_published": auto_publish,
        "threads_harvest_published": threads_harvest_published,
        "drafts_queued": queued_count,
        "lessons_added": total_new_pub if auto_publish else queued_count,
        "lessons_merged": published_merged if auto_publish else merge_candidates,
        "reminders_queued": reminders_queued,
        "threads_draft_id": threads_draft_id,
        "notes": notes,
    }


if __name__ == "__main__":
    result = run_daily_update(triggered_by="cli")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0)
