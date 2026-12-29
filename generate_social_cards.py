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
STATIC_SOCIAL_DIR = os.path.join(BASE_DIR, "static", "social")


def get_social_storage_dir() -> str:
    """
    Use persistent /data/social_cache on Render when LEARNAI_DB_PATH lives under a mounted disk
    (so dynamically generated IG/XHS slides & ffmpeg Reels survive container redeploys!),
    falling back to static/social locally.
    """
    db_path = os.environ.get("LEARNAI_DB_PATH", "")
    if db_path and os.path.isabs(db_path):
        db_dir = os.path.dirname(db_path)
        if db_dir and db_dir != BASE_DIR and os.path.isdir(db_dir):
            cache_dir = os.path.join(db_dir, "social_cache")
            try:
                os.makedirs(cache_dir, exist_ok=True)
                return cache_dir
            except Exception:
                pass
    os.makedirs(STATIC_SOCIAL_DIR, exist_ok=True)
    return STATIC_SOCIAL_DIR


SOCIAL_DIR = STATIC_SOCIAL_DIR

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
    "deepseek": {
        "name": "DeepSeek",
        "bg1": "#0c1433",
        "bg2": "#1c2d6e",
        "accent": "#4d6bfe",
        "accent_soft": "#c7d2fe",
        "pill_bg": "#3149c4",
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
  <text x="122" y="962" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="27" font-weight="600" fill="#334155">✅ 免費註冊：每日 2 篇近 7 日實戰 ＋ 送 1 次客製 AI 解答</text>
  <text x="122" y="1008" font-family="'Noto Sans CJK TC', 'PingFang TC', sans-serif" font-size="25" font-weight="600" fill="#334155">✅ 每日 08:00 HKT 自動更新 · 免費睇晒 AI 101 問＋返工生活攻略</text>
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


def _svg_to_png(svg_path: str, png_path: str, width: int = 1080, height: int = 1350) -> bool:
    """Convert SVG to crisp PNG using rsvg-convert (Linux/Docker) or cairosvg if installed."""
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        try:
            subprocess.run([rsvg, "-w", str(width), "-h", str(height), svg_path, "-o", png_path], check=True, timeout=20)
            return os.path.isfile(png_path)
        except Exception:
            pass
    try:
        import cairosvg  # type: ignore

        cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=width, output_height=height)
        return os.path.isfile(png_path)
    except Exception:
        return False


def _render_xhs_slide1_svg(lesson: dict, theme: dict, xhs_title: str) -> str:
    """Xiaohongshu 3:4 Portrait Slide 1 (1080x1440): High-CTR Simplified Chinese Cover (0 external URLs)."""
    from zh_convert import to_simplified

    title_sc = to_simplified(xhs_title or lesson.get("title_zh") or "AI 实战干货")
    summary_sc = to_simplified(lesson.get("summary_zh") or "")
    track_tag = "生活省心攻略" if (lesson.get("content_track") == "life") else "职场效率神器"

    title_lines = _wrap_cjk(title_sc, max_units=12, max_lines=4)
    sum_lines = _wrap_cjk(summary_sc, max_units=22, max_lines=3)

    title_svg = []
    y = 470
    for ln in title_lines:
        title_svg.append(
            f'<text x="76" y="{y}" font-family="\'Noto Sans CJK SC\', \'PingFang SC\', \'Noto Sans CJK TC\', sans-serif" '
            f'font-size="72" font-weight="900" fill="#FFFFFF">{escape(ln)}</text>'
        )
        y += 98

    sum_y = y + 36
    sum_svg = []
    for ln in sum_lines:
        sum_svg.append(
            f'<text x="76" y="{sum_y}" font-family="\'Noto Sans CJK SC\', \'PingFang SC\', sans-serif" '
            f'font-size="33" font-weight="500" fill="rgba(255,255,255,0.84)">{escape(ln)}</text>'
        )
        sum_y += 52

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440">
  <defs>
    <pattern id="xhsGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.4" fill="rgba(255,255,255,0.12)"/>
    </pattern>
  </defs>
  <rect width="1080" height="1440" fill="#0D0D0F"/>
  <rect width="1080" height="1440" fill="url(#xhsGrid)"/>
  <rect x="40" y="40" width="1000" height="1360" fill="none" stroke="#27272A" stroke-width="2"/>
  <rect x="40" y="40" width="1000" height="10" fill="{theme['accent']}"/>

  <!-- Top Badges -->
  <rect x="76" y="106" width="260" height="60" fill="{theme['accent']}"/>
  <text x="206" y="146" text-anchor="middle" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="30" font-weight="900" fill="#0D0D0F">{escape(theme['name'])} 实战</text>
  <rect x="356" y="106" width="250" height="60" fill="#141417" stroke="#FF4F00" stroke-width="2"/>
  <text x="481" y="146" text-anchor="middle" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="27" font-weight="800" fill="#FF4F00">{escape(track_tag)}</text>
  <text x="1004" y="146" text-anchor="end" font-family="monospace" font-size="26" font-weight="700" fill="#8E8E93">01 / 03</text>

  <!-- Big Headline -->
  <rect x="76" y="236" width="928" height="120" fill="#141417" stroke="#27272A" stroke-width="2"/>
  <text x="108" y="310" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="34" font-weight="800" fill="#FF4F00">3 分钟直接抄作业 · 建议先点赞收藏防走丢</text>
  {"".join(title_svg)}
  {"".join(sum_svg)}

  <!-- Bottom Swipe CTA (100% XHS compliant, zero external URLs) -->
  <rect x="76" y="1140" width="928" height="150" fill="#141417" stroke="{theme['accent']}" stroke-width="2.5"/>
  <text x="116" y="1204" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="34" font-weight="900" fill="#FFFFFF">右滑看保姆级 3 步实操 ＋ 完整可抄指令 →</text>
  <text x="116" y="1256" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="26" font-weight="600" fill="{theme['accent_soft']}">Learn AI Asia · 每天 3 分钟用 AI 省下 2 小时</text>
  <text x="76" y="1356" font-family="monospace" font-size="22" font-weight="700" fill="#71717A">XHS 3:4 EDITION // ZERO-FLUFF AI PLAYBOOK</text>
</svg>"""


def _render_xhs_slide2_svg(lesson: dict, theme: dict) -> str:
    """Xiaohongshu 3:4 Portrait Slide 2 (1080x1440): Numbered 3-4 Step Action Checklist."""
    from zh_convert import to_simplified

    steps = lesson.get("steps_zh")
    if isinstance(steps, str):
        try:
            steps = json.loads(steps)
        except Exception:
            steps = []
    steps = [to_simplified(str(s)) for s in (steps or [])[:4]]

    cards = []
    y = 290
    card_h = 220 if len(steps) >= 4 else 270
    gap = 24
    for idx, step in enumerate(steps, 1):
        lines = _wrap_cjk(step, max_units=21, max_lines=3)
        text_svg = []
        ty = y + 76
        for ln in lines:
            text_svg.append(
                f'<text x="196" y="{ty}" font-family="\'PingFang SC\', \'Noto Sans CJK SC\', sans-serif" '
                f'font-size="31" font-weight="600" fill="#F5F5F7">{escape(ln)}</text>'
            )
            ty += 46
        cards.append(
            f'<rect x="76" y="{y}" width="928" height="{card_h}" fill="#141417" stroke="#27272A" stroke-width="2"/>'
            f'<rect x="76" y="{y}" width="8" height="{card_h}" fill="{theme["accent"]}"/>'
            f'<rect x="108" y="{y + 38}" width="64" height="64" fill="{theme["accent"]}"/>'
            f'<text x="140" y="{y + 82}" text-anchor="middle" font-family="monospace" font-size="32" font-weight="900" fill="#0D0D0F">0{idx}</text>'
            + "".join(text_svg)
        )
        y += card_h + gap

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440">
  <rect width="1080" height="1440" fill="#0D0D0F"/>
  <rect x="40" y="40" width="1000" height="1360" fill="none" stroke="#27272A" stroke-width="2"/>
  <rect x="40" y="40" width="1000" height="10" fill="{theme['accent']}"/>

  <text x="76" y="138" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="52" font-weight="900" fill="#FFFFFF">保姆级实操步骤（照做即用）</text>
  <text x="76" y="196" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="28" font-weight="600" fill="{theme['accent_soft']}">直接打开 {escape(theme['name'])} 按顺序操作，新手 3 分钟上手</text>
  <text x="1004" y="138" text-anchor="end" font-family="monospace" font-size="26" font-weight="700" fill="#8E8E93">02 / 03</text>

  {"".join(cards)}

  <text x="76" y="1356" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="26" font-weight="700" fill="#FF4F00">最后一页：完整可复制指令模板（建议截图或收藏） →</text>
</svg>"""


def _render_xhs_slide3_svg(lesson: dict, theme: dict) -> str:
    """Xiaohongshu 3:4 Portrait Slide 3 (1080x1440): Prompt Box + Safe Comment Engagement CTA (Zero External URLs!)."""
    from zh_convert import to_simplified

    prompt_sc = to_simplified(lesson.get("prompt_zh") or lesson.get("prompt_en") or "")
    p_lines = _wrap_cjk(prompt_sc, max_units=22, max_lines=9)

    prompt_svg = []
    py = 334
    for ln in p_lines:
        prompt_svg.append(
            f'<text x="116" y="{py}" font-family="\'PingFang SC\', \'Noto Sans CJK SC\', monospace" '
            f'font-size="29" font-weight="500" fill="#E4E4E7">{escape(ln)}</text>'
        )
        py += 50

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440">
  <rect width="1080" height="1440" fill="#0D0D0F"/>
  <rect x="40" y="40" width="1000" height="1360" fill="none" stroke="#27272A" stroke-width="2"/>
  <rect x="40" y="40" width="1000" height="10" fill="#FF4F00"/>

  <text x="76" y="138" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="50" font-weight="900" fill="#FFFFFF">直接抄！专属 AI 指令模板</text>
  <text x="76" y="194" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="27" font-weight="600" fill="{theme['accent_soft']}">把方括号 [ ] 替换成你的真实情况就能直接出结果</text>
  <text x="1004" y="138" text-anchor="end" font-family="monospace" font-size="26" font-weight="700" fill="#8E8E93">03 / 03</text>

  <!-- Swiss Terminal Prompt Card -->
  <rect x="76" y="236" width="928" height="580" fill="#141417" stroke="{theme['accent']}" stroke-width="2.5"/>
  <rect x="76" y="236" width="928" height="48" fill="#1C1C21" stroke="#27272A" stroke-width="1.5"/>
  <text x="116" y="268" font-family="monospace" font-size="22" font-weight="700" fill="#FF4F00">PROMPT TEMPLATE // {escape(theme['name'].upper())}</text>
  {"".join(prompt_svg)}

  <!-- 100% XHS Safe Engagement CTA (NO URLs / NO banned words!) -->
  <rect x="76" y="868" width="928" height="390" fill="#141417" stroke="#FF4F00" stroke-width="2.5"/>
  <text x="118" y="944" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="40" font-weight="900" fill="#FFFFFF">想要文字版一键复制＋更多干货？</text>
  <text x="118" y="1012" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="30" font-weight="700" fill="#E4E4E7">01  点赞 ＋ 收藏本篇，需要时随时翻出来用</text>
  <text x="118" y="1074" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="30" font-weight="700" fill="#E4E4E7">02  评论区扣「指令」或看主页置顶合集</text>
  <rect x="118" y="1126" width="844" height="86" fill="#FF4F00"/>
  <text x="540" y="1181" text-anchor="middle" font-family="'PingFang SC', 'Noto Sans CJK SC', sans-serif" font-size="33" font-weight="900" fill="#0D0D0F">关注我 · 每天更新 1 个超实用 AI 生活与职场技巧</text>

  <text x="76" y="1356" font-family="monospace" font-size="22" font-weight="700" fill="#71717A">LEARN AI ASIA // 3:4 PORTRAIT CAROUSEL</text>
</svg>"""


def generate_xhs_carousel_for_lesson(lesson_row, xhs_title: str = "") -> list:
    """
    Generate 3-slide Xiaohongshu 3:4 Portrait Carousel Cards (1080x1440 SVG + PNG) with ZERO external URLs
    so creators can safely upload to creator.xiaohongshu.com scheduled publishing with zero throttling risk.
    """
    out_dir = get_social_storage_dir()
    os.makedirs(out_dir, exist_ok=True)
    lesson = dict(lesson_row)
    lid = lesson.get("id", 0)
    theme = TOOL_THEMES.get((lesson.get("ai_tool") or "chatgpt").lower(), TOOL_THEMES["chatgpt"])

    renderers = [
        (1, _render_xhs_slide1_svg(lesson, theme, xhs_title)),
        (2, _render_xhs_slide2_svg(lesson, theme)),
        (3, _render_xhs_slide3_svg(lesson, theme)),
    ]
    slides = []
    for idx, svg_content in renderers:
        base = f"lesson-{lid}-xhs-slide{idx}"
        svg_file = os.path.join(out_dir, f"{base}.svg")
        png_file = os.path.join(out_dir, f"{base}.png")
        with open(svg_file, "w", encoding="utf-8") as f:
            f.write(svg_content)
        has_png = _svg_to_png(svg_file, png_file, width=1080, height=1440)
        slides.append(
            {
                "slide": idx,
                "svg": f"/static/social/{base}.svg",
                "png": f"/static/social/{base}.png" if has_png else "",
            }
        )
    return slides


def _render_reel_frame_svg(lesson: dict, theme: dict, frame_idx: int) -> str:
    """Render a 1080x1920 (9:16) vertical Swiss-Technical frame for automated ffmpeg Instagram Reels."""
    title = lesson.get("title_zh") or lesson.get("title_en") or "AI 實戰教學"
    summary = lesson.get("summary_zh") or ""
    steps = lesson.get("steps_zh")
    if isinstance(steps, str):
        try:
            steps = json.loads(steps)
        except Exception:
            steps = []
    steps = (steps or [])[:3]
    prompt_zh = lesson.get("prompt_zh") or lesson.get("prompt_en") or ""

    if frame_idx == 1:
        t_lines = _wrap_cjk(title, max_units=11, max_lines=4)
        s_lines = _wrap_cjk(summary, max_units=20, max_lines=3)
        t_svg = "".join(
            f'<text x="84" y="{610 + i * 108}" font-family="\'Noto Sans CJK TC\', sans-serif" font-size="76" font-weight="900" fill="#FFFFFF">{escape(ln)}</text>'
            for i, ln in enumerate(t_lines)
        )
        s_svg = "".join(
            f'<text x="84" y="{1080 + i * 56}" font-family="\'Noto Sans CJK TC\', sans-serif" font-size="35" font-weight="500" fill="#D4D4D8">{escape(ln)}</text>'
            for i, ln in enumerate(s_lines)
        )
        body = f"""
          <rect x="84" y="370" width="290" height="68" fill="{theme['accent']}"/>
          <text x="229" y="416" text-anchor="middle" font-family="monospace" font-size="34" font-weight="900" fill="#0D0D0F">{escape(theme['name'].upper())}</text>
          <rect x="394" y="370" width="280" height="68" fill="#141417" stroke="#FF4F00" stroke-width="2.5"/>
          <text x="534" y="416" text-anchor="middle" font-family="'Noto Sans CJK TC', sans-serif" font-size="30" font-weight="800" fill="#FF4F00">3 分鐘實戰</text>
          {t_svg}
          {s_svg}
          <rect x="84" y="1380" width="912" height="120" fill="#141417" stroke="{theme['accent']}" stroke-width="2.5"/>
          <text x="126" y="1452" font-family="'Noto Sans CJK TC', sans-serif" font-size="34" font-weight="800" fill="#FFFFFF">01 // 睇晒下面 3 步＋即抄 Prompt →</text>
        """
    elif frame_idx == 2:
        cards = []
        y = 480
        for idx, st in enumerate(steps, 1):
            lines = _wrap_cjk(str(st), max_units=19, max_lines=3)
            txt = "".join(
                f'<text x="210" y="{y + 82 + j * 48}" font-family="\'Noto Sans CJK TC\', sans-serif" font-size="33" font-weight="600" fill="#F5F5F7">{escape(ln)}</text>'
                for j, ln in enumerate(lines)
            )
            cards.append(
                f'<rect x="84" y="{y}" width="912" height="270" fill="#141417" stroke="#27272A" stroke-width="2"/>'
                f'<rect x="84" y="{y}" width="10" height="270" fill="{theme["accent"]}"/>'
                f'<rect x="118" y="{y + 42}" width="66" height="66" fill="{theme["accent"]}"/>'
                f'<text x="151" y="{y + 87}" text-anchor="middle" font-family="monospace" font-size="34" font-weight="900" fill="#0D0D0F">0{idx}</text>'
                + txt
            )
            y += 300
        body = f"""
          <text x="84" y="370" font-family="monospace" font-size="28" font-weight="700" fill="#FF4F00">STEP-BY-STEP WORKFLOW // {escape(theme['name'].upper())}</text>
          <text x="84" y="438" font-family="'Noto Sans CJK TC', sans-serif" font-size="54" font-weight="900" fill="#FFFFFF">3 步即刻上手實操</text>
          {"".join(cards)}
        """
    else:
        p_lines = _wrap_cjk(prompt_zh, max_units=20, max_lines=8)
        p_svg = "".join(
            f'<text x="122" y="{560 + i * 54}" font-family="\'Noto Sans CJK TC\', monospace" font-size="31" font-weight="500" fill="#E4E4E7">{escape(ln)}</text>'
            for i, ln in enumerate(p_lines)
        )
        body = f"""
          <text x="84" y="360" font-family="monospace" font-size="28" font-weight="700" fill="#FF4F00">COPY-PASTE PROMPT // LEARNAIASIA.COM</text>
          <text x="84" y="428" font-family="'Noto Sans CJK TC', sans-serif" font-size="52" font-weight="900" fill="#FFFFFF">完整即抄 Prompt 指令</text>
          <rect x="84" y="476" width="912" height="580" fill="#141417" stroke="{theme['accent']}" stroke-width="2.5"/>
          {p_svg}
          <rect x="84" y="1120" width="912" height="310" fill="#141417" stroke="#FF4F00" stroke-width="3"/>
          <text x="128" y="1202" font-family="'Noto Sans CJK TC', sans-serif" font-size="40" font-weight="900" fill="#FFFFFF">一鍵複製完整指令 ＋ 每日 08:00 更新</text>
          <text x="128" y="1264" font-family="'Noto Sans CJK TC', sans-serif" font-size="30" font-weight="600" fill="#D4D4D8">免註冊免費試睇 1 篇 · 註冊每日 2 篇＋送客製 AI 解答</text>
          <rect x="128" y="1312" width="824" height="84" fill="#FF4F00"/>
          <text x="540" y="1366" text-anchor="middle" font-family="monospace" font-size="36" font-weight="900" fill="#0D0D0F">LEARNAIASIA.COM // LINK IN BIO</text>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <rect width="1080" height="1920" fill="#0D0D0F"/>
  <rect x="44" y="180" width="992" height="1480" fill="none" stroke="#27272A" stroke-width="2"/>
  <rect x="44" y="180" width="992" height="10" fill="{theme['accent']}"/>
  <text x="84" y="256" font-family="monospace" font-size="28" font-weight="800" fill="#FFFFFF">LEARN AI ASIA</text>
  <text x="996" y="256" text-anchor="end" font-family="monospace" font-size="26" font-weight="700" fill="#8E8E93">0{frame_idx} / 03</text>
  {body}
  <text x="540" y="1620" text-anchor="middle" font-family="monospace" font-size="24" font-weight="700" fill="#71717A">LEARN AI ASIA // DAILY 08:00 HKT AI PLAYBOOK</text>
</svg>"""


def find_existing_reel_path(lesson_id: int) -> str:
    """Locate an existing valid 9:16 Reel MP4 across persistent cache and built-in static/social/reels/."""
    if not lesson_id:
        return ""
    fname = f"lesson-{lesson_id}-reel.mp4"
    candidates = [
        os.path.join(get_social_storage_dir(), "reels", fname),
        os.path.join(STATIC_SOCIAL_DIR, "reels", fname),
    ]
    for p in candidates:
        if os.path.isfile(p) and os.path.getsize(p) > 10_000:
            return p
    return ""


def generate_reel_mp4_for_lesson(lesson_row) -> str:
    """
    Ensure a Meta-compliant 1080x1920 (9:16) 12-second H.264/AAC MP4 Reel exists for `lesson_row`.
    - Returns `/static/social/reels/lesson-{id}-reel.mp4` if pre-baked OR freshly rendered via ffmpeg.
    - Returns `""` cleanly if ffmpeg/rsvg-convert aren't installed locally.
    """
    lesson = dict(lesson_row)
    lid = int(lesson.get("id") or 0)
    if not lid:
        return ""
    existing = find_existing_reel_path(lid)
    if existing:
        return f"/static/social/reels/lesson-{lid}-reel.mp4"

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return ""

    out_dir = os.path.join(get_social_storage_dir(), "reels")
    os.makedirs(out_dir, exist_ok=True)
    mp4_path = os.path.join(out_dir, f"lesson-{lid}-reel.mp4")
    tmp_dir = os.path.join(out_dir, f"_tmp_reel_{lid}")
    os.makedirs(tmp_dir, exist_ok=True)

    theme = TOOL_THEMES.get((lesson.get("ai_tool") or "chatgpt").lower(), TOOL_THEMES["chatgpt"])
    png_frames = []
    try:
        for idx in (1, 2, 3):
            svg_p = os.path.join(tmp_dir, f"f{idx}.svg")
            png_p = os.path.join(tmp_dir, f"f{idx}.png")
            with open(svg_p, "w", encoding="utf-8") as f:
                f.write(_render_reel_frame_svg(lesson, theme, idx))
            if not _svg_to_png(svg_p, png_p, width=1080, height=1920):
                return ""
            png_frames.append(png_p)

        # Assemble 12s (4s per slide) 1080x1920 H.264 + soft ambient AAC audio track (+faststart for IG Reels)
        cmd = [
            ffmpeg_bin,
            "-y",
            "-loop", "1", "-t", "4", "-i", png_frames[0],
            "-loop", "1", "-t", "4", "-i", png_frames[1],
            "-loop", "1", "-t", "4", "-i", png_frames[2],
            "-f", "lavfi", "-t", "12", "-i", "sine=frequency=440:sample_rate=44100",
            "-filter_complex",
            "[0:v]scale=1080:1920,setsar=1,fps=30[v0];"
            "[1:v]scale=1080:1920,setsar=1,fps=30[v1];"
            "[2:v]scale=1080:1920,setsar=1,fps=30[v2];"
            "[v0][v1][v2]concat=n=3:v=1:a=0[v];"
            "[3:a]volume=0.04,afade=t=in:st=0:d=0.6,afade=t=out:st=11:d=1[a]",
            "-map", "[v]",
            "-map", "[a]",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            "-shortest",
            mp4_path,
        ]
        subprocess.run(cmd, check=True, timeout=60, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.isfile(mp4_path) and os.path.getsize(mp4_path) > 10_000:
            return f"/static/social/reels/lesson-{lid}-reel.mp4"
    except Exception:
        return ""
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    return ""


def generate_ig_carousel_for_lesson(lesson_row) -> list:
    """
    Generate 3-slide 1080x1350 carousel assets (SVG + PNG + Meta-compliant JPEG) for a lesson.
    Returns list of dicts: [{"slide": 1, "svg": "...", "png": "...", "jpg": "..."}, ...]
    """
    out_dir = get_social_storage_dir()
    os.makedirs(out_dir, exist_ok=True)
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
        svg_file = os.path.join(out_dir, f"{base}.svg")
        png_file = os.path.join(out_dir, f"{base}.png")
        jpg_file = os.path.join(out_dir, f"{base}.jpg")
        with open(svg_file, "w", encoding="utf-8") as f:
            f.write(svg_content)
        has_png = _svg_to_png(svg_file, png_file, width=1080, height=1350)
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
