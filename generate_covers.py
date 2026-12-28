#!/usr/bin/env python3
"""
Generate elevated Japanese editorial 16:9 cover artwork (SVG) in BOTH:
  - Traditional Chinese: static/covers/zh/<topic_key>.svg
  - English:             static/covers/en/<topic_key>.svg
Rich layered paper-magazine visual craft with distinct tool palettes, subtle grid texture,
depth shadows, and crisp vector scenes.
"""

import html
import os
from zh_convert import to_simplified

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVERS_DIR = os.path.join(BASE_DIR, "static", "covers")
ZH_DIR = os.path.join(COVERS_DIR, "zh")
SC_DIR = os.path.join(COVERS_DIR, "sc")
EN_DIR = os.path.join(COVERS_DIR, "en")

PALETTES = {
    "chatgpt": {
        "bg1": "#062B22",
        "bg2": "#0C4A3A",
        "card_bg": "#ECFDF5",
        "accent": "#10B981",
        "accent2": "#34D399",
        "glow": "#6EE7B7",
        "pill_bg": "#10B981",
        "pill_text": "#022C22",
        "pill": "ChatGPT",
    },
    "gemini": {
        "bg1": "#0C1E42",
        "bg2": "#173775",
        "card_bg": "#EFF6FF",
        "accent": "#3B82F6",
        "accent2": "#38BDF8",
        "glow": "#93C5FD",
        "pill_bg": "#38BDF8",
        "pill_text": "#082F49",
        "pill": "Gemini",
    },
    "antigravity": {
        "bg1": "#18153E",
        "bg2": "#312E81",
        "card_bg": "#EEF2FF",
        "accent": "#818CF8",
        "accent2": "#C084FC",
        "glow": "#A5B4FC",
        "pill_bg": "#A5B4FC",
        "pill_text": "#1E1B4B",
        "pill": "Antigravity",
    },
    "claude": {
        "bg1": "#2C1810",
        "bg2": "#572B17",
        "card_bg": "#FFF7ED",
        "accent": "#F59E0B",
        "accent2": "#FB923C",
        "glow": "#FCD34D",
        "pill_bg": "#FBBF24",
        "pill_text": "#451A03",
        "pill": "Claude",
    },
    "muse": {
        "bg1": "#0B1F4B",
        "bg2": "#163B8C",
        "card_bg": "#EFF6FF",
        "accent": "#0EA5E9",
        "accent2": "#38BDF8",
        "glow": "#7DD3FC",
        "pill_bg": "#38BDF8",
        "pill_text": "#082F49",
        "pill": "Meta Muse",
    },
}

ICONS = {
    "spreadsheet": """
      <rect x="414" y="64" width="190" height="202" rx="20" fill="#FFFFFF" fill-opacity="0.96"/>
      <rect x="434" y="88" width="150" height="24" rx="7" fill="{card_bg}"/>
      <rect x="434" y="124" width="66" height="20" rx="5" fill="#E2E8F0"/>
      <rect x="510" y="124" width="74" height="20" rx="5" fill="{accent}" fill-opacity="0.25"/>
      <rect x="434" y="154" width="66" height="20" rx="5" fill="#E2E8F0"/>
      <rect x="510" y="154" width="74" height="20" rx="5" fill="{accent}" fill-opacity="0.45"/>
      <rect x="434" y="184" width="66" height="20" rx="5" fill="#E2E8F0"/>
      <rect x="510" y="184" width="74" height="20" rx="5" fill="{accent}"/>
      <rect x="434" y="218" width="110" height="12" rx="6" fill="#CBD5E1"/>
      <circle cx="584" cy="244" r="24" fill="{accent}"/>
      <path d="M574 244l7 7 13-14" stroke="#FFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    """,
    "agents": """
      <circle cx="508" cy="166" r="76" fill="#FFFFFF" fill-opacity="0.08" stroke="{glow}" stroke-width="1.8" stroke-dasharray="6 6"/>
      <circle cx="508" cy="166" r="36" fill="{accent}"/>
      <path d="M508 144l5.5 16.5L530 166l-16.5 5.5L508 188l-5.5-16.5L486 166l16.5-5.5z" fill="#FFF"/>
      <circle cx="434" cy="112" r="22" fill="#FFFFFF" fill-opacity="0.95"/>
      <circle cx="582" cy="112" r="22" fill="#FFFFFF" fill-opacity="0.95"/>
      <circle cx="508" cy="246" r="22" fill="#FFFFFF" fill-opacity="0.95"/>
      <circle cx="434" cy="112" r="8" fill="{accent}"/>
      <circle cx="582" cy="112" r="8" fill="{accent2}"/>
      <circle cx="508" cy="246" r="8" fill="{accent}"/>
    """,
    "code": """
      <rect x="406" y="68" width="202" height="194" rx="20" fill="#0B1120" stroke="{glow}" stroke-opacity="0.35" stroke-width="1.5"/>
      <circle cx="430" cy="92" r="5" fill="#F87171"/>
      <circle cx="448" cy="92" r="5" fill="#FBBF24"/>
      <circle cx="466" cy="92" r="5" fill="#34D399"/>
      <rect x="428" y="118" width="96" height="10" rx="5" fill="{accent2}"/>
      <rect x="428" y="140" width="150" height="10" rx="5" fill="#334155"/>
      <rect x="444" y="162" width="122" height="10" rx="5" fill="{glow}"/>
      <rect x="444" y="184" width="94" height="10" rx="5" fill="#475569"/>
      <rect x="428" y="212" width="144" height="28" rx="9" fill="{accent}" fill-opacity="0.24" stroke="{accent2}" stroke-width="1.4"/>
    """,
    "workspace": """
      <rect x="410" y="70" width="122" height="94" rx="16" fill="#FFFFFF" fill-opacity="0.95"/>
      <path d="M420 86l51 34 51-34" stroke="{accent}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
      <rect x="480" y="138" width="128" height="122" rx="16" fill="#FFFFFF" fill-opacity="0.98"/>
      <rect x="498" y="162" width="92" height="12" rx="6" fill="{accent}"/>
      <rect x="498" y="186" width="76" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="498" y="206" width="84" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="498" y="226" width="58" height="10" rx="5" fill="{accent2}" fill-opacity="0.5"/>
    """,
    "document": """
      <rect x="426" y="56" width="166" height="214" rx="18" fill="#FFFFFF" fill-opacity="0.96"/>
      <rect x="450" y="86" width="82" height="14" rx="7" fill="{accent}"/>
      <rect x="450" y="114" width="116" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="450" y="134" width="106" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="450" y="154" width="88" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="450" y="182" width="116" height="54" rx="12" fill="{card_bg}" stroke="{accent}" stroke-width="1.5"/>
      <circle cx="576" cy="242" r="24" fill="{accent2}"/>
      <path d="M568 242h16M576 234v16" stroke="#FFF" stroke-width="3" stroke-linecap="round"/>
    """,
    "megaphone": """
      <rect x="412" y="72" width="192" height="182" rx="20" fill="#FFFFFF" fill-opacity="0.96"/>
      <rect x="432" y="94" width="152" height="64" rx="14" fill="{card_bg}"/>
      <circle cx="458" cy="126" r="15" fill="{accent}"/>
      <rect x="484" y="114" width="82" height="10" rx="5" fill="#0F172A" fill-opacity="0.72"/>
      <rect x="484" y="132" width="58" height="8" rx="4" fill="#0F172A" fill-opacity="0.32"/>
      <rect x="432" y="176" width="44" height="54" rx="10" fill="{accent}" fill-opacity="0.22"/>
      <rect x="486" y="176" width="44" height="54" rx="10" fill="{accent}" fill-opacity="0.52"/>
      <rect x="540" y="176" width="44" height="54" rx="10" fill="{accent}"/>
    """,
    "chart": """
      <rect x="410" y="66" width="196" height="194" rx="20" fill="#FFFFFF" fill-opacity="0.96"/>
      <rect x="436" y="178" width="24" height="56" rx="6" fill="#CBD5E1"/>
      <rect x="472" y="150" width="24" height="84" rx="6" fill="{accent}" fill-opacity="0.42"/>
      <rect x="508" y="124" width="24" height="110" rx="6" fill="{accent}" fill-opacity="0.72"/>
      <rect x="544" y="96" width="24" height="138" rx="6" fill="{accent}"/>
      <path d="M444 156 L484 130 L520 108 L556 84" stroke="{accent2}" stroke-width="3.5" stroke-linecap="round" fill="none"/>
      <circle cx="556" cy="84" r="6" fill="{accent2}"/>
    """,
    "design": """
      <rect x="412" y="66" width="192" height="194" rx="20" fill="#FFFFFF" fill-opacity="0.96"/>
      <circle cx="470" cy="136" r="36" fill="{accent}" fill-opacity="0.24"/>
      <rect x="480" y="126" width="88" height="88" rx="18" fill="{accent}" fill-opacity="0.9"/>
      <circle cx="524" cy="170" r="19" fill="#FFF"/>
      <rect x="434" y="200" width="62" height="36" rx="10" fill="{card_bg}" stroke="{accent2}" stroke-width="2"/>
    """,
}


def build_cover_svg(
    topic_key: str,
    ai_tool: str,
    headline_top: str,
    headline_sub: str,
    badge_text: str,
    icon_type: str,
    is_hot: bool,
    lang: str,
) -> str:
    pal = PALETTES.get(ai_tool, PALETTES["chatgpt"])
    icon_svg = ICONS.get(icon_type, ICONS["document"]).format(**pal)
    # Keep top-left clean (tool pill only); Hot badge is shown cleanly in the card top-right!
    hot_pill = ""
    h1_size = "31" if lang == "zh" else "27"
    h2_size = "24" if lang == "zh" else "20"
    badge_size = "13.5" if lang == "zh" else "12.5"
    uid = f"{topic_key}_{lang}".replace("-", "_")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" fill="none">
  <defs>
    <linearGradient id="bg_{uid}" x1="0" y1="0" x2="640" y2="360" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{pal['bg1']}"/>
      <stop offset="100%" stop-color="{pal['bg2']}"/>
    </linearGradient>
    <radialGradient id="glow_{uid}" cx="78%" cy="22%" r="55%">
      <stop offset="0%" stop-color="{pal['glow']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{pal['glow']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid_{uid}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#FFFFFF" fill-opacity="0.09"/>
    </pattern>
  </defs>

  <rect width="640" height="360" fill="url(#bg_{uid})"/>
  <rect width="640" height="360" fill="url(#grid_{uid})"/>
  <rect width="640" height="360" fill="url(#glow_{uid})"/>

  <!-- Top AI Tool Pill -->
  <g transform="translate(36, 34)">
    <rect width="108" height="28" rx="14" fill="{pal['pill_bg']}"/>
    <text x="54" y="19" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, Inter, sans-serif" font-size="12.5" font-weight="800" fill="{pal['pill_text']}">{html.escape(pal['pill'])}</text>
  </g>
  {hot_pill}

  <!-- Editorial Headline -->
  <text x="36" y="132" font-family="-apple-system, BlinkMacSystemFont, Inter, Noto Sans TC, PingFang HK, sans-serif" font-size="{h1_size}" font-weight="900" fill="#FFFFFF" letter-spacing="-0.02em">{html.escape(headline_top)}</text>
  <text x="36" y="174" font-family="-apple-system, BlinkMacSystemFont, Inter, Noto Sans TC, PingFang HK, sans-serif" font-size="{h2_size}" font-weight="700" fill="{pal['glow']}">{html.escape(headline_sub)}</text>

    <!-- Technical Benefit Chip -->
  <g transform="translate(36, 210)">
    <rect width="332" height="40" rx="2" fill="#0D0D0F" fill-opacity="0.72" stroke="#FF4F00" stroke-opacity="0.65" stroke-width="1.2"/>
    <rect x="12" y="16" width="7" height="7" fill="#FF4F00"/>
    <text x="28" y="25" font-family="'Noto Sans TC', 'Space Grotesk', -apple-system, sans-serif" font-size="{badge_size}" font-weight="700" fill="#F5F5F7">{html.escape(badge_text)}</text>
  </g>

  <!-- Brand Watermark -->
  <text x="36" y="324" font-family="-apple-system, BlinkMacSystemFont, Inter, sans-serif" font-size="13" font-weight="700" fill="#FFFFFF" fill-opacity="0.62" letter-spacing="0.03em">Learn AI Asia  ·  learnaiasia.com</text>

  <!-- Right Editorial Vector Illustration -->
  {icon_svg}
</svg>
"""


# (topic_key, ai_tool, zh_h1, zh_h2, zh_badge, en_h1, en_h2, en_badge, icon_type, is_hot)
COVER_SPECS = [
    ("chatgpt-excel-master-formula-accounting", "chatgpt",
     "Excel 零失誤公式", "5 秒自動對帳清表", "會計 & 財務每日省 2 小時",
     "Zero-Error Excel", "5-Sec Auto Reconciliation", "Save 2 Hours Daily in Finance", "spreadsheet", True),
    ("antigravity-spec-plan-multi-agent-workflow", "antigravity",
     "Antigravity 先計劃", "指揮多代理自動開發", "IT & 工程師效率翻倍心法",
     "Antigravity Plan-First", "Orchestrate AI Agent Teams", "2x Engineering Delivery Speed", "agents", True),
    ("claude-analyze-wait-coding-writing-guardrails", "claude",
     "Claude 4 大神級習慣", "防亂改指令＋去 AI 味", "工程師與文案高手都在用",
     "4 Pro Claude Habits", "Stop-Words & Human Tone", "Zero Runaway Code or AI Fluff", "code", True),
    ("gemini-workspace-gmail-docs-sheets-pipeline", "gemini",
     "Gemini 一條龍辦公", "串聯 Gmail·Docs·Sheets", "告別切換 20 個分頁",
     "Gemini Workspace Flow", "Gmail · Docs · Sheets Sync", "End 20-Tab Switching Forever", "workspace", True),
    ("chatgpt-triro-5c-universal-prompt-formula", "chatgpt",
     "萬用 Prompt 黃金公式", "TRIRO 5 步告別廢話", "第一次提問就出專業成品",
     "Master TRIRO Prompt", "5-Block Universal Blueprint", "Pro Results on Your First Try", "document", True),
    ("claude-long-contract-financial-pdf-review", "claude",
     "10 分鐘審 50 頁合約", "抓出隱藏違約與財務風險", "附原文條款對照表模板",
     "10-Min Contract Audit", "Catch Hidden Clause Risks", "Clause-Cited Risk Matrix", "document", True),
    ("chatgpt-polite-ar-collection-client-emails", "chatgpt",
     "高情商催款與催件", "三段階梯電郵不傷客情", "會計行政即抄即用範本",
     "High-EQ Client Emails", "3-Stage Polite Follow-Ups", "Chase Invoices Professionally", "workspace", False),
    ("gemini-meeting-transcript-minutes-action-items", "gemini",
     "30 秒出專業會議紀錄", "逐字稿變決議＋死線表", "中英夾雜會議一樣精準",
     "30-Sec Meeting Notes", "Transcripts to Action Lists", "Owners & Deadlines Extracted", "document", False),
    ("antigravity-browser-ui-verification-bug-fix", "antigravity",
     "瀏覽器自動驗收 Bug", "發現跑版即刻自我修復", "前端與設計師必學閉環",
     "Auto Browser QA Loop", "Spot & Self-Heal UI Bugs", "Desktop + Mobile Verified", "code", False),
    ("chatgpt-multi-platform-marketing-copy-xhs-ig-fb", "chatgpt",
     "一稿四吃爆款文案", "IG·FB·LinkedIn·小紅書", "FAB 賣點＋在地語氣切換",
     "1 Brief -> 4 Viral Posts", "IG · FB · LinkedIn · XHS", "FAB Hooks & Native Tones", "megaphone", True),
    ("claude-artifacts-interactive-prototypes-designers", "claude",
     "5 分鐘做可點擊原型", "零程式基礎也能出 UI", "提案比靜態簡報更有說服力",
     "5-Min Live Prototypes", "No-Code Claude Artifacts", "Clickable UI Pitch Demos", "design", False),
    ("gemini-multimodal-receipts-whiteboard-data-extraction", "gemini",
     "拍收據秒變報銷 Excel", "白板手繪轉標準流程圖", "多模態視覺防錯提示詞",
     "Snap Receipts -> CSV", "Whiteboards to Clean Docs", "Zero-Guess Vision Prompts", "spreadsheet", False),
    ("chatgpt-vba-power-query-automation-non-coders", "chatgpt",
     "一鍵合併 30 份 CSV", "免寫程式搞定 Power Query", "月底結算 5 秒自動跑完",
     "Merge 30 CSVs in 5s", "No-Code Power Query & VBA", "End Month-End Overtime", "spreadsheet", False),
    ("claude-code-modular-refactoring-testing-engineers", "claude",
     "CLAUDE.md 專案記憶", "大型專案零漂移重構法", "計劃→實作→審查三段閉環",
     "CLAUDE.md Memory", "Stop Multi-File Code Drift", "Plan -> Build -> Review Loop", "code", False),
    ("antigravity-non-coders-daily-automation-skills", "antigravity",
     "非工程師自動化助理", "每日整理日曆與週報", "設定一次天天自動幫你做",
     "AI Office Autopilot", "Daily Calendar & Reports", "Antigravity for Non-Coders", "agents", False),
    ("gemini-deep-research-competitor-market-analysis", "gemini",
     "10 分鐘完成競品分析", "自動比對定價與市場缺口", "直接匯出主管級簡報表",
     "10-Min Market Research", "Gemini Deep Competitor Grid", "Pricing & Gap Matrix Ready", "chart", False),
    ("chatgpt-data-analysis-charts-business-reporting", "chatgpt",
     "CSV 秒變簡報圖表", "自動偵測銷售異常趨勢", "免寫 Python 做商業分析",
     "CSV to Slide Charts", "Zero-Python Data Analytics", "Auto Anomaly & KPI Insights", "chart", False),
    ("claude-hr-interview-jd-performance-review-toolkit", "claude",
     "HR 主管高效工具包", "精準 JD·面試題·績效評語", "STAR 評分標準一鍵生成",
     "HR & Manager Toolkit", "Sharp JDs & STAR Rubrics", "Fair SBI Review Drafts", "document", False),
    ("antigravity-design-system-tokens-ui-polish", "antigravity",
     "全站統一視覺設計", "Design Tokens 自動校準", "桌機手機零跑版質感升級",
     "Unified Design Tokens", "Consistent Pro UI System", "Zero Layout Drift on Mobile", "design", False),
    ("chatgpt-voice-commute-brainstorming-outline", "chatgpt",
     "通勤 5 分鐘口述企劃", "語音模式自動去蕪存菁", "回公司已有完整大綱清單",
     "5-Min Voice Proposal", "Commute Brainstorm -> Plan", "Structured Outlines Hands-Free", "megaphone", False),
    ("gemini-notebooklm-study-policy-audio-briefing", "gemini",
     "200 頁手冊變問答庫", "精準引用頁碼零幻覺", "報銷規章與法規秒查神器",
     "200-Page PDF Q&A Bot", "Exact Page Citations Only", "Instant Policy & Tax Lookup", "document", False),
    ("claude-sql-analytics-plain-english-queries", "claude",
     "白話文直接寫 SQL", "安全唯讀查詢＋索引建議", "行銷財務不再苦等拉數據",
     "Plain English -> SQL", "Safe Read-Only Analytics", "CTE Queries & Index Tips", "chart", False),
    ("antigravity-skills-rules-team-standardization", "antigravity",
     "團隊共享 AI Skills", "把最佳實踐變成自動標準", "每個專案自動套用高規格",
     "Team AI Skills Pack", "Automate Best Practices", "Consistent Workflows for All", "agents", False),
    ("claude-student-paper-research-study-notes", "claude",
     "10 分鐘讀透英文論文", "重點拆解＋架構大綱筆記", "大學生趕 Paper 必學神技",
     "10-Min Paper Mastery", "Thesis & Citation Breakdown", "Zero-Plagiarism Study Notes", "document", True),
    ("gemini-student-exam-prep-flashcards-quiz", "gemini",
     "Exam 溫書效率 3 倍", "講義一秒變模擬題與解析", "針對弱項精準溫習不熬夜",
     "3x Faster Exam Prep", "Slides -> Quizzes & Anki", "Active Recall Study Coach", "chart", False),
    ("chatgpt-powerpoint-slide-deck-10min-structure", "chatgpt",
     "10 分鐘出主管級簡報", "頁頁分鏡＋口語演講稿", "大學匯報與提案即刻升級",
     "10-Min Slide Deck", "Storyboard + Speaker Notes", "Executive & Class Pitch Ready", "megaphone", True),
    ("claude-english-ielts-workplace-writing-coach", "claude",
     "英文寫作秒變 Native", "紅筆批改＋地道替換對照", "IELTS·商務電郵告別中式英文",
     "Native English Coach", "Red-Pen Upgrades Matrix", "IELTS & Business Email Polish", "document", True),
    ("muse-spark-instant-thinking-contemplating-guide", "muse",
     "三段推理模式實戰", "Instant · Thinking · Contemplating", "多代理平行思考攻克難題",
     "Muse Spark 3 Modes", "Instant, Thinking & Contemplating", "Parallel Multi-Agent Reasoning", "agents", True),
    ("muse-whatsapp-ig-calendar-daily-autopilot", "muse",
     "串聯 WhatsApp 與日曆", "Meta Muse 個人代理實戰", "主動追蹤目標·格價·排程",
     "App-Connected Agent", "WhatsApp, IG & Calendar Sync", "Proactive Goal & Price Tracking", "megaphone", True),
    ("muse-visual-cot-screenshot-diagram-analysis", "muse",
     "視覺思維鏈精準讀圖", "複雜圖表·截圖·手繪秒拆解", "原生多模態逐步推理零漏看",
     "Visual Chain of Thought", "Native Multimodal Image Logic", "Charts, UI & Sketches Decoded", "design", False),
    ("muse-secure-vm-custom-tool-spaces-collab", "muse",
     "安全沙盒自動造工具", "Muse Secure VM ＋ Spaces", "隔離環境執行兼團隊協作",
     "Secure VM & Spaces", "Auto-Build Custom Tools Safely", "Isolated Sandbox + Team Collab", "code", False),
]


def pick_icon_type_for_lesson(topic_key: str, title_zh: str = "", title_en: str = "") -> str:
    blob = f"{topic_key} {title_zh} {title_en}".lower()
    if any(k in blob for k in ("excel", "csv", "sheet", "receipt", "budget", "finance", "收據", "對帳", "報銷", "財務", "理財", "儲錢", "開支")):
        return "spreadsheet"
    if any(k in blob for k in ("sql", "chart", "data", "analytics", "competitor", "exam", "shopping", "comparison", "數據", "競品", "溫書", "圖表", "格價", "家電")):
        return "chart"
    if any(k in blob for k in ("agent", "autopilot", "skills", "multi-agent", "contemplating", "trip", "travel", "japan", "代理", "自動化", "排程", "自由行", "行程", "旅遊")):
        return "agents"
    if any(k in blob for k in ("code", "bug", "claude.md", "vm", "sandbox", "refactor", "程式", "沙盒", "瀏覽器")):
        return "code"
    if any(k in blob for k in ("design", "artifact", "ui", "token", "visual", "fridge", "meal", "recipe", "設計", "原型", "讀圖", "視覺", "雪櫃", "食譜", "煮食", "減脂")):
        return "design"
    if any(k in blob for k in ("slide", "deck", "ig", "threads", "fb", "marketing", "voice", "簡報", "文案", "語音", "whatsapp")):
        return "megaphone"
    if any(k in blob for k in ("gmail", "workspace", "email", "催款", "電郵", "辦公")):
        return "workspace"
    return "document"


def _split_cover_lines(text: str, lang: str) -> tuple[str, str]:
    s = " ".join((text or "").replace("！", "｜").replace("!", "｜").split()).strip()
    if lang == "en":
        if len(s) <= 22:
            return s, "Step-by-Step Practical Playbook"
        words = s.split(" ")
        line1, line2 = [], []
        for w in words:
            if len(" ".join(line1 + [w])) <= 22 and not line2:
                line1.append(w)
            elif len(" ".join(line2 + [w])) <= 28:
                line2.append(w)
        return (" ".join(line1) or s[:22]), (" ".join(line2) or "Practical AI Workflow")
    # CJK splitting
    parts = [p.strip("｜：: ") for p in s.split("｜") if p.strip("｜：: ")]
    if len(parts) >= 2:
        return parts[0][:14], parts[1][:16]
    if len(s) <= 13:
        return s, "實戰步驟與即抄指令"
    return s[:12], s[12:26]


def render_dynamic_cover_for_lesson(lesson_row, lang: str = "zh") -> str:
    """Dynamically render a unique, topic-matched, language-matched SVG cover for ANY lesson."""
    lesson = dict(lesson_row)
    tk = lesson.get("topic_key") or f"lesson-{lesson.get('id', 0)}"
    tool = (lesson.get("ai_tool") or "chatgpt").lower()
    is_hot = bool(lesson.get("is_hot"))
    icon_type = pick_icon_type_for_lesson(tk, lesson.get("title_zh", ""), lesson.get("title_en", ""))

    if lang == "en":
        h1, h2 = _split_cover_lines(lesson.get("title_en") or "Practical AI Workflow", "en")
        badge = (lesson.get("summary_en") or "Actionable Prompt & Guide")[:34]
        return build_cover_svg(tk, tool, h1, h2, badge, icon_type, is_hot, "en")

    raw_title = lesson.get("title_zh") or "實戰 AI 技巧教學"
    raw_summary = lesson.get("summary_zh") or "即抄實戰指令與步驟"
    h1, h2 = _split_cover_lines(raw_title, "zh")
    badge = raw_summary.replace("\n", " ")[:18]
    if lang == "sc":
        h1 = to_simplified(h1)
        h2 = to_simplified(h2)
        badge = to_simplified(badge)
    return build_cover_svg(tk, tool, h1, h2, badge, icon_type, is_hot, "zh")


def generate_all_covers():
    os.makedirs(ZH_DIR, exist_ok=True)
    os.makedirs(SC_DIR, exist_ok=True)
    os.makedirs(EN_DIR, exist_ok=True)
    for spec in COVER_SPECS:
        tk, tool, zh1, zh2, zhb, en1, en2, enb, icon_type, is_hot = spec
        zh_svg = build_cover_svg(tk, tool, zh1, zh2, zhb, icon_type, is_hot, "zh")
        sc_svg = build_cover_svg(tk, tool, to_simplified(zh1), to_simplified(zh2), to_simplified(zhb), icon_type, is_hot, "zh")
        en_svg = build_cover_svg(tk, tool, en1, en2, enb, icon_type, is_hot, "en")
        with open(os.path.join(ZH_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
        with open(os.path.join(SC_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(sc_svg)
        with open(os.path.join(EN_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(en_svg)
        # Keep backwards-compatible flat path pointing to ZH cover
        with open(os.path.join(COVERS_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
    return len(COVER_SPECS) * 3


if __name__ == "__main__":
    n = generate_all_covers()
    print(f"Generated {n} elevated bilingual ZH + EN 16:9 cover images in {COVERS_DIR}")
