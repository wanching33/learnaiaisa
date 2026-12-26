#!/usr/bin/env python3
"""
Generate bespoke Japanese note.com-inspired 16:9 editorial cover artwork (SVG)
for every AI tutorial so every card looks crisp, inviting, and magazine-grade.
"""

import html
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVERS_DIR = os.path.join(BASE_DIR, "static", "covers")

PALETTES = {
    "chatgpt": {
        "bg1": "#ECFDF5",
        "bg2": "#D1FAE5",
        "accent": "#059669",
        "accent2": "#0D9488",
        "ink": "#064E3B",
        "pill": "ChatGPT",
    },
    "gemini": {
        "bg1": "#EFF6FF",
        "bg2": "#DBEAFE",
        "accent": "#2563EB",
        "accent2": "#0284C7",
        "ink": "#1E3A8A",
        "pill": "Gemini",
    },
    "antigravity": {
        "bg1": "#EEF2FF",
        "bg2": "#E0E7FF",
        "accent": "#4F46E5",
        "accent2": "#7C3AED",
        "ink": "#312E81",
        "pill": "Antigravity",
    },
    "claude": {
        "bg1": "#FFF7ED",
        "bg2": "#FFEDD5",
        "accent": "#D97706",
        "accent2": "#EA580C",
        "ink": "#7C2D12",
        "pill": "Claude",
    },
}

ICONS = {
    "spreadsheet": """
      <rect x="410" y="64" width="186" height="196" rx="18" fill="#FFFFFF" stroke="{accent}" stroke-width="2.5"/>
      <rect x="430" y="88" width="146" height="24" rx="6" fill="{bg2}"/>
      <rect x="430" y="124" width="66" height="20" rx="5" fill="#F1F5F9"/>
      <rect x="506" y="124" width="70" height="20" rx="5" fill="{accent}" fill-opacity="0.18"/>
      <rect x="430" y="154" width="66" height="20" rx="5" fill="#F1F5F9"/>
      <rect x="506" y="154" width="70" height="20" rx="5" fill="{accent}" fill-opacity="0.28"/>
      <rect x="430" y="184" width="66" height="20" rx="5" fill="#F1F5F9"/>
      <rect x="506" y="184" width="70" height="20" rx="5" fill="{accent}"/>
      <circle cx="578" cy="238" r="24" fill="{accent}"/>
      <path d="M568 238l7 7 13-14" stroke="#FFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    """,
    "agents": """
      <circle cx="505" cy="158" r="68" fill="#FFFFFF" stroke="{accent}" stroke-width="2.5" stroke-dasharray="7 6"/>
      <circle cx="505" cy="158" r="30" fill="{accent}"/>
      <path d="M505 138l5 13 13 5-13 5-5 13-5-13-13-5 13-5z" fill="#FFF"/>
      <circle cx="436" cy="108" r="22" fill="#FFF" stroke="{accent}" stroke-width="2.5"/>
      <circle cx="574" cy="108" r="22" fill="#FFF" stroke="{accent2}" stroke-width="2.5"/>
      <circle cx="505" cy="238" r="22" fill="#FFF" stroke="{accent}" stroke-width="2.5"/>
      <circle cx="436" cy="108" r="7" fill="{accent}"/>
      <circle cx="574" cy="108" r="7" fill="{accent2}"/>
      <circle cx="505" cy="238" r="7" fill="{accent}"/>
    """,
    "code": """
      <rect x="404" y="68" width="198" height="186" rx="18" fill="#0F172A"/>
      <circle cx="426" cy="90" r="5" fill="#F87171"/>
      <circle cx="444" cy="90" r="5" fill="#FBBF24"/>
      <circle cx="462" cy="90" r="5" fill="#34D399"/>
      <rect x="424" y="114" width="94" height="10" rx="5" fill="{accent}"/>
      <rect x="424" y="136" width="146" height="10" rx="5" fill="#334155"/>
      <rect x="440" y="158" width="118" height="10" rx="5" fill="#38BDF8"/>
      <rect x="440" y="180" width="90" height="10" rx="5" fill="#475569"/>
      <rect x="424" y="206" width="136" height="24" rx="8" fill="{accent}" fill-opacity="0.22" stroke="{accent}" stroke-width="1.5"/>
    """,
    "workspace": """
      <rect x="408" y="72" width="116" height="92" rx="14" fill="#FFFFFF" stroke="{accent}" stroke-width="2.2"/>
      <path d="M416 86l50 34 50-34" stroke="{accent}" stroke-width="2.4" fill="none" stroke-linecap="round"/>
      <rect x="478" y="138" width="124" height="114" rx="14" fill="#FFFFFF" stroke="{accent2}" stroke-width="2.5"/>
      <rect x="496" y="160" width="88" height="12" rx="6" fill="{accent2}"/>
      <rect x="496" y="182" width="72" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="496" y="202" width="82" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="496" y="222" width="54" height="10" rx="5" fill="{bg2}"/>
    """,
    "document": """
      <rect x="424" y="58" width="160" height="206" rx="16" fill="#FFFFFF" stroke="{accent}" stroke-width="2.5"/>
      <rect x="448" y="88" width="76" height="14" rx="7" fill="{accent}"/>
      <rect x="448" y="116" width="112" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="448" y="136" width="104" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="448" y="156" width="86" height="10" rx="5" fill="#CBD5E1"/>
      <rect x="448" y="184" width="112" height="48" rx="10" fill="{bg1}" stroke="{accent}" stroke-width="1.5"/>
      <circle cx="568" cy="236" r="24" fill="{accent2}"/>
      <path d="M560 236h16M568 228v16" stroke="#FFF" stroke-width="3" stroke-linecap="round"/>
    """,
    "megaphone": """
      <rect x="410" y="76" width="186" height="172" rx="20" fill="#FFFFFF" stroke="{accent}" stroke-width="2.4"/>
      <rect x="430" y="98" width="146" height="62" rx="12" fill="{bg2}"/>
      <circle cx="456" cy="129" r="14" fill="{accent}"/>
      <rect x="480" y="118" width="80" height="10" rx="5" fill="{ink}" fill-opacity="0.7"/>
      <rect x="480" y="134" width="56" height="8" rx="4" fill="{ink}" fill-opacity="0.35"/>
      <rect x="430" y="176" width="42" height="48" rx="10" fill="{accent}" fill-opacity="0.18"/>
      <rect x="482" y="176" width="42" height="48" rx="10" fill="{accent}" fill-opacity="0.38"/>
      <rect x="534" y="176" width="42" height="48" rx="10" fill="{accent}"/>
    """,
    "chart": """
      <rect x="408" y="68" width="192" height="186" rx="18" fill="#FFFFFF" stroke="{accent}" stroke-width="2.4"/>
      <rect x="434" y="174" width="24" height="54" rx="6" fill="{bg2}"/>
      <rect x="470" y="146" width="24" height="82" rx="6" fill="{accent}" fill-opacity="0.45"/>
      <rect x="506" y="122" width="24" height="106" rx="6" fill="{accent}" fill-opacity="0.72"/>
      <rect x="542" y="94" width="24" height="134" rx="6" fill="{accent}"/>
      <path d="M440 154 L482 128 L518 106 L556 82" stroke="{accent2}" stroke-width="3.5" stroke-linecap="round" fill="none"/>
      <circle cx="556" cy="82" r="6" fill="{accent2}"/>
    """,
    "design": """
      <rect x="410" y="68" width="188" height="186" rx="18" fill="#FFFFFF" stroke="{accent}" stroke-width="2.4"/>
      <circle cx="468" cy="134" r="34" fill="{accent}" fill-opacity="0.22"/>
      <rect x="478" y="126" width="84" height="84" rx="16" fill="{accent}" fill-opacity="0.88"/>
      <circle cx="520" cy="168" r="18" fill="#FFF"/>
      <rect x="432" y="196" width="60" height="34" rx="10" fill="{bg2}" stroke="{accent2}" stroke-width="2"/>
    """,
}


def build_cover_svg(topic_key: str, ai_tool: str, headline_top: str, headline_sub: str, badge_text: str, icon_type: str = "document", is_hot: bool = False) -> str:
    pal = PALETTES.get(ai_tool, PALETTES["chatgpt"])
    icon_svg = ICONS.get(icon_type, ICONS["document"]).format(**pal)
    hot_pill = (
        f'<g transform="translate(158, 34)"><rect width="98" height="30" rx="15" fill="#EF4444"/>'
        f'<text x="49" y="20" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, Noto Sans TC, sans-serif" font-size="13" font-weight="800" fill="#FFFFFF">🔥 HOT 熱門</text></g>'
        if is_hot
        else ""
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" fill="none">
  <defs>
    <linearGradient id="bg_{topic_key}" x1="0" y1="0" x2="640" y2="360" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{pal['bg1']}"/>
      <stop offset="100%" stop-color="{pal['bg2']}"/>
    </linearGradient>
  </defs>
  <rect width="640" height="360" fill="url(#bg_{topic_key})"/>
  <circle cx="580" cy="30" r="120" fill="{pal['accent']}" fill-opacity="0.06"/>
  <circle cx="50" cy="340" r="110" fill="{pal['accent2']}" fill-opacity="0.07"/>

  <!-- Top AI Tool Pill -->
  <g transform="translate(36, 34)">
    <rect width="112" height="30" rx="15" fill="{pal['accent']}"/>
    <text x="56" y="20" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, Inter, sans-serif" font-size="13.5" font-weight="800" fill="#FFFFFF">{html.escape(pal['pill'])}</text>
  </g>
  {hot_pill}

  <!-- Editorial Headline -->
  <text x="36" y="128" font-family="-apple-system, BlinkMacSystemFont, Noto Sans TC, PingFang HK, sans-serif" font-size="31" font-weight="900" fill="#0F172A" letter-spacing="-0.02em">{html.escape(headline_top)}</text>
  <text x="36" y="172" font-family="-apple-system, BlinkMacSystemFont, Noto Sans TC, PingFang HK, sans-serif" font-size="25" font-weight="800" fill="{pal['ink']}">{html.escape(headline_sub)}</text>

  <!-- Benefit Chip -->
  <g transform="translate(36, 206)">
    <rect width="290" height="38" rx="10" fill="#FFFFFF" fill-opacity="0.92" stroke="{pal['accent']}" stroke-opacity="0.35" stroke-width="1.5"/>
    <text x="16" y="24" font-family="-apple-system, BlinkMacSystemFont, Noto Sans TC, sans-serif" font-size="14.5" font-weight="700" fill="{pal['ink']}">✦ {html.escape(badge_text)}</text>
  </g>

  <!-- Brand Watermark -->
  <text x="36" y="324" font-family="-apple-system, BlinkMacSystemFont, Inter, sans-serif" font-size="13.5" font-weight="800" fill="{pal['ink']}" fill-opacity="0.65">AI learner  ·  learnaiasia.com</text>

  <!-- Right Editorial Vector Art -->
  {icon_svg}
</svg>
"""


COVER_SPECS = [
    ("chatgpt-excel-master-formula-accounting", "chatgpt", "Excel 零失誤公式", "5 秒自動對帳清表", "會計 & 文員每日省 2 小時", "spreadsheet", True),
    ("antigravity-spec-plan-multi-agent-workflow", "antigravity", "Antigravity 先計劃", "指揮多代理自動開發", "工程師效率倍增實戰心法", "agents", True),
    ("claude-analyze-wait-coding-writing-guardrails", "claude", "Claude 4 大神級習慣", "防亂改指令＋去 AI 味", "工程師與文案高手都在用", "code", True),
    ("gemini-workspace-gmail-docs-sheets-pipeline", "gemini", "Gemini 一條龍辦公", "串聯 Gmail·Docs·Sheets", "告別切換 20 個分頁", "workspace", True),
    ("chatgpt-triro-5c-universal-prompt-formula", "chatgpt", "萬用 Prompt 黃金公式", "TRIRO 5 步告別廢話", "第一次就出高水準成品", "document", True),
    ("claude-long-contract-financial-pdf-review", "claude", "10 分鐘審 50 頁合約", "抓出隱藏違約與財務風險", "附原文條款對照表模板", "document", True),
    ("chatgpt-polite-ar-collection-client-emails", "chatgpt", "高情商催款與催件", "三段階梯電郵不傷感情", "會計行政即抄即用範本", "workspace", False),
    ("gemini-meeting-transcript-minutes-action-items", "gemini", "30 秒出專業會議紀錄", "逐字稿變決議＋死線表", "中英夾雜會議一樣精準", "document", False),
    ("antigravity-browser-ui-verification-bug-fix", "antigravity", "瀏覽器自動驗收 Bug", "發現跑版即刻自我修復", "前端與設計師必學閉環", "code", False),
    ("chatgpt-multi-platform-marketing-copy-xhs-ig-fb", "chatgpt", "一稿四吃爆款文案", "IG·FB·LinkedIn·小紅書", "FAB 賣點＋在地語氣切換", "megaphone", True),
    ("claude-artifacts-interactive-prototypes-designers", "claude", "5 分鐘做可點擊原型", "零程式基礎也能出 UI", "提案比簡報更有說服力", "design", False),
    ("gemini-multimodal-receipts-whiteboard-data-extraction", "gemini", "手機拍收據秒變報銷表", "白板手繪轉標準流程圖", "多模態視覺防錯提示詞", "spreadsheet", False),
    ("chatgpt-vba-power-query-automation-non-coders", "chatgpt", "一鍵合併 30 份 CSV", "免寫程式搞定 Power Query", "月底結算 5 秒自動跑完", "spreadsheet", False),
    ("claude-code-modular-refactoring-testing-engineers", "claude", "CLAUDE.md 專案記憶", "大型專案零漂移重構法", "計劃→實作→審查三段閉環", "code", False),
    ("antigravity-non-coders-daily-automation-skills", "antigravity", "非工程師自動化助理", "每日整理日曆與週報", "設定一次天天自動幫你做", "agents", False),
    ("gemini-deep-research-competitor-market-analysis", "gemini", "10 分鐘完成競品分析", "自動比對定價與市場缺口", "直接匯出主管級簡報表", "chart", False),
    ("chatgpt-data-analysis-charts-business-reporting", "chatgpt", "CSV 秒變簡報圖表", "自動偵測銷售異常趨勢", "免寫 Python 做商業分析", "chart", False),
    ("claude-hr-interview-jd-performance-review-toolkit", "claude", "HR 主管高效工具包", "精準 JD·面試題·績效評語", "STAR 評分標準一鍵生成", "document", False),
    ("antigravity-design-system-tokens-ui-polish", "antigravity", "全站統一視覺設計", "Design Tokens 自動校準", "桌機手機零跑版質感升級", "design", False),
    # Daily queue covers too!
    ("chatgpt-voice-commute-brainstorming-outline", "chatgpt", "通勤 5 分鐘口述企劃", "語音模式自動去蕪存菁", "回公司已有完整大綱清單", "megaphone", False),
    ("gemini-notebooklm-study-policy-audio-briefing", "gemini", "200 頁手冊變問答庫", "精準引用頁碼零幻覺", "報銷規章與法規秒查神器", "document", False),
    ("claude-sql-analytics-plain-english-queries", "claude", "白話文直接寫 SQL", "安全唯讀查詢＋索引建議", "行銷財務不再苦等拉數據", "chart", False),
    ("antigravity-skills-rules-team-standardization", "antigravity", "團隊共享 AI Skills", "把最佳實踐變成自動標準", "每個專案自動套用高規格", "agents", False),
    ("claude-student-paper-research-study-notes", "claude", "10 分鐘讀透英文論文", "重點拆解＋架構大綱筆記", "大學生趕 Paper 必學神技", "document", True),
    ("gemini-student-exam-prep-flashcards-quiz", "gemini", "Exam 溫書效率 3 倍", "講義一秒變模擬題與解析", "針對弱項精準溫習不熬夜", "chart", False),
    ("chatgpt-powerpoint-slide-deck-10min-structure", "chatgpt", "10 分鐘出主管級簡報", "頁頁分鏡＋口語演講稿", "大學匯報與提案即刻升級", "megaphone", True),
    ("claude-english-ielts-workplace-writing-coach", "claude", "英文寫作秒變 Native", "紅筆批改＋地道替換對照", "IELTS·商務電郵告別中式英文", "document", True),
]


def generate_all_covers():
    os.makedirs(COVERS_DIR, exist_ok=True)
    for spec in COVER_SPECS:
        topic_key, ai_tool, h1, h2, badge, icon_type, is_hot = spec
        svg = build_cover_svg(topic_key, ai_tool, h1, h2, badge, icon_type, is_hot)
        out_path = os.path.join(COVERS_DIR, f"{topic_key}.svg")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg)
    return len(COVER_SPECS)


if __name__ == "__main__":
    n = generate_all_covers()
    print(f"Generated {n} bespoke 16:9 editorial cover images in {COVERS_DIR}")
