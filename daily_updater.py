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
    enforce_deepseek_hot_cap,
    get_conn,
    get_settings,
    init_db,
    log_automation_event,
    now_hkt,
    now_hkt_iso,
    today_hkt_str,
)
from generate_social_cards import (
    find_existing_reel_path,
    generate_ig_carousel_for_lesson,
    generate_reel_mp4_for_lesson,
    generate_xhs_carousel_for_lesson,
    get_social_storage_dir,
)
from zh_convert import to_simplified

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
    # === 2026-12-30+ Live-Researched 1-Week Blockbuster Work Pack (10 New Playbooks) ===
    {
        "topic_key": "claude-year-end-appraisal-salary-raise-star",
        "ai_tool": "claude",
        "professions": ["admin_hr", "accounting_fin", "mkt_sales", "mgmt_consult", "it_eng", "ops_property"],
        "difficulty": "beginner",
        "source_likes": 2450,
        "source_comments": 520,
        "source_shares": 788,
        "title_zh": "跨年 Appraisal 必救！用 Claude 把一年流水帳變成「老細點頭加人工」STAR 量化自評表",
        "title_en": "Ace Your Year-End Appraisal: Turn Daily Tasks into a Raise-Worthy STAR Review with Claude",
        "summary_zh": "年尾寫 Appraisal 只交流水帳好易蝕底！用「商業價值翻譯＋STAR 量化」指令，把執 Excel、跟單、帶新人等日常工作升級成管理層一眼睇明嘅績效成果，順手預埋加薪談判重點。",
        "summary_en": "Writing a year-end self-review that reads like a chore list leaves money on the table. Use this Claude STAR framework to translate routine tasks into business impact and prepare calm raise talking points.",
        "steps_zh": [
            "第 1 步：花 3 分鐘列出你今年做過嘅 6–8 件實事（唔使修飾，直接寫白話流水帳，記得刪去公司機密數字）。",
            "第 2 步：把清單貼入 Claude 並套用下方指令，指定用「香港外資／大型企業管理層角度」重寫成中英雙語 STAR 戰績。",
            "第 3 步：針對你最想爭取嘅目標（升職／加人工／轉組），要求 Claude 順手寫出 3 句見老細時唔亢唔卑嘅面談開場白。"
        ],
        "steps_en": [
            "Step 1: Jot down 6–8 raw things you accomplished this year in plain notes (anonymize sensitive company numbers).",
            "Step 2: Paste into Claude with the executive STAR prompt below to convert chores into measurable outcomes.",
            "Step 3: Review the 3 concise raise/promotion talking points tailored for your 1-on-1 appraisal meeting."
        ],
        "prompt_zh": """請擔任熟悉香港企業文化的資深 HR 總監與管理顧問。
我今年實際做過的工作（白話流水帳，已脫敏）：
1. [例如：重新整理部門 Excel 報表流程，減少同事入錯數]
2. [例如：跟進 5 個重點客戶／供應商，全年零延誤交付]
3. [例如：主動引入 AI 指令範本幫團隊慳返整理會議紀錄時間]
我的職位與目標：[例如：高級主任，想爭取升職或加薪 10%]

請幫我輸出：
1. 【高分自評 STAR 戰績（英文商務版＋繁中摘要版）】每點用強動詞開頭，突顯效率提升、風險控制與主動性（如缺實際數字請用 `[填入約數%]` 標示）
2. 【來年 3 大工作目標（OKR 寫法）】讓主管覺得你有清晰規劃與領導潛力
3. 【1-on-1 談加薪 3 句自然講法】零卑微、以事實與貢獻說話。""",
        "prompt_en": """Act as a senior HR director and executive performance coach.
My raw list of accomplishments this year (anonymized):
1. [e.g. Rebuilt department Excel tracker, reducing manual input errors]
2. [e.g. Managed 5 key accounts/vendors with zero missed deadlines]
3. [e.g. Introduced AI prompt templates saving weekly reporting hours]
Role & Goal: [e.g. Senior Executive aiming for promotion or 10% raise]

Deliver:
1. [STAR Self-Review Bullets] Action-verb driven, impact-focused bullets (flag missing figures with `[insert %]`)
2. [Next-Year Top 3 OKRs] Framing proactive ownership and leadership readiness
3. [3 Calm 1-on-1 Talking Points] Fact-based phrasing for discussing compensation confidently.""",
        "tips_zh": [
            "千祈唔好照抄空泛字眼（例如 hard-working、synergy），改用具體「節省時數／錯誤率下降／準時交付率」最能說服老細。",
            "寫完後順手存成個人戰績庫，無論留低爭取加薪定下年轉工改 CV 都即刻用得著！"
        ],
        "tips_en": [
            "Cut vague adjectives like 'hard-working' or 'synergy'—replace with hours saved, error reduction, or on-time delivery rates.",
            "Keep your finished STAR bullets in a personal brag doc for future promotions or CV updates."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude 寫出高分年終 Appraisal 自評與加薪策略",
        "youtube_title_en": "Write a High-Impact Year-End Self-Review with Claude AI",
        "youtube_channel": "YouTube Career AI Picks",
        "youtube_search_query": "Claude AI performance review appraisal STAR salary negotiation",
        "internal_origin": "HK Workplace Year-End Trend",
    },
    {
        "topic_key": "antigravity-multi-agent-mode-selector-swarm-skills",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "mgmt_consult", "design_media"],
        "difficulty": "intermediate",
        "source_likes": 2210,
        "source_comments": 470,
        "source_shares": 760,
        "title_zh": "Antigravity 實戰分流法：幾時用 Subagent、Workflow 定 Swarm 先最慳額度又唔走鐘？",
        "title_en": "Antigravity Multi-Agent Playbook: When to Use Subagents, Workflows, or Swarm Without Wasting Tokens",
        "summary_zh": "乜都開大型多代理反而又慢又易亂改檔案？拆解 2026 最實用「任務分級選模法」：單檔修 Bug 用 Subagent、重複審核寫成 Skill／Workflow、跨多檔並行開發先開 Swarm，效率直接翻倍！",
        "summary_en": "Running heavy multi-agent swarms on tiny fixes burns context and invites merge chaos. Learn the crisp Antigravity decision matrix matching task scope to Subagents, repeatable Skills/Workflows, or Swarm.",
        "steps_zh": [
            "第 1 步：落指令前先用 10 秒判斷任務範圍——只改 1–2 個檔案、定係需要同時掃描或修改超過 5 個模組？",
            "第 2 步：單點除錯或查資料直接派輕量 Subagent；每週都要重複做的檢查（如安全掃描、上線驗收）寫成固定 Skill／Workflow。",
            "第 3 步：跨前後端多檔案大改動時，先鎖定一份清晰 Plan Artifact 並切分每個 Worker 負責的檔案邊界，最後直接驗收 Diff 與截圖 Artifact。"
        ],
        "steps_en": [
            "Step 1: Spend 10 seconds sizing scope before prompting—1–2 files vs a 5+ module cross-cutting change.",
            "Step 2: Use focused Subagents for isolated bugs/research, and codify repeatable audits into reusable Agent Skills.",
            "Step 3: Reserve multi-worker Swarm mode for parallel file ownership with an upfront Plan Artifact, reviewing final diffs rather than micromanaging every step."
        ],
        "prompt_zh": """在動手修改任何程式碼之前，請先按以下「Antigravity 任務分流規格」幫我拆解這次需求：
需求目標：[簡述你想做的功能或修復的問題]

請先輸出計畫（暫勿寫扣，等我確認）：
1. 【範圍評估】會涉及哪幾個檔案？最適合單一主線、輕量 Subagent、固定 Workflow 還是多工並行？
2. 【風險與邊界】列出 2 個最容易改壞現有功能的連帶影響，以及不可觸碰的檔案清單
3. 【驗收標準（Harness）】說明完成後會用哪 2 個自動化指令或瀏覽器檢查來證明 100% 通過。""",
        "prompt_en": """Before editing any files, scope this task using our Antigravity execution matrix:
Objective: [Describe the feature or bug]

Output a concise Plan Artifact first (do not edit code yet):
1. [Scope & Mode] Exact files affected and whether single-turn, Subagent, reusable Skill, or parallel Swarm fits best
2. [Guardrails] Top 2 regression risks and files that must remain untouched
3. [Verification Harness] Exact commands or browser checks proving completion.""",
        "tips_zh": [
            "與其喺聊天視窗逐句盯實 AI 寫每一行，不如把精力放喺「先定好驗收標準（測試腳本＋檢查清單）」，事半功倍。",
            "如果見到 Agent 開始偏離方向或越改越複雜，即刻煞停重設清晰約束，永遠比硬救慳 5 倍時間！"
        ],
        "tips_en": [
            "Invest effort upfront in clear acceptance tests and artifact diffs instead of micromanaging chat turns.",
            "If an agent starts drifting into over-engineering, stop early and reset with tighter constraints."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Google Antigravity IDE 多代理工作流與 Skills 實戰指南",
        "youtube_title_en": "Mastering Google Antigravity Agents, Workflows & Skills",
        "youtube_channel": "YouTube Dev AI Picks",
        "youtube_search_query": "Google Antigravity IDE multi-agent workflow skills tutorial",
        "internal_origin": "Antigravity Developer Community",
    },
    {
        "topic_key": "chatgpt-deep-research-canvas-competitor-brief",
        "ai_tool": "chatgpt",
        "professions": ["mkt_sales", "mgmt_consult", "accounting_fin", "student"],
        "difficulty": "beginner",
        "source_likes": 2120,
        "source_comments": 440,
        "source_shares": 748,
        "title_zh": "ChatGPT「Deep Research＋Canvas」雙段工作流：10 分鐘交出顧問級市場競品簡報",
        "title_en": "The ChatGPT Deep Research + Canvas Pipeline: Executive Competitor Reports in 10 Minutes",
        "summary_zh": "做市場調研仲逐個網站開 30 個分頁抄資料？學會「Deep Research 先深度搜證 → 轉入 Canvas 分段精修」兩步法，唔止自動整合最新定價與客訴，仲可以劃選單段直接改成老細愛睇嘅簡報風格！",
        "summary_en": "Stop juggling 30 browser tabs for market research. Pair ChatGPT Deep Research with Canvas to synthesize live pricing and gaps, then polish individual sections side-by-side without regenerating the whole doc.",
        "steps_zh": [
            "第 1 步：啟動 Deep Research 前，先給出一張明確評分維度表（定價模型、獲客渠道、最大賣點、用家最常投訴缺點），避免它寫出空泛百科。",
            "第 2 步：等 Deep Research 交出附引用來源的完整報告後，切忌在普通對話框叫它「成篇重寫」——直接轉入 Canvas 協作模式。",
            "第 3 步：在 Canvas 內逐段反白，只針對核心結論做「縮短 50%」、「轉成管理層表格」或「加入我方切入機會」局部精修。"
        ],
        "steps_en": [
            "Step 1: Pre-seed Deep Research with a strict rubric (pricing tiers, acquisition channels, strengths, top customer complaints).",
            "Step 2: Once the cited report finishes, move it into ChatGPT Canvas instead of endlessly re-prompting in linear chat.",
            "Step 3: Highlight only specific sections in Canvas to tighten copy, build executive tables, and add strategic recommendations."
        ],
        "prompt_zh": """請啟動深度研究，針對「[填寫行業／產品類別，例如：香港及亞洲線上 AI 學習平台]」的 5 個主要競爭對手進行實戰對比分析。

請嚴格按以下欄位輸出結構化研究報告（每項結論須附帶資料依據）：
1. 【定價與變現矩陣】免費額度、月費／試用機制、最高轉換賣點
2. 【流量與獲客打法】主要依賴哪個社群平台（IG／Threads／YouTube／SEO）及爆款內容形式
3. 【真實用家痛點（Gap Analysis）】整理各對手最常被抱怨的 3 個不足之處
4. 【我方差異化切入建議】列出 3 個 30 天內可落地的反超行動。
完成報告後，請為我整理成適合放進 Canvas 分段編輯的管理層摘要格式。""",
        "prompt_en": """Run a structured competitor deep-dive on the top 5 players in [Industry / Product Niche].

Organize findings strictly by this rubric (with cited evidence):
1. [Pricing & Monetization Matrix] Free tier, trial/subscription model, primary upsell hook
2. [Acquisition Channels] Dominant growth channels and highest-performing content formats
3. [Customer Pain Points] Top 3 recurring user complaints or unmet needs across competitors
4. [30-Day Differentiation Playbook] Three actionable gaps we can win immediately.
Format cleanly for side-by-side editing in Canvas.""",
        "tips_zh": [
            "給 Deep Research 下指令時加上「只參考近 12 個月資料，並標註每個對手最新收費變動」，準確度大幅飆升。",
            "Canvas 最強之處係局部微調——反白一小段要求「轉為 3 點簡報金句」，完全唔會破壞其他已經滿意的段落！"
        ],
        "tips_en": [
            "Constrain Deep Research to the last 12 months so outdated pricing doesn't pollute your matrix.",
            "Highlight individual paragraphs in Canvas to adjust tone or length without disturbing approved sections."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "ChatGPT Deep Research 結合 Canvas 寫商業報告實戰",
        "youtube_title_en": "ChatGPT Deep Research + Canvas Workflow for Business Reports",
        "youtube_channel": "YouTube Strategy AI Picks",
        "youtube_search_query": "ChatGPT Deep Research Canvas workflow competitor analysis tutorial",
        "internal_origin": "Power User Office Workflow",
    },
    {
        "topic_key": "gemini-notebooklm-gems-golden-loop-workspace",
        "ai_tool": "gemini",
        "professions": ["admin_hr", "mgmt_consult", "legal_gov", "edu_train", "accounting_fin"],
        "difficulty": "beginner",
        "source_likes": 2010,
        "source_comments": 410,
        "source_shares": 742,
        "title_zh": "Gemini「NotebookLM＋自訂 Gem」黃金閉環：把公司 SOP 與報價表變 24 小時專屬部門顧問",
        "title_en": "The Gemini Golden Loop: Connect NotebookLM Knowledge Bases to Custom Gems & Google Workspace",
        "summary_zh": "每次問 AI 都要重新上傳十份公司 PDF？把所有手冊、報價規則同案例放進 NotebookLM，再掛載成專屬 Gemini Gem 並連動 Gmail／Docs，日後打一句就按公司鐵律零幻覺出稿！",
        "summary_en": "Stop re-uploading company SOPs every morning. Consolidate PDFs and playbooks in NotebookLM, attach that notebook directly to a specialized Gemini Gem, and output Workspace-ready docs and emails on demand.",
        "steps_zh": [
            "第 1 步：把同一個專案或部門的參考文件（SOP、報價準則、常見客訴 FAQ）集中放進一個 NotebookLM 筆記本。",
            "第 2 步：在 Gemini 建立一個專屬 Gem（例如「公司客服與報價顧問」），直接把剛才的 NotebookLM 掛載為知識來源。",
            "第 3 步：在 Gem 系統指令寫死輸出格式（例如「必須引用條文標題＋直接排出適合貼上 Gmail / Google Docs 的表格」），以後全隊一鍵共用！"
        ],
        "steps_en": [
            "Step 1: Group your team's core PDFs, pricing tables, and SOPs inside one clean NotebookLM notebook.",
            "Step 2: Create a focused Gemini Gem and attach that NotebookLM notebook as its grounded source.",
            "Step 3: Lock output templates in the Gem instructions (e.g. Gmail-ready reply + source citation) for instant daily reuse."
        ],
        "prompt_zh": """【貼入 Gemini 自訂 Gem 系統指令（System Instructions）】
角色定位：你是本公司專屬的「[部門名稱，例如：營運與客戶報價] 內部顧問」，所有回答必須嚴格依據我掛載的 NotebookLM 知識庫文件。

工作鐵律：
1. 每次回答必須優先查閱已掛載文件，並標明參考來源文件名稱；如文件內找不到答案，必須直接回覆「現有 SOP 未涵蓋，建議向主管確認」，嚴禁自行猜測。
2. 回答格式一律先給「2 句直接結論」，再附「可直接貼入 Gmail / Google Docs 的標準對外回覆草稿」。
3. 語氣保持香港專業商務繁體中文，簡潔有禮、不拖泥帶水。""",
        "prompt_en": """[Paste into Gemini Custom Gem System Instructions]
Role: You are our dedicated [Department] Advisor, strictly grounded in the attached NotebookLM knowledge base.

Operating Rules:
1. Base every answer strictly on the attached sources and cite the document title. If unspecified, state 'Not covered in current SOP—verify with lead' instead of guessing.
2. Structure outputs as: (a) 2-sentence executive answer, then (b) ready-to-send Gmail/Google Docs draft.
3. Keep tone crisp, courteous, and action-oriented.""",
        "tips_zh": [
            "不要把所有不相關檔案塞進同一個 Gem——按功能拆成「報價審核 Gem」、「會議紀錄 Gem」兩個細專才，準確度高好多。",
            "定期在 NotebookLM 刪走過期舊版價目表，就唔會出現 AI 錯引舊價錢的尷尬！"
        ],
        "tips_en": [
            "Build narrow micro-expert Gems (e.g. Pricing Gem vs Meeting Triage Gem) instead of one bloated catch-all bot.",
            "Prune outdated price sheets from NotebookLM quarterly so answers stay 100% current."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Gemini Gems 連動 NotebookLM 與 Google Workspace 完整工作流",
        "youtube_title_en": "Connect NotebookLM to Custom Gemini Gems for Workspace Productivity",
        "youtube_channel": "YouTube Workspace AI Picks",
        "youtube_search_query": "Google Gemini Gems NotebookLM Google Workspace workflow tutorial",
        "internal_origin": "Google Workspace Power Guide",
    },
    {
        "topic_key": "muse-agent-delegation-brief-approval-gate",
        "ai_tool": "muse",
        "professions": ["mgmt_consult", "mkt_sales", "ops_property", "admin_hr"],
        "difficulty": "beginner",
        "source_likes": 1950,
        "source_comments": 395,
        "source_shares": 729,
        "title_zh": "唔使再逐句湊 AI！用 Meta Muse「4 要素派工清單＋審批閘門」自動跑背景監控與彙整",
        "title_en": "Delegate Like a Manager: The 4-Part Meta Muse Brief & Approval Gate for Background Tasks",
        "summary_zh": "叫 AI 代理「幫我跟進呢件事」點解成日做到一鑊粥？學會 Meta Muse 專家必用「目標＋硬性預算邊界＋輸出成品格式＋強制確認閘門」四步派工法，放心交俾佢喺背景自動跑而又絕唔會越權！",
        "summary_en": "Vague instructions like 'handle this project' make autonomous agents spin in circles. Use this 4-part Meta Muse delegation brief—Objective, Hard Constraints, Artifact Format, and Mandatory Approval Gate—for safe background execution.",
        "steps_zh": [
            "第 1 步：初次使用 Meta Muse 連接外部服務時，先從「唯讀查資料與整理彙報」開始，切勿一開始就授權自動付款或自動群發訊息。",
            "第 2 步：用下方「4 要素派工公式」一次寫清預算上限、篩選條件、指定成品格式（例如對比表格）。",
            "第 3 步：結尾必定加上「審批閘門（Approval Gate）」——叫 Muse 完成整理後停喺度等你睇完點頭，先至執行下一步動作！"
        ],
        "steps_en": [
            "Step 1: Start Meta Muse integrations with read-only research and reporting before granting write or external messaging permissions.",
            "Step 2: Structure every brief with Objective + Hard Constraints + Output Format + Approval Gate.",
            "Step 3: Use recurring background checks so Muse pings you only when a price, metric, or deliverable hits your threshold."
        ],
        "prompt_zh": """請按以下「4 要素派工規格」為我執行背景整理任務：
1. 【任務目標】：[例如：搜集下月香港往返東京直航機票／或 3 間競品最新官網方案變動]
2. 【硬性限制】：[例如：預算必須低於 HK$4,000、只看直航或官方公布價錢、排除無明確日期資料]
3. 【指定成品】：將結果整理成一份清晰的對比表格（項目｜價格／重點｜優缺點｜直達連結），存檔供我檢視
4. 【強制審批閘門】：完成研究與表格後請立即暫停並向我匯報摘要，未經我明確回覆「批准執行」前，絕不可自行下單、填表或發送任何對外訊息。""",
        "prompt_en": """Execute this background task using my 4-part delegation brief:
1. [Objective]: [e.g. Compare direct HKG-TYO flights for next month / track 3 competitor pricing pages]
2. [Hard Constraints]: [e.g. Strictly under HK$4,000, verified official listings only]
3. [Deliverable Artifact]: Compile a clean comparison table (Option | Price/Specs | Pros & Cons | Verification Note)
4. [Mandatory Approval Gate]: Pause once the summary artifact is ready and wait for my explicit confirmation before booking, submitting forms, or messaging anyone.""",
        "tips_zh": [
            "把「一次性腦力激盪」同「長期背景監控任務」分開管理，查閱成品庫會清晰得多。",
            "永遠在交付對外前親自複核一次生成的表格數字，兼享自動化速度同零失誤安心感。"
        ],
        "tips_en": [
            "Keep one-off brainstorming separate from recurring background monitoring workflows.",
            "Always inspect generated artifacts before forwarding numbers externally."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "Meta Muse AI 代理派工與安全背景自動化實戰",
        "youtube_title_en": "Safe Delegation & Background Workflows with Meta Muse AI",
        "youtube_channel": "YouTube Agent AI Picks",
        "youtube_search_query": "Meta Muse AI agent workflow delegation automation tips",
        "internal_origin": "Meta Muse Practical Workflow",
    },
    {
        "topic_key": "claude-cowork-about-me-memory-morning-brief",
        "ai_tool": "claude",
        "professions": ["admin_hr", "mgmt_consult", "mkt_sales", "accounting_fin", "it_eng"],
        "difficulty": "beginner",
        "source_likes": 1910,
        "source_comments": 380,
        "source_shares": 714,
        "title_zh": "停止每次重複交代背景！建立 `about-me`＋`writing-rules` 記憶檔讓 Claude 秒懂你公司規格",
        "title_en": "Stop Repeating Context Every Morning: Build an about-me & writing-rules Pack for Claude",
        "summary_zh": "每次開新對話都要重講自己咩職位、公司咩口吻、唔准用邊啲字眼？參考頂尖職場用家做法，花 5 分鐘寫好 2 份輕量 Markdown 記憶檔放進 Claude Projects，從此每一份電郵同報告都似跟咗你 3 年嘅資深秘書！",
        "summary_en": "Tired of re-explaining your role, team hierarchy, and banned buzzwords in every new chat? Spend 5 minutes crafting two lightweight Markdown files (`about-me.md` and `writing-rules.md`) inside Claude Projects so every draft sounds unmistakably yours.",
        "steps_zh": [
            "第 1 步：用記事本建立第一份 `about-me.md`：寫低你的職位、常對接部門、常用語言（香港繁體＋商務英文）與核心目標。",
            "第 2 步：建立第二份 `writing-rules.md`：明確寫低「禁語清單」（例如唔好用「賦能／抓手／希望這封信找到你安好」）同你鍾意嘅排版結構。",
            "第 3 步：把兩份檔案上傳至 Claude Project 知識庫；日後收工前問一句「今次傾完有邊 2 條新規則值得寫返入記憶檔？」，越用越準！"
        ],
        "steps_en": [
            "Step 1: Create `about-me.md` summarizing your role, key stakeholders, language conventions, and recurring deliverables.",
            "Step 2: Create `writing-rules.md` listing banned clichés, preferred length limits, and formatting defaults.",
            "Step 3: Upload both into a Claude Project and run a quick retro prompt after big tasks to evolve your rules over time."
        ],
        "prompt_zh": """請幫我透過「一問一答」快速生成兩份專屬於我的職場 AI 記憶檔（`about-me.md` 與 `writing-rules.md`），方便日後放進 Claude Projects 長期共用。

請先不要直接寫文件，分 2 輪向我提問：
- 第 1 輪：問我 4 條關於我職位、日常最常寫嘅文件類型、受眾（老細／客戶／同事）嘅問題。
- 第 2 輪：我答完後，再幫我整理出：
  1. `about-me.md`（精簡背景規格，300 字內）
  2. `writing-rules.md`（香港自然商務語氣、嚴格字數上限、禁止 AI 官腔字眼清單）。""",
        "prompt_en": """Help me build two reusable context files (`about-me.md` and `writing-rules.md`) for my Claude Projects workspace.

Do not generate the files yet—interview me in 2 quick rounds:
- Round 1: Ask 4 sharp questions about my role, recurring deliverables, and primary audience.
- Round 2: After I answer, output two crisp Markdown files under 300 words each covering my context, tone standards, hard length limits, and banned AI clichés.""",
        "tips_zh": [
            "記憶檔貴精不貴長，每份保持 300–500 字內最有效，寫得太長反而會稀釋重點規則。",
            "同一套 `about-me.md` 同 `writing-rules.md` 亦可直接放進 ChatGPT Custom Instructions 或 Gemini Gem，一次寫好跨平台通用！"
        ],
        "tips_en": [
            "Keep each context file lean (300–500 words) so critical rules never get diluted.",
            "Reuse the exact same Markdown files across Claude Projects, ChatGPT Custom Instructions, and Gemini Gems."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude Projects 與記憶檔打造個人化職場 AI 助手",
        "youtube_title_en": "Build Persistent Context Files (about-me & writing-rules) for Claude",
        "youtube_channel": "YouTube Claude AI Picks",
        "youtube_search_query": "Claude Projects CLAUDE.md writing rules office workflow setup",
        "internal_origin": "Claude Power User Guide",
    },
    {
        "topic_key": "chatgpt-reverse-interview-adversarial-steelman",
        "ai_tool": "chatgpt",
        "professions": ["mgmt_consult", "mkt_sales", "admin_hr", "student", "it_eng"],
        "difficulty": "beginner",
        "source_likes": 1880,
        "source_comments": 360,
        "source_shares": 704,
        "title_zh": "唔識寫長 Prompt 點算？用「反向提問＋魔鬼辯護」兩招，叫 ChatGPT 自己問清需求兼抓漏",
        "title_en": "Stop Struggling with Long Prompts: The Reverse-Interview + Adversarial Review Technique",
        "summary_zh": "2026 頂尖用家已經唔再背死板長咒語！面對複雜企劃或商業決定，先叫 ChatGPT「唔好急住答，逐條反問我 5 條問題釐清背景」，出完方案再用「魔鬼辯護」叫佢狠批自己，思考深度即時高三班！",
        "summary_en": "Top AI users no longer memorize giant magic prompts. Use Reverse-Interviewing to let ChatGPT extract missing context first, then trigger an Adversarial Steelman critique to expose blind spots before your boss does.",
        "steps_zh": [
            "第 1 步：當你有個模糊大目標（例如想搞新活動、寫提案、轉型業務），唔好逼自己寫千字指令——先用下方「反向提問」起手。",
            "第 2 步：逐條回答 AI 問你的 4–5 條關鍵釐清問題，再讓它一次生成「保守穩陣版 vs 大膽創新版」兩套方案（Two-Draft Divergence）。",
            "第 3 步：選定方案後，立即補一句「魔鬼辯護」指令，逼 AI 扮演挑剔投資人或老細狠批 3 個致命漏洞，提早補鑊！"
        ],
        "steps_en": [
            "Step 1: When facing a messy goal, skip giant prompts and tell ChatGPT to ask clarifying questions one by one first.",
            "Step 2: Request two contrasting drafts—one safe/conventional and one bold/creative—to unlock real options.",
            "Step 3: Immediately run an adversarial critique asking ChatGPT to argue aggressively against its own plan."
        ],
        "prompt_zh": """【第一段：反向提問起手式】
我想完成這個目標：[用 1–2 句白話寫出你的想法，例如：下季想用有限預算提升香港客群回購率]。
請先不要直接寫方案！請像資深策略顧問一樣，先一次過問我 5 條最關鍵的釐清問題（例如預算、客群、限制），等我回答後，請分別交出「方案 A（穩陣低風險版）」與「方案 B（破格高回報版）」。

【第二段：出完方案後必追問嘅「魔鬼辯護」】
請現在切換成極度挑剔的審批總監／創投合夥人，狠批你剛才給出的方案：列出 3 個最有可能在執行時翻車的致命盲點，並給出對應低成本防範對策（每點不超過 2 句）。""",
        "prompt_en": """[Phase 1: Reverse-Interview Kickoff]
Goal: [Describe your rough objective in 1–2 sentences].
Do not write the plan yet. Ask me 5 sharp clarifying questions first. After I reply, produce two distinct drafts: Option A (safe/conventional) and Option B (bold/creative).

[Phase 2: Adversarial Steelman Follow-Up]
Now argue aggressively against your own proposal as a skeptical executive. Expose the top 3 failure modes and give one lean mitigation for each (max 2 lines per point).""",
        "tips_zh": [
            "提出限制時唔好寫「簡短啲」，改用硬數字限制（例如「最多 5 點、每點不超過 25 字」），效果明顯乾淨好多。",
            "提案簡報前跑一次「魔鬼辯護」，老細開會可能會問嘅刁鑽 Q&A 你一早全部準備好！"
        ],
        "tips_en": [
            "Replace vague constraints like 'be concise' with hard caps like 'max 5 bullets, 20 words each'.",
            "Running an adversarial critique before a pitch predicts 90% of tough executive Q&A questions."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "告別死板 Prompt：反向提問與 AI 深度思考工作法",
        "youtube_title_en": "Reverse-Interview Prompting & Red-Teaming Ideas with ChatGPT",
        "youtube_channel": "YouTube Prompt Craft",
        "youtube_search_query": "ChatGPT reverse interview prompt steelman adversarial thinking",
        "internal_origin": "AI Power User Community",
    },
    {
        "topic_key": "antigravity-red-green-tdd-agentic-coding-loop",
        "ai_tool": "antigravity",
        "professions": ["it_eng", "student"],
        "difficulty": "intermediate",
        "source_likes": 1820,
        "source_comments": 340,
        "source_shares": 688,
        "title_zh": "點樣叫 AI 寫 Code 唔再改完 A 爆 B？Antigravity「紅綠測試驅動（TDD）」自動修 Bug 閉環",
        "title_en": "Stop AI Regressions for Good: The Red-Green TDD Agentic Loop in Google Antigravity",
        "summary_zh": "好多工程師用 AI 改完一個 Bug 結果弄壞三個舊功能！採用頂尖工程師推崇嘅「紅燈復現 → 最小改動 → 綠燈驗證」閉環指令，叫 Antigravity 先寫出必爆測試再動主程式，直到自動跑全綠先收工！",
        "summary_en": "Tired of AI fixing Bug A while quietly breaking Feature B? Enforce a strict Red-Green TDD loop in Antigravity: write a failing reproduction test first, apply the minimal fix, and let the agent iterate autonomously until every test passes.",
        "steps_zh": [
            "第 1 步：遇到 Bug 或想加新邏輯時，唔好叫 AI 直接改主程式——先要求它寫一段「一定會失敗（紅燈）」的最小復現測試。",
            "第 2 步：確認終端機真的跑出預期錯誤後，再授權 Antigravity 以最小範圍修改程式碼，並重複執行測試直至全部變綠燈。",
            "第 3 步：收尾補一句「總結今次踩坑教訓，建議邊 1 條防呆規則寫入專案規範」，從此同類 Bug 永不重犯！"
        ],
        "steps_en": [
            "Step 1: Never patch production code blind—instruct Antigravity to write a minimal failing test reproducing the exact bug first (Red).",
            "Step 2: Once the failure is observed in terminal output, let the agent implement the minimal fix and re-run tests until all pass (Green).",
            "Step 3: End with a 1-line retro capturing any invariant worth saving in your project rules."
        ],
        "prompt_zh": """我們要用嚴格的「紅綠測試驅動（Red-Green TDD）」方式修復／開發以下需求：
問題／需求描述：[貼上報錯訊息或期望行為]

請嚴格按順序執行：
1. 【紅燈階段】先撰寫一個獨立、快速的單元測試重現這個 Bug（或驗證新需求邊界條件），並在終端機跑一次確認它確實失敗。
2. 【綠燈階段】只做最小必要改動修復核心程式碼，切勿順手重構無關檔案，然後重跑新舊測試直至全部 PASS。
3. 【防呆回顧】最後用 2 句總結根因，說明我們可以在程式或排程加上哪個防護避免再次發生。""",
        "prompt_en": """Fix/implement this using a strict Red-Green TDD loop:
Issue / Spec: [Paste error log or expected behavior]

Follow these exact gates:
1. [Red] Write a fast minimal test reproducing the bug or edge case and run it to verify it fails as expected.
2. [Green] Apply the smallest clean code fix (no unrelated refactors) and iterate until both new and existing tests pass.
3. [Retro] Summarize root cause in 2 sentences plus one guardrail to prevent recurrence.""",
        "tips_zh": [
            "當終端機報錯時，直接把完整 Traceback 貼返俾 Agent 並要求「先解釋根因再修復」，比自己半懂不懂手動硬補安全得多。",
            "對於排程、金流 Webhook 或資料解析邏輯，紅綠測試特別保命——30 秒就擋走 9 成線上事故！"
        ],
        "tips_en": [
            "Paste the full terminal traceback back to the agent and ask it to update its mental model before patching.",
            "Red-Green loops pay the highest dividends on schedulers, billing webhooks, and parsers."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 AI 代理跑 Red-Green TDD 自動測試與修復工作流",
        "youtube_title_en": "Agentic Engineering: Red-Green TDD Loops with Coding Agents",
        "youtube_channel": "YouTube Engineering AI",
        "youtube_search_query": "agentic coding Red Green TDD workflow automated testing",
        "internal_origin": "Agentic Engineering Patterns",
    },
    {
        "topic_key": "muse-physical-to-digital-fieldwork-content-loop",
        "ai_tool": "muse",
        "professions": ["mkt_sales", "ops_property", "design_media", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 1750,
        "source_comments": 320,
        "source_shares": 664,
        "title_zh": "門市／地盤／展會實拍即出文！用 Meta Muse 視覺辨識 1 分鐘把現場相變巡檢報告與 IG 草稿",
        "title_en": "Physical-to-Digital in 60 Seconds: Turn Field Photos into Inspection Logs & Social Drafts with Meta Muse",
        "summary_zh": "巡舖、睇盤、跑展覽影咗成手機相，返到公司仲要逐張寫報告同出 IG？把現場實拍圖直接傳給 Meta Muse，用「細節掃描模式」1 分鐘同時輸出專業巡檢改善清單＋吸睛社群貼文草稿！",
        "summary_en": "Returning from a store visit, site walk, or trade show with 50 photos and hours of write-ups ahead? Feed your shots into Meta Muse to generate a structured inspection checklist and ready-to-post social captions in 60 seconds.",
        "steps_zh": [
            "第 1 步：在門市陳列、物業巡檢、活動現場或產品打樣時，用手機拍下 1–3 張光線清晰的重點照片。",
            "第 2 步：上傳照片到 Meta Muse，明確啟用詳細視覺拆解指令（要求同時讀取畫面文字、擺設細節與空間問題）。",
            "第 3 步：一次過拿到「對內：條列式現場巡檢＋待跟進清單」同「對外：IG／Threads 現場花絮文案草稿」，收工前唔使再熬夜趕字！"
        ],
        "steps_en": [
            "Step 1: Snap 1–3 clear photos of your retail display, property site, prototype, or live event.",
            "Step 2: Upload to Meta Muse asking for a detailed breakdown of visible layout, signage text, and key elements.",
            "Step 3: Export both an internal action-item log and a ready-to-polish social caption in one pass."
        ],
        "prompt_zh": """請仔細分析我上傳的這張現場實拍照片（場景：[零售門市陳列 / 物業地盤巡檢 / 展覽活動 / 新產品實物]）。

請進行詳細視覺辨識，並幫我分開輸出兩份即用草稿：
1. 【對內工作紀錄】客觀描述畫面中的核心重點、可見文字／標牌資訊，並列出 3 個值得讚賞或需要即時改善的現場細節（條列式，方便直接貼上工作群組）。
2. 【對外社群文案（選用）】如果這張相用來發 IG / Threads 現場直擊，請寫 1 段 100 字內自然貼地的香港繁中文案（含 1 句吸睛開頭＋1 句互動提問＋5 個相關 Hashtag）。""",
        "prompt_en": """Inspect this uploaded field photo in detail (context: [Retail Display / Site Inspection / Trade Show / Product Sample]).

Produce two ready-to-use outputs:
1. [Internal Field Note] Objective breakdown of visible layout, signage text, and top 3 highlights or follow-up fixes in crisp bullet points.
2. [Social Draft] One concise, engaging caption (under 100 words) with an opening hook, a question to spark replies, and 5 relevant hashtags.""",
        "tips_zh": [
            "拍現場相前注意唔好影到客人正面容貌、職員證件或內部價目機密，保護私隱最緊要。",
            "如果想檢查展板或海報有冇錯別字，補一句「逐字朗讀並檢查畫面中所有中英文標牌有冇拼錯」，準確率極高！"
        ],
        "tips_en": [
            "Avoid capturing customer faces, staff badges, or confidential internal price boards in field photos.",
            "Add 'transcribe every visible sign and flag any typos' when proofing physical banners or displays."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Meta AI 多模態視覺把現場照片變成工作紀錄與社群內容",
        "youtube_title_en": "Physical-to-Digital Workflows with Meta Multimodal Vision AI",
        "youtube_channel": "YouTube Field AI Picks",
        "youtube_search_query": "Meta AI multimodal vision photo analysis fieldwork content workflow",
        "internal_origin": "Multimodal Vision Field Guide",
    },
    {
        "topic_key": "claude-academic-literature-review-matrix-students",
        "ai_tool": "claude",
        "professions": ["student", "edu_train", "healthcare", "legal_gov"],
        "difficulty": "beginner",
        "source_likes": 1710,
        "source_comments": 310,
        "source_shares": 652,
        "title_zh": "大學生趕 FYP／論文救星！用 Claude 零幻覺整理 10 篇文獻對比矩陣（強制標註原文未提及）",
        "title_en": "Zero-Hallucination Literature Review Matrix for Students & Researchers Using Claude",
        "summary_zh": "寫 Literature Review 睇幾十份全英文 Paper 睇到懷疑人生？用 Claude「強制原文約束矩陣」指令，把每篇論文自動拆成研究問題、樣本、核心發現與局限性 5 欄對比，搵唔到一律標「原文未提及」，徹底杜絕 AI 老作引用！",
        "summary_en": "Drowning in 20 academic PDFs for your thesis or FYP? Use this zero-hallucination Claude matrix prompt to extract Research Question, Method, Findings, Limitations, and Relevance strictly from the uploaded text.",
        "steps_zh": [
            "第 1 步：把下載好的英文期刊論文 PDF（或摘要與結論段落）逐篇或分批上傳到 Claude。",
            "第 2 步：貼入下方「零幻覺文獻分析矩陣」指令，強制規定只可根據上傳原文作答，絕不可自行補作年份或數據。",
            "第 3 步：收集好 5–10 篇矩陣後，再叫 Claude 總結「邊幾篇學者結論互相矛盾、仲有咩研究缺口（Research Gap）」，文獻回顧骨幹即時成型！"
        ],
        "steps_en": [
            "Step 1: Upload your downloaded journal PDFs (or Abstract + Methods + Discussion sections) into Claude.",
            "Step 2: Run the strict grounded matrix prompt below forbidding external speculation or fabricated citations.",
            "Step 3: Combine 5–10 paper matrices and ask Claude to surface conflicting findings and clear research gaps."
        ],
        "prompt_zh": """請擔任嚴謹的學術研究方法顧問。請閱讀我提供的論文原文，並嚴格只根據這份文本幫我整理成「文獻分析矩陣（Literature Review Matrix）」。

【硬性學術防幻覺守則】：
- 絕對不可編造任何原文沒有的數據、作者或年份；如某欄位在原文找不到，必須直接寫「原文未提及」。
- 關鍵論點請盡量附上原文章節或頁碼線索方便我覆核。

請用表格輸出以下 5 欄（繁體中文解說＋保留核心英文學術名詞）：
1. 研究背景與核心問題（Research Question）
2. 研究方法與樣本規模（Methodology & Sample）
3. 最關鍵實證發現（Key Findings）
4. 研究限制與不足（Limitations）
5. 對我題目「[填入你的 FYP / 論文題目]」的比較或切入啟示。""",
        "prompt_en": """Act as a rigorous academic research methodology advisor. Read ONLY the uploaded paper text and extract a structured Literature Review Matrix.

[Strict Grounding Rules]:
- Never invent statistics, authors, or citations. If a field is absent, write 'Not stated in text'.
- Note section headings or page clues so I can verify directly.

Output a 5-column table:
1. Research Background & Core RQ
2. Methodology & Sample Size
3. Key Empirical Findings
4. Stated Limitations
5. Relevance & Contrast to my thesis topic: [Insert your thesis/FYP topic].""",
        "tips_zh": [
            "用 AI 整理文獻結構與找研究缺口完全合規高效，但最終引文格式（APA / MLA）同關鍵數字務必親自對返原始 PDF 一次。",
            "切忌直接把 AI 生成段落一字不漏貼進論文，用矩陣理清脈絡後以自己文字撰寫先至真正高分又過到 Turnitin！"
        ],
        "tips_en": [
            "Always verify exact APA/MLA citations and statistics against the original PDF before submitting.",
            "Use the matrix to map arguments and gaps, then draft the prose in your own academic voice."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 Claude 整理學術論文文獻回顧矩陣實戰教學",
        "youtube_title_en": "Build a Grounded Literature Review Matrix with Claude AI",
        "youtube_channel": "YouTube Academic AI Picks",
        "youtube_search_query": "Claude AI academic paper literature review matrix students tutorial",
        "internal_origin": "University Student AI Workflow",
    },
    {
        "topic_key": "work-deepseek-excel-formula-debug-rewrite",
        "ai_tool": "deepseek",
        "content_track": "work",
        "professions": ["accounting_fin", "admin_hr", "mgmt_consult"],
        "difficulty": "beginner",
        "source_likes": 2080,
        "source_comments": 360,
        "source_shares": 710,
        "read_minutes": 3,
        "title_zh": "Excel 複雜公式成日出 #N/A 搵唔到 Bug？DeepSeek 深度推理逐層拆解兼重寫最簡公式",
        "title_en": "Fix Broken Nested Excel Formulas Fast: Step-by-Step Debugging & Simplification with DeepSeek R1",
        "summary_zh": "接手前同事留低嘅幾行長 IF＋VLOOKUP／XLOOKUP 巢狀公式，一改就全表報錯？交給 DeepSeek 開啟「深度思考（R1）」，逐層推理出出錯原因、修正空格／格式隱藏坑，再重寫成乾淨易維護嘅新公式！",
        "summary_en": "Inherited a monster nested IF + VLOOKUP spreadsheet that throws #N/A or #VALUE!? Paste the formula and column layout into DeepSeek R1 to trace the exact bug and rewrite a clean modern XLOOKUP/LET formula.",
        "steps_zh": [
            "第 1 步：把報錯的完整公式、出錯訊息（如 #N/A、#VALUE!）與欄位名稱貼給 DeepSeek（只貼欄位結構與假數據，切勿貼真實客戶敏感表）。",
            "第 2 步：點亮「深度思考（R1）」按鈕並貼入下方「公式拆彈指令」，讓它逐步追蹤每一層括號與資料型態。",
            "第 3 步：直接複製它給出的「防錯升級版公式（自動兼容文字／數字型態與去除前後空格）」。",
            "第 4 步：如要批量清理幾千行舊表，可再叫 DeepSeek 順便附一段一鍵執行嘅 Power Query 或 VBA 步驟。"
        ],
        "steps_en": [
            "Step 1: Paste the broken formula, error code (#N/A, #VALUE!), and column headers into DeepSeek (use dummy sample rows—never paste private client data).",
            "Step 2: Toggle Deep Thinking (R1) ON and run the formula-debugging prompt below.",
            "Step 3: Copy the hardened replacement formula (auto-handling trimmed spaces, text-vs-number types, and IFERROR fallbacks).",
            "Step 4: Optionally ask for a Power Query step if you clean the same export every month."
        ],
        "prompt_zh": "請開啟深度思考，擔任精通 Excel 365 與財務報表的公式除錯專家。\n- 我的 Excel 版本：[Excel 365 / Excel 2019 / Google Sheets]\n- 現有報錯公式：[貼上公式]\n- 出現的錯誤：[例如：#N/A，但肉眼睇兩邊編號一模一樣]\n- 欄位結構（假範例）：[例如：A欄=訂單號(文字)、B欄=金額、Sheet2 A欄=對帳編號]\n\n請逐步推理並輸出：\n1. 導致報錯的最可能 2 個真正原因（例如文字與數字型態不一、隱藏空格）\n2. 一個乾淨、防錯兼易讀的新公式（可直接貼進儲存格使用）\n3. 用 2 句白話解釋新公式點解唔會再錯，方便我日後自己改。",
        "prompt_en": "Use deep reasoning as an Excel 365 & financial-modeling debugger.\n- Version: [Excel 365 / Excel 2019 / Google Sheets]\n- Broken formula: [Paste formula]\n- Error seen: [e.g. #N/A even though the IDs look identical]\n- Column structure (dummy data): [e.g. Col A = Order ID, Col B = Amount, Sheet2 Col A = Invoice ID]\n\nOutput:\n1. Top 2 root causes (e.g., text vs number mismatch, trailing spaces)\n2. A clean, hardened replacement formula ready to paste\n3. A 2-sentence plain-English explanation so I can maintain it myself.",
        "tips_zh": [
            "Excel 編號最常見嘅 #N/A 坑係「一邊係文字型態、一邊係數字型態」或尾部多咗隱藏空格，DeepSeek R1 推理模式幾乎次次秒捉！",
            "記得用假資料例子測試公式無誤，再套用到正式公司檔案。"
        ],
        "tips_en": [
            "90% of mysterious #N/A errors stem from text-vs-number mismatches or trailing spaces—DeepSeek R1 catches these immediately.",
            "Always validate the rewritten formula on 5 dummy rows before filling down a production workbook."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 DeepSeek R1 深度推理修復複雜 Excel 公式與自動除錯",
        "youtube_title_en": "Debug & Simplify Complex Excel Formulas with DeepSeek R1",
        "youtube_channel": "YouTube Excel AI Picks",
        "youtube_search_query": "DeepSeek R1 Excel formula debugging XLOOKUP tutorial",
        "internal_origin": "DeepSeek Workplace Reasoning Workflow",
    },
    {
        "topic_key": "work-deepseek-proposal-red-team-audit",
        "ai_tool": "deepseek",
        "content_track": "work",
        "professions": ["mgmt_consult", "mkt_sales", "admin_hr"],
        "difficulty": "intermediate",
        "source_likes": 1910,
        "source_comments": 315,
        "source_shares": 650,
        "read_minutes": 4,
        "title_zh": "交標書／企劃案前必做！用 DeepSeek 模擬「最挑剔老細與客戶」提前抓出 5 大漏洞",
        "title_en": "Stress-Test Proposals Before Pitching: Simulate a Tough Executive Review with DeepSeek R1",
        "summary_zh": "寫完提案自己睇極都覺得無問題，一上會就俾老闆或客戶問到口啞啞？用 DeepSeek R1 做「紅隊壓力測試（Red-Team Audit）」，從預算回報、執行風險與競爭盲點反覆挑骨頭，順便幫你寫埋高分應對答法！",
        "summary_en": "Stop getting blindsided in client pitches or budget reviews. Run a DeepSeek R1 Red-Team Audit to expose ROI gaps, execution risks, and tough Q&A objections—plus crisp rebuttal scripts.",
        "steps_zh": [
            "第 1 步：把脫敏後的企劃案重點（目標、預算、時間表、預期成果）貼給 DeepSeek。",
            "第 2 步：開啟深度思考，貼入下方「紅隊挑剔審查指令」，指定要模擬的角色（如 CFO 財務總監／挑剔大客戶）。",
            "第 3 步：仔細睇 DeepSeek 搵出的「5 個最致命漏洞與會被追問的刁鑽問題」。",
            "第 4 步：把 AI 建議的補強論據直接加入簡報附錄（Appendix），開會時對手一問你就從容拎出數據反擊！"
        ],
        "steps_en": [
            "Step 1: Paste your anonymized proposal outline (goal, budget, timeline, expected ROI) into DeepSeek.",
            "Step 2: Enable Deep Thinking and run the Red-Team Audit prompt below, choosing a tough persona (CFO or skeptical buyer).",
            "Step 3: Review the top 5 logic/ROI gaps and hardest questions likely to come up in the room.",
            "Step 4: Add the suggested evidence slides to your appendix so you answer tough pushback effortlessly."
        ],
        "prompt_zh": "請開啟深度思考，擔任極度挑剔但專業的 [財務總監 CFO / 大企業採購決策人]。\n請對我即將提交的提案大綱進行「紅隊壓力測試（Red-Team Audit）」（已移除公司與客戶機密）：\n[貼上提案目標、方案內容、預算與時間表]\n\n請毫不留情指出：\n1. 這份提案最容易被當場否決的 5 個邏輯／ROI／執行風險漏洞\n2. 開會 Q&A 時最有可能被問倒的 3 條刁鑽問題\n3. 針對每條刁鑽問題，給我一段 30 秒內講完、有數據思維的「高情商專業回應話術」\n4. 如果只改 2 個地方就能令通過率大增，應該優先補什麼資料？",
        "prompt_en": "Use deep reasoning as a sharp, skeptical [CFO / Enterprise Buyer].\nRun a ruthless Red-Team Audit on my anonymized proposal outline:\n[Paste goal, approach, budget & timeline]\n\nPlease deliver:\n1. The 5 biggest ROI, logic, or execution weaknesses that could get this rejected\n2. The 3 toughest Q&A questions I will face in the room\n3. Concise 30-second executive-ready responses for each question\n4. The top 2 additions that would raise approval odds the most.",
        "tips_zh": [
            "DeepSeek R1 的長鏈條邏輯推理非常擅長抓出「假設同預算唔吻合」的漏洞，交方案前跑一次至少救你免被問啞 80% 問題。",
            "切記把公司名、客戶名同真實機密報價替換成代號（如公司 A、預算 X 萬元）。"
        ],
        "tips_en": [
            "DeepSeek R1 excels at spotting hidden mismatches between budget assumptions and projected KPIs.",
            "Always anonymize client names and exact confidential pricing with placeholders."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 DeepSeek R1 做商業企劃書壓力測試與 Q&A 預演",
        "youtube_title_en": "Red-Team Business Proposals Using DeepSeek R1 Reasoning",
        "youtube_channel": "YouTube Strategy AI Picks",
        "youtube_search_query": "DeepSeek R1 business proposal critique executive review prompt",
        "internal_origin": "DeepSeek Workplace Reasoning Workflow",
    },
    {
        "topic_key": "work-deepseek-meeting-action-risk-matrix",
        "ai_tool": "deepseek",
        "content_track": "work",
        "professions": ["admin_hr", "mgmt_consult", "it_eng"],
        "difficulty": "beginner",
        "source_likes": 1780,
        "source_comments": 275,
        "source_shares": 595,
        "read_minutes": 3,
        "title_zh": "開完 1 小時會總係無下文？用 DeepSeek 2 分鐘抽出決策清單、負責人同延期風險預警",
        "title_en": "Turn Messy Meeting Notes into an Action & Risk Matrix in 2 Minutes with DeepSeek",
        "summary_zh": "開完跨部門會議成堆零散筆記，無人記得邊個負責、幾時交貨？將脫敏會議重點交給 DeepSeek，唔止自動分好「已拍板決策／待辦負責人／截止日」，仲會幫你標出「無人認領的灰色任務」同潛在塞車位！",
        "summary_en": "Stop letting cross-team meetings end with vague promises. Feed anonymized notes into DeepSeek to extract confirmed decisions, owner/deadline tables, unowned gray tasks, and bottleneck warnings.",
        "steps_zh": [
            "第 1 步：把會議期間隨手記下的零散重點或語音轉文字貼入 DeepSeek（人名可用職稱或英文代號，避免機密外洩）。",
            "第 2 步：貼入下方「決策＋風險預警矩陣」指令，要求 AI 特別揪出「講過要做但冇人認領」嘅任務。",
            "第 3 步：核對輸出的 3 段式結構（已拍板事項／行動負責人表格／未決議風險點）。",
            "第 4 步：直接複製文末已寫好的「30 秒可讀完版」Follow-up 電郵或群組訊息，散會後 5 分鐘內發出！"
        ],
        "steps_en": [
            "Step 1: Paste rough meeting jottings or anonymized transcript snippets into DeepSeek (use roles/initials instead of full sensitive details).",
            "Step 2: Run the Action & Risk Matrix prompt below to flag any task discussed without a clear owner or deadline.",
            "Step 3: Review the 3-part output: Confirmed Decisions, Owner/Deadline Table, and Unresolved Bottlenecks.",
            "Step 4: Send the ready-made 30-second recap email or Slack/Teams update right after the meeting."
        ],
        "prompt_zh": "請擔任高效率專案經理（PM），把以下零散的脫敏會議紀錄整理成可直接執行的跟進清單：\n[貼上會議重點／雜亂筆記]\n\n請輸出 4 個部分（精簡、無廢話）：\n1. 【已拍板決策】：用項目符號列出今次會議已達成共識的決定\n2. 【行動清單矩陣】：表格（任務項目｜負責人｜截止日期｜交付物標準）\n3. 【隱藏風險與無人認領項】：指出邊啲事傾過但冇定負責人／冇定時間，或者有跨部門依賴塞車風險\n4. 【一鍵發出跟進訊息】：寫一段 150 字內、語氣專業清晰的群組／電郵摘要，方便我散會即發。",
        "prompt_en": "Act as a sharp project manager. Distill these rough anonymized meeting notes into an execution-ready follow-up:\n[Paste meeting notes]\n\nOutput 4 concise sections:\n1. [Confirmed Decisions]: bullet list of agreements reached\n2. [Action Matrix]: Table (Task | Owner | Due Date | Deliverable)\n3. [Risks & Unowned Tasks]: items mentioned without an owner/date or carrying cross-team dependency risk\n4. [Ready-to-Send Recap]: a crisp under-150-word email/chat summary I can post immediately.",
        "tips_zh": [
            "要求 AI 專門抽「冇人認領嘅任務」係最大賣點，可以即刻喺散會後補問返清楚，避免一星期後互相推卸。",
            "敏感內部項目請用代號（例如 Project X、同事 A），保障公司資訊安全。"
        ],
        "tips_en": [
            "Explicitly hunting for 'unowned tasks' stops items from falling through the cracks before next week's check-in.",
            "Replace confidential client/project names with neutral code names."
        ],
        "youtube_video_id": "",
        "youtube_title_zh": "用 DeepSeek 快速整理會議紀要、行動清單與專案風險",
        "youtube_title_en": "Turn Meeting Notes into Action & Risk Matrices with DeepSeek",
        "youtube_channel": "YouTube Productivity AI Picks",
        "youtube_search_query": "DeepSeek AI meeting notes action items summary workflow",
        "internal_origin": "DeepSeek Workplace Reasoning Workflow",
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
        enforce_deepseek_hot_cap(conn, commit=False)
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
    enforce_deepseek_hot_cap(conn, commit=False)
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


def _trim_threads_text(text: str, limit: int = 498) -> str:
    """Enforce Meta Threads Graph API 500-character hard limit without truncating URLs."""
    s = (text or "").strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def _wait_threads_container_ready(container_id: str, token: str, max_wait_sec: int = 60, poll_interval: float = 2.0) -> None:
    """Poll Threads media/text/reply container status until FINISHED before calling threads_publish."""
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
            raise RuntimeError(f"Threads container failed: {json.dumps(info, ensure_ascii=False)}")
        time.sleep(poll_interval)


def _default_threads_reply_for_post(post, site_url: str) -> str:
    lid = post["lesson_id"] or 0
    deep_link = f"{site_url.rstrip('/')}/?lesson={lid}&utm_source=threads&utm_medium=reply1" if lid else f"{site_url.rstrip('/')}/?utm_source=threads&utm_medium=reply1"
    return (
        f"完整可以直接一鍵複製嘅中英文 Prompt 範本＋實操示範放晒喺呢度👇\n"
        f"{deep_link}\n\n"
        f"網站免註冊即可免費試睇 1 篇（免費註冊每日睇 2 篇＋送 1 次客製 AI 解答＋全套 AI 101問），快啲 Save 低備用！"
    )


def _publish_threads_reply_for_pub_id(
    user_id: str,
    token: str,
    pub_id: str,
    reply_text: str,
    max_attempts: int = 3,
) -> tuple:
    """
    Reliably publish the 1st-floor reply comment (`reply_to_id=pub_id`) via Threads Graph API v1.0.
    Meta's backend needs a brief indexing delay after main-post publish AND container readiness polling
    before calling `threads_publish`; retries up to 3 times with backoff and logs full Meta errors.
    Returns: (reply_pub_id: str, last_error: str)
    """
    clean_reply = _trim_threads_text(reply_text, limit=498)
    if not clean_reply or not pub_id:
        return "", "Missing reply text or parent post ID"

    wait_schedule = (4.0, 6.0, 10.0)
    last_err = ""
    for attempt in range(max_attempts):
        delay_sec = wait_schedule[min(attempt, len(wait_schedule) - 1)]
        time.sleep(delay_sec)
        try:
            req_create = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads",
                data=urllib.parse.urlencode(
                    {
                        "media_type": "TEXT",
                        "text": clean_reply,
                        "reply_to_id": str(pub_id),
                        "access_token": token,
                    }
                ).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req_create, timeout=16) as r_create:
                d_create = json.loads(r_create.read().decode("utf-8", errors="replace") or "{}")
            reply_cid = d_create.get("id", "")
            if not reply_cid:
                raise RuntimeError(f"Missing creation_id for reply container: {json.dumps(d_create, ensure_ascii=False)}")

            # Poll reply container status until FINISHED (avoids premature publish IN_PROGRESS errors)
            _wait_threads_container_ready(reply_cid, token, max_wait_sec=25, poll_interval=1.5)

            req_pub = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads_publish",
                data=urllib.parse.urlencode({"creation_id": reply_cid, "access_token": token}).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req_pub, timeout=16) as r_pub:
                d_pub = json.loads(r_pub.read().decode("utf-8", errors="replace") or "{}")
            reply_pub_id = d_pub.get("id", reply_cid)
            print(f"[Meta Threads Reply OK] parent={pub_id} reply_id={reply_pub_id} (attempt {attempt + 1})", flush=True)
            return str(reply_pub_id), ""
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            last_err = f"HTTP {exc.code}: {err_body}"
            print(f"[Meta Threads Reply Error] attempt={attempt + 1}/{max_attempts} parent={pub_id} {last_err}", flush=True)
            # If clearly a permission/auth issue (403 or missing threads_manage_replies), don't waste retries
            if exc.code in (401, 403) or "permission" in err_body.lower():
                break
        except Exception as exc:
            last_err = str(exc)
            print(f"[Meta Threads Reply Error] attempt={attempt + 1}/{max_attempts} parent={pub_id} {last_err}", flush=True)

    return "", last_err


def publish_threads_reply_only(conn, post_id: int) -> dict:
    """Publish ONLY the missing 1st-floor reply for an already-published Threads post."""
    post = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        return {"ok": False, "error": "Draft not found"}

    raw_cid = (post["threads_container_id"] or "").strip()
    if not raw_cid or raw_cid.startswith("demo_"):
        return {"ok": False, "error": "此帖尚未透過真實 Threads API 發佈主帖，請先按「經 Threads API 發佈兩段」。"}
    if ":" in raw_cid:
        return {"ok": True, "already_replied": True, "message": "此帖已完成第 1 樓自動留言！"}

    settings = get_settings(conn)
    user_id = (settings.get("threads_user_id") or "").strip()
    token = (settings.get("threads_access_token") or "").strip()
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    if not user_id or not token:
        return {"ok": False, "error": "尚未設定 Meta Threads User ID 或 Access Token。"}

    reply_text = (post["threads_reply_zh"] or "").strip() or _default_threads_reply_for_post(post, site_url)
    reply_pub_id, reply_err = _publish_threads_reply_for_pub_id(user_id, token, raw_cid, reply_text, max_attempts=3)
    if reply_pub_id:
        conn.execute(
            "UPDATE threads_posts SET threads_container_id = ?, threads_reply_zh = ? WHERE id = ?",
            (f"{raw_cid}:{reply_pub_id}", reply_text, post_id),
        )
        conn.commit()
        log_automation_event(
            conn, "threads_reply_zh", "success", f"Threads #{post_id}",
            f"已成功補發中文第 1 樓留言（reply_id={reply_pub_id}）",
            f"parent={raw_cid} | reply={reply_pub_id}",
        )
        return {
            "ok": True,
            "reply_published": True,
            "reply_id": reply_pub_id,
            "message": "已成功補發 Threads 第 1 樓導流留言！",
        }
    log_automation_event(
        conn, "threads_reply_zh", "failed", f"Threads #{post_id}",
        "補發中文第 1 樓留言失敗（請檢查 Meta Token threads_manage_replies 權限）",
        reply_err,
    )
    return {
        "ok": False,
        "reply_published": False,
        "error": f"補發第 1 樓留言失敗（請確認 Token 已開通 threads_manage_replies 權限）：{reply_err}",
    }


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
            main_text = _trim_threads_text(post["caption_zh"], limit=498)
            used_format = "TEXT"
            container_id = ""

            if use_video:
                try:
                    payload_v = {
                        "media_type": "VIDEO",
                        "video_url": f"{site_url}{reel_rel}",
                        "text": main_text,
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
                        _wait_threads_container_ready(container_id, token, max_wait_sec=60, poll_interval=3.0)
                        used_format = "VIDEO"
                except Exception as v_exc:
                    print(f"[Threads Video Fallback to TEXT] post_id={post_id} err={v_exc}", flush=True)
                    container_id = ""

            if not container_id:
                payload1 = {"media_type": "TEXT", "text": main_text, "access_token": token}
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
                _wait_threads_container_ready(container_id, token, max_wait_sec=20, poll_interval=1.5)
                used_format = "TEXT"

            req2 = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads_publish",
                data=urllib.parse.urlencode({"creation_id": container_id, "access_token": token}).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=14) as r2:
                d2 = json.loads(r2.read().decode("utf-8"))
            pub_id = d2.get("id", container_id)

            # Auto-Reply #1 with deep-link URL (waits for Meta indexing + polls readiness + retries up to 3x)
            reply_text = (post["threads_reply_zh"] or "").strip() or _default_threads_reply_for_post(post, site_url)
            reply_pub_id, reply_err = _publish_threads_reply_for_pub_id(
                user_id, token, str(pub_id), reply_text, max_attempts=3
            )

            permalink = f"https://www.threads.net/t/{pub_id}"
            conn.execute(
                "UPDATE threads_posts SET status = 'published', threads_container_id = ?, threads_permalink = ?, threads_reply_zh = ?, published_at = ? WHERE id = ?",
                (f"{pub_id}:{reply_pub_id}" if reply_pub_id else str(pub_id), permalink, reply_text, now_iso, post_id),
            )
            conn.commit()
            log_automation_event(
                conn, "threads_zh", "success", f"Threads #{post_id}",
                f"已發佈中文主帖（{used_format}，pub_id={pub_id}）",
                permalink,
            )
            if reply_pub_id:
                log_automation_event(
                    conn, "threads_reply_zh", "success", f"Threads #{post_id}",
                    f"已自動補上中文第 1 樓導流留言（reply_id={reply_pub_id}）",
                    f"parent={pub_id} | reply={reply_pub_id}",
                )
            else:
                log_automation_event(
                    conn, "threads_reply_zh", "failed", f"Threads #{post_id}",
                    "主帖已發，但自動第 1 樓留言失敗（見右側完整 Meta 錯誤）",
                    reply_err or "未知錯誤",
                )
            msg = (
                "已成功發佈 Threads 主帖＋自動第 1 樓導流留言！"
                if reply_pub_id
                else f"Threads 主帖已發佈，但自動第 1 樓留言失敗（可按「補發第 1 樓留言」重試）：{reply_err}"
            )
            return {
                "ok": True,
                "mode": f"meta_threads_api_{used_format.lower()}",
                "permalink": permalink,
                "reply_published": bool(reply_pub_id),
                "reply_id": reply_pub_id,
                "reply_error": reply_err,
                "message": msg,
            }
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            print(f"[Meta Threads API Error] HTTP {exc.code}: {err_body}", flush=True)
            conn.execute("UPDATE threads_posts SET status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            log_automation_event(
                conn, "threads_zh", "failed", f"Threads #{post_id}",
                f"中文主帖發佈失敗（HTTP {exc.code}）",
                err_body,
            )
            return {"ok": False, "error": f"Meta Threads API HTTP {exc.code}: {err_body}"}
        except Exception as exc:
            conn.execute("UPDATE threads_posts SET status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            log_automation_event(
                conn, "threads_zh", "failed", f"Threads #{post_id}",
                "中文主帖發佈失敗（系統例外）",
                str(exc),
            )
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


def _default_threads_reply_en_for_post(post, site_url: str) -> str:
    lid = post["lesson_id"] or 0
    deep_link = (
        f"{site_url.rstrip('/')}/?lesson={lid}&lang=en&utm_source=threads&utm_medium=reply1_en"
        if lid
        else f"{site_url.rstrip('/')}/?lang=en&utm_source=threads&utm_medium=reply1_en"
    )
    return (
        f"Full copy-paste prompt template + walkthrough right here 👇\n"
        f"{deep_link}\n\n"
        f"Free to grab on our site (3 playbooks/day + all 101 AI guides for work & daily life) — bookmark it for later!"
    )


def publish_threads_en_reply_only(conn, post_id: int) -> dict:
    """Publish ONLY the missing 1st-floor English reply for an already-published 20:00 HKT English Thread."""
    post = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        return {"ok": False, "error": "Draft not found"}

    raw_cid = (post["threads_en_container_id"] or "").strip()
    if not raw_cid or raw_cid.startswith("demo_"):
        return {"ok": False, "error": "此帖英文版尚未透過真實 Threads API 發佈主帖，請先按「發佈英文版（20:00 檔）」。"}
    if ":" in raw_cid:
        return {"ok": True, "already_replied": True, "message": "英文版第 1 樓留言已完成！"}

    settings = get_settings(conn)
    user_id = (settings.get("threads_user_id") or "").strip()
    token = (settings.get("threads_access_token") or "").strip()
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    if not user_id or not token:
        return {"ok": False, "error": "尚未設定 Meta Threads User ID 或 Access Token。"}

    reply_text = (post["threads_reply_en"] or "").strip() or _default_threads_reply_en_for_post(post, site_url)
    reply_pub_id, reply_err = _publish_threads_reply_for_pub_id(user_id, token, raw_cid, reply_text, max_attempts=3)
    if reply_pub_id:
        conn.execute(
            "UPDATE threads_posts SET threads_en_container_id = ?, threads_reply_en = ? WHERE id = ?",
            (f"{raw_cid}:{reply_pub_id}", reply_text, post_id),
        )
        conn.commit()
        log_automation_event(
            conn, "threads_reply_en", "success", f"Threads EN #{post_id}",
            f"已成功補發英文第 1 樓留言（reply_id={reply_pub_id}）",
            f"parent={raw_cid} | reply={reply_pub_id}",
        )
        return {
            "ok": True,
            "reply_published": True,
            "reply_id": reply_pub_id,
            "message": "已成功補發英文版 Threads 第 1 樓留言！",
        }
    log_automation_event(
        conn, "threads_reply_en", "failed", f"Threads EN #{post_id}",
        "補發英文第 1 樓留言失敗",
        reply_err,
    )
    return {
        "ok": False,
        "reply_published": False,
        "error": f"補發英文版第 1 樓留言失敗：{reply_err}",
    }


def publish_threads_en_post_via_api(conn, post_id: int) -> dict:
    """
    Publish the daily 20:00 HKT English International Thread (Post #2/day — APAC evening + US East 07:00-08:00 + UK noon):
      - Pure TEXT main post (zero links, avoids Chinese captions from local Reels)
      - Auto 1st-floor English reply carrying `?lang=en&utm_source=threads&utm_medium=reply1_en`
    """
    post = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not post:
        return {"ok": False, "error": "Draft not found"}

    settings = get_settings(conn)
    user_id = (settings.get("threads_user_id") or "").strip()
    token = (settings.get("threads_access_token") or "").strip()
    site_url = (settings.get("site_domain") or "https://learnaiasia.com").rstrip("/")
    now_iso = now_hkt_iso()

    main_text = _trim_threads_text(post["caption_en"] or "", limit=498)
    if not main_text:
        return {"ok": False, "error": "英文版主帖內容為空，請先填入英文文案。"}
    reply_text = (post["threads_reply_en"] or "").strip() or _default_threads_reply_en_for_post(post, site_url)

    if user_id and token:
        try:
            payload1 = {
                "media_type": "TEXT",
                "text": main_text,
                "topic_tag": "AIProductivity",
                "access_token": token,
            }
            req1 = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads",
                data=urllib.parse.urlencode(payload1).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req1, timeout=14) as r1:
                d1 = json.loads(r1.read().decode("utf-8"))
            container_id = d1.get("id", "")
            if not container_id:
                raise RuntimeError("Missing creation_id for English Thread post")
            _wait_threads_container_ready(container_id, token, max_wait_sec=20, poll_interval=1.5)

            req2 = urllib.request.Request(
                f"https://graph.threads.net/v1.0/{urllib.parse.quote(user_id)}/threads_publish",
                data=urllib.parse.urlencode({"creation_id": container_id, "access_token": token}).encode("utf-8"),
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=14) as r2:
                d2 = json.loads(r2.read().decode("utf-8"))
            pub_id = d2.get("id", container_id)

            reply_pub_id, reply_err = _publish_threads_reply_for_pub_id(
                user_id, token, str(pub_id), reply_text, max_attempts=3
            )
            permalink = f"https://www.threads.net/t/{pub_id}"
            conn.execute(
                """
                UPDATE threads_posts
                SET threads_en_status = 'published', threads_en_container_id = ?,
                    threads_en_permalink = ?, threads_reply_en = ?, threads_en_published_at = ?
                WHERE id = ?
                """,
                (f"{pub_id}:{reply_pub_id}" if reply_pub_id else str(pub_id), permalink, reply_text, now_iso, post_id),
            )
            conn.commit()
            log_automation_event(
                conn, "threads_en", "success", f"Threads EN #{post_id}",
                f"已發佈 20:00 英文版主帖（pub_id={pub_id}）",
                permalink,
            )
            if reply_pub_id:
                log_automation_event(
                    conn, "threads_reply_en", "success", f"Threads EN #{post_id}",
                    f"已自動補上英文第 1 樓留言（帶 ?lang=en，reply_id={reply_pub_id}）",
                    f"parent={pub_id} | reply={reply_pub_id}",
                )
            else:
                log_automation_event(
                    conn, "threads_reply_en", "failed", f"Threads EN #{post_id}",
                    "英文主帖已發，但自動第 1 樓留言失敗",
                    reply_err or "未知錯誤",
                )
            msg = (
                "已成功發佈英文版 Threads 主帖＋自動第 1 樓留言（帶 ?lang=en）！"
                if reply_pub_id
                else f"英文版 Threads 主帖已發佈，但自動第 1 樓留言失敗：{reply_err}"
            )
            return {
                "ok": True,
                "mode": "meta_threads_api_en_text",
                "permalink": permalink,
                "reply_published": bool(reply_pub_id),
                "reply_id": reply_pub_id,
                "reply_error": reply_err,
                "message": msg,
            }
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            print(f"[Meta Threads EN API Error] HTTP {exc.code}: {err_body}", flush=True)
            conn.execute("UPDATE threads_posts SET threads_en_status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            log_automation_event(
                conn, "threads_en", "failed", f"Threads EN #{post_id}",
                f"20:00 英文版主帖發佈失敗（HTTP {exc.code}）",
                err_body,
            )
            return {"ok": False, "error": f"Meta Threads EN API HTTP {exc.code}: {err_body}"}
        except Exception as exc:
            conn.execute("UPDATE threads_posts SET threads_en_status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            log_automation_event(
                conn, "threads_en", "failed", f"Threads EN #{post_id}",
                "20:00 英文版主帖發佈失敗（系統例外）",
                str(exc),
            )
            return {"ok": False, "error": f"Meta Threads EN API error: {exc}"}

    demo_permalink = f"https://www.threads.net/@learnaiasia/post/demo-en-{post_id}"
    conn.execute(
        """
        UPDATE threads_posts
        SET threads_en_status = 'published', threads_en_container_id = ?,
            threads_en_permalink = ?, threads_en_published_at = ?
        WHERE id = ?
        """,
        (f"demo_en_{post_id}", demo_permalink, now_iso, post_id),
    )
    conn.commit()
    return {
        "ok": True,
        "mode": "preview_no_token",
        "permalink": demo_permalink,
        "message": "已標記英文版 Threads 發佈（預覽模式；填入 Meta Threads Token 即可真實自動直發！）",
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


def _fetch_ig_real_permalink(media_id: str, ig_token: str, fallback: str = "https://www.instagram.com/learnaiasia/") -> str:
    """Query Meta Graph API for the exact published Instagram post/reel permalink."""
    if not media_id or not ig_token:
        return fallback
    try:
        info = _meta_graph_request(
            f"{META_GRAPH_API_BASE}/{urllib.parse.quote(str(media_id))}",
            params={"fields": "permalink,media_type,username", "access_token": ig_token},
            method="GET",
            step_label="fetch_ig_permalink",
        )
        pl = (info.get("permalink") or "").strip()
        if pl.startswith("http"):
            return pl
    except Exception:
        pass
    return fallback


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

    lid = post["lesson_id"] or 0
    reel_rel = f"/static/social/reels/lesson-{lid}-reel.mp4"
    reel_disk = find_existing_reel_path(lid)
    if not reel_disk and lid:
        lrow_for_reel = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
        if lrow_for_reel:
            generate_reel_mp4_for_lesson(lrow_for_reel)
            reel_disk = find_existing_reel_path(lid)
    has_reel = bool(lid and reel_disk)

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
            permalink = _fetch_ig_real_permalink(media_id, ig_token)
            conn.execute(
                "UPDATE threads_posts SET ig_status = 'published', ig_media_id = ?, ig_permalink = ?, ig_published_at = ? WHERE id = ?",
                (media_id, permalink, now_iso, post_id),
            )
            conn.commit()
            log_automation_event(
                conn, "instagram", "success", f"IG #{post_id}",
                f"已發佈 IG 9:16 Reels 短片（media_id={media_id}）",
                permalink,
            )
            return {
                "ok": True,
                "mode": "meta_ig_reel_v27",
                "media_id": media_id,
                "permalink": permalink,
                "message": f"已透過 Instagram Graph API v27.0 成功發佈 9:16 豎屏 Reels 短片！連結：{permalink}",
            }
        except Exception as exc:
            err_msg = f"Meta Instagram Reel API error: {exc}"
            print(f"[IG Reel Publish Failed -> auto-fallback to 3-slide carousel] post_id={post_id} {err_msg}", flush=True)
            log_automation_event(
                conn, "instagram", "warning", f"IG #{post_id}",
                "IG 9:16 Reels 發佈異常，已自動降級改發 3 頁 4:5 輪播圖以確保當日不漏發",
                err_msg,
            )

    slides = json.loads(post["ig_slides_json"] or "[]")

    # Ensure 1080x1350 JPEG files actually exist (checking persistent /data/social_cache + static/social)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cache_dir = get_social_storage_dir()
    def _slide_jpg_exists(sl_list):
        if len(sl_list) < 2:
            return False
        for s in sl_list:
            j = s.get("jpg") or ""
            if not j:
                return False
            sub = j.replace("/static/social/", "", 1)
            in_cache = os.path.isfile(os.path.join(cache_dir, sub))
            in_static = os.path.isfile(os.path.join(base_dir, j.lstrip("/")))
            if not (in_cache or in_static):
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
            permalink = _fetch_ig_real_permalink(media_id, ig_token)
            conn.execute(
                "UPDATE threads_posts SET ig_status = 'published', ig_media_id = ?, ig_permalink = ?, ig_published_at = ? WHERE id = ?",
                (media_id, permalink, now_iso, post_id),
            )
            conn.commit()
            log_automation_event(
                conn, "instagram", "success", f"IG #{post_id}",
                f"已發佈 IG 4:5 3 頁輪播圖（media_id={media_id}）",
                permalink,
            )
            return {"ok": True, "mode": "meta_ig_api_v27", "media_id": media_id, "permalink": permalink}
        except Exception as exc:
            err_msg = f"Meta Instagram API error: {exc}"
            print(f"[IG Publish Failed] post_id={post_id} {err_msg}", flush=True)
            conn.execute("UPDATE threads_posts SET ig_status = 'failed' WHERE id = ?", (post_id,))
            conn.commit()
            log_automation_event(
                conn, "instagram", "failed", f"IG #{post_id}",
                "IG 3 頁輪播發佈失敗",
                err_msg,
            )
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
        "deepseek": "DeepSeek",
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
            "deepseek": "你有冇試過開住 DeepSeek 深度思考解決生活定返工難題？覺得邊樣最驚喜？留言分享👇",
        }
        engage_q = work_questions.get(tool, "你返工最想用 AI 幫你慳返邊段時間？留言話我知👇")
        ig_opener = f"返工慳時間必學｜{lesson_row['title_zh']}，先 Save 低遲下一定用得著 📌"
        ig_hashtags = f"#LearnAIAsia #香港打工仔 #香港AI教學 #{tool_disp}教學 #AI生活應用"
        topic_tag = f"{tool_disp}教學"

    deep_link_threads_zh = f"{site_url.rstrip('/')}/?lesson={lid}&lang=zh&utm_source=threads&utm_medium=reply1_zh"
    deep_link_threads_en = f"{site_url.rstrip('/')}/?lesson={lid}&lang=en&utm_source=threads&utm_medium=reply1_en"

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
            f"{deep_link_threads_zh}\n\n"
            f"免註冊可即睇 1 篇，免費註冊每日睇 2 篇＋送 1 次客製 AI 解答＋全套 AI 101問；想全站無限睇、解鎖 7 日前歷史精華庫＋朝早 8 點提你＋每日 10 次客製 AI 問答，"
            f"Pro 首月 US$1（約 HK$8）試晒成個月，啱用先由次月按正價 US$4.99/月（一杯咖啡價錢）續訂，唔啱隨時一鍵取消。"
        )
        threads_reply_en = (
            f"Full copy-paste prompt template + walkthrough right here 👇\n"
            f"{deep_link_threads_en}\n\n"
            f"Read 1 free without signup, or register free for 2/day + 1 Custom AI Q&A trial + all 101 AI guides. "
            f"Want unlimited access, full 7+ day archive, 8 AM alerts & 10/day Custom Q&A? Try Pro for US$1 your first month, then US$4.99/mo (cancel anytime)."
        )
        ig_footer_zh = (
            f"👉 完整一鍵即抄 Prompt 指令＋示範短片，撳主頁 Bio 連結（learnaiasia.com）免費拎！\n"
            f"免註冊可即睇 1 篇，免費註冊每日睇 2 篇＋送 1 次客製 AI 解答＋全套 AI 101問；想全站無限睇＋解鎖 7 日前歷史精華庫＋每日 08:00 提你＋每日 10 次客製 AI 問答，"
            f"Pro 首月 US$1（約 HK$8）試晒成個月，啱用先由次月按正價 US$4.99/月（一杯咖啡價錢）續訂，唔啱隨時一鍵取消。\n\n"
        )
        ig_footer_en = (
            f"👉 Tap the link in bio (learnaiasia.com) for the full copy-paste prompt & walkthrough.\n"
            f"Updated daily 08:00 HKT · Free 2/day + 1 Custom AI Q&A trial + AI 101 · Pro US$1 first month, then US$4.99/mo (cancel anytime).\n\n"
        )
    else:
        threads_reply_zh = (
            f"完整可以直接一鍵複製嘅中英文 Prompt 範本＋實操示範放晒喺呢度👇\n"
            f"{deep_link_threads_zh}\n\n"
            f"網站免註冊即可免費試睇 1 篇（免費註冊每日睇 2 篇＋送 1 次客製 AI 解答＋全套 AI 101問，返工同生活攻略都有），快啲 Save 低備用！"
        )
        threads_reply_en = (
            f"Full copy-paste prompt template + walkthrough right here 👇\n"
            f"{deep_link_threads_en}\n\n"
            f"Read 1 playbook free with no signup (or register free for 2/day + 1 Custom AI Q&A trial + all 101 AI guides) — bookmark it for later!"
        )
        ig_footer_zh = (
            f"👉 完整一鍵即抄 Prompt 指令＋示範短片，撳主頁 Bio 連結（learnaiasia.com）免費拎！\n"
            f"每日朝早 08:00 自動更新，免註冊可免費試睇 1 篇，免費註冊每日睇 2 篇＋送 1 次客製 AI 解答＋免費睇晒 AI 101問。\n\n"
        )
        ig_footer_en = (
            f"👉 Tap the link in bio (learnaiasia.com) for the full copy-paste prompt & walkthrough.\n"
            f"Updated daily at 08:00 HKT · Read 1 free without signup, or register free for 2/day + 1 Custom AI Q&A trial + all 101 AI guides.\n\n"
        )

    en_hook = (
        f"AI isn't just for office work — {tool_disp} solves this everyday headache in 3 minutes:"
        if is_life
        else f"Still spending 30 minutes doing this manually? {tool_disp} handles it in 3 minutes:"
    )
    en_q = (
        "What everyday hassle (travel, budgeting, meal prep, shopping) do you want AI to solve next? 👇"
        if is_life
        else "Which repetitive workday task would you hand off to AI first? 👇"
    )
    threads_main_en = (
        f"{en_hook}\n\n"
        f"{lesson_row['title_en']}\n\n"
        f"{bullets_en}\n\n"
        f"{en_q}"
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

    xhs_pkg = _build_xhs_package(lesson_row)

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
        "xhs_title": xhs_pkg["xhs_title"],
        "xhs_caption": xhs_pkg["xhs_caption"],
        "xhs_tags": xhs_pkg["xhs_tags"],
    }


def _build_xhs_package(lesson_row) -> dict:
    """
    Build a 100% Xiaohongshu-compliant Simplified Chinese content pack:
      - High-CTR title strictly <= 20 Chinese chars (XHS title field limit)
      - Scannable Simplified Chinese body with ZERO external URLs and ZERO XHS throttled words
      - Curated high-search #话题标签 for organic XHS discovery
    """
    tool = (lesson_row["ai_tool"] or "chatgpt").lower()
    tool_disp = {
        "chatgpt": "ChatGPT",
        "gemini": "Gemini",
        "claude": "Claude",
        "antigravity": "Antigravity",
        "muse": "Meta Muse",
        "deepseek": "DeepSeek",
    }.get(tool, tool.upper())
    track = (lesson_row["content_track"] if "content_track" in lesson_row.keys() else "") or "work"
    is_life = track == "life"

    raw_title_sc = to_simplified((lesson_row["title_zh"] or "").strip())
    # Clean concise <= 20 char XHS hook title
    short_core = re.sub(r"[「」『』【】（）()]", "", raw_title_sc)
    if "！" in short_core:
        parts = [p.strip() for p in short_core.split("！") if p.strip()]
        cand = parts[0] if len(parts[0]) >= 8 else short_core
    elif "？" in short_core:
        parts = [p.strip() for p in short_core.split("？") if p.strip()]
        cand = parts[0] + "？" if len(parts[0]) >= 8 else short_core
    else:
        cand = short_core
    if tool_disp.lower() not in cand.lower() and len(cand) + len(tool_disp) + 1 <= 20:
        cand = f"{tool_disp}｜{cand}"
    xhs_title = cand[:20].rstrip("，、：；|｜ ")

    summary_sc = to_simplified((lesson_row["summary_zh"] or "").strip())
    steps_raw = json.loads(lesson_row["steps_zh"] or "[]")
    steps_sc = [to_simplified(_clean_hk_step(s)) for s in steps_raw if (s or "").strip()][:4]
    tips_raw = json.loads(lesson_row["tips_zh"] or "[]")
    tip_sc = to_simplified(tips_raw[0]) if tips_raw else ""

    steps_block = "\n".join([f"{i}️⃣ {s}" for i, s in enumerate(steps_sc, 1)])
    opener = (
        f"姐妹们/打工人必存！原来用 {tool_disp} 搞定这件事只要 3 分钟，亲测真的省心又省钱👇"
        if is_life
        else f"打工人别再傻傻加班了！用 {tool_disp} 这样做，原本半小时的活 3 分钟搞定👇"
    )
    tip_block = f"\n💡 避坑小贴士：\n{tip_sc}\n" if tip_sc else ""
    safe_cta = (
        "📌 完整可直接复制的指令模板已经放进图 3 了！\n"
        "怕划走找不到记得先【点赞＋收藏】，评论区扣「指令」或留言你最想解决的生活/职场问题，下期继续出保姆级拆解！"
    )

    tool_tag = tool_disp.replace(" ", "")
    if is_life:
        xhs_tags = f"#{tool_tag} #AI生活应用 #AI工具推荐 #效率神器 #普通人用AI #实用干货 #省钱攻略"
    else:
        xhs_tags = f"#{tool_tag} #打工人效率 #AI办公 #职场干货 #AI指令 #实用技巧 #拒绝加班"

    xhs_caption = (
        f"{opener}\n\n"
        f"✨ 核心思路：\n{summary_sc}\n\n"
        f"🧭 3 分钟保姆级步骤：\n{steps_block}\n"
        f"{tip_block}\n"
        f"{safe_cta}\n\n"
        f"{xhs_tags}"
    )
    # Strict safety scrub: strip any accidental URL or domain from XHS copy so account never gets throttled
    xhs_caption = re.sub(r"https?://\S+|learnaiasia\.com", "", xhs_caption, flags=re.IGNORECASE).strip()
    return {
        "xhs_title": xhs_title,
        "xhs_caption": xhs_caption,
        "xhs_tags": xhs_tags,
    }


def ensure_xhs_pack_for_threads_post(conn, post_id: int) -> dict:
    """Generate or refresh the 3:4 Xiaohongshu pack (copy + 3 PNG/SVG slides) for an existing threads_posts row."""
    tp = conn.execute("SELECT * FROM threads_posts WHERE id = ?", (post_id,)).fetchone()
    if not tp:
        return {"ok": False, "error": "Post not found"}
    lesson_row = conn.execute("SELECT * FROM lessons WHERE id = ?", (tp["lesson_id"],)).fetchone() if tp["lesson_id"] else None
    if not lesson_row:
        lesson_row = conn.execute("SELECT * FROM lessons ORDER BY hot_score DESC LIMIT 1").fetchone()
    if not lesson_row:
        return {"ok": False, "error": "No lesson found"}
    xhs_pkg = _build_xhs_package(lesson_row)
    xhs_slides = generate_xhs_carousel_for_lesson(lesson_row, xhs_title=xhs_pkg["xhs_title"])
    conn.execute(
        """
        UPDATE threads_posts
        SET xhs_title = ?, xhs_caption = ?, xhs_tags = ?, xhs_slides_json = ?
        WHERE id = ?
        """,
        (
            xhs_pkg["xhs_title"],
            xhs_pkg["xhs_caption"],
            xhs_pkg["xhs_tags"],
            json.dumps(xhs_slides, ensure_ascii=False),
            post_id,
        ),
    )
    conn.commit()
    return {"ok": True, "xhs_title": xhs_pkg["xhs_title"], "xhs_slides": xhs_slides}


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
    xhs_slides = generate_xhs_carousel_for_lesson(lesson_row, xhs_title=pkg.get("xhs_title", ""))
    generate_reel_mp4_for_lesson(lesson_row)

    cur = conn.execute(
        """
        INSERT INTO threads_posts (
            lesson_id, scheduled_date_hkt, caption_zh, caption_en,
            threads_reply_zh, threads_reply_en, threads_topic_tag,
            ig_caption_zh, ig_caption_en, ig_alt_text_zh, ig_alt_text_en, ig_slides_json,
            xhs_title, xhs_caption, xhs_tags, xhs_slides_json,
            ig_status, cover_image, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'draft', ?, 'draft', ?)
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
            pkg.get("xhs_title", ""),
            pkg.get("xhs_caption", ""),
            pkg.get("xhs_tags", ""),
            json.dumps(xhs_slides, ensure_ascii=False),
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
        Learn AI Asia (learnaiasia.com) · 免費會員每日 2 篇＋送 1 次客製 AI 解答 · Pro 首月 US$1 試用（解鎖全歷史庫，其後每月 US$4.99，可隨時取消）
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
    if queued > 0:
        log_automation_event(
            conn, "email", "success", f"08:00 早報 ({today})",
            f"已派發 {queued} 則 Pro 會員早報提醒（Resend={'已啟用' if resend_key else '站內模式'}）",
        )
    else:
        log_automation_event(
            conn, "email", "skipped", f"08:00 早報 ({today})",
            "今日無新增待派發 Pro 會員早報（可能已寄出或未有 Pro 訂閱者）",
        )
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
    ai_keywords = ("ai", "gpt", "chatgpt", "claude", "gemini", "antigravity", "muse", "deepseek", "深度求索", "prompt", "agent", "llm", "excel", "workflow", "生成ai", "人工智慧", "人工智能")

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
                    low = f"{r['raw_title']} {r.get('origin', '')}".lower()
                    ai_guess = "deepseek" if "deepseek" in low else "muse" if "muse" in low else "claude" if "claude" in low else "gemini" if "gemini" in low else "antigravity" if "antigravity" in low else "chatgpt"
                    prof_guess = ["it_eng"] if any(w in low for w in ("code", "sql", "agent", "mcp", "cli", "github", "python")) else ["student", "admin_hr"]
                    draft_item = rewrite_raw_post_to_draft(
                        r.get("raw_text") or r["raw_title"], ai_guess, prof_guess, r["likes"], r["comments"], r["shares"], r["origin"], gemini_key
                    )
                    # Strict translation purity gate: NEVER accept untranslated English/Japanese into ZH!
                    if not _is_valid_zh_content(draft_item.get("title_zh", ""), draft_item.get("summary_zh", "")):
                        log_automation_event(
                            conn, "collector", "rejected", (r.get("raw_title") or "")[:90],
                            "外語來源翻譯未通過純繁中審查（含未翻譯英文／日文），已自動攔截拒絕",
                            f"origin={r.get('origin', '')} | raw_title={r.get('raw_title', '')}",
                        )
                        continue
                    already_handled = conn.execute(
                        "SELECT id FROM draft_lessons WHERE topic_key = ? AND status IN ('pending', 'approved')",
                        (draft_item["topic_key"],),
                    ).fetchone()
                    if already_handled:
                        log_automation_event(
                            conn, "collector", "skipped", draft_item.get("title_zh", "")[:90],
                            "偵測到相同主題已處理過，自動跳過避免重複",
                            draft_item["topic_key"],
                        )
                        continue
                    did, st = enqueue_draft_lesson(conn, draft_item)
                    if st == "queued":
                        queued_count += 1
                        queued_draft_ids.append(did)
                        log_automation_event(
                            conn, "collector", "success", draft_item.get("title_zh", "")[:90],
                            f"已從實時來源翻譯改寫並排入草稿 #{did}",
                            f"tool={draft_item.get('ai_tool')} | topic={draft_item['topic_key']}",
                        )
        except Exception as live_exc:
            print(f"[daily_updater] live RSS collector warning: {live_exc}", flush=True)
            log_automation_event(
                conn, "collector", "warning", "RSS / Gemini 實時抓取",
                "實時來源抓取過程出現異常，已自動切換精選備貨庫補位",
                str(live_exc),
            )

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
            d_meta = conn.execute("SELECT title_zh, ai_tool, topic_key FROM draft_lessons WHERE id = ?", (did,)).fetchone()
            res = approve_draft_lesson(conn, did, trigger_side_effects=False)
            if res.get("ok"):
                if res.get("outcome") == "merged":
                    published_merged += 1
                    log_automation_event(
                        conn, "publish", "success", (d_meta["title_zh"] if d_meta else f"Draft #{did}")[:90],
                        "相似主題已自動合併強化至現有文章（無重複發佈）",
                        d_meta["topic_key"] if d_meta else "",
                    )
                else:
                    published_added += 1
                    log_automation_event(
                        conn, "publish", "success", (d_meta["title_zh"] if d_meta else f"Draft #{did}")[:90],
                        f"已自動發佈全新返工教學上網站（{(d_meta['ai_tool'] if d_meta else '').upper()}）",
                        d_meta["topic_key"] if d_meta else "",
                    )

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
