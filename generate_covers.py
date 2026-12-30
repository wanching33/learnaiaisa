#!/usr/bin/env python3
"""
Reusable Swiss Technical Brutalism 60:40 Blueprint UI Micro-Scene Cover SVG Generator (640x360 / 16:9).
Matches the frontend `ArticleCover` component 1:1:
  - Left 60%: Extreme Subtraction (AI Badge + [CATEGORY] -> Giant Bold Headline -> 1-Line Subtitle -> Brand)
  - Right 40%: Pure Swiss Blueprint UI Micro-Scene Window (10 Topic-Matched Engineering Wireframe Scenes)
  - Matte charcoal #0D0D0F + subtle dot grid + #141417 inner window + 1px #27272A + 4 corner (+) crosshairs
  - Auto AI color coding: Meta Muse (#00D2FF), Claude (#D97757), Gemini (#38BDF8),
    ChatGPT/OpenAI (#10A37F), Antigravity (#8B5CF6), default (#FF4F00)
"""

import html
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

BLUEPRINT_SCENES = {
    "spreadsheet": (
        "DATA GRID",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="14" y="14" width="192" height="24" fill="#18181B" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="24" y="22" width="18" height="8" fill="{accent}"/>'
        '<line x1="50" y1="26" x2="152" y2="26" stroke="#A1A1AA" stroke-width="1.5"/>'
        '<rect x="186" y="22" width="10" height="8" fill="#FF4F00"/>'
        '<line x1="62" y1="38" x2="62" y2="166" stroke="#27272A" stroke-width="1"/>'
        '<line x1="118" y1="38" x2="118" y2="166" stroke="#27272A" stroke-width="1"/>'
        '<line x1="164" y1="38" x2="164" y2="166" stroke="#27272A" stroke-width="1"/>'
        '<line x1="14" y1="68" x2="206" y2="68" stroke="#27272A" stroke-width="1"/>'
        '<line x1="14" y1="98" x2="206" y2="98" stroke="#27272A" stroke-width="1"/>'
        '<line x1="14" y1="128" x2="206" y2="128" stroke="#27272A" stroke-width="1"/>'
        '<rect x="24" y="49" width="26" height="6" fill="#3F3F46"/>'
        '<rect x="72" y="49" width="34" height="6" fill="#52525B"/>'
        '<rect x="128" y="49" width="26" height="6" fill="#52525B"/>'
        '<rect x="24" y="79" width="24" height="6" fill="#3F3F46"/>'
        '<rect x="72" y="79" width="36" height="6" fill="#71717A"/>'
        '<rect x="24" y="109" width="28" height="6" fill="#3F3F46"/>'
        '<rect x="72" y="109" width="30" height="6" fill="#52525B"/>'
        '<rect x="24" y="141" width="26" height="6" fill="#52525B"/>'
        '<rect x="72" y="141" width="38" height="6" fill="#A1A1AA"/>'
        '<rect x="118" y="68" width="46" height="30" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-width="1.6"/>'
        '<rect x="126" y="79" width="30" height="7" fill="{accent}"/>'
        '<rect x="164" y="128" width="42" height="38" fill="#18181B" stroke="#FF4F00" stroke-width="1.4"/>'
        '<path d="M177 147l5 5 11-12" stroke="#FF4F00" stroke-width="2" fill="none"/>',
    ),
    "travel": (
        "ROUTE MAP",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<path d="M54 14v152M110 14v152M166 14v152M14 54h192M14 96h192M14 136h192" stroke="#1E1E24" stroke-width="1"/>'
        '<path d="M28 134 L74 134 L110 96 L184 96" stroke="#52525B" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>'
        '<path d="M40 132 L40 76 L110 76 L110 46 L176 46" stroke="{accent}" stroke-width="2.2" fill="none"/>'
        '<rect x="34" y="126" width="12" height="12" fill="#0D0D0F" stroke="#F5F5F7" stroke-width="1.8"/>'
        '<rect x="35" y="71" width="10" height="10" fill="#0D0D0F" stroke="{accent}" stroke-width="1.6"/>'
        '<rect x="104" y="70" width="12" height="12" fill="{accent}"/>'
        '<rect x="105" y="41" width="10" height="10" fill="#0D0D0F" stroke="{accent}" stroke-width="1.6"/>'
        '<rect x="166" y="36" width="20" height="20" fill="#FF4F00" fill-opacity="0.16" stroke="#FF4F00" stroke-width="1.5"/>'
        '<rect x="173" y="43" width="6" height="6" fill="#FF4F00"/>'
        '<rect x="122" y="114" width="74" height="42" fill="#141417" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="130" y="123" width="24" height="5" fill="{accent}"/>'
        '<rect x="130" y="134" width="54" height="5" fill="#71717A"/>'
        '<rect x="130" y="144" width="40" height="5" fill="#52525B"/>',
    ),
    "finance": (
        "ANALYTICS",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<line x1="26" y1="48" x2="194" y2="48" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>'
        '<line x1="26" y1="84" x2="194" y2="84" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>'
        '<line x1="26" y1="120" x2="194" y2="120" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>'
        '<line x1="26" y1="148" x2="194" y2="148" stroke="#3F3F46" stroke-width="1.4"/>'
        '<rect x="34" y="106" width="22" height="42" fill="#27272A" stroke="#52525B" stroke-width="1"/>'
        '<rect x="66" y="88" width="22" height="60" fill="#27272A" stroke="#52525B" stroke-width="1"/>'
        '<rect x="98" y="96" width="22" height="52" fill="#27272A" stroke="#71717A" stroke-width="1"/>'
        '<rect x="130" y="64" width="22" height="84" fill="{accent}" fill-opacity="0.28" stroke="{accent}" stroke-width="1.4"/>'
        '<rect x="162" y="42" width="22" height="106" fill="{accent}"/>'
        '<polyline points="45,94 77,74 109,80 141,50 173,28" stroke="#FF4F00" stroke-width="2" fill="none"/>'
        '<rect x="42" y="91" width="6" height="6" fill="#0D0D0F" stroke="#FF4F00" stroke-width="1.5"/>'
        '<rect x="138" y="47" width="6" height="6" fill="#0D0D0F" stroke="#FF4F00" stroke-width="1.5"/>'
        '<rect x="170" y="25" width="7" height="7" fill="#FF4F00"/>',
    ),
    "contract": (
        "DOC AUDIT",
        '<rect x="34" y="14" width="136" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="48" y="28" width="54" height="8" fill="#F5F5F7"/>'
        '<rect x="48" y="44" width="104" height="5" fill="#3F3F46"/>'
        '<rect x="48" y="55" width="92" height="5" fill="#3F3F46"/>'
        '<rect x="44" y="70" width="116" height="32" fill="#FF4F00" fill-opacity="0.14" stroke="#FF4F00" stroke-width="1.4"/>'
        '<rect x="52" y="79" width="78" height="5" fill="#F5F5F7"/>'
        '<rect x="52" y="90" width="60" height="5" fill="#FF4F00"/>'
        '<line x1="20" y1="86" x2="200" y2="86" stroke="{accent}" stroke-width="1.2" stroke-dasharray="3 2"/>'
        '<rect x="48" y="114" width="102" height="5" fill="#52525B"/>'
        '<rect x="48" y="125" width="84" height="5" fill="#3F3F46"/>'
        '<rect x="48" y="136" width="94" height="5" fill="#3F3F46"/>'
        '<rect x="148" y="116" width="54" height="44" fill="#141417" stroke="{accent}" stroke-width="1.5"/>'
        '<path d="M164 138l6 6 14-14" stroke="{accent}" stroke-width="2" fill="none"/>',
    ),
    "code": (
        "TERMINAL IDE",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="14" y="14" width="192" height="22" fill="#18181B" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="23" y="22" width="6" height="6" fill="#FF4F00"/>'
        '<rect x="34" y="22" width="6" height="6" fill="#52525B"/>'
        '<rect x="45" y="22" width="6" height="6" fill="#3F3F46"/>'
        '<rect x="150" y="22" width="46" height="6" fill="#27272A"/>'
        '<line x1="40" y1="36" x2="40" y2="166" stroke="#27272A" stroke-width="1"/>'
        '<rect x="24" y="48" width="8" height="4" fill="#52525B"/>'
        '<rect x="50" y="47" width="42" height="6" fill="{accent}"/>'
        '<rect x="98" y="47" width="64" height="6" fill="#71717A"/>'
        '<rect x="24" y="65" width="8" height="4" fill="#52525B"/>'
        '<rect x="60" y="64" width="86" height="6" fill="#E4E4E7"/>'
        '<rect x="24" y="82" width="8" height="4" fill="#52525B"/>'
        '<rect x="60" y="81" width="54" height="6" fill="#A1A1AA"/>'
        '<rect x="120" y="81" width="48" height="6" fill="{accent}"/>'
        '<rect x="24" y="99" width="8" height="4" fill="#52525B"/>'
        '<rect x="50" y="98" width="76" height="6" fill="#52525B"/>'
        '<rect x="24" y="120" width="172" height="34" fill="#141417" stroke="{accent}" stroke-width="1.3"/>'
        '<path d="M34 132l6 5-6 5" stroke="#FF4F00" stroke-width="1.8" fill="none"/>'
        '<rect x="48" y="134" width="74" height="6" fill="#F5F5F7"/>'
        '<rect x="164" y="132" width="22" height="10" fill="{accent}"/>',
    ),
    "vision": (
        "VISION SCAN",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="28" y="28" width="114" height="124" fill="#141417" stroke="#27272A" stroke-width="1"/>'
        '<path d="M28 124 L62 84 L92 110 L114 90 L142 124 Z" fill="#27272A" stroke="#52525B" stroke-width="1.2"/>'
        '<rect x="44" y="44" width="18" height="18" fill="{accent}" fill-opacity="0.25" stroke="{accent}" stroke-width="1.4"/>'
        '<path d="M68 62 H82 M68 62 V76 M132 62 H118 M132 62 V76 M68 134 H82 M68 134 V120 M132 134 H118 M132 134 V120" stroke="#FF4F00" stroke-width="2" fill="none"/>'
        '<line x1="94" y1="98" x2="106" y2="98" stroke="{accent}" stroke-width="1.5"/>'
        '<line x1="100" y1="92" x2="100" y2="104" stroke="{accent}" stroke-width="1.5"/>'
        '<line x1="132" y1="74" x2="156" y2="52" stroke="{accent}" stroke-width="1.2" stroke-dasharray="2 2"/>'
        '<line x1="132" y1="112" x2="156" y2="122" stroke="#FF4F00" stroke-width="1.2" stroke-dasharray="2 2"/>'
        '<rect x="156" y="36" width="38" height="32" fill="#141417" stroke="{accent}" stroke-width="1.3"/>'
        '<rect x="163" y="46" width="24" height="5" fill="{accent}"/>'
        '<rect x="163" y="55" width="16" height="4" fill="#71717A"/>'
        '<rect x="156" y="106" width="38" height="32" fill="#141417" stroke="#FF4F00" stroke-width="1.3"/>'
        '<rect x="163" y="116" width="24" height="5" fill="#FF4F00"/>'
        '<rect x="163" y="125" width="18" height="4" fill="#71717A"/>',
    ),
    "slides": (
        "SLIDE DECK",
        '<rect x="14" y="14" width="192" height="104" fill="#0D0D0F" stroke="{accent}" stroke-width="1.5"/>'
        '<rect x="26" y="28" width="64" height="10" fill="#F5F5F7"/>'
        '<rect x="26" y="45" width="84" height="6" fill="{accent}"/>'
        '<rect x="26" y="62" width="72" height="5" fill="#52525B"/>'
        '<rect x="26" y="74" width="60" height="5" fill="#3F3F46"/>'
        '<rect x="26" y="86" width="68" height="5" fill="#3F3F46"/>'
        '<rect x="122" y="28" width="70" height="76" fill="#141417" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="134" y="68" width="12" height="24" fill="#3F3F46"/>'
        '<rect x="152" y="52" width="12" height="40" fill="{accent}"/>'
        '<rect x="170" y="40" width="12" height="52" fill="#FF4F00"/>'
        '<rect x="14" y="128" width="58" height="38" fill="#141417" stroke="{accent}" stroke-width="1.4"/>'
        '<rect x="22" y="138" width="24" height="5" fill="{accent}"/>'
        '<rect x="22" y="148" width="36" height="4" fill="#52525B"/>'
        '<rect x="81" y="128" width="58" height="38" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="89" y="138" width="28" height="5" fill="#71717A"/>'
        '<rect x="89" y="148" width="38" height="4" fill="#3F3F46"/>'
        '<rect x="148" y="128" width="58" height="38" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="156" y="138" width="26" height="5" fill="#71717A"/>'
        '<rect x="156" y="148" width="34" height="4" fill="#3F3F46"/>',
    ),
    "email": (
        "COPY & MAIL",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="26" y="26" width="168" height="42" fill="#141417" stroke="#27272A" stroke-width="1.2"/>'
        '<path d="M26 26 L110 56 L194 26" stroke="{accent}" stroke-width="1.5" fill="none"/>'
        '<rect x="26" y="80" width="94" height="7" fill="#F5F5F7"/>'
        '<rect x="26" y="96" width="156" height="5" fill="#52525B"/>'
        '<rect x="26" y="108" width="138" height="5" fill="#3F3F46"/>'
        '<rect x="26" y="120" width="112" height="5" fill="#3F3F46"/>'
        '<rect x="26" y="138" width="56" height="16" fill="{accent}" fill-opacity="0.2" stroke="{accent}" stroke-width="1.2"/>'
        '<rect x="144" y="136" width="50" height="20" fill="#FF4F00"/>'
        '<path d="M161 146h16M171 141l6 5-6 5" stroke="#0D0D0F" stroke-width="1.8" fill="none"/>',
    ),
    "agent": (
        "AGENT FLOW",
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>'
        '<path d="M110 66 V36 M110 114 V144 M82 90 H38 M138 90 H182" stroke="#3F3F46" stroke-width="1.4" stroke-dasharray="3 3"/>'
        '<path d="M56 54 H86 V74 M164 54 H134 V74 M56 126 H86 V106 M164 126 H134 V106" stroke="{accent}" stroke-width="1.3" fill="none"/>'
        '<rect x="82" y="66" width="56" height="48" fill="#141417" stroke="{accent}" stroke-width="1.8"/>'
        '<rect x="96" y="78" width="28" height="24" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-width="1.2"/>'
        '<rect x="106" y="86" width="8" height="8" fill="#FF4F00"/>'
        '<rect x="26" y="38" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>'
        '<rect x="36" y="48" width="12" height="12" fill="{accent}"/>'
        '<rect x="162" y="38" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>'
        '<rect x="172" y="48" width="12" height="12" fill="#F5F5F7"/>'
        '<rect x="26" y="110" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>'
        '<rect x="36" y="120" width="12" height="12" fill="#71717A"/>'
        '<rect x="162" y="110" width="32" height="32" fill="#141417" stroke="#FF4F00" stroke-width="1.4"/>'
        '<rect x="172" y="120" width="12" height="12" fill="#FF4F00"/>',
    ),
    "study": (
        "SMART CARDS",
        '<rect x="36" y="22" width="154" height="114" fill="#141417" stroke="#27272A" stroke-width="1.2"/>'
        '<rect x="24" y="34" width="154" height="114" fill="#0D0D0F" stroke="{accent}" stroke-width="1.5"/>'
        '<rect x="38" y="48" width="44" height="8" fill="{accent}"/>'
        '<rect x="38" y="68" width="14" height="14" fill="#141417" stroke="{accent}" stroke-width="1.4"/>'
        '<path d="M41 75l3 3 6-6" stroke="{accent}" stroke-width="1.6" fill="none"/>'
        '<rect x="60" y="72" width="96" height="6" fill="#E4E4E7"/>'
        '<rect x="38" y="92" width="14" height="14" fill="#141417" stroke="{accent}" stroke-width="1.4"/>'
        '<path d="M41 99l3 3 6-6" stroke="{accent}" stroke-width="1.6" fill="none"/>'
        '<rect x="60" y="96" width="82" height="6" fill="#A1A1AA"/>'
        '<rect x="38" y="116" width="14" height="14" fill="#FF4F00"/>'
        '<rect x="60" y="120" width="68" height="6" fill="#FF4F00"/>',
    ),
}


def resolve_ai_theme(ai_tool: str) -> dict:
    key = (ai_tool or "").strip().lower()
    if key in AI_THEMES:
        return AI_THEMES[key]
    for k, v in AI_THEMES.items():
        if k in key:
            return v
    return {"label": ai_tool or "AI Tool", "accent": DEFAULT_ACCENT, "category": "AUTOMATION"}


def pick_scene_type_for_lesson(topic_key: str, title_zh: str = "", title_en: str = "") -> str:
    blob = f"{topic_key} {title_zh} {title_en}".lower()
    if any(k in blob for k in ("travel", "trip", "japan", "route", "itinerary", "行程", "路線", "日本", "旅遊", "自由行")):
        return "travel"
    if any(k in blob for k in ("vision", "visual", "screenshot", "photo", "diagram", "fridge", "recipe", "meal", "讀圖", "視覺", "截圖", "雪櫃", "食譜", "減脂")):
        return "vision"
    if any(k in blob for k in ("excel", "csv", "sheet", "receipt", "invoice", "ledger", "vba", "表格", "收據", "對帳", "報銷")):
        return "spreadsheet"
    if any(k in blob for k in ("finance", "budget", "credit", "savings", "chart", "competitor", "swot", "analytics", "sql", "數據", "理財", "儲錢", "開支", "競品", "月光族")):
        return "finance"
    if any(k in blob for k in ("contract", "policy", "pdf", "clause", "rent", "legal", "audit", "手冊", "合約", "租約", "違約", "條款")):
        return "contract"
    if any(k in blob for k in ("slide", "deck", "powerpoint", "prototype", "artifact", "design", "ui", "簡報", "投影片", "原型", "設計")):
        return "slides"
    if any(k in blob for k in ("code", "bug", "refactor", "sandbox", "vm", "claude.md", "browser", "程式", "沙盒", "重構", "測試", "除錯")):
        return "code"
    if any(k in blob for k in ("email", "mail", "collection", "writing", "ielts", "copy", "xhs", "ig", "fb", "marketing", "voice", "meeting", "電郵", "催款", "寫作", "文案", "語音", "會議")):
        return "email"
    if any(k in blob for k in ("exam", "student", "flashcard", "study", "paper", "溫習", "考前", "記憶", "測驗", "學生")):
        return "study"
    return "agent"


# Backwards-compatible alias
pick_icon_type_for_lesson = pick_scene_type_for_lesson


def _visual_units(text: str) -> float:
    return sum(1.0 if ord(c) > 127 else 0.56 for c in (text or ""))


def _wrap_cover_svg_lines(text: str, max_units: float, max_lines: int = 4) -> list:
    """Wrap CJK + English cleanly without breaking ASCII words or pushing closing punctuation to line start."""
    s = " ".join((text or "").split()).strip()
    if not s:
        return []
    tokens = re.findall(r"[A-Za-z0-9_./+-]+|\s+|.", s)
    no_start = set("，。！？、：；）】」』,.!?;:)]")
    lines, cur, units = [], "", 0.0
    for tok in tokens:
        w = _visual_units(tok)
        if not cur and tok.isspace():
            continue
        if cur and units + w > max_units and tok not in no_start:
            lines.append(cur.strip())
            if len(lines) >= max_lines:
                cur = ""
                break
            cur = "" if tok.isspace() else tok
            units = 0.0 if tok.isspace() else w
        else:
            cur += tok
            units += w
    if cur and len(lines) < max_lines:
        lines.append(cur.strip())
    return lines


def build_cover_svg(
    topic_key: str,
    ai_tool: str,
    headline_top: str,
    headline_sub: str,
    badge_text: str = "",
    icon_type: str = "agent",
    is_hot: bool = False,
    lang: str = "zh",
    category: str = "",
    issue_date: str = "",
    read_time: str = "3M",
) -> str:
    theme = resolve_ai_theme(ai_tool)
    accent = theme["accent"]
    cat_label = (category or theme["category"] or "AUTOMATION").upper()
    tool_label = theme["label"]
    uid = re.sub(r"[^a-zA-Z0-9_]", "_", f"{topic_key}_{lang}")

    scene_key = icon_type if icon_type in BLUEPRINT_SCENES else pick_scene_type_for_lesson(topic_key, headline_top, headline_sub)
    scene_tag, scene_inner = BLUEPRINT_SCENES.get(scene_key, BLUEPRINT_SCENES["agent"])
    scene_svg = scene_inner.format(accent=accent)

    hl_u = _visual_units(headline_top)
    sub_u = _visual_units(headline_sub)
    total_u = hl_u + sub_u * 0.72
    if total_u > 40 or hl_u > 24:
        h1_px, h1_max_u = (20, 17.5)
    elif total_u > 28 or hl_u > 15:
        h1_px, h1_max_u = (24, 14.5)
    elif hl_u > 9:
        h1_px, h1_max_u = (28, 12.2)
    else:
        h1_px, h1_max_u = (34, 10.2)

    if total_u > 40 or sub_u > 30:
        h2_px, h2_max_u = (13.5, 26.0)
    elif total_u > 26 or sub_u > 18:
        h2_px, h2_max_u = (15.5, 22.5)
    else:
        h2_px, h2_max_u = (18.0, 19.5)

    h1_lines = _wrap_cover_svg_lines(headline_top, h1_max_u, max_lines=3)
    h2_lines = _wrap_cover_svg_lines(headline_sub, h2_max_u, max_lines=3) if headline_sub else []

    h1_lh = int(h1_px * 1.24)
    h2_lh = int(h2_px * 1.32)
    block_h = len(h1_lines) * h1_lh + (10 + len(h2_lines) * h2_lh if h2_lines else 0)
    # Vertically center text block cleanly between top badge (y=60) and bottom divider (y=300)
    start_y = max(88, int(68 + (232 - block_h) / 2 + h1_px * 0.85))

    text_nodes = []
    cy = start_y
    for ln in h1_lines:
        text_nodes.append(
            f'  <text x="24" y="{cy}" font-family="\'Space Grotesk\', \'Noto Sans TC\', \'PingFang HK\', -apple-system, sans-serif" '
            f'font-size="{h1_px}" font-weight="800" fill="#F5F5F7" letter-spacing="-0.025em">{html.escape(ln)}</text>'
        )
        cy += h1_lh
    if h2_lines:
        cy += 6
        for ln in h2_lines:
            text_nodes.append(
                f'  <text x="24" y="{cy}" font-family="\'Space Grotesk\', \'Noto Sans TC\', \'PingFang HK\', -apple-system, sans-serif" '
                f'font-size="{h2_px}" font-weight="700" fill="#FF4F00" letter-spacing="-0.01em">{html.escape(ln)}</text>'
            )
            cy += h2_lh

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

  <!-- LEFT 65%: Extreme Subtraction Swiss Editorial Poster (x=24..402) -->
  <g transform="translate(24, 24)">
    <rect width="{badge_w}" height="24" fill="#141417" stroke="{accent}" stroke-width="1"/>
    <rect x="9" y="9" width="6" height="6" fill="{accent}"/>
    <text x="22" y="16" font-family="'JetBrains Mono', monospace" font-size="11.5" font-weight="700" fill="#F5F5F7" letter-spacing="0.04em">{html.escape(tool_label)}</text>
    <text x="{badge_w + 10}" y="16" font-family="'JetBrains Mono', monospace" font-size="11" font-weight="700" fill="{accent}" letter-spacing="0.06em">[{html.escape(cat_label)}]</text>
  </g>

  <!-- Full Wrapped Headline + Subtitle (Zero Mid-Word Truncation) -->
{chr(10).join(text_nodes)}

  <!-- Fixed Brand Identifier & Metadata -->
  <line x1="24" y1="310" x2="398" y2="310" stroke="#1E1E24" stroke-width="1"/>
  <text x="24" y="330" font-family="'JetBrains Mono', monospace" font-size="10.5" font-weight="600" fill="#71717A" letter-spacing="0.04em">Learn AI Asia · learnaiasia.com</text>
  <text x="398" y="330" text-anchor="end" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="600" fill="#52525B">{html.escape(meta_right)}</text>

  <!-- RIGHT 35%: Pure Swiss Blueprint UI Micro-Scene Window (x=414..616, w=202, y=24..336) -->
  <rect x="414" y="24" width="202" height="312" fill="#141417" stroke="#27272A" stroke-width="1"/>
  <svg x="422" y="40" width="186" height="242" viewBox="0 0 220 180" fill="none" stroke-linecap="square" stroke-linejoin="miter">
    {scene_svg}
  </svg>
  <line x1="424" y1="300" x2="606" y2="300" stroke="#27272A" stroke-width="1"/>
  <text x="426" y="320" font-family="'JetBrains Mono', monospace" font-size="9.5" font-weight="700" fill="#8E8E93" letter-spacing="0.06em">SCENE // {html.escape(scene_tag)}</text>
  <rect x="600" y="313" width="6" height="6" fill="{accent}"/>
</svg>
"""


COVER_SPECS = [
    ("chatgpt-excel-master-formula-accounting", "chatgpt",
     "Excel 零失誤公式", "5 秒自動對帳清表", "",
     "Zero-Error Excel", "5-Sec Auto Reconciliation", "", "spreadsheet", True),
    ("antigravity-spec-plan-multi-agent-workflow", "antigravity",
     "Antigravity 先計劃", "指揮多代理自動開發", "",
     "Antigravity Plan-First", "Orchestrate AI Agent Teams", "", "agent", True),
    ("claude-analyze-wait-coding-writing-guardrails", "claude",
     "Claude 4 大神級習慣", "防亂改指令＋去 AI 味", "",
     "4 Pro Claude Habits", "Stop-Words & Human Tone", "", "code", True),
    ("gemini-workspace-gmail-docs-sheets-pipeline", "gemini",
     "Gemini 一條龍辦公", "串聯 Gmail·Docs·Sheets", "",
     "Gemini Workspace Flow", "Gmail · Docs · Sheets Sync", "", "agent", True),
    ("chatgpt-triro-5c-universal-prompt-formula", "chatgpt",
     "萬用指令黃金公式", "TRIRO 5 步告別廢話", "",
     "Master TRIRO Prompt", "5-Block Universal Blueprint", "", "study", True),
    ("claude-long-contract-financial-pdf-review", "claude",
     "10 分鐘審 50 頁合約", "抓出隱藏違約與財務風險", "",
     "10-Min Contract Audit", "Catch Hidden Clause Risks", "", "contract", True),
    ("chatgpt-polite-ar-collection-client-emails", "chatgpt",
     "高情商催款與催件", "三段階梯電郵不傷客情", "",
     "High-EQ Client Emails", "3-Stage Polite Follow-Ups", "", "email", False),
    ("gemini-meeting-transcript-minutes-action-items", "gemini",
     "30 秒出專業會議紀錄", "逐字稿變決議＋死線表", "",
     "30-Sec Meeting Notes", "Transcripts to Action Lists", "", "email", False),
    ("antigravity-browser-ui-verification-bug-fix", "antigravity",
     "瀏覽器自動驗收 Bug", "發現跑版即刻自我修復", "",
     "Auto Browser QA Loop", "Spot & Self-Heal UI Bugs", "", "code", False),
    ("chatgpt-multi-platform-marketing-copy-xhs-ig-fb", "chatgpt",
     "一稿四吃爆款文案", "IG·FB·LinkedIn·小紅書", "",
     "1 Brief -> 4 Viral Posts", "IG · FB · LinkedIn · XHS", "", "email", True),
    ("claude-artifacts-interactive-prototypes-designers", "claude",
     "5 分鐘做可點擊原型", "零程式基礎也能出 UI", "",
     "5-Min Clickable UI", "Interactive Prototypes Fast", "", "slides", True),
    ("gemini-receipt-invoice-ocr-expense-table", "gemini",
     "收據拍照自動變表格", "5 秒入帳零手動打字", "",
     "Snap Receipts to CSV", "5-Sec Auto Expense Ledger", "", "spreadsheet", True),
    ("antigravity-legacy-code-refactor-test-suite", "antigravity",
     "舊系統安全重構攻略", "先補單元測試再動主程式", "",
     "Safe Legacy Refactor", "Auto Test Harness First", "", "code", False),
    ("claude-project-instructions-brand-voice-memory", "claude",
     "打造 AI 永久大腦", "自動記住品牌語氣與規範", "",
     "Permanent AI Memory", "Lock In Brand Tone & SOPs", "", "agent", False),
    ("chatgpt-data-analysis-charts-csv-insights", "chatgpt",
     "CSV 數據秒變簡報圖", "一鍵找出銷售異常與趨勢", "",
     "Instant CSV Insights", "Auto Charts & Anomaly Flags", "", "finance", True),
    ("gemini-deep-research-competitor-report", "gemini",
     "10 分鐘出競品調研報告", "自動交叉查證附參考來源", "",
     "10-Min Competitor Intel", "Cited Deep Research Brief", "", "finance", True),
    ("chatgpt-powerpoint-slide-deck-10min-structure", "chatgpt",
     "10 分鐘出簡報大綱", "頁頁分鏡＋逐字演講稿", "",
     "10-Min Slide Storyboard", "Slide-by-Slide Storyboard", "", "slides", True),
    ("claude-english-ielts-workplace-writing-coach", "claude",
     "英文寫作秒變 Native", "紅筆批改＋地道替換對照", "",
     "Write Like a Native", "Red-Pen Matrix & Idioms", "", "email", True),
    ("chatgpt-voice-commute-brainstorming-outline", "chatgpt",
     "通勤 5 分鐘口述企劃", "語音靈感秒變結構化大綱", "",
     "5-Min Voice Proposal", "Commute Ideas to Outlines", "", "email", False),
    ("gemini-notebooklm-study-policy-audio-briefing", "gemini",
     "200 頁手冊變秒答庫", "長文件精準引用頁碼防幻覺", "",
     "200-Page Policy Bot", "Page-Cited Q&A Zero Fluff", "", "contract", True),
    ("antigravity-skills-rules-team-standardization", "antigravity",
     "團隊規範變自動 Skill", "一次寫好全隊 AI 自動遵守", "",
     "Team Playbooks as Skills", "Share AI Standards Instantly", "", "agent", False),
    ("claude-sql-analytics-plain-english-queries", "claude",
     "不會 SQL 也能撈數據", "白話文轉安全報表查詢", "",
     "Plain English to SQL", "Safe Analytical Queries", "", "finance", False),
    ("chatgpt-student-exam-active-recall-flashcards", "chatgpt",
     "考前 10 倍記憶複習法", "筆記自動變測驗與錯題本", "",
     "10x Exam Active Recall", "Notes to Quizzes & Flashcards", "", "study", True),
    ("muse-ai-contemplating-mode-autopilot-workflows", "muse",
     "深度思考自動排程", "Meta Muse 跨 App 一條龍", "",
     "Muse Contemplating Mode", "Multi-Step Autopilot Flows", "", "agent", True),
    ("muse-ai-visual-chain-of-thought-chart-analysis", "muse",
     "視覺思維鏈精準讀圖", "複雜圖表·截圖·手寫秒拆解", "",
     "Visual Chain-of-Thought", "Decode Charts & Screenshots", "", "vision", True),
    ("muse-ai-secure-vm-spaces-custom-app-builder", "muse",
     "安全沙盒自動造工具", "Muse Secure VM ＋ Spaces", "",
     "Secure VM & Spaces", "Auto-Build Custom Tools", "", "code", False),
]


def _split_cover_lines(text: str, lang: str) -> tuple[str, str]:
    s = " ".join((text or "").split()).strip()
    if not s:
        return ("Practical AI Workflow", "") if lang == "en" else ("AI 實戰工作流", "")
    m = re.match(r"^(.+?)([！!？?：:｜|]|—{1,2}|\s+-\s+)(.+)$", s)
    if m:
        keep_mark = m.group(2) if m.group(2) in ("？", "?") else ""
        head = (m.group(1).strip() + keep_mark).strip()
        sub = m.group(3).strip()
        if head and sub:
            return head, sub
    return s, ""


def render_dynamic_cover_for_lesson(lesson_row, lang: str = "zh") -> str:
    """Dynamically render a unique 60:40 Swiss Blueprint UI Micro-Scene SVG cover for ANY lesson or draft."""
    lesson = dict(lesson_row)
    tk = lesson.get("topic_key") or f"lesson-{lesson.get('id', 0)}"
    tool = (lesson.get("ai_tool") or "chatgpt").lower()
    is_hot = bool(lesson.get("is_hot"))
    scene_type = pick_scene_type_for_lesson(tk, lesson.get("title_zh", ""), lesson.get("title_en", ""))
    cat = "LIFE AI" if lesson.get("content_track") == "life" else ""
    issue_date = lesson.get("published_date") or lesson.get("collected_date_hkt") or ""
    read_min = lesson.get("read_minutes") or 3
    read_time = f"{read_min} MIN" if lang == "en" else f"{read_min}M"

    if lang == "en":
        h1, h2 = _split_cover_lines(lesson.get("title_en") or "Practical AI Workflow", "en")
        return build_cover_svg(tk, tool, h1, h2, "", scene_type, is_hot, "en", category=cat, issue_date=issue_date, read_time=read_time)

    raw_title = lesson.get("title_zh") or "實戰 AI 技巧教學"
    h1, h2 = _split_cover_lines(raw_title, "zh")
    if lang == "sc":
        h1 = to_simplified(h1)
        h2 = to_simplified(h2)
    return build_cover_svg(tk, tool, h1, h2, "", scene_type, is_hot, lang, category=cat, issue_date=issue_date, read_time=read_time)


def generate_all_covers():
    os.makedirs(ZH_DIR, exist_ok=True)
    os.makedirs(SC_DIR, exist_ok=True)
    os.makedirs(EN_DIR, exist_ok=True)
    count = 0
    for spec in COVER_SPECS:
        tk, tool, zh1, zh2, zhb, en1, en2, enb, scene_type, is_hot = spec
        zh_svg = build_cover_svg(tk, tool, zh1, zh2, zhb, scene_type, is_hot, "zh")
        sc_svg = build_cover_svg(tk, tool, to_simplified(zh1), to_simplified(zh2), "", scene_type, is_hot, "sc")
        en_svg = build_cover_svg(tk, tool, en1, en2, enb, scene_type, is_hot, "en")
        with open(os.path.join(ZH_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
        with open(os.path.join(SC_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(sc_svg)
        with open(os.path.join(EN_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(en_svg)
        with open(os.path.join(COVERS_DIR, f"{tk}.svg"), "w", encoding="utf-8") as f:
            f.write(zh_svg)
        count += 3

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
    print(f"Generated {n} Swiss 60:40 Blueprint UI Micro-Scene SVGs in {COVERS_DIR}")
