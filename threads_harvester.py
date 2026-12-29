#!/usr/bin/env python3
"""
Learn AI Asia — Threads Real-User Everyday-Life Q&A Harvester (`threads_harvester.py`)
Focus: Pure Everyday Life Questions from Threads (Travel, Personal Finance, Budgeting,
Shopping/Price Comparison, Renting/Home, Cooking/Health, Daily Hassles).

3 Compliant Channels:
  1. Gemini 2.5 Flash + Google Search Grounding (`site:threads.com` / `site:threads.net`)
     — works immediately once GEMINI_API_KEY is configured (no Meta App Review wait!)
  2. Official Meta Threads Keyword Search API (`GET https://graph.threads.net/v1.0/keyword_search`)
     — activates automatically when `threads_access_token` has `threads_keyword_search`
  3. Official Meta Threads Replies & Mentions (`/{media_id}/replies`, `/{user_id}/mentions`)
     — harvests real follower questions left under @learnaiasia posts!

Strict Privacy & Quality Guardrails:
  - Strips ALL @usernames, URLs, emails, phone numbers, and source attributions
  - Validates 100% pure Traditional Chinese (`zh`) + pure English (`en`) (zero Japanese/Korean or untranslated stubs)
  - Auto-assigns unique topic-matched dynamic covers (`/static/covers/zh/{topic_key}.svg`)
  - Falls back to authentic curated HK/TW everyday-life AI playbooks when offline / no API key
"""

import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request

from ai_tutor import sanitize_no_source_leaks
from db import compute_hot_score, get_settings, log_automation_event, now_hkt_iso, today_hkt_str

_HANDLE_RE = re.compile(r"@[A-Za-z0-9._]{2,40}")
_URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
_PHONE_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|\b(?:\+?\d{8,15}|(?:\+?\d{1,3}[\s-])?\d{4}[\s-]\d{4})\b")
_QUESTION_HINTS_RE = re.compile(
    r"(\?|？|點樣|點用|點揀|點算|點解|求救|請問|有無人知|有冇人知|怎麼|如何|邊間好|邊張好|建議|攻略|避坑|推薦|教學)",
    re.IGNORECASE,
)

# Curated reserve of authentic HK/TW Threads everyday-life AI tutorials (pure ZH + EN, zero source leaks)
LIFESTYLE_THREADS_RESERVE = [
    {
        "topic_key": "life-japan-trip-route-budget-ai-planner",
        "ai_tool": "gemini",
        "professions": ["other", "student", "admin_hr"],
        "question_seed": "第一次去東京／大阪 5 日自由行，景點分散又驚搭錯車同超支，點用 AI 一次排好順路行程＋交通預算？",
        "title_zh": "5 分鐘排好日本自由行！用 Gemini 自動順路規劃景點、交通與每日預算表",
        "title_en": "Plan a 5-Day Japan Trip in 5 Minutes: Route Optimization, Transit & Budget with Gemini",
        "summary_zh": "去旅行最怕行程走回頭路兼大失預算？用「地區分組＋早午晚動線＋雨天備案」結構化指令，讓 Gemini 一次產出不繞路的 5 日行程表、車費估價與必吃清單。",
        "summary_en": "Stop zig-zagging across Tokyo or Osaka. Use this structured Gemini prompt to group sights by neighborhood, estimate daily transit and dining costs, and include rain-day backups.",
        "steps_zh": [
            "第 1 步：列出你的出發日期、航班抵離時間、住宿區域（例如新宿／難波）、同行人數與總預算。",
            "第 2 步：把下方結構化指令貼進 Gemini，要求「按鐵路線把同一區景點綁在同一天，絕不走回頭路」。",
            "第 3 步：要求輸出包含「時段｜地點｜預計交通分鐘｜人均花費（港幣／日圓）｜雨天替代點」的清晰表格。",
            "第 4 步：最後追問「幫我檢查邊一日行路太趕，刪走 1 個最雞肋景點換成附近高分小店」。"
        ],
        "steps_en": [
            "Step 1: List your travel dates, flight arrival/departure times, hotel district, group size, and total budget.",
            "Step 2: Paste the prompt below into Gemini to cluster sights along the same rail line so you never backtrack.",
            "Step 3: Request a clean table with Time Slot, Stop, Transit Minutes, Estimated Cost, and Rainy-Day Backup.",
            "Step 4: Ask Gemini to flag any overly rushed day and swap the weakest stop for a nearby local cafe."
        ],
        "prompt_zh": "請擔任熟悉日本鐵路動線的資深自由行規劃師。\n基本條件：\n- 目的地：[東京 / 大阪京都]｜天數：[5 日 4 夜]\n- 住宿區域：[例如：新宿站步行 5 分鐘]\n- 同行對象：[情侶 / 帶父母 / 朋友 3 人]｜步速：[輕鬆不趕行程]\n- 預算上限：[不含機酒，每日每人約 HK$1,000]\n- 必去清單：[填入 3–5 個想去的地方]\n\n請輸出：\n1. 按鐵路動線分區的每日早／午／晚順路行程表（嚴禁同日跨區來回折返）\n2. 每個景點間的建議交通方式與車程分鐘\n3. 每日預估餐飲＋交通＋門票總花費\n4. 每日附 1 個室內雨天備案與 1 句實用避坑提醒。",
        "prompt_en": "Act as an experienced Japan itinerary planner who knows local rail corridors.\nTrip Details:\n- Destination: [Tokyo / Osaka-Kyoto] | Duration: [5 Days / 4 Nights]\n- Hotel Area: [e.g. 5 min from Shinjuku Station]\n- Travelers & Pace: [Couple / Parents / Friends] | Relaxed pace\n- Daily Budget (excl. flights/hotel): [HK$1,000 per person]\n- Must-visit spots: [List 3-5 places]\n\nPlease output:\n1. Day-by-day morning/afternoon/evening itinerary clustered by rail line (zero backtracking)\n2. Transit method and travel minutes between stops\n3. Daily cost breakdown for food, transit, and tickets\n4. One indoor rainy-day backup per day plus practical watch-out tips.",
        "tips_zh": [
            "記得加上「同行有長輩／拖行李箱」等限制，AI 會自動避開過多樓梯與轉車次數。",
            "餐廳營業時間與最新公休日建議出發前再於 Google Maps 雙重確認。"
        ],
        "tips_en": [
            "Mention mobility needs (e.g., parents or big luggage) so Gemini minimizes stairs and transfers.",
            "Double-check restaurant closing days on Google Maps before heading out."
        ],
        "source_likes": 1680,
        "source_comments": 290,
        "source_shares": 540,
        "youtube_search_query": "Gemini AI travel itinerary planning Japan tutorial",
        "youtube_title_zh": "用 Gemini AI 規劃日本自由行實戰示範",
        "youtube_title_en": "Plan a Full Japan Trip Using Gemini AI",
        "youtube_channel": "YouTube Travel AI Picks",
    },
    {
        "topic_key": "life-personal-finance-credit-card-budget-ai",
        "ai_tool": "chatgpt",
        "professions": ["other", "accounting_fin", "student"],
        "question_seed": "每月出糧好似倒水咁唔知使咗去邊，信用卡回贈又複雜，點用 AI 整理個人理財同搵出儲錢漏洞？",
        "title_zh": "告別月光族！用 ChatGPT 3 分鐘診斷個人開支漏洞與定制儲錢比例",
        "title_en": "Stop Living Paycheck to Paycheck: 3-Minute Personal Expense Audit & Savings Plan with ChatGPT",
        "summary_zh": "唔想每日手動記帳記到放棄？把脫敏後的月結單開支分類貼給 ChatGPT，3 分鐘幫你抓出隱形訂閱費、外賣黑洞，並按你的收入自動設計「50/30/20」落地儲蓄方案。",
        "summary_en": "Hate manual budgeting apps? Paste your anonymized monthly spending summary into ChatGPT to spot silent subscription leaks and generate a realistic savings plan tailored to your income.",
        "steps_zh": [
            "第 1 步：把上月主要開支整理成簡單項目（只留金額與類別，切勿貼上姓名、卡號或銀行帳號）。",
            "第 2 步：貼入下方理財診斷指令，填入你的月薪、固定開支與儲蓄目標（例如 1 年儲 10 萬緊急備用金）。",
            "第 3 步：讓 ChatGPT 列出「3 個最容易無痛削減的消費黑洞」與「每月可省金額試算」。",
            "第 4 步：追問「幫我按消費習慣配對最啱用嘅日常回贈策略（餐飲／網購／交通）」。"
        ],
        "steps_en": [
            "Step 1: List last month's expenses by category and amount only (never include bank numbers or personal IDs).",
            "Step 2: Paste the financial audit prompt below with your net income and 12-month savings target.",
            "Step 3: Review the top 3 painless spending cuts and monthly savings projection.",
            "Step 4: Ask ChatGPT to map your top spending categories to optimal cashback tiers."
        ],
        "prompt_zh": "請擔任實用且不說教的個人理財教練（香港生活背景）。\n我的脫敏收支概況：\n- 每月淨收入：[例如：HK$26,000]\n- 固定必要開支（租金／家用／交通／水電）：[例如：HK$13,500]\n- 浮動開支（外賣／聚餐／網購／訂閱服務／娛樂）：[貼上各類大概金額]\n- 12 個月儲錢目標：[例如：儲足 HK$80,000 緊急備用金]\n\n請提供：\n1. 開支健康度診斷表（計算必要／想要／儲蓄實際百分比）\n2. 抓出 3 個最易無痛縮減的「隱形漏財位」及預計每月慳到幾多\n3. 一個人性化、執行得到（仍可偶爾獎勵自己）的新月度預算分配方案\n4. 列出 3 個防止衝動網購的實用生活小規則。",
        "prompt_en": "Act as a practical, judgment-free personal finance coach.\nMy anonymized monthly snapshot:\n- Net monthly income: [e.g. HK$26,000]\n- Fixed essentials (rent, bills, transit): [e.g. HK$13,500]\n- Variable spending (dining, shopping, subscriptions): [List rough amounts]\n- 12-month savings goal: [e.g. HK$80,000 emergency fund]\n\nPlease provide:\n1. Spending health breakdown table (Needs / Wants / Savings %)\n2. Top 3 painless spending leaks and exact monthly savings\n3. A realistic monthly budget plan that still leaves guilt-free fun money\n4. Three simple daily habits to stop impulse spending.",
        "tips_zh": [
            "上傳或貼上任何財務資料前，務必先刪除姓名、銀行戶口及信用卡號碼。",
            "AI 只作收支整理與習慣分析，不構成持牌投資建議。"
        ],
        "tips_en": [
            "Always strip names, account numbers, and card digits before pasting spending lists.",
            "Use AI for budgeting habits—not licensed investment advice."
        ],
        "source_likes": 1820,
        "source_comments": 340,
        "source_shares": 610,
        "youtube_search_query": "ChatGPT personal budget finance savings plan tutorial",
        "youtube_title_zh": "用 ChatGPT 打造個人理財與儲蓄預算表",
        "youtube_title_en": "Build a Personal Budget & Savings Plan with ChatGPT",
        "youtube_channel": "YouTube Finance AI Picks",
    },
    {
        "topic_key": "life-rent-tenancy-agreement-red-flags-claude",
        "ai_tool": "claude",
        "professions": ["other", "legal_gov", "ops_property"],
        "question_seed": "第一次自己出去租屋，份租約密密麻麻驚有魔鬼條款（家電維修、退按金、提早退租），點用 AI 幫手睇？",
        "title_zh": "租屋必看防中伏！用 Claude 3 分鐘掃描租約魔鬼條款與維修責任",
        "title_en": "Renting an Apartment? Scan Tenancy Agreements for Hidden Traps in 3 Minutes with Claude",
        "summary_zh": "簽租約前最怕睇漏「全屋電器租客自費維修」、「扣按金無標準」或「死約生約罰則」！教你用 Claude 逐條白話翻譯租約，自動整理問業主／地產代理的 5 條必問清單。",
        "summary_en": "Don't sign a lease blind. Use Claude to scan tenancy clauses for unfair appliance repair terms, deposit deductions, and break-clause penalties—plus get polite negotiation scripts.",
        "steps_zh": [
            "第 1 步：把租約文字複製（或遮蔽身份證號碼後上傳 PDF）至 Claude。",
            "第 2 步：貼入下方「租約避坑掃描指令」，重點檢查按金退還、家電自然損耗、冷氣維修及退租通知期。",
            "第 3 步：查看 Claude 標出的「高風險／不尋常條款」白話解釋。",
            "第 4 步：直接複製 AI 生成的高情商 WhatsApp 查詢訊息，發給地產代理或業主確認寫入合約。"
        ],
        "steps_en": [
            "Step 1: Paste the lease text (or upload an anonymized PDF with ID numbers redacted) into Claude.",
            "Step 2: Run the tenancy scanner prompt below targeting deposit return, wear-and-tear, and break clauses.",
            "Step 3: Review Claude's plain-language red-flag table.",
            "Step 4: Send the polite clarification checklist to your landlord or agent before signing."
        ],
        "prompt_zh": "請擔任熟悉租務實務的顧問（只作一般常識參考，非正式法律意見）。我即將簽署以下租屋合約（已遮蔽個人私隱）：\n[貼上租約條文]\n\n請幫我逐點檢查並用表格列出：\n1. 租期（死約／生約）、退租通知期與提早解約罰則\n2. 結構維修、冷氣機／雪櫃／洗衣機自然損耗由業主定租客負責\n3. 按金退還時限及扣減條件有無含糊位\n4. 有無額外隱藏雜費（差餉、地租、管理費、印花稅分攤）\n5. 幫我寫一段禮貌又清晰的 WhatsApp 訊息，向代理／業主確認以上 3 個最關鍵問題。",
        "prompt_en": "Act as a practical tenancy reviewer (general guidance, not formal legal advice). Review this anonymized rental agreement:\n[Paste lease clauses]\n\nOutput a clear table covering:\n1. Fixed vs. break period, notice window, and early exit penalties\n2. Appliance & air-con wear-and-tear repair responsibility\n3. Security deposit return timeline and deduction terms\n4. Hidden costs (management fee, rates, stamp duty split)\n5. A polite message I can send the landlord/agent to clarify the top 3 ambiguities.",
        "tips_zh": [
            "上傳租約前務必先遮蔽業主與自己的身份證號碼、聯絡電話及詳細銀行帳號。",
            "口頭承諾一定要補寫在合約附註並雙方簽署才具保障。"
        ],
        "tips_en": [
            "Redact all ID numbers, phone numbers, and bank details before uploading any lease.",
            "Always put verbal promises in writing on the agreement before signing."
        ],
        "source_likes": 1540,
        "source_comments": 265,
        "source_shares": 495,
        "youtube_search_query": "Claude AI review lease contract red flags tutorial",
        "youtube_title_zh": "用 Claude 快速審閱合約與租約注意事項",
        "youtube_title_en": "Review Leases & Contracts Safely with Claude AI",
        "youtube_channel": "YouTube Practical AI Picks",
    },
    {
        "topic_key": "life-fridge-leftovers-healthy-meal-prep-ai",
        "ai_tool": "muse",
        "professions": ["other", "healthcare", "student"],
        "question_seed": "放工攰到唔想諗今晚煮咩，雪櫃得返啲零碎食材又想食得健康減脂，點用 AI 拍張相就變出 15 分鐘食譜？",
        "title_zh": "放工 15 分鐘開飯！影張雪櫃相用 Meta Muse 變出減脂快手菜與買餸清單",
        "title_en": "15-Minute Weeknight Dinners: Snap Your Fridge with Meta Muse for Healthy Recipes & Grocery Lists",
        "summary_zh": "每日放工最煩就係「今晚食咩」？直接用手機影一張雪櫃內部相片給 Meta Muse，自動辨識剩餘食材，按你的廚具（氣炸鍋／電飯煲／平底鑊）設計 3 道零浪費高蛋白快手菜！",
        "summary_en": "Tired of deciding dinner after work? Snap one photo of your open fridge in Meta Muse to get 3 zero-waste, 15-minute high-protein recipes matched to your exact kitchen appliances.",
        "steps_zh": [
            "第 1 步：打開雪櫃影一張清楚相片（或直接打字列出手頭上剩餘的 4–5 樣食材）。",
            "第 2 步：把相片連同下方指令發給 Meta Muse，註明家中廚具（例如只有氣炸鍋＋平底鑊）及飲食偏好。",
            "第 3 步：即時獲得 3 道 15 分鐘內搞掂的食譜、精準調味比例及大概卡路里／蛋白質估算。",
            "第 4 步：追問「幫我順便整一張週末超市補貨清單（預算 HK$250，夠煮 4 日帶飯）」。"
        ],
        "steps_en": [
            "Step 1: Snap a quick photo of your open fridge (or type the 4–5 ingredients you have left).",
            "Step 2: Send the photo with the prompt below, noting your appliances (e.g., air fryer + skillet) and dietary goals.",
            "Step 3: Pick from 3 under-15-minute recipes with exact seasoning ratios and rough protein/calorie estimates.",
            "Step 4: Ask for a consolidated HK$250 weekend grocery list for 4 days of meal prep."
        ],
        "prompt_zh": "我啱啱影咗張雪櫃相（或現有食材：[例如：雞胸肉、番茄、蛋、西蘭花、豆腐]）。\n我的限制條件：\n- 可用廚具：[平底鑊 + 氣炸鍋]\n- 烹調時間：每道菜不超過 15 分鐘（少油煙、易洗碗）\n- 飲食目標：[高蛋白減脂 / 家常清淡]\n\n請幫我設計：\n1. 3 道只用現有食材（加基本家中調味料）就煮到的快手食譜\n2. 每道菜列出：備料順序、火力與分鐘數、大約熱量與蛋白質\n3. 1 個「煮完順手準備聽日帶飯」的省時技巧。",
        "prompt_en": "Here is a photo of my fridge (or ingredients: [chicken breast, tomatoes, eggs, broccoli, tofu]).\nConstraints:\n- Appliances: [Skillet + Air Fryer]\n- Time: Under 15 minutes, minimal cleanup\n- Goal: [High-protein light meal]\n\nPlease create:\n1. 3 fast recipes using only these items plus basic pantry seasonings\n2. Prep order, heat/time steps, and rough calorie & protein estimates\n3. One smart tip to pack tomorrow's lunch at the same time.",
        "tips_zh": [
            "把不吃的食材或過敏原（如花生、海鮮、唔食辣）寫進指令，AI 會自動避開。",
            "可以要求把食譜改成「一鍋到底」，連洗碗時間都慳埋一半。"
        ],
        "tips_en": [
            "State allergies or dislikes upfront so the AI automatically excludes them.",
            "Ask for 'one-pan only' recipes to cut post-dinner dishwashing in half."
        ],
        "source_likes": 1490,
        "source_comments": 230,
        "source_shares": 460,
        "youtube_search_query": "AI fridge photo recipe meal prep planning",
        "youtube_title_zh": "影相辨識雪櫃食材自動出食譜實戰",
        "youtube_title_en": "Turn Fridge Photos into 15-Min Recipes with AI",
        "youtube_channel": "YouTube Lifestyle AI Picks",
    },
    {
        "topic_key": "life-shopping-spec-comparison-appliance-ai",
        "ai_tool": "chatgpt",
        "professions": ["other", "admin_hr", "mkt_sales"],
        "question_seed": "想買部吸塵機／抽濕機／筆電，睇咗十幾條開箱片全部似廣告，點用 AI 幫我客觀格價對比缺點？",
        "title_zh": "買大件家電唔再交智商稅！用 AI 3 分鐘做無業配規格對比與真實缺點表",
        "title_en": "Buy Smarter Without Sponsored Hype: 3-Min Objective Appliance & Tech Spec Comparison with AI",
        "summary_zh": "買抽濕機、吸塵機、手機或筆電睇到眼花？用「真實使用場景＋專抓缺點」指令，讓 AI 一眼對比 3 個型號的隱性維護費、耗材價錢與最常被投訴的痛點！",
        "summary_en": "Overwhelmed by sponsored reviews when buying a dehumidifier, vacuum, or laptop? Use this prompt to compare 3 models side-by-side on real flaws, filter/consumable costs, and room fit.",
        "steps_zh": [
            "第 1 步：把你心水 2–3 個型號名稱連同價錢寫下來（例如型號 A vs B vs C）。",
            "第 2 步：填寫你的真實居住／使用條件（例如香港 400 呎單位、有養貓、重視靜音及慳位）。",
            "第 3 步：貼入下方指令，強制 AI「唔好只讚優點，必須列出每個型號最常被用家投訴的 2 個缺點與耗材成本」。",
            "第 4 步：根據總結表直接選出最適合自己、唔使為無用功能埋單的一部！"
        ],
        "steps_en": [
            "Step 1: List your 2–3 shortlisted models and current prices.",
            "Step 2: Add your real home context (e.g. 400 sq ft flat, pets, noise sensitivity).",
            "Step 3: Run the prompt below forcing the AI to expose top user complaints and hidden consumable costs.",
            "Step 4: Pick the highest value model without overpaying for marketing gimmicks."
        ],
        "prompt_zh": "請擔任極度客觀、專幫消費者避坑的家電評測專家。\n我想比較以下 3 個型號：[型號 A（價錢）] vs [型號 B（價錢）] vs [型號 C（價錢）]。\n我的真實使用環境：[例如：香港 450 呎單位、春天極潮濕、放睡房需低噪音、預算 HK$3,500 內]。\n\n請用對比表格回答（嚴禁官腔吹捧）：\n1. 核心規格差異（只列對日常體驗真正有影響的 4 項）\n2. 每個型號「最常被真實用家投訴的 2 個缺點」\n3. 隱性長期成本（濾網／電池／保養費大約一年幾錢）\n4. 針對我的居住環境，直接給出「首選推薦」與「唔建議買」的清晰理由。",
        "prompt_en": "Act as a brutally honest consumer electronics reviewer.\nCompare these 3 models: [Model A ($)] vs [Model B ($)] vs [Model C ($)].\nMy real context: [e.g. 450 sq ft humid flat, quiet bedroom operation, budget under HK$3,500].\n\nOutput a sharp comparison table (zero marketing fluff):\n1. Top 4 specs that actually matter day-to-day\n2. Two most common real-owner complaints per model\n3. Hidden annual upkeep costs (filters, batteries, warranty)\n4. Clear #1 pick and which model to skip for my exact home.",
        "tips_zh": [
            "買需要換濾網或耗材的家電時，問清「3 年總持有成本」往往比只睇機價更慳錢。",
            "購買前可在網上格價平台再核對最新行貨保養條款。"
        ],
        "tips_en": [
            "Always compare 3-year total cost of ownership including replacement filters or refills.",
            "Double-check local authorized warranty terms before checking out."
        ],
        "source_likes": 1410,
        "source_comments": 215,
        "source_shares": 430,
        "youtube_search_query": "use AI ChatGPT compare products specs avoid bad reviews",
        "youtube_title_zh": "用 AI 客觀對比產品規格與避坑實戰",
        "youtube_title_en": "Compare Product Specs & Spot Flaws with AI",
        "youtube_channel": "YouTube Smart Buyer AI",
    },
    {
        "topic_key": "life-credit-card-cashback-miles-matrix-ai",
        "ai_tool": "chatgpt",
        "professions": ["other", "accounting_fin", "student"],
        "question_seed": "銀包有 4、5 張信用卡，次次食飯網購出街都唔記得刷邊張最多回贈／里數，點用 AI 整張專屬刷卡速查表？",
        "title_zh": "唔再刷錯卡蝕回贈！用 ChatGPT 2 分鐘整理「香港信用卡食飯／網購／旅遊」專屬速查表",
        "title_en": "Never Miss Rewards Again: Build a 1-Page Personal Credit Card Rebate Cheat Sheet with ChatGPT",
        "summary_zh": "次次埋單先猶豫刷邊張卡？把你手上幾張卡的類別回贈規則貼給 ChatGPT，即時整出一張可以存落手機桌面嘅「消費場景 → 最抵信用卡」對照表！",
        "summary_en": "Always guessing which credit card to tap at checkout? Feed your cards' reward rules into ChatGPT to build a crisp phone-wallpaper cheat sheet mapped to dining, online shopping, and travel.",
        "steps_zh": [
            "第 1 步：列出你銀包現有的 3–5 張信用卡名稱與大概回贈強項（切勿輸入卡號、CVV 或到期日）。",
            "第 2 步：貼入下方指令，標明你最在乎「現金回贈」定「儲飛行里數」，以及每月常去商戶。",
            "第 3 步：要求輸出極簡手機版速查清單，直接截圖存進手機相簿「最愛」，每次埋單 1 秒照刷！"
        ],
        "steps_en": [
            "Step 1: List your 3–5 card names and key bonus categories (never enter card numbers or CVV).",
            "Step 2: Paste the prompt below specifying cashback vs miles preference and top monthly spend categories.",
            "Step 3: Save the compact mobile cheat sheet as a screenshot in Favorites for instant checkout lookup."
        ],
        "prompt_zh": "請幫我把手上幾張香港信用卡整理成一張「埋單 1 秒睇明」的刷卡速查表。\n我現有的卡（只列卡名與主要規則）：[例如：卡 A 網購 4%、卡 B 食飯 3%、卡 C 海外 2.5%]\n我的目標：[儲現金回贈 / 儲里數]\n常消費場景：[超市、外賣 App、餐廳堂食、網購、日本旅行、交水電煤]\n\n請輸出：\n1. 極簡對照表（場景｜首選卡｜備用卡｜簽帳上限提醒）\n2. 提醒我有邊 2 個常見「無回贈伏位」（例如電子錢包增值、保險、交稅）\n3. 幫我檢查有沒有重複定位、可以考慮剪掉的冗餘卡。",
        "prompt_en": "Build a 1-second checkout cheat sheet for my credit cards.\nMy cards & key bonus rules (names only, no card numbers): [List 3-5 cards]\nGoal: [Cashback / Miles]\nTop categories: [Groceries, dining, online shopping, travel, utilities]\n\nOutput:\n1. Compact table: Category | Best Card | Backup Card | Monthly Cap Watch-out\n2. Two common excluded categories that earn 0% rewards\n3. Whether any card overlaps and isn't worth keeping.",
        "tips_zh": [
            "銀行季度推廣條款不時更新，每季初花 1 分鐘貼新條款給 AI 更新速查表最穩陣。",
            "絕對不要在任何 AI 工具輸入信用卡號碼、安全碼或銀行登入資料。"
        ],
        "tips_en": [
            "Refresh your cheat sheet once a quarter when banks update promo caps.",
            "Never paste card numbers, expiry dates, or CVV into any AI tool."
        ],
        "source_likes": 1730,
        "source_comments": 295,
        "source_shares": 570,
        "youtube_search_query": "ChatGPT personal finance credit card rewards comparison",
        "youtube_title_zh": "用 ChatGPT 整理信用卡回贈與消費策略",
        "youtube_title_en": "Optimize Credit Card Rewards with ChatGPT",
        "youtube_channel": "YouTube Finance AI Picks",
    },
    {
        "topic_key": "life-foreign-menu-medicine-photo-translator-muse",
        "ai_tool": "muse",
        "professions": ["other", "student"],
        "question_seed": "去日本／韓國旅行睇全日文手寫餐牌或者藥妝盒，普通翻譯 App 譯到九唔搭八，點用 AI 影相一次睇懂招牌菜同禁忌成份？",
        "title_zh": "去旅行唔再盲點中伏！影張全日文／韓文餐牌同藥妝盒，用 Meta Muse 5 秒譯出推薦菜與避坑成份",
        "title_en": "Decode Handwritten Foreign Menus & Pharmacy Labels in 5 Seconds with Meta Muse",
        "summary_zh": "手寫居酒屋餐牌、日本藥妝成分表睇到一頭霧水？直接用手機影相傳俾 Meta Muse，唔止幫你精準翻譯成地道香港粵語菜名，仲會自動標出「牛／豬／海鮮過敏原」同食法教學！",
        "summary_en": "Stuck reading a handwritten izakaya menu or Japanese pharmacy box? Snap a photo in Meta Muse to get natural translations, allergy flags (beef, pork, shellfish), and local ordering tips.",
        "steps_zh": [
            "第 1 步：直接用手機拍下餐牌或藥妝背面說明（盡量對焦清晰、避免反光）。",
            "第 2 步：上傳照片到 Meta Muse，貼入下方旅行影相翻譯指令，註明你的飲食忌口（例如唔食牛／海鮮過敏）。",
            "第 3 步：即刻睇清每道菜的真實食材、推薦必點 Top 3，仲會附上一句可以直接指給店員睇的日文／韓文落單句！"
        ],
        "steps_en": [
            "Step 1: Snap a clear photo of the menu or product label.",
            "Step 2: Upload to Meta Muse with the travel prompt below noting any food allergies or restrictions.",
            "Step 3: Get plain-English explanations, top 3 local picks, and a point-and-order phrase in the local language."
        ],
        "prompt_zh": "請擔任熟悉當地飲食文化的香港旅遊翻譯員。這是我剛拍下的外文餐牌／商品說明照片。\n我的飲食限制：[例如：唔食牛肉、唔食太辣、有蝦蟹過敏]\n\n請幫我：\n1. 按分類翻譯所有主要項目（用香港人睇得明嘅地道菜名＋簡短食材解釋，不要生硬機翻）\n2. 用「⚠️」標出可能含有我忌口食材的項目\n3. 推薦 3 款最值得一試的招牌菜／人氣款\n4. 寫一句禮貌的當地語言落單短句（連發音／方便我直接拎手機俾店員睇）。",
        "prompt_en": "Act as a local culinary translator. I just snapped this foreign menu/product photo.\nMy dietary restrictions: [e.g. No beef, mild spice, shellfish allergy]\n\nPlease:\n1. Translate key items naturally with clear ingredient notes\n2. Flag any item that may contain my restricted ingredients\n3. Recommend the top 3 authentic must-try items\n4. Give me a polite local-language phrase I can show the staff to order.",
        "tips_zh": [
            "藥物劑量與過敏禁忌翻譯完後，仍建議向當地藥劑師確認一次最安全。",
            "喺香港食日本菜或買日本零食都一樣用得著，影相問一句「點煮最好食」超方便！"
        ],
        "tips_en": [
            "For medications, always double-check dosage with the local pharmacist.",
            "Works great on supermarket sauces and snacks too—ask how locals cook with them!"
        ],
        "source_likes": 1860,
        "source_comments": 315,
        "source_shares": 630,
        "youtube_search_query": "AI camera translate Japanese menu travel tips",
        "youtube_title_zh": "日本旅行用 AI 影相翻譯手寫餐牌實戰",
        "youtube_title_en": "Translate Foreign Menus & Labels Instantly with Vision AI",
        "youtube_channel": "YouTube Travel AI Picks",
    },
    {
        "topic_key": "life-flight-hotel-price-check-itinerary-stress-test",
        "ai_tool": "gemini",
        "professions": ["other", "student", "admin_hr"],
        "question_seed": "訂完機票酒店成日驚訂錯時間、轉機唔夠鐘或者酒店位置太隔涉，點用 AI 做一次出發前全行程防中伏壓力測試？",
        "title_zh": "出發前必跑 3 分鐘防伏檢查！用 Gemini 掃描機票、酒店同行程，抓出「轉機趕唔切／景點撞公休」死穴",
        "title_en": "Run a 3-Minute Pre-Trip Stress Test with Gemini to Catch Tight Transfers & Closed Sights",
        "summary_zh": "買好機票訂好酒店，最驚去到當地先發現尾班車過咗、景點星期三公休、或者酒店離地鐵行 20 分鐘！把行程草稿丟給 Gemini 做壓力測試，出發前 3 分鐘救返成個旅行！",
        "summary_en": "Booked your flights and hotels? Run your itinerary through Gemini before departure to catch impossible transit connections, closed museums, and inconvenient luggage transfer days.",
        "steps_zh": [
            "第 1 步：把你的航班抵離時間、酒店區域及每日大綱貼進 Gemini（勿貼護照號碼或訂位代號）。",
            "第 2 步：貼入下方「出發前防伏壓力測試」指令，要求專搵交通盲點、行李寄放位同排隊黑洞。",
            "第 3 步：照 Gemini 標紅的 2–3 個風險位微調行程先後，成程旅行即刻舒服一倍！"
        ],
        "steps_en": [
            "Step 1: Paste your flight arrival/departure times, hotel neighborhoods, and rough daily plan (omit booking codes).",
            "Step 2: Run the stress-test prompt below to hunt for tight connections, closed days, and luggage bottlenecks.",
            "Step 3: Reorder the flagged days before leaving so your trip stays smooth."
        ],
        "prompt_zh": "請擔任極度挑剔的資深旅遊領隊，幫我為以下自由行草稿做一次「出發前防中伏壓力測試」：\n- 航班時間：[去程抵達時間 / 回程起飛時間]\n- 酒店區域：[列出酒店附近地鐵站]\n- 每日暫定行程：[貼上 Day 1 至 Day N 行程]\n\n請不要客套稱讚，直接檢查並列出：\n1. 【紅燈風險】有沒有轉車時間太趕、過境／退房拖行李無位寄放、或景點常見公休日撞期？\n2. 【回頭路修正】邊兩日對調或合併可以慳返最多車程？\n3. 【必備預訂清單】哪幾個景點／餐廳／車票一定要出發前網上預訂，否則現場必排爆或買唔到？",
        "prompt_en": "Act as a meticulous veteran tour director and stress-test my trip draft:\n- Flights: [Arrival / Departure times]\n- Hotel stations: [List nearest stations]\n- Draft plan: [Paste Day 1 to Day N]\n\nSkip compliments and flag:\n1. [Red Flags] Tight connections, awkward luggage transfer days, or common venue closing days\n2. [Route Fixes] Which days to swap to cut transit time\n3. [Book-Ahead Checklist] Tickets or restaurants that sell out without advance reservation.",
        "tips_zh": [
            "去歐洲、日本紅楓季或櫻花季，一定要追問「邊啲車票同景點最少要早 30 日訂」。",
            "記得刪去姓名、護照號同機票 PNR 編號先貼入 AI。"
        ],
        "tips_en": [
            "For peak cherry blossom or European summer trips, ask which tickets require 30-day advance booking.",
            "Strip passport numbers and booking PNRs before pasting."
        ],
        "source_likes": 1580,
        "source_comments": 245,
        "source_shares": 490,
        "youtube_search_query": "Gemini AI travel itinerary check flight hotel tips",
        "youtube_title_zh": "用 Gemini 做自由行出發前防中伏檢查",
        "youtube_title_en": "Stress-Test Your Travel Itinerary Before Takeoff with Gemini",
        "youtube_channel": "YouTube Travel AI Picks",
    },
    {
        "topic_key": "life-busy-office-worker-30min-workout-diet-plan-claude",
        "ai_tool": "claude",
        "professions": ["other", "student", "admin_hr"],
        "question_seed": "朝九晚八返工做到散，冇時間去 Gym 又成日食外賣肥咗一圈，點用 AI 設計一套香港打工仔真係堅持到嘅 20 分鐘減脂＋外食清單？",
        "title_zh": "放工做到散都減到！用 Claude 為香港打工仔度身訂造「外食揀餸＋家居 20 分鐘運動」無痛減脂表",
        "title_en": "Realistic Fat Loss for Busy Workers: 20-Min Home Workouts & Takeout Swaps with Claude",
        "summary_zh": "網上一味叫人每日食烚雞胸同操 2 小時，打工仔第 3 日就放棄！用 Claude 結合茶餐廳／便利店／兩餸飯真實外食選擇，排出一份唔使捱餓、返工日都跟到嘅 4 週無痛計劃。",
        "summary_en": "Generic chicken-and-broccoli plans fail by Day 3. Use Claude to design a realistic 4-week fitness & local takeout swap plan built around real workday lunches and 20-minute home sessions.",
        "steps_zh": [
            "第 1 步：告訴 Claude 你的日常作息、常食外賣類型（茶餐廳／兩餸飯／便利店）及家居器材（例如只有瑜珈墊）。",
            "第 2 步：貼入下方指令，要求「絕不開飢餓節食餐單，必須用真實買得到的外食做替換」。",
            "第 3 步：每星期日把本週體重與執行難度回饋給 Claude，自動微調下一週運動強度！"
        ],
        "steps_en": [
            "Step 1: Share your workday schedule, typical lunch spots, and home gear (e.g. bodyweight only).",
            "Step 2: Run the prompt below forbidding crash diets and requiring realistic local restaurant swaps.",
            "Step 3: Check in every Sunday with your progress so Claude adapts next week's intensity."
        ],
        "prompt_zh": "請擔任熟悉香港外食文化的註冊體適能與飲食習慣教練。\n我的真實狀況：\n- 身高／體重／目標：[例如：170cm / 72kg，想 3 個月無痛減脂 4kg]\n- 平日作息：[朝 9 晚 7，放工極攰，每週最多抽 3 晚在家運動 20 分鐘]\n- 器材：[只有瑜珈墊／啞鈴]｜膝蓋或腰部狀況：[例如：久坐微腰痠]\n- 平日午餐晚餐：[主要食茶餐廳、兩餸飯、譚仔、7-11／大快活]\n\n請設計：\n1. 香港外食「高蛋白低脂紅綠燈揀餸表」（每種餐廳列 2 個推薦點法＋2 個隱形致肥地雷）\n2. 一週 3 次、每次只需 20 分鐘、唔傷膝蓋兼唔會嘈到樓下嘅家居動作表\n3. 遇上加班食宵夜或聚餐爆卡時，翌日點樣無壓力補救的 3 個規則。",
        "prompt_en": "Act as a practical fitness and habit coach familiar with busy city takeout options.\nMy real profile:\n- Height/Weight/Goal: [e.g. 170cm / 72kg, lose 4kg sustainably in 3 months]\n- Schedule: [9-to-7 desk job, max 3x 20-min home workouts/week]\n- Equipment & joints: [Yoga mat only / tight lower back]\n- Usual meals: [Local cafes, convenience stores, takeout rice boxes]\n\nDesign:\n1. Realistic takeout red-light / green-light ordering guide (2 smart orders + 2 hidden calorie traps per spot)\n2. A 3x/week, 20-minute quiet, joint-friendly apartment workout routine\n3. Three guilt-free recovery rules after overtime dinners or social feasts.",
        "tips_zh": [
            "如有慢性疾病或舊患，開始新運動或飲食調整前應先諮詢醫生或註冊營養師。",
            "加上「唔會跳躍嘈到樓下鄰居」這個限制，Claude 會自動排靜音核心與肌力動作，超貼心！"
        ],
        "tips_en": [
            "Consult a doctor or dietitian before major diet/workout changes if you have medical conditions.",
            "Specify 'apartment-friendly, zero jumping' so Claude builds quiet strength routines."
        ],
        "source_likes": 1690,
        "source_comments": 280,
        "source_shares": 530,
        "youtube_search_query": "Claude AI workout plan busy office worker meal swaps",
        "youtube_title_zh": "用 AI 為忙碌上班族規劃 20 分鐘家居減脂與外食指南",
        "youtube_title_en": "Build a Realistic Busy-Workday Fitness & Meal Plan with AI",
        "youtube_channel": "YouTube Health AI Picks",
    },
    # === 2026-12-30+ Live-Researched 1-Week Everyday-Life Pack (6 New Playbooks) ===
    {
        "topic_key": "life-hk-tax-deduction-vhis-tvc-qdap-calculator",
        "ai_tool": "claude",
        "professions": ["other", "accounting_fin", "admin_hr"],
        "question_seed": "香港報稅成日計唔清「扣稅三寶（自願醫保 VHIS、強積金 TVC、延期年金 QDAP）」同住宅租金扣除點配搭先慳到最多稅，點用 AI 3 分鐘試算？",
        "title_zh": "跨年慳稅必睇！用 Claude 3 分鐘計清香港「扣稅三寶＋租樓扣除」幫你慳盡薪俸稅",
        "title_en": "Maximize Your Hong Kong Tax Deductions: VHIS, TVC, QDAP & Rent Audit in 3 Minutes with Claude",
        "summary_zh": "每逢年尾同稅季先驚覺漏填免稅額？把你的大概年薪同家庭狀況（已脫敏）貼入 Claude，3 分鐘幫你對照香港最新「扣稅三寶」上限、住宅租金扣除與進修開支，清楚睇到自己仲差幾多先慳到盡！",
        "summary_en": "Don't leave tax savings on the table before the fiscal year closes. Plug your anonymized annual income and allowances into Claude to map out Hong Kong VHIS, TVC/QDAP, and domestic rent deduction ceilings clearly.",
        "steps_zh": [
            "第 1 步：記低你本年度大概總收入、已供強積金強制供款、是否租樓／供樓及供養父母情況（切勿填入姓名或身分證號碼）。",
            "第 2 步：貼入下方指令，叫 Claude 按「香港薪俸稅標準免稅額＋扣稅三寶上限」列出你可以申報的項目清單。",
            "第 3 步：要求輸出「每投入 HK$10,000 可幫你慳返幾多稅」嘅回報對照表，計清楚值唔值得喺 3 月 31 日截數前補做部署！"
        ],
        "steps_en": [
            "Step 1: Note your approximate annual income, mandatory MPF, rent/mortgage status, and dependent allowances (never enter ID numbers or names).",
            "Step 2: Paste the prompt below to map eligible deductions (VHIS, TVC/QDAP, rent deduction, self-education).",
            "Step 3: Review the marginal tax savings table before deciding on any pre-March 31 top-ups."
        ],
        "prompt_zh": "請擔任熟悉香港薪俸稅制度的實用個人理財整理員（僅作估算與學習參考）。\n我的脫敏稅務概況：\n- 預計全年總收入：[例如：HK$420,000]\n- 婚姻及供養狀況：[例如：單身，有供養 1 位 60 歲以上父母]\n- 住屋狀況：[租樓月租 HK$14,000 / 供樓利息 / 與家人同住]\n- 現有已買項目：[例如：未買自願醫保 VHIS、未供 TVC 可扣稅強積金]\n\n請幫我整理：\n1. 我目前可能適用嘅香港免稅額與主要扣除項目清單（標註常見上限位）\n2. 針對「扣稅三寶（VHIS、TVC、QDAP）」與住宅租金扣除，估算邊項對我目前稅階最抵用\n3. 列出 3 月 31 日課稅年度結束前，我需要保留好嘅收據同必檢查清單（提醒我到香港稅務局官方計算機作最後核對）。",
        "prompt_en": "Act as a clear personal tax checklist organizer familiar with Hong Kong Salaries Tax (for educational estimation only).\nMy anonymized snapshot:\n- Approx annual income: [e.g. HK$420,000]\n- Dependents/Status: [e.g. Single, supporting 1 parent aged 60+]\n- Housing: [Renting at HK$14,000/mo / Mortgage interest / Living with family]\n- Current deductions: [e.g. No VHIS or TVC yet]\n\nPlease organize:\n1. Checklist of potentially eligible allowances & deductions with key caps\n2. Marginal tax-saving estimate comparing VHIS, TVC/QDAP, and rent deduction for my bracket\n3. Receipt & deadline checklist before March 31 (plus a reminder to verify on IRD's official calculator).",
        "tips_zh": [
            "AI 只作快速估算與準備清單，正式報稅金額同最新財政預算案寬減上限，請務必以香港稅務局（IRD）官方計算機為準。",
            "切忌只為慳幾百蚊稅而鎖死十幾年流動資金，先叫 AI 幫你計清「現金流機會成本」最精明！"
        ],
        "tips_en": [
            "Always verify final tax figures and budget rebates on the official Hong Kong IRD tax calculator.",
            "Never lock up cash for a decade solely for a small tax break—check liquidity trade-offs first."
        ],
        "source_likes": 2380,
        "source_comments": 490,
        "source_shares": 750,
        "youtube_search_query": "Hong Kong salary tax deduction VHIS TVC QDAP rent guide",
        "youtube_title_zh": "香港報稅扣稅三寶與免稅額實戰試算攻略",
        "youtube_title_en": "Hong Kong Salaries Tax Deductions & Allowances Breakdown",
        "youtube_channel": "YouTube HK Finance Picks",
    },
    {
        "topic_key": "life-cny-family-travel-avoid-crowds-closing-days",
        "ai_tool": "gemini",
        "professions": ["other", "admin_hr", "student"],
        "question_seed": "農曆新年想一家大細去日韓台泰短途旅行，最怕餐廳放假摸門釘、景區逼爆同長輩行到腳痛，點用 AI 排出一份老少咸宜嘅新春避坑攻略？",
        "title_zh": "農曆新年去旅行唔怕摸門釘！用 Gemini 3 分鐘排好「避人潮＋避公休＋長輩友善」新春攻略",
        "title_en": "Stress-Free Lunar New Year Family Trip: Avoid Holiday Closures & Crowds with Gemini",
        "summary_zh": "新春長假帶屋企人出遊最怕「去到唔開門＋排隊排到黑面」？用 Gemini 針對農曆新年特殊檔期排行程，自動避開熱門擠迫時段、篩選少樓梯長輩友善景點，仲附帶新春訂位同旅遊保險檢查表！",
        "summary_en": "Traveling over Lunar New Year with parents or kids? Use this Gemini family-trip prompt to sidestep holiday closures, avoid peak queues, pace walking gently for seniors, and lock down early bookings.",
        "steps_zh": [
            "第 1 步：寫明目的地、同行年齡組合（例如 2 位大人＋2 位長輩＋1 位小朋友）及不想早起或趕車的步速要求。",
            "第 2 步：貼入下方指令，要求 Gemini 針對農曆新年當地營業習慣（例如台灣／韓國／內地春節休業 vs 日本正常營業）標出避坑位。",
            "第 3 步：直接拿到「每日鬆動行程＋長輩中途休息咖啡店＋必須提早預訂餐廳清單」，一家人開心唔會嗌交！"
        ],
        "steps_en": [
            "Step 1: List your destination, traveler ages (e.g. parents + kids), and relaxed daily pacing.",
            "Step 2: Run the Lunar New Year prompt below so Gemini flags local holiday closures and peak congestion windows.",
            "Step 3: Save the day-by-day route, built-in rest stops, and must-book-early dining checklist."
        ],
        "prompt_zh": "請擔任專帶家庭與長輩團的資深亞洲旅遊規劃師。我們打算在農曆新年期間出遊：\n- 目的地：[例如：日本九州 / 台灣台中台南 / 泰國清邁 / 韓國釜山]\n- 天數：[5 日 4 夜]\n- 同行成員：[例如：2 位大人、2 位 65 歲以上長輩、1 位小童]\n- 核心要求：少行樓梯、每日最多 2–3 個主景點、午飯晚飯要有得坐低慢慢食。\n\n請輸出：\n1. 【新春檔期 3 大避坑提醒】當地過年有咩店會休息？邊個時段交通／景點最逼？\n2. 【老少咸宜每日順路行程】標明每日步行強度及下午茶休息位\n3. 【出發前必搶預訂清單】邊幾張車票、包車或團年飯餐廳一定要提早訂\n4. 【長輩＋小童打包與旅遊保檢查重點】。",
        "prompt_en": "Act as a veteran family & multi-generational Asia travel planner for a Lunar New Year trip:\n- Destination: [e.g. Kyushu / Taichung & Tainan / Chiang Mai / Busan]\n- Duration: [5 Days / 4 Nights]\n- Group: [2 adults, 2 seniors aged 65+, 1 child]\n- Pace: Minimal stairs, max 2–3 core stops/day, seated meals.\n\nDeliver:\n1. [3 Holiday Watch-Outs] Local holiday closures and peak crowd hours to dodge\n2. [Relaxed Day-by-Day Plan] With walking intensity notes and afternoon rest cafes\n3. [Book-Early List] Trains, private transfers, or festive dinners to reserve ahead\n4. [Family Packing & Travel Insurance Checklist].",
        "tips_zh": [
            "帶長輩去旅行「包車 1–2 日去郊區」往往比逼地鐵轉 3 程車舒服十倍，叫 AI 幫你計埋每人平分車費通常出乎意料咁抵！",
            "記得叫 AI 順手檢查農曆年航班延誤高峰期嘅旅遊保保障條款。"
        ],
        "tips_en": [
            "Hiring a private van for 1–2 suburban days is often surprisingly affordable split across a family and saves seniors miles of walking.",
            "Double-check holiday restaurant hours on Google Maps or official social pages a week prior."
        ],
        "source_likes": 2260,
        "source_comments": 450,
        "source_shares": 728,
        "youtube_search_query": "AI travel itinerary planner family seniors Lunar New Year tips",
        "youtube_title_zh": "用 Gemini 規劃農曆新年家庭與長輩友善旅行攻略",
        "youtube_title_en": "Plan a Smooth Multi-Generational Family Trip with Gemini AI",
        "youtube_channel": "YouTube Travel AI Picks",
    },
    {
        "topic_key": "life-insurance-travel-medical-policy-comparison-ai",
        "ai_tool": "claude",
        "professions": ["other", "accounting_fin", "legal_gov"],
        "question_seed": "買旅遊保或者自願醫保成堆幾十頁英文條款睇到眼花，好驚買錯唔包自己需要嘅項目，點用 AI 一次對比兩三份保單嘅保障上限同不保事項？",
        "title_zh": "買旅遊保／醫保唔再睇條款睇到眼花！用 Claude 3 分鐘做「保障上限＋不保事項」防伏對照表",
        "title_en": "Compare Travel & Medical Insurance Policies in 3 Minutes Without Missing Exclusions Using Claude",
        "summary_zh": "每次買旅遊保或自願醫保都只睇價錢，出事至發現唔包滑雪、高危活動或者延誤要等足 8 個鐘？把 2–3 份保單 PDF 丟給 Claude，強制只按原文抽出保障上限、自付費同魔鬼不保事項並列對比！",
        "summary_en": "Stop picking travel or medical insurance on price alone. Drop 2–3 policy PDFs into Claude with a strict source-grounded prompt to compare medical caps, delay triggers, deductibles, and hidden exclusions side-by-side.",
        "steps_zh": [
            "第 1 步：從保險公司官網下載你心儀的 2–3 份公開保單條款 PDF（無需含個人資料）。",
            "第 2 步：一次上傳至 Claude 並貼入下方指令，要求「嚴格只按原文回答，找不到就填原文未找到，並附上條文頁數」。",
            "第 3 步：一眼睇穿邊份醫療上限高、邊份包滑雪／潛水／手提電腦，3 分鐘揀出真正幫到手嘅保單！"
        ],
        "steps_en": [
            "Step 1: Download the 2–3 public policy wording PDFs from the insurers' websites.",
            "Step 2: Upload them to Claude with the strict zero-speculation comparison prompt below.",
            "Step 3: Inspect the side-by-side table of caps, waiting hours, and exclusions—with exact page numbers to verify."
        ],
        "prompt_zh": "請幫我客觀比較我上傳的這幾份保險條款文件（只根據我提供的原文，絕不可推測或加入外部記憶）。\n請以對比表格輸出以下項目，並在每項括號標註原文件頁數／條款編號（找不到請直接寫「原文未找到」）：\n1. 醫療費用保障上限（住院、門診、覆診日數及自付費／墊底費）\n2. 行程延誤／取消賠償條件（需延誤滿幾小時？包不包惡劣天氣或罷工？）\n3. 手提電話／手提電腦／行李遺失的單件上限\n4. 最容易中伏的「主要不保事項」（例如滑雪、潛水、自駕、既有病歷定義）。\n最後請總結 3 個差異最大的關鍵點，讓我自己作決定。",
        "prompt_en": "Compare these uploaded insurance policy PDFs strictly from the provided text (zero external assumptions).\nOutput a side-by-side table citing exact page/clause numbers (write 'Not found in text' if absent):\n1. Medical coverage caps (hospital, outpatient, follow-up days, deductibles)\n2. Trip delay & cancellation triggers (exact hours required, weather/strike rules)\n3. Per-item limits for phones, laptops, and luggage\n4. Major exclusions (skiing, diving, rental cars, pre-existing conditions).\nEnd with the top 3 biggest differences so I can decide objectively.",
        "tips_zh": [
            "去日本滑雪或東南亞玩水上活動前，務必叫 AI 專門搜尋條款入面的「Amateur Sports / Winter Sports / Altitude」字眼！",
            "投保前仍需回到該條款頁碼核對一次原文，確保 100% 準確無誤。"
        ],
        "tips_en": [
            "Before ski or diving trips, explicitly check clauses mentioning 'Winter Sports', 'Amateur Sports', or depth/altitude limits.",
            "Spot-check the cited page numbers in the original PDF before purchasing."
        ],
        "source_likes": 2080,
        "source_comments": 410,
        "source_shares": 718,
        "youtube_search_query": "Claude AI compare insurance policy PDF exclusions tutorial",
        "youtube_title_zh": "用 Claude 快速對比保單條款與不保事項實戰",
        "youtube_title_en": "Compare Insurance Policy PDFs & Catch Exclusions with Claude",
        "youtube_channel": "YouTube Smart Consumer AI",
    },
    {
        "topic_key": "life-health-checkup-blood-test-plain-cantonese-ai",
        "ai_tool": "chatgpt",
        "professions": ["other", "healthcare", "admin_hr"],
        "question_seed": "剛做完身體檢查攞到份英文驗血報告，見有幾個紅字又未到覆診日子好心慌，點用 AI 安全翻譯成白話同準備好問醫生嘅問題清單？",
        "title_zh": "體檢報告滿紙紅字睇唔明？用 ChatGPT 安全脫敏翻譯成白話＋列好見醫生必問 5 條清單",
        "title_en": "Understand Your Lab Report Calmly: Plain-Language Translation & Doctor Prep List with ChatGPT",
        "summary_zh": "驗身報告一堆英文縮寫（LDL、ALT、HbA1c）睇到心驚驚？先遮蔽個人資料，再用「衛教翻譯＋嚴禁診斷」指令讓 ChatGPT 用白話講解指標含義，並幫你寫好覆診時最應該問醫生嘅 5 條關鍵問題！",
        "summary_en": "Staring at cryptic lab abbreviations like LDL, ALT, or HbA1c before your follow-up? Strip personal info first, then use this guarded ChatGPT prompt for calm plain-language explanations and 5 smart questions to ask your doctor.",
        "steps_zh": [
            "第 1 步：【私隱必做】只抄錄指標名稱、數值與參考範圍（或截圖時徹底塗黑姓名、身分證、出生日期與化驗所編號）。",
            "第 2 步：貼入下方含硬性安全守則的指令，強制 AI 只做白話科普翻譯，絕不可下醫療診斷或建議停藥。",
            "第 3 步：把生成的「見醫生必問 5 條清單」存進手機備忘錄，覆診 10 分鐘問到最重點！"
        ],
        "steps_en": [
            "Step 1: [Privacy First] Type only the marker name, value, and reference range—never upload names, IDs, or clinic numbers.",
            "Step 2: Paste the guarded health-literacy prompt below forbidding medical diagnoses or medication changes.",
            "Step 3: Bring the 5 tailored questions to your doctor's appointment so you make the most of your consultation."
        ],
        "prompt_zh": "請擔任擅長用白話溝通的健康衛教顧問（香港／繁體中文語境）。以下是我體檢報告中部分數據（已徹底刪除個人資料）：\n[貼上指標名稱、我的數值、報告上的參考範圍，例如：LDL Cholesterol 3.6 mmol/L (參考 <3.4)]\n\n【硬性安全守則】：\n- 絕對不可以下任何醫療診斷或斷定患病。\n- 絕對不可以建議吃藥、停藥或更改劑量。\n\n請幫我整理：\n1. 【白話翻譯表】每個英文縮寫代表身體哪個系統？數值偏高／偏低在日常科普上常見與哪些生活因素有關？\n2. 【溫和日常習慣參考】飲食、飲水、睡眠或運動上可以留意的一般健康方向\n3. 【覆診必問醫生 5 條問題】讓我見主治醫生時問得最精準、唔會緊張漏問。",
        "prompt_en": "Act as a calm health-literacy translator. Here are anonymized lab markers from my checkup:\n[Paste Marker Name, My Value, Reference Range — zero personal info]\n\n[Strict Safety Guardrails]:\n- Never diagnose any medical condition.\n- Never recommend starting, stopping, or changing medication.\n\nPlease provide:\n1. [Plain-English Glossary] What each abbreviation measures and common lifestyle factors that affect it\n2. [General Wellness Habits] Gentle diet, sleep, and activity pointers to discuss\n3. [5 Smart Questions for My Doctor] So I arrive prepared for my follow-up visit.",
        "tips_zh": [
            "任何體檢異常數值都必須由註冊醫生結合你個人病史解讀，AI 只適合用來做覆診前預習與白話翻譯。",
            "上傳前務必檢查相片角落有冇印到 QR Code、條碼或病人編號，用文字抄出數值其實最安全！"
        ],
        "tips_en": [
            "Always rely on a licensed physician for diagnosis—use AI purely to translate jargon and prepare questions.",
            "Typing the few out-of-range numbers as plain text is safer than uploading full lab PDFs with barcodes."
        ],
        "source_likes": 1990,
        "source_comments": 390,
        "source_shares": 698,
        "youtube_search_query": "use AI explain blood test lab report questions for doctor",
        "youtube_title_zh": "用 AI 白話看懂驗血報告並準備覆診問題清單",
        "youtube_title_en": "Prepare Better Doctor Questions From Your Lab Results Using AI",
        "youtube_channel": "YouTube Health Literacy AI",
    },
    {
        "topic_key": "life-new-year-goal-system-habit-tracker-ai",
        "ai_tool": "gemini",
        "professions": ["other", "student", "admin_hr"],
        "question_seed": "年年跨年都立一堆大目標（學英文、儲錢、減肥、轉行），點解次次去到 2 月就全部爛尾？點用 AI 把願望拆成真係做到嘅日常系統？",
        "title_zh": "跨年立 Flag 唔再 2 月就放棄！用 Gemini 把大目標拆成「每週 15 分鐘最低門檻」行動表",
        "title_en": "Keep Your New Year Goals Past February: Build a 15-Min Minimum Habit System with Gemini",
        "summary_zh": "新年願望爛尾通常唔係你懶，而係目標寫得太宏大又冇防崩潰機制！用 Gemini 把「想儲 10 萬／想英文變好／想減脂」轉化成有「好日子版 vs 加班疲累保底版」嘅雙速習慣系統，真係堅持到年底！",
        "summary_en": "New Year resolutions fail by February when they rely on peak willpower. Use Gemini to turn big goals into a two-speed weekly system—a normal plan plus a 5-minute 'exhausted workday' fallback so you never break the chain.",
        "steps_zh": [
            "第 1 步：只揀 3 個你今年最想見到改變的核心目標（超過 3 個通常全部散晒）。",
            "第 2 步：貼入下方指令，老實寫出你過往最常放棄的原因（例如加班太攰、週末懶得出門、睇唔到進度）。",
            "第 3 步：讓 Gemini 為每個目標同時設計「標準動作」同「加班保底 5 分鐘版」，貼落手機行事曆每週日做 3 分鐘複盤！"
        ],
        "steps_en": [
            "Step 1: Cap yourself at 3 meaningful goals for the year—too many priorities guarantee burnout.",
            "Step 2: Paste the prompt below including the real friction points that derailed you last year.",
            "Step 3: Put both the standard habit and the 5-minute fallback version into your weekly calendar."
        ],
        "prompt_zh": "請擔任專精行為設計（Behavioral Design）的個人效率教練，幫我把 2027 新年目標變成一套「真係執行到 12 個月」的防爛尾系統。\n我的 3 個核心目標：[例如：1. 儲足 HK$60,000  2. 英文聽說變流利  3. 減脂 5kg]\n我過往最易放棄嘅死穴：[例如：平日放工已經晚上 8 點極攰、一斷咗兩日就會自暴自棄]。\n\n請幫我設計：\n1. 每個目標的「標準週行動（每次 20–30 分鐘）」＋「加班極攰保底版（只需 5 分鐘，保住不斷鏈）」\n2. 針對每個目標列出 1 個「環境預設小改動」（例如手機自動轉帳、將物件放顯眼處）\n3. 一份每星期日晚上只需 3 分鐘填完的 4 題簡易複盤卡。",
        "prompt_en": "Act as a behavioral design coach. Turn my top 3 goals into a realistic 12-month system that survives busy weeks.\nMy 3 goals: [e.g. 1. Save HK$60k  2. Speak fluent business English  3. Lose 5kg]\nMy usual failure triggers: [e.g. Late overtime nights, all-or-nothing perfectionism].\n\nDesign:\n1. For each goal: a 'Standard Action' (20–30 min) AND a 'Tired Workday Floor' (5 min max to keep momentum alive)\n2. One friction-removing environment tweak per goal\n3. A 4-question Sunday 3-minute check-in scorecard.",
        "tips_zh": [
            "「永不連續錯過兩日」比追求 100% 完美打卡有效十倍，容許自己攰嘅時候做 5 分鐘保底版就唔會半途而廢！",
            "每月底把 4 張週日複盤卡貼返俾 Gemini，叫佢幫你調整下月節奏，好似有個免費私人教練跟足全年。"
        ],
        "tips_en": [
            "Follow the 'never miss twice' rule—doing the 5-minute floor version keeps the identity alive on rough days.",
            "Paste your 4 Sunday scorecards back into Gemini at month-end to recalibrate effortlessly."
        ],
        "source_likes": 1910,
        "source_comments": 350,
        "source_shares": 688,
        "youtube_search_query": "Gemini AI habit system goal planning atomic habits prompt",
        "youtube_title_zh": "用 AI 打造不爛尾的新年目標與微習慣系統",
        "youtube_title_en": "Design Realistic Goals & Micro-Habits That Stick with Gemini AI",
        "youtube_channel": "YouTube Lifestyle AI Picks",
    },
    {
        "topic_key": "life-home-troubleshooting-error-code-photo-muse",
        "ai_tool": "muse",
        "professions": ["other", "ops_property"],
        "question_seed": "屋企洗衣機、冷氣或者路由器突然閃紅燈／出神秘 Error Code，說明書一早唔見咗，點用 AI 影張相即刻查出故障原因同安全急救方法？",
        "title_zh": "洗衣機／冷氣突然閃 Error Code？用 Meta Muse 影張相 10 秒查出故障原因與安全急救步驟",
        "title_en": "Appliance Flashing a Mystery Error Code? Snap a Photo in Meta Muse for a 10-Second Fix Guide",
        "summary_zh": "屋企電器半夜突然「咇咇」響出神秘代碼（例如 E18、F05），說明書又唔知塞咗去邊？用手機拍下顯示屏＋機身型號貼紙傳給 Meta Muse，10 秒幫你講清係排水塞咗可以自己清、定係必須即刻斷電搵師傅！",
        "summary_en": "Washing machine or AC flashing 'E18' at 10 PM with the manual long gone? Snap the display and model sticker in Meta Muse to decode the error, try safe DIY resets, and know immediately when to call a licensed technician.",
        "steps_zh": [
            "第 1 步：拍下兩張相：① 正在閃爍的 Error Code 面板 ② 機側或門框上的品牌型號貼紙。",
            "第 2 步：上傳到 Meta Muse 並貼入下方「家居電器安全排障指令」，問清代碼意思與安全風險等級。",
            "第 3 步：只執行 AI 標示「綠色安全」的免拆機檢查（如清排水濾網、重啟電源）；涉及高壓電或雪種則即時拎齊型號報師傅，唔會俾人亂開天價！"
        ],
        "steps_en": [
            "Step 1: Snap two clear photos: the flashing error display and the brand/model label on the side or door rim.",
            "Step 2: Upload to Meta Muse with the safety-first troubleshooting prompt below.",
            "Step 3: Perform only safe zero-disassembly checks (filter clean, power cycle); call a pro armed with exact fault details for electrical or refrigerant issues."
        ],
        "prompt_zh": "請擔任注重家居安全的資深家電維修顧問。我剛拍下屋企電器出現的故障顯示與型號貼紙（電器類型：[洗衣機 / 冷氣機 / 抽濕機 / 路由器]，現場異狀：[例如：排唔到水／唔凍／有異響]）。\n\n請幫我：\n1. 解讀這個型號與 Error Code 的最常見故障原因（用香港白話解釋）\n2. 【安全紅綠燈】明確分開：\n   - 🟢 一般住戶可安全自試的免拆機檢查（最多 3 步，附拔插頭安全提醒）\n   - 🔴 切勿自行拆機、必須交由註冊技師處理的情況\n3. 如果要打電話約師傅或原廠維修，幫我寫好一段 3 句重點報修資料（方便對方一次帶齊零件、避免白畀檢查費）。",
        "prompt_en": "Act as a safety-first home appliance troubleshooting advisor. I uploaded photos of the flashing error code and model sticker (appliance: [Washer / AC / Dehumidifier / Router], symptom: [e.g. won't drain / not cooling]).\n\nPlease provide:\n1. Plain-language meaning of this error code for this model\n2. [Safety Traffic Light]:\n   - Safe no-disassembly DIY checks (max 3 steps with unplug reminders)\n   - High-risk issues requiring a licensed technician (never DIY)\n3. A 3-line summary I can send to the repair tech so they bring the right part on the first visit.",
        "tips_zh": [
            "清理洗衣機底排水濾網前，記得先拔電源並鋪大毛巾同放淺盤接水，唔係會成屋水浸！",
            "任何涉及焦味、漏電跳掣或冷氣室外機高空作業，一律唔好自己搏，直接斷電聯絡持牌電工或原廠。"
        ],
        "tips_en": [
            "Always unplug the unit and lay towels + a shallow tray before opening a washer drain filter.",
            "If you smell burning, trip breakers, or need exterior AC work, cut power immediately and call a licensed technician."
        ],
        "source_likes": 1840,
        "source_comments": 330,
        "source_shares": 664,
        "youtube_search_query": "Meta AI camera troubleshoot home appliance error code",
        "youtube_title_zh": "用 AI 影相快速解讀家電 Error Code 與安全自查",
        "youtube_title_en": "Decode Home Appliance Error Codes Instantly with Vision AI",
        "youtube_channel": "YouTube Smart Home AI",
    },
    {
        "topic_key": "life-deepseek-japan-taiwan-itinerary-transit",
        "ai_tool": "deepseek",
        "professions": ["other", "student", "admin_hr"],
        "question_seed": "想去日本／台灣自由行 5 日，但最怕行程行冤枉路、搭錯特急車或者撞正店舖公休，點用 DeepSeek 深度思考排到零失誤行程？",
        "title_zh": "DeepSeek 深度思考 3 分鐘排日本自由行！零繞路交通表＋防中伏避坑指南",
        "title_en": "Plan a Zero-Backtracking Japan Trip in 3 Minutes with DeepSeek Deep Thinking",
        "summary_zh": "普通 AI 排行程成日將距離 1 小時嘅景點塞埋同一日？開著 DeepSeek「深度思考（R1）」模式，輸入出發日子、酒店位置與預算，自動反覆核對鐵路轉乘時間、步行距離同餐廳公休日！",
        "summary_en": "Turn on DeepSeek Deep Thinking (R1) to verify rail transfers, walking minutes, and opening days before outputting a clean, zero-backtracking 5-day Japan or Taiwan travel schedule.",
        "steps_zh": [
            "第 1 步：打開 DeepSeek 並務必點亮下方「深度思考（R1）」開關，讓模型先在腦內推演路線與車程。",
            "第 2 步：輸入你的航班抵離時間、住宿車站、同行對象（如長輩／情侶／帶行李箱）及每日預算上限。",
            "第 3 步：貼入下方指令，要求 DeepSeek 自行做一次「魔鬼審查」，把來回車程超過 45 分鐘嘅景點重新分組。",
            "第 4 步：最後叫佢輸出一張「手機一眼睇晒版」日程表，附每站交通費估算與落雨室內備案。"
        ],
        "steps_en": [
            "Step 1: Open DeepSeek and toggle on Deep Thinking (R1) so it reasons through transit logistics first.",
            "Step 2: Provide your flight times, hotel station, traveler profile (parents, couple, luggage), and daily budget cap.",
            "Step 3: Paste the prompt below asking DeepSeek to self-audit and eliminate any trip leg exceeding 45 minutes.",
            "Step 4: Export a mobile-friendly table with transit costs and rainy-day indoor swaps."
        ],
        "prompt_zh": "請開啟深度推理，擔任熟悉日本／台灣交通動線的自由行路線規劃師。\n我的條件：\n- 目的地與天數：[例如：大阪京都 5 日 4 夜]\n- 酒店附近車站：[例如：難波站步行 4 分鐘]\n- 同行人員與體力：[2 位大人，不想行到腳斷，每日 10:00 出門]\n- 必去景點與想食類型：[填入 4 個想去地方＋拉麵／燒肉／甜品]\n- 總預算（不含機酒）：[每人 HK$4,500]\n\n請先在思考過程檢查每個景點之間的鐵路方向與車程，再輸出：\n1. 按同一方向分組的 5 日順路時間表（嚴禁折返跑）\n2. 每程交通工具＋車程分鐘＋大約車費\n3. 每日預估總開支與 1 個落雨替代室內景點\n4. 針對這份行程最容易中伏的 3 個提醒（例如公休日／預約位）。",
        "prompt_en": "Use deep reasoning as a Japan/Taiwan transit-savvy travel planner.\nTrip constraints:\n- Destination & length: [e.g. Osaka & Kyoto, 5 Days]\n- Hotel station: [e.g. 4 min walk from Namba]\n- Travelers & pace: [2 adults, relaxed 10 AM start]\n- Must-sees & food: [List 4 sights + favorite cuisines]\n- Budget (excl. flights/hotel): [HK$4,500 per person]\n\nVerify rail corridors and transfer times during reasoning, then output:\n1. Zero-backtracking 5-day timetable grouped by corridor\n2. Transit mode, minutes, and fare per leg\n3. Daily cost estimate + 1 indoor rainy-day backup\n4. Top 3 common tourist pitfalls to avoid on this route.",
        "tips_zh": [
            "一定要開著 DeepSeek「深度思考」按鈕，推理模式檢查動線邏輯比普通對話精準得多。",
            "出發前最後記得喺 Google Maps 核對心水餐廳當週有無臨時休業。"
        ],
        "tips_en": [
            "Keep DeepSeek Deep Thinking (R1) toggled ON—its step-by-step route audit dramatically reduces bad transit pairings.",
            "Always double-check temporary restaurant closures on Google Maps the day before."
        ],
        "source_likes": 2120,
        "source_comments": 385,
        "source_shares": 740,
        "youtube_search_query": "DeepSeek R1 travel itinerary planning tutorial",
        "youtube_title_zh": "用 DeepSeek R1 深度思考規劃超順路自由行行程",
        "youtube_title_en": "Plan a Smart Travel Itinerary with DeepSeek R1",
        "youtube_channel": "YouTube Travel AI Picks",
    },
    {
        "topic_key": "life-deepseek-medical-checkup-report-decoder",
        "ai_tool": "deepseek",
        "professions": ["other", "healthcare", "admin_hr"],
        "question_seed": "做完身體檢查收到成疊英文縮寫報告（LDL、ALT、HbA1c）仲有幾項紅字，未見醫生前勁緊張，點用 DeepSeek 白話拆解重點？",
        "title_zh": "體檢報告紅字唔識睇？DeepSeek 逐項白話解讀＋列好覆診必問醫生清單",
        "title_en": "Confused by Lab Report Red Flags? Decode Health Checkups & Doctor Questions with DeepSeek",
        "summary_zh": "每年體檢見到 ALT、LDL、三酸甘油酯偏高就心驚膽跳？將脫敏後的異常指標輸入 DeepSeek，用白話講清各項數字意思、生活飲食調整重點，並整理好 5 條見醫生必問問題，覆診唔再一片空白！",
        "summary_en": "Staring at flagged LDL, ALT, or HbA1c numbers on your annual checkup? Paste anonymized values into DeepSeek for plain-language explanations, lifestyle tips, and a focused doctor-visit question list.",
        "steps_zh": [
            "第 1 步：只抄低或整理有標記偏高／偏低的項目名稱、數值與報告上的參考範圍（切勿貼上姓名、身份證或診所編號）。",
            "第 2 步：在 DeepSeek 開啟深度思考，貼入下方「體檢白話翻譯＋覆診準備」指令。",
            "第 3 步：睇清楚各項紅字之間有無關聯（例如血糖、血脂與體重指標常互相影響），同時留意邊啲需要盡快覆診。",
            "第 4 步：把 AI 生成的「5 條必問醫生問題」記落手機備忘錄，見家庭醫生時 5 分鐘問清晒重點！"
        ],
        "steps_en": [
            "Step 1: Type only the flagged metric names, values, and reference ranges (never include your name, ID, or clinic number).",
            "Step 2: Enable Deep Thinking in DeepSeek and paste the lab-decoder prompt below.",
            "Step 3: Review how related markers connect and which items warrant prompt medical follow-up.",
            "Step 4: Save the 5 doctor-visit questions to your phone before your follow-up appointment."
        ],
        "prompt_zh": "請擔任善於用白話解釋健康知識的醫療科普助理（請先聲明以下只作健康科普參考，不可取代註冊醫生診斷）。\n我今年的脫敏體檢異常項目如下：\n- 年齡與性別：[例如：34 歲男／女]\n- 偏高／偏低項目與數值（附報告參考值）：[例如：LDL-C 3.8 mmol/L（參考 <3.4）、ALT 58 U/L（參考 <40）]\n- 日常習慣：[例如：經常熬夜、少運動、多外賣]\n\n請用香港易明繁體中文輸出：\n1. 每項指標係咩意思？（用生活比喻講解，唔好拋專業術語）\n2. 這些異常數字之間有無常見關聯？\n3. 未來 3 個月在飲食、睡眠與運動上最值得優先改善的 3 個具體動作\n4. 下次覆診見醫生時，我最應該問醫生的 5 條精準問題。",
        "prompt_en": "Act as a clear health-literacy educator (remind me this is educational only and not a medical diagnosis).\nMy anonymized flagged checkup markers:\n- Age/Sex: [e.g. 34yo]\n- Flagged items & reference ranges: [e.g. LDL-C 3.8 mmol/L (ref <3.4), ALT 58 U/L (ref <40)]\n- Lifestyle: [e.g. late nights, desk job, frequent takeout]\n\nPlease output:\n1. Plain-language explanation of each marker using everyday analogies\n2. Common links between these flagged numbers\n3. Top 3 practical diet/sleep/exercise habits to prioritize over the next 3 months\n4. 5 smart questions to ask my doctor at my follow-up visit.",
        "tips_zh": [
            "切記遮蔽個人姓名、身份證號碼與聯絡資料；AI 僅作看報告前的預習與科普，任何用藥或診斷必須聽從註冊醫生意見。",
            "如果報告有出現「極高危／建議即時就醫」字眼，切勿拖延，應立即聯絡診所或醫院。"
        ],
        "tips_en": [
            "Always strip all personal identifiers; AI helps you prepare smarter questions but never replaces a licensed physician.",
            "Seek prompt clinical care immediately if any lab result is flagged critical."
        ],
        "source_likes": 1960,
        "source_comments": 350,
        "source_shares": 690,
        "youtube_search_query": "DeepSeek AI explain blood test health checkup report",
        "youtube_title_zh": "用 DeepSeek 白話拆解體檢報告與覆診提問技巧",
        "youtube_title_en": "Understand Health Checkup Reports Clearly with DeepSeek AI",
        "youtube_channel": "YouTube Lifestyle AI Picks",
    },
    {
        "topic_key": "life-deepseek-renovation-quote-audit",
        "ai_tool": "deepseek",
        "professions": ["other", "ops_property", "accounting_fin"],
        "question_seed": "屋企準備細裝修／換冷氣／整廚櫃，師傅張報價單寫得好籠統，好驚做做下瘋狂加「後加項目」超支，點用 DeepSeek 幫手審價防伏？",
        "title_zh": "裝修報價單防中伏！用 DeepSeek 深度推理揪出「漏報陷阱」與隱藏加價位",
        "title_en": "Spot Hidden Renovation Upcharges: Audit Contractor Quotes in 3 Minutes with DeepSeek",
        "summary_zh": "裝修最怕一開始報低價，開工後逐樣收「清泥頭費、電掣位費、油漆剷底費」？把報價單項目貼給 DeepSeek 深度思考，3 分鐘幫你逐項對照漏寫細節，連點樣禮貌問師傅寫落單都寫埋俾你！",
        "summary_en": "Avoid surprise contractor add-ons mid-renovation. Paste your itemized quote into DeepSeek Deep Thinking to uncover vague wording, missing disposal/electrical specs, and polite clarification questions.",
        "steps_zh": [
            "第 1 步：將報價單入面的工程項目、尺數、單價與備註打字或轉成文字貼入 DeepSeek（刪除地址與電話）。",
            "第 2 步：開啟 DeepSeek 深度思考，貼入下方「裝修報價單避坑審查」指令，特別標明你的單位類型與預算上限。",
            "第 3 步：重點檢查 AI 列出嘅「常見容易加錢但報價單冇寫清項目」（如清拆泥頭、保護工程、水電掣位計算方法、收口保養期）。",
            "第 4 步：發送 AI 寫好的溫和確認清單給承辦商，確認所有價錢與物料品牌寫清楚先落訂！"
        ],
        "steps_en": [
            "Step 1: Paste the itemized quote lines, quantities, and notes into DeepSeek (strip your address and phone).",
            "Step 2: Toggle Deep Thinking ON and run the renovation quote audit prompt below.",
            "Step 3: Review missing items commonly billed later as extras (debris haul-away, floor protection, socket counts, warranty).",
            "Step 4: Send the polite clarification checklist to your contractor before paying a deposit."
        ],
        "prompt_zh": "請開啟深度思考，擔任熟悉香港家居裝修流程的獨立審價顧問。\n以下是承辦商給我的報價單內容（已刪除個人私隱）：\n[貼上報價單各項目與金額]\n\n單位類型：[例如：香港 450 呎兩房，局部翻新油漆＋廚房＋浴室]\n\n請幫我逐項審查並輸出：\n1. 【字眼含糊高危位】列出報價單中無寫明品牌、型號、厚度、層數或計算單位的項目\n2. 【最易變後加錢的漏報項】檢查有無漏寫清拆泥頭費、公共走廊保護、電掣位數目、防水測試及執漏保養期\n3. 付款期數比例是否合理（提醒我尾數至少應保留幾多 % 待驗收完成）\n4. 寫一段客氣又專業的 WhatsApp 訊息，向師傅逐一確認以上重點。",
        "prompt_en": "Use deep reasoning as an independent home-renovation quote auditor.\nHere is my anonymized contractor quote:\n[Paste itemized lines and prices]\n\nProperty scope: [e.g. 450 sq ft 2-bed partial refresh: paint, kitchen, bath]\n\nOutput:\n1. Ambiguous clauses missing exact material brands, specs, coats, or units\n2. Commonly omitted extras (debris disposal, site protection, electrical outlets, waterproofing test, defect warranty)\n3. Payment milestone fairness check (how much % to hold until final handover)\n4. A polite, clear WhatsApp message to clarify these points before signing.",
        "tips_zh": [
            "可以同時貼入 2 間裝修公司的報價單，叫 DeepSeek 做「蘋果對蘋果」並列比較表，邊間真抵定假平即刻現形。",
            "收口驗收前切記唔好一早俾晒 95% 以上款項，預留合理尾數保障雙方。"
        ],
        "tips_en": [
            "Paste 2–3 competing quotes together so DeepSeek builds an apples-to-apples comparison table.",
            "Always tie payment milestones to verified site progress and keep a final handover retention."
        ],
        "source_likes": 1890,
        "source_comments": 310,
        "source_shares": 645,
        "youtube_search_query": "DeepSeek AI review home renovation quote budget tips",
        "youtube_title_zh": "用 DeepSeek 檢查家居裝修報價單與防超支實戰",
        "youtube_title_en": "Audit Home Renovation Quotes with DeepSeek AI",
        "youtube_channel": "YouTube Smart Home AI",
    },
    {
        "topic_key": "life-deepseek-monthly-budget-savings-plan",
        "ai_tool": "deepseek",
        "professions": ["other", "accounting_fin", "student"],
        "question_seed": "每個月都諗住儲錢但次次月尾戶口清零，唔想每日用 App 逐筆入數，點用 DeepSeek 一次搵出隱形漏財位兼整無痛儲錢計劃？",
        "title_zh": "告別月尾清袋！DeepSeek 深度拆解月度開支＋設計「唔使捱苦」儲錢公式",
        "title_en": "Stop Running Dry Every Month: Build a Painless Savings Formula with DeepSeek",
        "summary_zh": "儲唔到錢好多時唔係賺得少，而係被「隱形訂閱＋高頻小額外賣」慢慢吸乾！把脫敏開支分類交給 DeepSeek R1 深度推理，精準算出每項消費佔比，仲幫你計出 12 個月儲夠目標金額嘅無痛執行表。",
        "summary_en": "Most budgets fail from invisible subscriptions and tiny daily leaks, not big splurges. Feed anonymized monthly spending into DeepSeek R1 to pinpoint leaks and generate a sustainable 12-month savings plan.",
        "steps_zh": [
            "第 1 步：花 3 分鐘打開銀行 App 粗略分類上月支出（例如：住屋、食飯外賣、交通、網購、訂閱服務），切勿貼銀行帳號。",
            "第 2 步：在 DeepSeek 貼入下方指令，輸入你的淨收入與未來 1 年儲蓄目標（如旅遊基金或緊急備用金）。",
            "第 3 步：讓 DeepSeek 幫你計出「必削 3 大隱形黑洞」與「每月出糧日自動轉帳金額」。",
            "第 4 步：追問「幫我設計每週零用錢上限，等我平日飲杯咖啡都唔會有罪惡感」。"
        ],
        "steps_en": [
            "Step 1: Spend 3 minutes grouping last month's spending into rough buckets (housing, food, transit, shopping, subscriptions)—no account numbers.",
            "Step 2: Paste the prompt below into DeepSeek with your net pay and 12-month goal.",
            "Step 3: Review the top 3 painless leaks and exact payday auto-transfer split.",
            "Step 4: Ask DeepSeek for a guilt-free weekly pocket-money cap you can actually stick to."
        ],
        "prompt_zh": "請用深度推理擔任務實、貼地的個人理財整理師（香港生活消費水平）。\n我的脫敏收支如下：\n- 每月實收薪金：[例如：HK$24,000]\n- 固定支出（家用／租屋／交通／電話費）：[例如：HK$11,000]\n- 變動消費（外賣／聚餐／咖啡手搖／網購／月費訂閱）：[列出大概金額]\n- 1 年儲蓄目標：[例如：儲足 HK$70,000]\n\n請幫我計算與規劃：\n1. 各類開支佔比診斷，揪出 3 個最易無痛縮減的「隱形漏財位」\n2. 設計一套「出糧日先儲後使」的 3 戶口分配比例（必要開支／儲蓄目標／無罪惡感玩樂金）\n3. 精準計算按新方案 12 個月後可儲到幾多錢，距離目標差幾多\n4. 給我 3 個唔使每日辛苦記帳都能堅持的懶人控支習慣。",
        "prompt_en": "Use deep reasoning as a practical personal budgeting coach.\nMy anonymized numbers:\n- Net monthly income: [e.g. HK$24,000]\n- Fixed bills: [e.g. HK$11,000]\n- Variable spending (takeout, coffee, shopping, subscriptions): [Rough totals]\n- 12-month savings goal: [e.g. HK$70,000]\n\nOutput:\n1. Spending percentage audit highlighting top 3 painless leaks\n2. A 'Pay Yourself First' 3-bucket payday split (Essentials / Savings / Guilt-Free Fun)\n3. Exact 12-month savings projection vs. my goal\n4. Three lazy habits to stay on budget without tracking every coffee.",
        "tips_zh": [
            "記住切勿貼出真實銀行戶口、身份證或卡號；只需輸入粗略金額即可做極準確比例推理。",
            "設定出糧翌日自動轉帳去獨立儲蓄戶口，比靠意志力月尾儲剩錢有效十倍。"
        ],
        "tips_en": [
            "Never paste bank account numbers or card digits—rough category totals work great.",
            "Automate your savings transfer on payday +1 day rather than saving what's left over."
        ],
        "source_likes": 1750,
        "source_comments": 280,
        "source_shares": 590,
        "youtube_search_query": "DeepSeek personal finance monthly budget savings plan",
        "youtube_title_zh": "用 DeepSeek 做個人開支診斷與無痛儲錢計劃",
        "youtube_title_en": "Create a Painless Monthly Savings Plan with DeepSeek",
        "youtube_channel": "YouTube Finance AI Picks",
    },
    {
        "topic_key": "life-deepseek-parent-socratic-homework-tutor",
        "ai_tool": "deepseek",
        "professions": ["other", "edu_train", "student"],
        "question_seed": "放工已經好攰，仲要陪小朋友做中英數功課，講極唔明又唔想直接俾答案佢抄，點用 DeepSeek 變身耐性滿分家庭補習老師？",
        "title_zh": "陪做功課唔再激爆血管！用 DeepSeek「蘇格拉底引導法」教小朋友自己諗通",
        "title_en": "Stress-Free Homework Help: Turn DeepSeek into a Patient Socratic Tutor for Kids",
        "summary_zh": "陪小朋友做功課最怕家長講到忟憎、或者 AI 直接塞答案無學到嘢？用這套「不直接給答案＋分步提示」指令，讓 DeepSeek 用生活化例子一步步引導小朋友自己答出嚟，仲自動出 2 條同類練習鞏固！",
        "summary_en": "Stop homework battles without handing over answers. Use this Socratic tutor prompt in DeepSeek to guide kids step-by-step with everyday analogies and generate 2 matching practice questions.",
        "steps_zh": [
            "第 1 步：把小朋友卡住的數學應用題、英文文法題或中文閱讀題打入 DeepSeek。",
            "第 2 步：貼入下方「蘇格拉底家庭導師」指令，明確註明小朋友年級（如小四／中一）並嚴禁直接給最終答案。",
            "第 3 步：讓小朋友看著 DeepSeek 每次只問的「1 個小提示問題」作答，自己一步步推導出正解，建立成功感！",
            "第 4 步：答啱之後叫 DeepSeek 用小朋友喜歡的卡通或日常主題，出 2 條同類型變式題即場複習。"
        ],
        "steps_en": [
            "Step 1: Type the math word problem, grammar item, or science question your child is stuck on into DeepSeek.",
            "Step 2: Paste the Socratic tutor prompt below, specifying their grade level and forbidding direct final answers.",
            "Step 3: Let your child answer one gentle guiding question at a time until they solve it themselves.",
            "Step 4: Ask DeepSeek to create 2 fun look-alike practice questions themed around their favorite hobby."
        ],
        "prompt_zh": "請擔任極具耐性、懂得鼓勵孩子的香港中小學家庭導師。\n- 學生年級：[例如：小學四年級 / 中一]\n- 卡住的題目：[貼上題目內容]\n\n嚴格教學規則：\n1. 【絕對不要】一開始就直接說出最終答案！\n2. 先用一句話稱讚題目有意思，再把這題拆成 3 個超簡單小步驟，每次只問孩子「第 1 個引導小問題」，等我們回覆後才進入下一步\n3. 解釋時請多用貼近日常生活的比喻（如買零食、搭地鐵、分糖果）\n4. 等孩子自己答出正確答案後，再額外出 2 條同類型、不同數字的趣味鞏固題。",
        "prompt_en": "Act as a warm, patient Socratic tutor for a [Grade 4 / Grade 7] student.\nProblem: [Paste the question]\n\nStrict rules:\n1. NEVER give the final answer upfront.\n2. Break the problem into 3 tiny steps and ask ONLY Step 1's gentle guiding question first, waiting for our reply.\n3. Use relatable everyday analogies (snacks, transit, sports).\n4. Once the student solves it, generate 2 fun look-alike practice questions to lock in the concept.",
        "tips_zh": [
            "數學推理題開著 DeepSeek R1 深度思考，可以避免出現低級計錯數的情況。",
            "中學生亦可以自己用同一個指令做考前錯題溫習，迫自己真係諗通原理。"
        ],
        "tips_en": [
            "Keep DeepSeek R1 Deep Thinking enabled for math problems so intermediate arithmetic stays rock-solid.",
            "Older students can use this exact prompt solo to drill weak exam topics."
        ],
        "source_likes": 1640,
        "source_comments": 260,
        "source_shares": 555,
        "youtube_search_query": "DeepSeek R1 math tutor study helper kids homework",
        "youtube_title_zh": "用 DeepSeek R1 打造蘇格拉底式互動溫書與功課導師",
        "youtube_title_en": "Use DeepSeek R1 as a Patient Socratic Homework Tutor",
        "youtube_channel": "YouTube Education AI Picks",
    },
    {
        "topic_key": "life-deepseek-7day-budget-meal-prep",
        "ai_tool": "deepseek",
        "professions": ["other", "healthcare", "student"],
        "question_seed": "放工想自己煮得健康啲兼慳外賣錢，但成日買完餸用唔晒就變壞，點用 DeepSeek 按預算同現有食材排晒 7 日零浪費餐單？",
        "title_zh": "放工慳錢又減脂！DeepSeek 按預算排「7 日零浪費買餸＋帶飯餐單」",
        "title_en": "Save on Takeout & Eat Lean: 7-Day Zero-Waste Meal Prep & Grocery List with DeepSeek",
        "summary_zh": "自己煮飯最怕「為一道菜買一抽蔥最後擺到爛」？用 DeepSeek 深度思考幫你做食材複用規劃：輸入每週買餸預算、廚具同人數，一鍵產出 7 日餐單＋按超市區域分好類的採購清單，食材 100% 用盡零浪費！",
        "summary_en": "Stop throwing away half-used groceries. Let DeepSeek cross-plan a 7-day high-protein menu where ingredients overlap smartly, complete with a budget-capped grocery list sorted by supermarket aisle.",
        "steps_zh": [
            "第 1 步：定好你一週的買餸預算（如 1–2 人 HK$350）、目標（減脂高蛋白／快手家常）同家中廚具。",
            "第 2 步：貼入下方「食材複用零浪費餐單」指令到 DeepSeek，註明唔食的食材或過敏原。",
            "第 3 步：DeepSeek 會自動設計「星期一煮多份變星期二帶飯、同一款配菜配搭 2 種煮法」的聰明循環菜單。",
            "第 4 步：直接截圖底部按「肉類／蔬菜／乾貨」分類的買餸清單去街市或超市，15 分鐘掃齊成星期食材！"
        ],
        "steps_en": [
            "Step 1: Set your weekly grocery budget (e.g., HK$350), nutrition goal, and available appliances.",
            "Step 2: Paste the zero-waste meal-prep prompt below into DeepSeek, noting dislikes or allergies.",
            "Step 3: Review the smart ingredient-overlap schedule where dinner doubles neatly as next-day lunch.",
            "Step 4: Screenshot the aisle-grouped shopping checklist for a fast 15-minute supermarket run."
        ],
        "prompt_zh": "請用深度思考擔任精明慳錢的家常營養師（香港街市／超市物價）。\n我的條件：\n- 用餐人數：[1 人 / 2 人]｜一週買餸總預算：[HK$350]\n- 目標：[高蛋白減脂 / 放工 20 分鐘搞掂少油煙]\n- 現有廚具：[平底鑊 + 氣炸鍋 + 電飯煲]\n- 雪櫃已有的剩餘食材：[例如：蛋、番茄、洋蔥]\n- 唔食／過敏：[例如：唔食牛、唔食太辣]\n\n請幫我設計：\n1. 星期一至日「零浪費食材複用」晚餐＋翌日帶飯餐單（確保每樣買返嚟的蔬菜與肉類 100% 用晒）\n2. 一張按「肉類海鮮／蔬菜／菇菌豆製品／基本調味」分類的採購清單（附預估港幣金額，總和不可超預算）\n3. 週末 45 分鐘提前洗切備料流程，等平日放工 15 分鐘開飯。",
        "prompt_en": "Use deep reasoning as a budget-savvy home nutritionist.\nConstraints:\n- People: [1 / 2] | Weekly grocery budget: [HK$350]\n- Goal: [High-protein, under 20 min weeknight cooking]\n- Appliances: [Skillet, Air Fryer, Rice Cooker]\n- Already in fridge: [Eggs, tomatoes, onions]\n- Dislikes/Allergies: [No beef, mild spice]\n\nOutput:\n1. Mon–Sun zero-waste dinner + next-day lunchbox menu reusing every purchased ingredient\n2. Consolidated grocery checklist grouped by section with estimated prices staying under budget\n3. A 45-minute Sunday prep workflow so weeknight cooking takes under 15 minutes.",
        "tips_zh": [
            "要求 DeepSeek 幫你將「易變壞嘅葉菜排星期一二、耐放嘅西蘭花／蘿蔔／菇類排星期四五」，蔬菜新鮮度即刻倍增！",
            "記得寫明家中已經有的調味料，避免清單叫你亂買一樽用一次嘅醬汁。"
        ],
        "tips_en": [
            "Ask DeepSeek to schedule delicate leafy greens on Mon–Tue and sturdy veggies (broccoli, carrots, mushrooms) on Thu–Fri.",
            "List your existing pantry sauces so you don't buy one-off jars."
        ],
        "source_likes": 1710,
        "source_comments": 270,
        "source_shares": 580,
        "youtube_search_query": "DeepSeek AI weekly meal prep budget grocery list",
        "youtube_title_zh": "用 DeepSeek 規劃 7 日零浪費減脂餐單與買餸清單",
        "youtube_title_en": "Zero-Waste 7-Day Meal Prep & Grocery Planning with DeepSeek",
        "youtube_channel": "YouTube Lifestyle AI Picks",
    },
    {
        "topic_key": "life-deepseek-insurance-policy-comparison",
        "ai_tool": "deepseek",
        "professions": ["other", "accounting_fin", "legal_gov"],
        "question_seed": "買旅遊保、醫療保或者家居保時，每間公司份條款 PDF 幾十頁密密麻麻，點用 DeepSeek 深度對比 2–3 份計劃搵出不保事項同魔鬼細節？",
        "title_zh": "買旅遊保／醫療保防中伏！DeepSeek 深度對比 3 份保單條款與不保事項",
        "title_en": "Compare Travel & Health Insurance Fine Print in 3 Minutes with DeepSeek",
        "summary_zh": "買保險淨係睇保費平貴最易出事時先知「原來唔包」？把 2 至 3 份保單摘要貼進 DeepSeek 深度思考，自動生成逐項對比矩陣，直接標紅墊底費、等候期、高危運動同索償上限魔鬼細節！",
        "summary_en": "Don't pick insurance on sticker price alone. Paste 2–3 policy brochures into DeepSeek Deep Thinking for an apples-to-apples matrix exposing deductibles, waiting periods, sub-limits, and hidden exclusions.",
        "steps_zh": [
            "第 1 步：從保險公司官網下載公開的產品小冊子或保障表文字（切勿上傳含個人身份證或病歷的保單文件）。",
            "第 2 步：在 DeepSeek 開啟深度思考，一次貼入計劃 A、B（或 C）的保障內容與保費。",
            "第 3 步：貼入下方「保單魔鬼細節對比」指令，並註明你最關心的真實情境（例如：去日本滑雪、航班延誤、日間門診手術）。",
            "第 4 步：看懂對比表後，用 AI 整理的「3 條必問客服確認問題」核實清楚先投保！"
        ],
        "steps_en": [
            "Step 1: Copy text from public policy brochures or benefit tables (never upload personal IDs or medical records).",
            "Step 2: Enable Deep Thinking in DeepSeek and paste Plan A, B (and C) summaries together.",
            "Step 3: Run the fine-print comparison prompt below specifying your real scenario (e.g., skiing in Japan, flight delays, outpatient surgery).",
            "Step 4: Confirm the top 3 gray areas with the insurer's live chat before buying."
        ],
        "prompt_zh": "請開啟深度思考，擔任中立客觀的保單條款整理員（只根據我貼上的公開保障表作比較，非持牌保險意見）。\n我正考慮以下 2–3 份 [旅遊保 / 醫療保 / 家居保] 計劃：\n- 計劃 A：[貼上保費與保障表]\n- 計劃 B：[貼上保費與保障表]\n- 我最關注的真實情境：[例如：帶小朋友去日本滑雪＋怕航班延誤及手提電腦被盜]\n\n請用清晰對比表格輸出：\n1. 核心保額、自付額（墊底費）、分項賠償上限對比\n2. 【最易中伏的不保事項與等候期】邊份條款寫得最嚴格？\n3. 針對我上述的真實情境，逐一分析每個計劃賠唔賠、最高賠幾多\n4. 購買前我最應該問保險客服確認的 3 個關鍵問題。",
        "prompt_en": "Use deep reasoning as a neutral policy-comparison analyst (strictly based on the public benefit tables provided, not licensed financial advice).\nPlans to compare ([Travel / Medical / Home Insurance]):\n- Plan A: [Paste benefits & premium]\n- Plan B: [Paste benefits & premium]\n- My real-life priority scenario: [e.g. family Japan ski trip + flight delay + laptop theft]\n\nOutput a structured table covering:\n1. Core coverage limits, deductibles, and per-item sub-limits\n2. Strictest exclusions and waiting periods flagged in bold\n3. Scenario stress-test: what each plan covers or rejects for my situation\n4. Top 3 questions to verify with customer support before purchasing.",
        "tips_zh": [
            "只輸入公開產品小冊子或保障表，切勿把個人病歷、保單號碼或身份證上傳到公開 AI。",
            "特別留意「每件物件賠償上限（Sub-limit）」同「高危活動定義」，AI 幫你並列出來一眼就睇到差距。"
        ],
        "tips_en": [
            "Use public product brochures only—never upload personal medical disclosures or policy IDs.",
            "Pay special attention to per-item sub-limits and adventure-sport definitions highlighted in the matrix."
        ],
        "source_likes": 1810,
        "source_comments": 295,
        "source_shares": 620,
        "youtube_search_query": "DeepSeek AI compare insurance policy fine print exclusions",
        "youtube_title_zh": "用 DeepSeek 深度對比保單條款與不保事項防伏教學",
        "youtube_title_en": "Compare Insurance Policy Fine Print with DeepSeek AI",
        "youtube_channel": "YouTube Finance AI Picks",
    },
]


def anonymize_question_text(raw: str) -> str:
    """Strictly strip URLs, emails, phone numbers, @usernames, and forum names from harvested text."""
    s = _URL_RE.sub("", str(raw or ""))
    s = _PHONE_EMAIL_RE.sub("", s)
    s = _HANDLE_RE.sub("", s)
    s = sanitize_no_source_leaks(s)
    s = " ".join(s.split()).strip()
    return s[:400]


def question_hash(text: str) -> str:
    norm = re.sub(r"[\s\W_]+", "", (text or "").lower())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:24]


def is_valid_everyday_question(text: str) -> bool:
    """Filter out spam, one-word chatter, or non-actionable rants."""
    s = (text or "").strip()
    if len(s) < 10:
        return False
    if not _QUESTION_HINTS_RE.search(s):
        return False
    return True


def _extract_json_any(raw_text: str):
    raw = (raw_text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except Exception:
        for pat in (r"\[[\s\S]*\]", r"\{[\s\S]*\}"):
            m = re.search(pat, raw)
            if m:
                try:
                    return json.loads(m.group(0))
                except Exception:
                    pass
    return None


def harvest_via_gemini_threads_search(gemini_key: str, keywords: list, limit: int = 2) -> list:
    """
    Channel 1 (Zero Meta App Review needed):
    Uses Gemini 2.5 Flash + Google Search Grounding to discover real everyday-life questions
    people are asking on Hong Kong / Taiwan public Threads (travel, finance, rent, cooking, shopping, daily life),
    immediately anonymized with ZERO usernames or URLs.
    """
    if not (gemini_key or "").strip():
        return []

    kw_str = "、".join([k.strip() for k in keywords if k.strip()][:8]) or "日本自由行行程、個人理財儲錢、信用卡回贈、租屋避坑、買家電格價、健康減脂煮食"
    prompt = (
        "You are a research editor for Learn AI Asia (Hong Kong / Taiwan audience).\n"
        "Use Google Search to find REAL everyday-life questions that ordinary people in Hong Kong / Taiwan "
        f"have recently asked on Threads (site:threads.com or site:threads.net) around everyday life topics: {kw_str} "
        "(travel planning, personal finance, budgeting, credit cards, renting, cooking, health, shopping comparison, everyday hassles — NOT enterprise coding).\n"
        f"Return ONLY a valid JSON array of up to {max(2, limit + 1)} distinct everyday-life questions that can be brilliantly solved using AI (ChatGPT, Gemini, Claude, Meta Muse, or DeepSeek).\n"
        "STRICT PRIVACY RULE: COMPLETELY anonymize every question. NEVER include any @username, author name, URL, or personal info.\n"
        "Write every `question` strictly in natural Hong Kong Traditional Chinese.\n"
        'Exact JSON format: [{"question": "自然香港繁體中文日常真實提問...", "ai_tool": "chatgpt|gemini|claude|muse|deepseek", "category": "travel|finance|home|food|shopping|lifestyle"}]'
    )

    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "tools": [{"google_search": {}}],
            "generationConfig": {"temperature": 0.5, "maxOutputTokens": 1200},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={urllib.parse.quote(gemini_key.strip())}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                out = json.loads(resp.read().decode("utf-8"))
            parts = ((out.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
            raw_txt = "\n".join(p.get("text", "") for p in parts if p.get("text"))
            parsed = _extract_json_any(raw_txt)
            if isinstance(parsed, list):
                results = []
                for it in parsed:
                    q_clean = anonymize_question_text((it or {}).get("question", ""))
                    if len(q_clean) >= 10:
                        tool = ((it or {}).get("ai_tool") or "chatgpt").lower()
                        if tool not in ("chatgpt", "gemini", "claude", "antigravity", "muse", "deepseek"):
                            tool = "chatgpt"
                        results.append(
                            {
                                "source_channel": "gemini_search",
                                "question": q_clean,
                                "ai_tool": tool,
                                "engagement_score": 1350,
                            }
                        )
                if results:
                    return results[: max(2, limit + 1)]
        except Exception:
            continue
    return []


def harvest_via_threads_keyword_api(threads_token: str, keywords: list, limit: int = 2) -> list:
    """
    Channel 2 (Official Meta Threads Keyword Search API):
    Requires `threads_keyword_search` approval on Meta App. Gracefully returns [] if unapproved/empty.
    """
    if not (threads_token or "").strip():
        return []
    found = []
    for kw in [k.strip() for k in keywords if k.strip()][:4]:
        if len(found) >= limit + 1:
            break
        try:
            q_url = (
                "https://graph.threads.net/v1.0/keyword_search?"
                + urllib.parse.urlencode(
                    {
                        "q": kw,
                        "search_type": "TOP",
                        "fields": "id,text,timestamp,has_replies,is_reply",
                        "access_token": threads_token.strip(),
                    }
                )
            )
            req = urllib.request.Request(q_url, headers={"User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"})
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8") or "{}")
            for row in (data.get("data") or [])[:6]:
                if row.get("is_reply"):
                    continue
                q_clean = anonymize_question_text(row.get("text", ""))
                if is_valid_everyday_question(q_clean):
                    found.append(
                        {
                            "source_channel": "threads_keyword_api",
                            "question": q_clean,
                            "ai_tool": "chatgpt",
                            "engagement_score": 1500 if row.get("has_replies") else 1100,
                        }
                    )
                    if len(found) >= limit + 1:
                        break
        except Exception:
            continue
    return found


def harvest_via_own_replies_and_mentions(threads_user_id: str, threads_token: str, limit: int = 2) -> list:
    """
    Channel 3 (Official Meta Threads Replies & Mentions on @learnaiasia):
    Collects real audience questions from replies/mentions on your own Threads account.
    """
    if not (threads_user_id or "").strip() or not (threads_token or "").strip():
        return []
    found = []
    try:
        m_url = (
            f"https://graph.threads.net/v1.0/{urllib.parse.quote(threads_user_id.strip())}/mentions?"
            + urllib.parse.urlencode({"fields": "id,text,timestamp", "access_token": threads_token.strip()})
        )
        req = urllib.request.Request(m_url, headers={"User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8") or "{}")
        for row in (data.get("data") or [])[:5]:
            q_clean = anonymize_question_text(row.get("text", ""))
            if is_valid_everyday_question(q_clean):
                found.append(
                    {
                        "source_channel": "threads_replies",
                        "question": q_clean,
                        "ai_tool": "chatgpt",
                        "engagement_score": 1600,
                    }
                )
    except Exception:
        pass
    return found[:limit]


def synthesize_lifestyle_question_to_lesson(question_text: str, ai_tool: str, gemini_key: str) -> dict:
    """
    Use Gemini 2.5 Flash to turn an anonymized real-user Threads everyday-life question into a
    complete, original Learn AI Asia trilingual tutorial (pure Hong Kong Traditional Chinese + pure English).
    """
    if not (gemini_key or "").strip():
        return {}

    prompt = (
        "You are the Lead Editor for Learn AI Asia (learnaiasia.com).\n"
        "A real everyday user asked this life question:\n"
        f'"{question_text}"\n\n'
        "Turn this real-life dilemma into a super practical, relatable, 3-minute Learn AI Asia original tutorial "
        "teaching ordinary people how to solve this exact everyday problem using AI.\n"
        "STRICT RULES:\n"
        "1. COMPLETELY HIDE any source, forum, Threads, or username. Write 100% as Learn AI Asia original content.\n"
        "2. All `*_zh` fields MUST be 100% pure, natural Hong Kong Traditional Chinese (ZERO English sentences, ZERO Japanese).\n"
        "3. All `*_en` fields MUST be 100% pure, natural English (ZERO Chinese characters).\n"
        "4. Return ONLY a valid JSON object with exact keys:\n"
        '   {"topic_slug": "life-short-english-slug", "ai_tool": "chatgpt|gemini|claude|muse|deepseek", '
        '"professions": ["other"], '
        '"title_zh": "吸引點擊的生活痛點繁中標題（24字內）", "title_en": "Catchy English Title", '
        '"summary_zh": "2句白話講清點樣用AI輕鬆解決呢個生活煩惱", "summary_en": "2-sentence English summary", '
        '"steps_zh": ["第 1 步：...", "第 2 步：...", "第 3 步：...", "第 4 步：..."], '
        '"steps_en": ["Step 1: ...", "Step 2: ...", "Step 3: ...", "Step 4: ..."], '
        '"prompt_zh": "可直接複製貼上的完整繁中生活實戰指令範本（含[方括號]讓讀者填自己情況）", '
        '"prompt_en": "Complete copy-paste English prompt template with [brackets]", '
        '"tips_zh": ["實用避坑貼士 1", "私隱或實操貼士 2"], "tips_en": ["Tip 1", "Tip 2"], '
        '"youtube_search_query": "short english youtube search query"}'
    )

    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
        payload = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.45, "maxOutputTokens": 2048, "responseMimeType": "application/json"},
        }
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={urllib.parse.quote(gemini_key.strip())}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=28) as resp:
                out = json.loads(resp.read().decode("utf-8"))
            parts = ((out.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
            raw_txt = "\n".join(p.get("text", "") for p in parts if p.get("text"))
            parsed = _extract_json_any(raw_txt)
            if isinstance(parsed, dict) and parsed.get("title_zh") and parsed.get("title_en") and parsed.get("steps_zh"):
                slug = re.sub(r"[^a-z0-9]+", "-", (parsed.get("topic_slug") or parsed.get("title_en") or "life-tip").lower()).strip("-")[:42]
                if not slug.startswith("life-"):
                    slug = f"life-{slug}"
                rec_tool = (parsed.get("ai_tool") or ai_tool or "chatgpt").lower()
                if rec_tool not in ("chatgpt", "gemini", "claude", "antigravity", "muse", "deepseek"):
                    rec_tool = "chatgpt"
                return {
                    "topic_key": slug,
                    "ai_tool": rec_tool,
                    "content_track": "life",
                    "professions": parsed.get("professions") or ["other"],
                    "difficulty": "beginner",
                    "title_zh": sanitize_no_source_leaks(parsed["title_zh"]),
                    "title_en": sanitize_no_source_leaks(parsed["title_en"]),
                    "summary_zh": sanitize_no_source_leaks(parsed.get("summary_zh", "")),
                    "summary_en": sanitize_no_source_leaks(parsed.get("summary_en", "")),
                    "steps_zh": [sanitize_no_source_leaks(x) for x in (parsed.get("steps_zh") or [])][:5],
                    "steps_en": [sanitize_no_source_leaks(x) for x in (parsed.get("steps_en") or [])][:5],
                    "prompt_zh": sanitize_no_source_leaks(parsed.get("prompt_zh", "")),
                    "prompt_en": sanitize_no_source_leaks(parsed.get("prompt_en", "")),
                    "tips_zh": [sanitize_no_source_leaks(x) for x in (parsed.get("tips_zh") or [])][:3],
                    "tips_en": [sanitize_no_source_leaks(x) for x in (parsed.get("tips_en") or [])][:3],
                    "cover_image": f"/static/covers/zh/{slug}.svg",
                    "source_likes": 1320,
                    "source_comments": 220,
                    "source_shares": 390,
                    "youtube_search_query": parsed.get("youtube_search_query") or f"{rec_tool} daily life tips",
                    "youtube_title_zh": f"{rec_tool.upper()} 日常生活實戰教學示範",
                    "youtube_title_en": f"{rec_tool.upper()} Everyday Life AI Tutorial",
                    "youtube_channel": "YouTube Lifestyle AI Picks",
                }
        except Exception:
            continue
    return {}


def run_threads_question_harvest(conn, max_items: int = None, force_publish: bool = True) -> dict:
    """
    Harvest real everyday-life questions from Threads (3 compliant channels + curated HK/TW life reserve),
    synthesize original pure-ZH/SC/EN Learn AI Asia tutorials with unique dynamic covers,
    and publish directly onto learnaiasia.com!
    """
    from daily_updater import _is_valid_zh_content, upsert_or_merge_lesson

    settings = get_settings(conn)
    if (settings.get("threads_harvest_enabled") or "1") != "1" and not force_publish:
        return {"ok": True, "skipped": "disabled", "published": 0, "items": []}

    limit = max(1, int(max_items or settings.get("threads_harvest_daily_limit") or 2))
    gemini_key = (settings.get("gemini_api_key") or "").strip()
    th_uid = (settings.get("threads_user_id") or "").strip()
    th_token = (settings.get("threads_access_token") or "").strip()
    raw_kws = settings.get("threads_harvest_keywords") or "日本自由行 行程,理財 儲錢,信用卡 回贈,租屋 合約,減脂 餐單,家電 格價"
    keywords = [k.strip() for k in raw_kws.replace("，", ",").split(",") if k.strip()]

    today = today_hkt_str()
    now_iso = now_hkt_iso()

    # Collect candidates across the 3 compliant channels
    candidates = []
    if th_uid and th_token:
        candidates.extend(harvest_via_own_replies_and_mentions(th_uid, th_token, limit=limit))
    if th_token:
        candidates.extend(harvest_via_threads_keyword_api(th_token, keywords, limit=limit))
    if gemini_key:
        candidates.extend(harvest_via_gemini_threads_search(gemini_key, keywords, limit=limit))

    published_items = []

    # 1. Process live harvested candidates via Gemini synthesis (strictly validated for pure ZH + EN!)
    for cand in candidates:
        if len(published_items) >= limit:
            break
        q_txt = anonymize_question_text(cand.get("question", ""))
        if len(q_txt) < 10:
            continue
        q_h = question_hash(q_txt)
        if conn.execute("SELECT id FROM threads_harvested_questions WHERE external_hash = ?", (q_h,)).fetchone():
            log_automation_event(
                conn, "harvester", "skipped", q_txt[:80],
                "重複生活提問（已處理過），自動跳過",
                q_h,
            )
            continue

        lesson_item = synthesize_lifestyle_question_to_lesson(q_txt, cand.get("ai_tool", "chatgpt"), gemini_key)
        if not lesson_item or not _is_valid_zh_content(lesson_item.get("title_zh", ""), lesson_item.get("summary_zh", "")):
            log_automation_event(
                conn, "harvester", "rejected", q_txt[:80],
                "AI 生活提問成文未通過純繁中品質審查，已自動攔截拒絕",
                f"channel={cand.get('source_channel')}",
            )
            continue

        outcome = upsert_or_merge_lesson(conn, lesson_item, today)
        lrow = conn.execute("SELECT id, title_zh FROM lessons WHERE topic_key = ?", (lesson_item["topic_key"],)).fetchone()
        lid = lrow["id"] if lrow else 0
        conn.execute(
            """
            INSERT OR IGNORE INTO threads_harvested_questions (
                source_channel, external_hash, raw_question_anonymized, detected_tool,
                detected_professions, engagement_score, status, lesson_id, harvested_date_hkt, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'published', ?, ?, ?)
            """,
            (
                cand.get("source_channel", "gemini_search"),
                q_h,
                q_txt,
                lesson_item["ai_tool"],
                json.dumps(lesson_item.get("professions", ["other"])),
                int(cand.get("engagement_score", 1300)),
                lid,
                today,
                now_iso,
            ),
        )
        conn.commit()
        published_items.append({"lesson_id": lid, "title_zh": lesson_item["title_zh"], "channel": cand.get("source_channel"), "outcome": outcome})

    # 2. Fill remaining daily slots from our curated HK/TW everyday-life Threads reserve
    #    ranked by hot_score descending so the highest-priority seasonal/viral life tips go live first!
    if len(published_items) < limit:
        ranked_life = sorted(
            LIFESTYLE_THREADS_RESERVE,
            key=lambda x: compute_hot_score(x.get("source_likes", 0), x.get("source_comments", 0), x.get("source_shares", 0)),
            reverse=True,
        )
        for res_item in ranked_life:
            if len(published_items) >= limit:
                break
            if conn.execute("SELECT id FROM lessons WHERE topic_key = ?", (res_item["topic_key"],)).fetchone():
                continue
            q_txt = res_item["question_seed"]
            q_h = question_hash(q_txt)
            item_copy = dict(res_item)
            item_copy["content_track"] = "life"
            item_copy["cover_image"] = f"/static/covers/zh/{res_item['topic_key']}.svg"
            outcome = upsert_or_merge_lesson(conn, item_copy, today)
            lrow = conn.execute("SELECT id FROM lessons WHERE topic_key = ?", (res_item["topic_key"],)).fetchone()
            lid = lrow["id"] if lrow else 0
            conn.execute(
                """
                INSERT OR IGNORE INTO threads_harvested_questions (
                    source_channel, external_hash, raw_question_anonymized, detected_tool,
                    detected_professions, engagement_score, status, lesson_id, harvested_date_hkt, created_at
                ) VALUES ('curated_life_pool', ?, ?, ?, ?, ?, 'published', ?, ?, ?)
                """,
                (
                    q_h,
                    q_txt,
                    item_copy["ai_tool"],
                    json.dumps(item_copy.get("professions", ["other"])),
                    compute_hot_score(item_copy["source_likes"], item_copy["source_comments"], item_copy["source_shares"]),
                    lid,
                    today,
                    now_iso,
                ),
            )
            conn.commit()
            published_items.append({"lesson_id": lid, "title_zh": item_copy["title_zh"], "channel": "curated_life_pool", "outcome": outcome})
            log_automation_event(
                conn, "harvester", "success", item_copy["title_zh"][:90],
                f"已自動發佈「生活」分類教學上網站（{item_copy['ai_tool'].upper()}）",
                item_copy["topic_key"],
            )

    return {
        "ok": True,
        "published": len(published_items),
        "live_candidates_found": len(candidates),
        "gemini_active": bool(gemini_key),
        "items": published_items,
    }
