#!/usr/bin/env python3
"""
Reusable Swiss Technical Brutalism 7:3 Cover SVG Generator (640x360 / 16:9).
Matches the frontend `ArticleCover` component specification 1:1:
  - Matte charcoal #0D0D0F + subtle dot grid + #141417 modules + 1px #27272A borders
  - 4-corner crosshair marks (+), zero gradients, zero large rounded corners, zero emojis
  - Auto AI color coding: Meta Muse (#00D2FF), Claude (#D97757), Gemini (#38BDF8),
    ChatGPT/OpenAI (#10A37F), Antigravity (#8B5CF6), default (#FF4F00)
  - Left 70%: JetBrains Mono metadata + huge bold headline + high-contrast subtitle
    + feature highlight box + fixed brand `Learn AI Asia · learnaiasia.com`
  - Right 30%: Compact generic 01 -> 02 -> 03 vertical schematic with stroke-width="1.5" geometric icons
"""

import html
import json
import os
import re
from zh_convert import to_simplified

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVERS_DIR = os.path.join(BASE_DIR, "static", "covers")
ZH_DIR = os.path.join(COVERS_DIR, "zh")
SC_DIR = os.path.join(COVERS_DIR, "sc")
EN_DIR = os.path.join(COVERS_DIR, "en")

DEFAULT_ACCENT = "#FF4F00"

AI_THEMES = {
    "muse": {"label": "Meta Muse", "accent": "#00D2FF", "category": "VISION AI"},
    "meta muse": {"label": "Meta Muse", "accent": "#00D2FF", "category": "VISION AI"},
    "claude": {"label": "Claude", "accent": "#D97757", "category": "CODE & TEXT"},
    "gemini": {"label": "Gemini", "accent": "#38BDF8", "category": "MULTIMODAL"},
    "chatgpt": {"label": "ChatGPT", "accent": "#10A37F", "category": "AGENT & API"},
    "openai": {"label": "OpenAI", "accent": "#10A37F", "category": "AGENT & API"},
    "antigravity": {"label": "Antigravity", "accent": "#8B5CF6", "category": "AI IDE"},
    "google antigravity": {"label": "Antigravity", "accent": "#8B5CF6", "category": "AI IDE"},
}

# Unified stroke-width="1.5" sharp geometric SVG icons (24x24 viewBox)
STEP_ICON_PATHS = {
    "chart": '<path d="M3 20h18M6 20v-6h3v6M11 20V8h3v12M16 20v-9h3v9"/><rect x="11" y="4" width="3" height="2" fill="{accent}" stroke="none"/>',
    "code": '<path d="M8 7L3 12l5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    "image": '<rect x="3" y="4" width="18" height="16"/><path d="M3 16l5-5 4 4 3-3 6 4"/><rect x="7" y="8" width="2.5" height="2.5" fill="{accent}" stroke="none"/>',
    "text": '<path d="M4 5h16M4 10h12M4 15h16M4 20h9"/><rect x="16" y="18" width="4" height="2" fill="{accent}" stroke="none"/>',
    "api": '<rect x="3" y="4" width="6" height="6"/><rect x="15" y="14" width="6" height="6"/><path d="M9 7h6v7M6 10v7h9"/><rect x="16.5" y="5.5" width="3" height="3" fill="{accent}" stroke="none"/>',
    "workflow": '<rect x="4" y="3" width="16" height="5"/><rect x="4" y="16" width="16" height="5"/><path d="M12 8v8M9 13l3 3 3-3"/><rect x="16.5" y="4.5" width="2" height="2" fill="{accent}" stroke="none"/>',
}


def resolve_ai_theme(ai_tool: str) -> dict:
    key = (ai_tool or "").strip().lower()
    if key in AI_THEMES:
        return AI_THEMES[key]
    for k, v in AI_THEMES.items():
        if k in key:
            return v
    return {"label": ai_tool or "AI Tool", "accent": DEFAULT_ACCENT, "category": "AUTOMATION"}


def pick_icon_type_for_lesson(topic_key: str, title_zh: str = "", title_en: str = "") -> str:
    blob = f"{topic_key} {title_zh} {title_en}".lower()
    if any(k in blob for k in ("excel", "csv", "sheet", "receipt", "budget", "finance", "sql", "chart", "data", "數據", "数据", "報表", "理財", "預算", "對帳", "儲錢", "格價", "開支")):
        return "chart"
    if any(k in blob for k in ("code", "bug", "claude.md", "vm", "sandbox", "refactor", "prompt", "formula", "程式", "指令", "公式", "沙盒")):
        return "code"
    if any(k in blob for k in ("design", "artifact", "ui", "visual", "image", "slide", "deck", "screenshot", "設計", "原型", "讀圖", "視覺", "簡報", "截圖")):
        return "image"
    if any(k in blob for k in ("agent", "autopilot", "skills", "multi-agent", "trip", "travel", "japan", "workspace", "gmail", "api", "代理", "自動化", "排程", "行程", "旅遊")):
        return "api"
    if any(k in blob for k in ("contract", "email", "writing", "pdf", "meeting", "policy", "電郵", "合約", "寫作", "會議", "摘要", "手冊")):
        return "text"
    return "workflow"


_SVG_STEP_RULES = [
    (re.compile(r"截圖|截图|圖片|图片|拍照|相片|收據|收据|image|screenshot|photo|receipt", re.I), "匯入圖片", "LOAD IMAGE", "image"),
    (re.compile(r"excel|csv|表格|報表|报表|數據|数据|對帳|对账|開支|开支|預算|预算|記帳|记账|sheet|data|budget|ledger", re.I), "整理數據", "CLEAN DATA", "chart"),
    (re.compile(r"行程|路線|路线|旅遊|旅游|景點|景点|交通|trip|route|travel|itinerary", re.I), "規劃路線", "MAP ROUTE", "api"),
    (re.compile(r"合約|合约|條款|条款|風險|风险|法務|法务|違約|违约|contract|clause|risk|audit", re.I), "審查風險", "AUDIT RISK", "text"),
    (re.compile(r"sql|查詢|查询|資料庫|数据库|索引|schema|query", re.I), "生成查詢", "BUILD SQL", "code"),
    (re.compile(r"測試|测试|bug|除錯|除错|重構|重构|驗證|验证|驗收|验收|test|debug|refactor|verify", re.I), "自動測試", "AUTO TEST", "code"),
    (re.compile(r"原型|ui|設計|设计|介面|界面|版面|簡報|简报|投影片|slide|deck|prototype|layout", re.I), "生成介面", "BUILD UI", "image"),
    (re.compile(r"語音|语音|口述|逐字稿|會議|会议|錄音|录音|voice|transcript|meeting", re.I), "整理重點", "DISTILL", "text"),
    (re.compile(r"電郵|电邮|信件|催款|回覆|回复|語氣|语气|寫作|写作|批改|email|mail|tone|write|draft", re.I), "優化文案", "REFINE COPY", "text"),
    (re.compile(r"pdf|手冊|手册|文件|頁碼|页码|資料|资料|背景|規格|规格|doc|policy|context|spec", re.I), "輸入資料", "INPUT SPEC", "text"),
    (re.compile(r"指令|prompt|公式|角色|範本|范本|規則|规则|skill|rule|formula", re.I), "套用指令", "RUN PROMPT", "code"),
    (re.compile(r"自動|自动|排程|代理|串聯|串联|沙盒|api|agent|automate|sync|sandbox|workflow", re.I), "自動執行", "AUTO FLOW", "api"),
    (re.compile(r"圖表|图表|趨勢|趋势|對比|对比|分析|比較|比较|格價|格价|chart|insight|compare|swot", re.I), "拆解分析", "ANALYZE", "chart"),
    (re.compile(r"測驗|测验|溫習|温习|複習|复习|記憶|记忆|錯題|错题|quiz|flashcard|study|recall", re.I), "生成測驗", "BUILD QUIZ", "text"),
    (re.compile(r"匯出|导出|輸出|输出|複製|复制|檢查|检查|完成|落地|清單|清单|export|output|checklist|deliver|ship", re.I), "輸出成品", "EXPORT", "workflow"),
]


def _distill_svg_steps(steps_raw: list, lang: str, fallback_icon: str) -> list:
    fb_zh = [("輸入需求", "text"), ("結構處理", "api"), ("輸出成品", "workflow")]
    fb_en = [("INPUT SPEC", "text"), ("AI PROCESS", "api"), ("OUTPUT", "workflow")]
    out = []
    used = set()
    for idx in range(3):
        raw = str(steps_raw[idx] if idx < len(steps_raw) else "").strip()
        picked = None
        for pat, zh_lbl, en_lbl, ic in _SVG_STEP_RULES:
            if pat.search(raw):
                lbl = en_lbl if lang == "en" else (to_simplified(zh_lbl) if lang == "sc" else zh_lbl)
                if lbl not in used:
                    picked = {"label": lbl, "iconType": ic}
                    used.add(lbl)
                    break
        if not picked:
            base_lbl, base_ic = fb_en[idx] if lang == "en" else fb_zh[idx]
            lbl = to_simplified(base_lbl) if lang == "sc" else base_lbl
            used.add(lbl)
            picked = {"label": lbl, "iconType": fallback_icon if idx == 1 else base_ic}
        out.append(picked)
    return out


def _default_steps_for(icon_type: str, lang: str) -> list:
    if lang == "en":
        presets = {
            "chart": [("CLEAN DATA", "chart"), ("RUN PROMPT", "code"), ("EXPORT VIEW", "workflow")],
            "code": [("DEFINE SPEC", "text"), ("BUILD & TEST", "code"), ("SHIP READY", "workflow")],
            "image": [("LOAD VISUAL", "image"), ("PARSE LAYOUT", "api"), ("RENDER SPEC", "workflow")],
            "api": [("SET CONTEXT", "text"), ("ORCHESTRATE", "api"), ("AUTO OUTPUT", "workflow")],
            "text": [("PASTE BRIEF", "text"), ("AI SYNTHESIS", "api"), ("READY COPY", "workflow")],
        }
        seq = presets.get(icon_type, [("INPUT SPEC", "text"), ("AI PROCESS", "api"), ("FINAL RESULT", "workflow")])
        return [{"label": a, "iconType": b} for a, b in seq]
    presets_zh = {
        "chart": [("整理數據", "chart"), ("套用指令", "code"), ("輸出報表", "workflow")],
        "code": [("輸入規格", "text"), ("指令執行", "code"), ("驗證交付", "workflow")],
        "image": [("匯入圖像", "image"), ("視覺拆解", "api"), ("生成成品", "workflow")],
        "api": [("設定目標", "text"), ("智能串聯", "api"), ("自動輸出", "workflow")],
        "text": [("貼上內容", "text"), ("結構改寫", "api"), ("直接應用", "workflow")],
    }
    seq = presets_zh.get(icon_type, [("輸入需求", "text"), ("結構處理", "api"), ("即時輸出", "workflow")])
    return [{"label": to_simplified(a) if lang == "sc" else a, "iconType": b} for a, b in seq]


def build_cover_svg(
    topic_key: str,
    ai_tool: str,
    headline_top: str,
    headline_sub: str,
    badge_text: str,
    icon_type: str = "workflow",
    is_hot: bool = False,
    lang: str = "zh",
    category: str = "",
    issue_date: str = "",
    read_time: str = "3M",
    steps: list = None,
) -> str:
    theme = resolve_ai_theme(ai_tool)
    accent = theme["accent"]
    cat_label = (category or theme["category"] or "AUTOMATION").upper()
    tool_label = theme["label"]
    uid = re.sub(r"[^a-zA-Z0-9_]", "_", f"{topic_key}_{lang}")

    step_list = steps[:3] if (steps and len(steps) >= 3) else _default_steps_for(icon_type, lang)

    # Render Right 30% compact 01 -> 02 -> 03 vertical schematic (x=444..616, w=172, y=24..336, h=312)
    node_ys = [64, 154, 244]
    nodes_svg = []
    for idx, st in enumerate(step_list):
        ny = node_ys[idx]
        is_final = idx == len(step_list) - 1
        border_col = accent if is_final else "#27272A"
        icon_col = accent if is_final else "#D4D4D8"
        ic_key = (st.get("iconType") or "workflow").lower()
        ic_inner = STEP_ICON_PATHS.get(ic_key, STEP_ICON_PATHS["workflow"]).format(accent=accent)
        lbl = html.escape(str(st.get("label") or f"STEP 0{idx+1}"))
        nodes_svg.append(
            f"""
    <g transform="translate(454, {ny})">
      <rect width="152" height="62" rx="1" fill="#0D0D0F" stroke="{border_col}" stroke-width="1"/>
      <text x="12" y="21" font-family="'JetBrains Mono', ui-monospace, monospace" font-size="11" font-weight="700" fill="{accent}" letter-spacing="0.06em">0{idx + 1}</text>
      <svg x="124" y="8" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="{icon_col}" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter">{ic_inner}</svg>
      <text x="12" y="48" font-family="'Noto Sans TC', 'Space Grotesk', sans-serif" font-size="14.5" font-weight="700" fill="#F5F5F7">{lbl}</text>
    </g>"""
        )
        if not is_final:
            ay1 = ny + 64
            ay2 = ny + 84
            nodes_svg.append(
                f"""
    <line x1="530" y1="{ay1}" x2="530" y2="{ay2}" stroke="#52525B" stroke-width="1.2" stroke-dasharray="2 2"/>
    <path d="M526 {ay2 - 4} L530 {ay2 + 1} L534 {ay2 - 4}" stroke="#52525B" stroke-width="1.2" fill="none"/>"""
            )

    h1_size = "38" if lang != "en" else "31"
    h2_size = "21" if lang != "en" else "18"
    hl_size = "13.5" if lang != "en" else "12.5"
    meta_right = f"{issue_date} / {read_time}" if issue_date else read_time
    badge_w = max(92, min(148, len(tool_label) * 9 + 34))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" fill="none">
  <defs>
    <pattern id="dot_{uid}" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#27272A"/>
    </pattern>
  </defs>

  <!-- Matte Charcoal Canvas + Dot Grid + Crisp 1px Frame -->
  <rect width="640" height="360" fill="#0D0D0F"/>
  <rect width="640" height="360" fill="url(#dot_{uid})"/>
  <rect x="0.5" y="0.5" width="639" height="359" rx="2" stroke="#27272A" stroke-width="1"/>

  <!-- 4-Corner Calibration Crosshairs (+) -->
  <text x="8" y="15" font-family="'JetBrains Mono', monospace" font-size="11" fill="#52525B">+</text>
  <text x="625" y="15" font-family="'JetBrains Mono', monospace" font-size="11" fill="#52525B">+</text>
  <text x="8" y="354" font-family="'JetBrains Mono', monospace" font-size="11" fill="#52525B">+</text>
  <text x="625" y="354" font-family="'JetBrains Mono', monospace" font-size="11" fill="#52525B">+</text>

  <!-- LEFT 70%: Typography-First Core (x=28..428) -->
  <g transform="translate(28, 28)">
    <rect width="{badge_w}" height="24" fill="#141417" stroke="{accent}" stroke-width="1"/>
    <rect x="9" y="9" width="6" height="6" fill="{accent}"/>
    <text x="22" y="16" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="700" fill="#F5F5F7" letter-spacing="0.04em">{html.escape(tool_label)}</text>
    <text x="{badge_w + 10}" y="16" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700" fill="{accent}" letter-spacing="0.06em">[{html.escape(cat_label)}]</text>
    <text x="398" y="16" text-anchor="end" font-family="'JetBrains Mono', monospace" font-size="10.5" font-weight="600" fill="#71717A">{html.escape(meta_right)}</text>
  </g>

  <!-- Large Primary Headline & High-Contrast Subtitle -->
  <text x="28" y="142" font-family="'Space Grotesk', 'Noto Sans TC', 'PingFang HK', -apple-system, sans-serif" font-size="{h1_size}" font-weight="800" fill="#F5F5F7" letter-spacing="-0.03em">{html.escape(headline_top)}</text>
  <text x="28" y="182" font-family="'Space Grotesk', 'Noto Sans TC', 'PingFang HK', -apple-system, sans-serif" font-size="{h2_size}" font-weight="700" fill="#FF4F00" letter-spacing="-0.015em">{html.escape(headline_sub)}</text>

  <!-- Feature Highlight Box -->
  <g transform="translate(28, 232)">
    <rect width="398" height="40" fill="#141417" stroke="#27272A" stroke-width="1"/>
    <rect width="3" height="40" fill="{accent}"/>
    <rect x="14" y="17" width="6" height="6" fill="{accent}"/>
    <text x="28" y="25" font-family="'Noto Sans TC', 'Space Grotesk', sans-serif" font-size="{hl_size}" font-weight="600" fill="#D4D4D8">{html.escape(badge_text)}</text>
  </g>

  <!-- Fixed Brand Identifier -->
  <text x="28" y="330" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="600" fill="#71717A" letter-spacing="0.04em">Learn AI Asia · learnaiasia.com</text>

  <!-- RIGHT 30%: Compact Technical Module Box -->
  <rect x="444" y="28" width="172" height="304" fill="#141417" stroke="#27272A" stroke-width="1"/>
  <text x="454" y="48" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="700" fill="#8E8E93" letter-spacing="0.08em">FLOW // 01–03</text>
  <rect x="601" y="41" width="5" height="5" fill="{accent}"/>
  <line x1="454" y1="55" x2="606" y2="55" stroke="#27272A" stroke-width="1"/>
  {''.join(nodes_svg)}
</svg>
"""


# (topic_key, ai_tool, zh_h1, zh_h2, zh_badge, en_h1, en_h2, en_badge, icon_type, is_hot)
COVER_SPECS = [
    ("chatgpt-excel-master-formula-accounting", "chatgpt",
     "Excel 零失誤公式", "5 秒自動對帳清表", "會計 & 財務每日省 2 小時",
     "Zero-Error Excel", "5-Sec Auto Reconciliation", "Save 2 Hours Daily in Finance", "chart", True),
    ("antigravity-spec-plan-multi-agent-workflow", "antigravity",
     "Antigravity 先計劃", "指揮多代理自動開發", "IT & 工程師效率翻倍心法",
     "Antigravity Plan-First", "Orchestrate AI Agent Teams", "2x Engineering Delivery Speed", "api", True),
    ("claude-analyze-wait-coding-writing-guardrails", "claude",
     "Claude 4 大神級習慣", "防亂改指令＋去 AI 味", "工程師與文案高手都在用",
     "4 Pro Claude Habits", "Stop-Words & Human Tone", "Zero Runaway Code or AI Fluff", "code", True),
    ("gemini-workspace-gmail-docs-sheets-pipeline", "gemini",
     "Gemini 一條龍辦公", "串聯 Gmail·Docs·Sheets", "告別切換 20 個分頁",
     "Gemini Workspace Flow", "Gmail · Docs · Sheets Sync", "End 20-Tab Switching Forever", "api", True),
    ("chatgpt-triro-5c-universal-prompt-formula", "chatgpt",
     "萬用指令黃金公式", "TRIRO 5 步告別廢話", "第一次提問就出專業成品",
     "Master TRIRO Prompt", "5-Block Universal Blueprint", "Pro Results on Your First Try", "text", True),
    ("claude-long-contract-financial-pdf-review", "claude",
     "10 分鐘審 50 頁合約", "抓出隱藏違約與財務風險", "附原文條款對照表模板",
     "10-Min Contract Audit", "Catch Hidden Clause Risks", "Clause-Cited Risk Matrix", "text", True),
    ("chatgpt-polite-ar-collection-client-emails", "chatgpt",
     "高情商催款與催件", "三段階梯電郵不傷客情", "會計行政即抄即用範本",
     "High-EQ Client Emails", "3-Stage Polite Follow-Ups", "Chase Invoices Professionally", "text", False),
    ("gemini-meeting-transcript-minutes-action-items", "gemini",
     "30 秒出專業會議紀錄", "逐字稿變決議＋死線表", "中英夾雜會議一樣精準",
     "30-Sec Meeting Notes", "Transcripts to Action Lists", "Owners & Deadlines Extracted", "text", False),
    ("antigravity-browser-ui-verification-bug-fix", "antigravity",
     "瀏覽器自動驗收 Bug", "發現跑版即刻自我修復", "前端與設計師必學閉環",
     "Auto Browser QA Loop", "Spot & Self-Heal UI Bugs", "Desktop + Mobile Verified", "code", False),
    ("chatgpt-multi-platform-marketing-copy-xhs-ig-fb", "chatgpt",
     "一稿四吃爆款文案", "IG·FB·LinkedIn·小紅書", "FAB 賣點＋在地語氣切換",
     "1 Brief -> 4 Viral Posts", "IG · FB · LinkedIn · XHS", "FAB Hooks & Native Tones", "text", True),
    ("claude-artifacts-interactive-prototypes-designers", "claude",
     "5 分鐘做可點擊原型", "零程式基礎也能出 UI", "提案比靜態簡報更有說服力",
     "5-Min Clickable UI", "Interactive Prototypes Fast", "Zero Code Needed for Pitches", "image", True),
    ("gemini-receipt-invoice-ocr-expense-table", "gemini",
     "收據拍照自動變表格", "5 秒入帳零手動打字", "支援多幣種匯率自動彙總",
     "Snap Receipts to CSV", "5-Sec Auto Expense Ledger", "Multi-Currency Totals Ready", "chart", True),
    ("antigravity-legacy-code-refactor-test-suite", "antigravity",
     "舊系統安全重構攻略", "先補單元測試再動主程式", "杜絕改 A 壞 B 線上事故",
     "Safe Legacy Refactor", "Auto Test Harness First", "Zero Production Regressions", "code", False),
    ("claude-project-instructions-brand-voice-memory", "claude",
     "打造 AI 永久大腦", "自動記住品牌語氣與規範", "告別每次重貼背景資料",
     "Permanent AI Memory", "Lock In Brand Tone & SOPs", "Never Re-Explain Context", "api", False),
    ("chatgpt-data-analysis-charts-csv-insights", "chatgpt",
     "CSV 數據秒變簡報圖", "一鍵找出銷售異常與趨勢", "不會寫程式也能做數據分析",
     "Instant CSV Insights", "Auto Charts & Anomaly Flags", "Boardroom Visuals in Seconds", "chart", True),
    ("gemini-deep-research-competitor-report", "gemini",
     "10 分鐘出競品調研報告", "自動交叉查證附參考來源", "主管開會必備 SWOT 表格",
     "10-Min Competitor Intel", "Cited Deep Research Brief", "Executive SWOT Tables Ready", "chart", True),
    ("chatgpt-powerpoint-slide-deck-10min-structure", "chatgpt",
     "10 分鐘出簡報大綱", "頁頁分鏡＋逐字演講稿", "大學匯報與商業提案通用",
     "10-Min Slide Storyboard", "Slide-by-Slide + Speaker Notes", "Clean Executive Deck Formula", "image", True),
    ("claude-english-ielts-workplace-writing-coach", "claude",
     "英文寫作秒變 Native", "紅筆批改＋地道替換對照", "電郵、IELTS 與履歷必備",
     "Write Like a Native", "Red-Pen Matrix & Idioms", "Upgrade Emails, IELTS & CVs", "text", True),
    ("chatgpt-voice-commute-brainstorming-outline", "chatgpt",
     "通勤 5 分鐘口述企劃", "語音靈感秒變結構化大綱", "搭車就能完成提案初稿",
     "5-Min Voice Proposal", "Commute Ideas to Outlines", "Hands-Free Brainstorming Flow", "text", False),
    ("gemini-notebooklm-study-policy-audio-briefing", "gemini",
     "200 頁手冊變秒答庫", "長文件精準引用頁碼防幻覺", "新人訓練與期末溫習神器",
     "200-Page Policy Bot", "Page-Cited Q&A Zero Fluff", "Study & Onboarding Turbo", "text", True),
    ("antigravity-skills-rules-team-standardization", "antigravity",
     "團隊規範變自動 Skill", "一次寫好全隊 AI 自動遵守", "部署與程式碼品質標準化",
     "Team Playbooks as Skills", "Share AI Standards Instantly", "Consistent Team Engineering", "api", False),
    ("claude-sql-analytics-plain-english-queries", "claude",
     "不會 SQL 也能撈數據", "白話文轉安全報表查詢", "附索引優化與防呆註解",
     "Plain English to SQL", "Safe Analytical Queries", "Zero-Risk Schema Prompting", "chart", False),
    ("chatgpt-student-exam-active-recall-flashcards", "chatgpt",
     "考前 10 倍記憶複習法", "筆記自動變測驗與錯題本", "大學生與考證照必學指令",
     "10x Exam Active Recall", "Notes to Quizzes & Weak Spots", "Student & Exam Prep System", "text", True),
    ("muse-ai-contemplating-mode-autopilot-workflows", "muse",
     "深度思考自動排程", "Meta Muse 跨 App 一條龍", "串聯行程、訊息與研究任務",
     "Muse Contemplating Mode", "Multi-Step Autopilot Flows", "Calendar · Messages · Research", "api", True),
    ("muse-ai-visual-chain-of-thought-chart-analysis", "muse",
     "視覺思維鏈精準讀圖", "複雜圖表·截圖·手寫秒拆解", "原生多模態逐步推理零漏看",
     "Visual Chain-of-Thought", "Decode Charts & Screenshots", "Native Multimodal Reasoning", "image", True),
    ("muse-ai-secure-vm-spaces-custom-app-builder", "muse",
     "安全沙盒自動造工具", "Muse Secure VM ＋ Spaces", "隔離環境執行兼團隊協作",
     "Secure VM & Spaces", "Auto-Build Custom Tools Safely", "Isolated Sandbox + Team Collab", "code", False),
]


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
            elif len(" ".join(line2 + [w])) <= 30:
                line2.append(w)
        return (" ".join(line1) or s[:22]), (" ".join(line2) or "Practical AI Workflow")
    parts = [p.strip("｜：: ") for p in s.split("｜") if p.strip("｜：: ")]
    if len(parts) >= 2:
        return parts[0][:11], parts[1][:18]
    if len(s) <= 11:
        return s, "實戰步驟與即抄指令"
    return s[:10], s[10:26]


def render_dynamic_cover_for_lesson(lesson_row, lang: str = "zh") -> str:
    """Dynamically render a unique, 7:3 Swiss Technical Brutalism SVG cover for ANY lesson or draft."""
    lesson = dict(lesson_row)
    tk = lesson.get("topic_key") or f"lesson-{lesson.get('id', 0)}"
    tool = (lesson.get("ai_tool") or "chatgpt").lower()
    is_hot = bool(lesson.get("is_hot"))
    icon_type = pick_icon_type_for_lesson(tk, lesson.get("title_zh", ""), lesson.get("title_en", ""))
    cat = "LIFE AI" if lesson.get("content_track") == "life" else ""
    issue_date = lesson.get("published_date") or lesson.get("collected_date_hkt") or ""
    read_min = lesson.get("read_minutes") or 3
    read_time = f"{read_min} MIN" if lang == "en" else f"{read_min}M"

    raw_steps_field = lesson.get("steps_en" if lang == "en" else "steps_zh")
    steps_raw = []
    if isinstance(raw_steps_field, list):
        steps_raw = raw_steps_field
    elif isinstance(raw_steps_field, str) and raw_steps_field.strip().startswith("["):
        try:
            steps_raw = json.loads(raw_steps_field)
        except Exception:
            steps_raw = []

    steps = _distill_svg_steps(steps_raw, lang, icon_type) if steps_raw else None

    if lang == "en":
        h1, h2 = _split_cover_lines(lesson.get("title_en") or "Practical AI Workflow", "en")
        badge = (lesson.get("summary_en") or "Actionable Prompt & Guide")[:42]
        return build_cover_svg(tk, tool, h1, h2, badge, icon_type, is_hot, "en", category=cat, issue_date=issue_date, read_time=read_time, steps=steps)

    raw_title = lesson.get("title_zh") or "實戰 AI 技巧教學"
    raw_summary = lesson.get("summary_zh") or "即抄實戰指令與步驟"
    h1, h2 = _split_cover_lines(raw_title, "zh")
    badge = raw_summary.replace("\n", " ")[:22]
    if lang == "sc":
        h1 = to_simplified(h1)
        h2 = to_simplified(h2)
        badge = to_simplified(badge)
    return build_cover_svg(tk, tool, h1, h2, badge, icon_type, is_hot, lang, category=cat, issue_date=issue_date, read_time=read_time, steps=steps)


def generate_all_covers():
    os.makedirs(ZH_DIR, exist_ok=True)
    os.makedirs(SC_DIR, exist_ok=True)
    os.makedirs(EN_DIR, exist_ok=True)
    count = 0
    for spec in COVER_SPECS:
        tk, tool, zh1, zh2, zhb, en1, en2, enb, icon_type, is_hot = spec
        zh_svg = build_cover_svg(tk, tool, zh1, zh2, zhb, icon_type, is_hot, "zh")
        sc_svg = build_cover_svg(tk, tool, to_simplified(zh1), to_simplified(zh2), to_simplified(zhb), icon_type, is_hot, "sc")
        en_svg = build_cover_svg(tk, tool, en1, en2, enb, icon_type, is_hot, "en")
        with open(os.path.join(ZH_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
        with open(os.path.join(SC_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(sc_svg)
        with open(os.path.join(EN_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(en_svg)
        with open(os.path.join(COVERS_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
        count += 3

    # Also regenerate covers for ALL lessons currently in SQLite (including 'life' and daily-added lessons!)
    try:
        from db import get_conn
        conn = get_conn()
        for row in conn.execute("SELECT * FROM lessons").fetchall():
            tk = row["topic_key"]
            if any(s[0] == tk for s in COVER_SPECS):
                continue
            for lang, out_dir in (("zh", ZH_DIR), ("sc", SC_DIR), ("en", EN_DIR)):
                svg = render_dynamic_cover_for_lesson(row, lang)
                with open(os.path.join(out_dir, f"{tk}.svg"), "w", encoding="utf-8") as f:
                    f.write(svg)
                count += 1
        conn.close()
    except Exception:
        pass
    return count


if __name__ == "__main__":
    n = generate_all_covers()
    print(f"Generated {n} Swiss Technical Brutalism 7:3 cover SVGs in {COVERS_DIR}")
