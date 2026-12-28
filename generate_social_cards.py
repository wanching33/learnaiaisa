#!/usr/bin/env python3
"""
Generate 3-slide Instagram 4:5 Portrait Carousel Cards (1080x1350) for any Learn AI Asia lesson:
  - Slide 1: Pain-Point Hook Cover (scroll-stopping headline + AI badge + swipe cue)
  - Slide 2: Actionable Step-by-Step Breakdown (numbered high-save checklist)
  - Slide 3: Copy-Paste Prompt Preview + Bio CTA (learnaiasia.com)

Outputs crisp SVGs to static/social/ and automatically converts to 1080x1350 PNG
when `rsvg-convert` (installed in Dockerfile for Render) or `cairosvg` is available.
"""

import json
import os
import shutil
import subprocess
import textwrap
from xml.sax.saxutils import escape

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOCIAL_DIR = os.path.join(BASE_DIR, "static", "social")

TOOL_THEMES = {
    "chatgpt": {
        "name": "ChatGPT",
        "bg1": "#062c24",
        "bg2": "#0d4a3e",
        "accent": "#10b981",
        "accent_soft": "#a7f3d0",
        "pill_bg": "#065f46",
    },
    "claude": {
        "name": "Claude",
        "bg1": "#2d1609",
        "bg2": "#5c2b12",
        "accent": "#f59e0b",
        "accent_soft": "#fde68a",
        "pill_bg": "#92400e",
    },
    "gemini": {
        "name": "Gemini",
        "bg1": "#0c1c3d",
        "bg2": "#1d3a73",
        "accent": "#38bdf8",
        "accent_soft": "#bae6fd",
        "pill_bg": "#1e40af",
    },
    "antigravity": {
        "name": "Antigravity",
        "bg1": "#1d103a",
        "bg2": "#3b1d75",
        "accent": "#a78bfa",
        "accent_soft": "#ddd6fe",
        "pill_bg": "#5b21b6",
    },
    "muse": {
        "name": "Meta Muse",
        "bg1": "#0b1f4b",
        "bg2": "#163b8c",
        "accent": "#0ea5e9",
        "accent_soft": "#bae6fd",
        "pill_bg": "#0369a1",
    },
}


def _wrap_cjk(text: str, max_units: int = 16, max_lines: int = 4) -> list:
    """Wrap Traditional Chinese + English text cleanly (no mid-English-word breaks, no leading CJK punctuation)."""
    import re

    text = " ".join((text or "").replace("\r", " ").split())
    if not text:
        return []
    # Tokenize into ASCII words/numbers or individual CJK/symbol chars
    tokens = re.findall(r"[A-Za-z0-9_./+-]+|\s+|.", text)
    no_line_start = set("，。！？、：；）】」』,.!?;:)]")

    def tok_units(tok: str) -> float:
        return sum(1.0 if ord(c) > 127 else 0.56 for c in tok)

    lines = []
    cur = ""
    units = 0.0
    consumed = 0

    for tok in tokens:
        w = tok_units(tok)
        if not cur and tok.isspace():
            consumed += len(tok)
            continue
        # Never push closing/trailing punctuation onto the start of the next line
        if cur and units + w > max_units and tok not in no_line_start:
            lines.append(cur.strip())
            if len(lines) >= max_lines:
                break
            if tok.isspace():
                cur = ""
                units = 0.0
            else:
                cur = tok
                units = w
            consumed += len(tok)
        else:
            cur += tok
            units += w
            consumed += len(tok)

    if cur and len(lines) < max_lines:
        lines.append(cur.strip())
    if len(lines) == max_lines and consumed < len(text) - 1:
        lines[-1] = lines[-1].rstrip("，、：；")[:-1] + "…"
    return lines


def _brand_header(tool_theme: dict, slide_idx: int, total_slides: int = 3) -> str:
    dots = []
    for i in range(1, total_slides + 1):
        cx = 928 + (i - 1) * 28
        fill = tool_theme["accent"] if i == slide_idx else "rgba(255,255,255,0.28)"
        r = 8 if i == slide_idx else 6
        dots.append(f'<circle cx="{cx}" cy="96" r="{r}" fill="{fill}"/>')
    return f"""
  <!-- Top Brand Header -->
  <rect x="72" y="64" width="64" height="64" rx="18" fill="url(#laaIconGrad)"/>
  <path d="M104 75L106.8 82.6L114.4 85.4L106.8 88.2L104 95.8L101.2 88.2L93.6 85.4L101.2 82.6L104 75Z" fill="#FFFFFF"/>
  <path d="M90.5 93.2C95.8 93.7 100.3 95.4 103 98.9V114.6C99.8 111.7 95.5 110.4 90.5 110.1V93.2Z" fill="#FFFFFF"/>
  <path d="M117.5 93.2C112.2 93.7 107.7 95.4 105 98.9V114.6C108.2 111.7 112.5 110.4 117.5 110.1V93.2Z" fill="#FFFFFF"/>
  <text x="154" y="96" font-family="'Noto Sans CJK TC', 'PingFang TC', 'Plus Jakarta Sans', sans-serif" font-size="30" font-weight="800" fill="#FFFFFF">Learn AI Asia</text>
  <text x="154" y="124" font-family="'Plus Jakarta Sans', 'Noto Sans CJK TC', sans-serif" font-size="20" font-weight="600" fill="rgba(255,255,255,0.68)">learnaiasia.com · 每日 08:00 AI 實戰誌</text>
  {"".join(dots)}
"""


def _brand_footer(tool_theme: dict, cta_text: str, slide_tag: str) -> str:
    return f"""
  <!-- Footer Bar -->
  <line x1="72" y1="1210" x2="1008" y2="1210" stroke="rgba(255,255,255,0.16)" stroke-width="2"/>
  <text x="72" y="1268" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="26" font-weight="700" fill="{tool_theme['accent_soft']}">{escape(cta_text)}</text>
  <text x="1008" y="1268" text-anchor="end" font-family="'Plus Jakarta Sans', 'Noto Sans CJK TC', sans-serif" font-size="24" font-weight="700" fill="rgba(255,255,255,0.65)">{escape(slide_tag)}</text>
"""


def _render_slide1_svg(lesson: dict, theme: dict) -> str:
    title = lesson.get("title_zh") or lesson.get("title_en") or "AI 實戰教學"
    summary = lesson.get("summary_zh") or lesson.get("summary_en") or ""
    hot_score = int(lesson.get("hot_score") or 0)
    is_hot = bool(lesson.get("is_hot"))

    title_lines = _wrap_cjk(title, max_units=13, max_lines=4)
    sum_lines = _wrap_cjk(summary, max_units=23, max_lines=3)

    title_svg = []
    y = 430
    for ln in title_lines:
        title_svg.append(
            f'<text x="72" y="{y}" font-family="\'Noto Sans CJK TC\', \'PingFang TC\', sans-serif" '
            f'font-size="66" font-weight="900" fill="#FFFFFF">{escape(ln)}</text>'
        )
        y += 92

    sum_y = y + 36
    sum_svg = []
    for ln in sum_lines:
        sum_svg.append(
            f'<text x="72" y="{sum_y}" font-family="\'Noto Sans CJK TC\', \'PingFang TC\', sans-serif" '
            f'font-size="33" font-weight="500" fill="rgba(255,255,255,0.84)">{escape(ln)}</text>'
        )
        sum_y += 50

    hot_badge = (
        f'<rect x="330" y="250" width="248" height="58" rx="29" fill="#dc2626"/>'
        f'<text x="454" y="289" text-anchor="middle" font-family="\'Noto Sans CJK TC\', sans-serif" font-size="26" font-weight="800" fill="#FFFFFF">🔥 熱度 {hot_score:,}</text>'
        if is_hot
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1080" y2="1350" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{theme['bg1']}"/>
      <stop offset="100%" stop-color="{theme['bg2']}"/>
    </linearGradient>
    <linearGradient id="laaIconGrad" x1="72" y1="64" x2="136" y2="128" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7C3AED"/>
      <stop offset="50%" stop-color="#2563EB"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1350" fill="url(#bgGrad)"/>
  <circle cx="960" cy="240" r="320" fill="{theme['accent']}" opacity="0.14"/>
  <circle cx="120" cy="1120" r="280" fill="{theme['accent']}" opacity="0.10"/>
  {_brand_header(theme, 1)}

  <!-- Category Pill -->
  <rect x="72" y="250" width="236" height="58" rx="29" fill="{theme['pill_bg']}" stroke="{theme['accent']}" stroke-width="2"/>
  <text x="190" y="289" text-anchor="middle" font-family="'Plus Jakarta Sans', 'Noto Sans CJK TC', sans-serif" font-size="27" font-weight="800" fill="#FFFFFF">{escape(theme['name'])} 實戰</text>
  {hot_badge}

  <!-- Hero Headline -->
  {"".join(title_svg)}

  <!-- Summary -->
  {"".join(sum_svg)}

  <!-- Save Hook Card -->
  <rect x="72" y="1015" width="936" height="132" rx="26" fill="rgba(255,255,255,0.09)" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
  <text x="114" y="1072" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="30" font-weight="800" fill="{theme['accent_soft']}">📌 先收藏慢慢睇 · 往右滑睇 3 步實操＋即抄指令 →</text>
  <text x="114" y="1118" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="24" font-weight="500" fill="rgba(255,255,255,0.78)">每日早上 08:00 HKT 嚴選職場省時 AI 技巧</text>

  {_brand_footer(theme, "👉 往右滑睇實操步驟", "01 / 03")}
</svg>"""


def _render_slide2_svg(lesson: dict, theme: dict) -> str:
    steps = lesson.get("steps_zh")
    if isinstance(steps, str):
        try:
            steps = json.loads(steps)
        except Exception:
            steps = []
    steps = (steps or [])[:4]

    cards = []
    y = 310
    card_h = 196 if len(steps) >= 4 else 245
    gap = 24
    for idx, step in enumerate(steps, 1):
        lines = _wrap_cjk(step, max_units=22, max_lines=3)
        text_svg = []
        ty = y + 72
        for ln in lines:
            text_svg.append(
                f'<text x="190" y="{ty}" font-family="\'Noto Sans CJK TC\', \'PingFang TC\', sans-serif" '
                f'font-size="30" font-weight="600" fill="#F8FAFC">{escape(ln)}</text>'
            )
            ty += 44
        cards.append(
            f'<rect x="72" y="{y}" width="936" height="{card_h}" rx="24" fill="rgba(255,255,255,0.08)" stroke="rgba(255,255,255,0.18)" stroke-width="2"/>'
            f'<circle cx="132" cy="{y + 66}" r="30" fill="{theme["accent"]}"/>'
            f'<text x="132" y="{y + 77}" text-anchor="middle" font-family="\'Plus Jakarta Sans\', sans-serif" font-size="30" font-weight="900" fill="#0F172A">{idx}</text>'
            + "".join(text_svg)
        )
        y += card_h + gap

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1080" y2="1350" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="{theme['bg2']}"/>
    </linearGradient>
    <linearGradient id="laaIconGrad" x1="72" y1="64" x2="136" y2="128" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7C3AED"/>
      <stop offset="50%" stop-color="#2563EB"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1350" fill="url(#bgGrad)"/>
  {_brand_header(theme, 2)}

  <text x="72" y="232" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="48" font-weight="900" fill="#FFFFFF">🧭 3 分鐘上手實操步驟</text>
  <text x="72" y="276" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="25" font-weight="600" fill="{theme['accent_soft']}">照住以下步驟做，直接複製去 {escape(theme['name'])} 即見效</text>

  {"".join(cards)}

  {_brand_footer(theme, "👉 最後一頁：可直接複製 Prompt 預覽", "02 / 03")}
</svg>"""


def _render_slide3_svg(lesson: dict, theme: dict) -> str:
    prompt_zh = lesson.get("prompt_zh") or lesson.get("prompt_en") or ""
    p_lines = _wrap_cjk(prompt_zh, max_units=23, max_lines=8)

    prompt_svg = []
    py = 380
    for ln in p_lines:
        prompt_svg.append(
            f'<text x="116" y="{py}" font-family="\'Noto Sans CJK TC\', \'PingFang TC\', monospace" '
            f'font-size="28" font-weight="500" fill="#E2E8F0">{escape(ln)}</text>'
        )
        py += 48

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1080" y2="1350" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{theme['bg1']}"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <linearGradient id="laaIconGrad" x1="72" y1="64" x2="136" y2="128" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7C3AED"/>
      <stop offset="50%" stop-color="#2563EB"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1350" fill="url(#bgGrad)"/>
  {_brand_header(theme, 3)}

  <text x="72" y="228" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="46" font-weight="900" fill="#FFFFFF">📋 完整即抄 Prompt 預覽</text>
  <text x="72" y="272" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="25" font-weight="600" fill="{theme['accent_soft']}">想一鍵複製完整指令＋睇 YouTube 示範片？去 Bio 連結！</text>

  <!-- Terminal Prompt Box -->
  <rect x="72" y="308" width="936" height="480" rx="28" fill="#020617" stroke="{theme['accent']}" stroke-width="2.5"/>
  <circle cx="116" cy="342" r="9" fill="#ef4444"/>
  <circle cx="146" cy="342" r="9" fill="#f59e0b"/>
  <circle cx="176" cy="342" r="9" fill="#10b981"/>
  {"".join(prompt_svg)}

  <!-- Conversion CTA Box -->
  <rect x="72" y="834" width="936" height="328" rx="30" fill="#FFFFFF"/>
  <text x="122" y="906" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="38" font-weight="900" fill="#0F172A">免費領取今日完整指令 ＋ 熱門精選</text>
  <text x="122" y="962" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="27" font-weight="600" fill="#334155">✅ 免費註冊：每日 3 條實戰教學 ＋ 解鎖 🔥 熱門專區</text>
  <text x="122" y="1008" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="25" font-weight="600" fill="#334155">✅ 每日 08:00 HKT 更新 · Pro 首月 US$1 試用（次月起 US$4.99/月）</text>
  <rect x="122" y="1044" width="836" height="80" rx="40" fill="#0F172A"/>
  <text x="540" y="1095" text-anchor="middle" font-family="'Plus Jakarta Sans', 'Noto Sans CJK TC', sans-serif" font-size="31" font-weight="800" fill="#FEF08A">🔗 點擊 Bio 連結 · learnaiasia.com</text>

  {_brand_footer(theme, "💾 記得按右下角收藏，返工隨時拎出嚟用", "03 / 03")}
</svg>"""


def _png_to_jpg(png_path: str, jpg_path: str) -> bool:
    """Convert 1080x1350 PNG to baseline sRGB JPEG (Instagram Graph API strictly requires image/jpeg)."""
    if not os.path.isfile(png_path):
        return False
    try:
        from PIL import Image  # type: ignore

        with Image.open(png_path) as im:
            im.convert("RGB").save(jpg_path, "JPEG", quality=92, optimize=True)
        return os.path.isfile(jpg_path)
    except Exception:
        pass
    for cmd in (
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "92", png_path, "--out", jpg_path],
        ["convert", png_path, "-background", "#0f172a", "-flatten", "-quality", "92", jpg_path],
    ):
        if shutil.which(cmd[0]):
            try:
                subprocess.run(cmd, check=True, timeout=20, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if os.path.isfile(jpg_path):
                    return True
            except Exception:
                pass
    return False


def _svg_to_png(svg_path: str, png_path: str) -> bool:
    """Convert SVG to crisp 1080x1350 PNG using rsvg-convert (Linux/Docker) or cairosvg if installed."""
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        try:
            subprocess.run([rsvg, "-w", "1080", "-h", "1350", svg_path, "-o", png_path], check=True, timeout=20)
            return os.path.isfile(png_path)
        except Exception:
            pass
    try:
        import cairosvg  # type: ignore

        cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=1080, output_height=1350)
        return os.path.isfile(png_path)
    except Exception:
        return False


def generate_ig_carousel_for_lesson(lesson_row) -> list:
    """
    Generate 3-slide 1080x1350 carousel assets (SVG + PNG + Meta-compliant JPEG) for a lesson.
    Returns list of dicts: [{"slide": 1, "svg": "...", "png": "...", "jpg": "..."}, ...]
    """
    os.makedirs(SOCIAL_DIR, exist_ok=True)
    lesson = dict(lesson_row)
    lid = lesson.get("id", 0)
    theme = TOOL_THEMES.get((lesson.get("ai_tool") or "chatgpt").lower(), TOOL_THEMES["chatgpt"])

    renderers = [
        (1, _render_slide1_svg(lesson, theme)),
        (2, _render_slide2_svg(lesson, theme)),
        (3, _render_slide3_svg(lesson, theme)),
    ]
    slides = []
    for idx, svg_content in renderers:
        base = f"lesson-{lid}-ig-slide{idx}"
        svg_file = os.path.join(SOCIAL_DIR, f"{base}.svg")
        png_file = os.path.join(SOCIAL_DIR, f"{base}.png")
        jpg_file = os.path.join(SOCIAL_DIR, f"{base}.jpg")
        with open(svg_file, "w", encoding="utf-8") as f:
            f.write(svg_content)
        has_png = _svg_to_png(svg_file, png_file)
        has_jpg = _png_to_jpg(png_file, jpg_file) if has_png else False
        slides.append(
            {
                "slide": idx,
                "svg": f"/static/social/{base}.svg",
                "png": f"/static/social/{base}.png" if has_png else "",
                "jpg": f"/static/social/{base}.jpg" if has_jpg else "",
            }
        )
    return slides


if __name__ == "__main__":
    import sqlite3

    db_path = os.environ.get("LEARNAI_DB_PATH", os.path.join(BASE_DIR, "learnai.db"))
    if os.path.isfile(db_path):
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM lessons ORDER BY hot_score DESC LIMIT 5").fetchall()
        for r in rows:
            res = generate_ig_carousel_for_lesson(r)
            print(f"Lesson #{r['id']}: {[s['png'] or s['svg'] for s in res]}")
        conn.close()
