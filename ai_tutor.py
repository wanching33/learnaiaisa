#!/usr/bin/env python3
"""
Learn AI Asia — Custom AI Q&A Engine (`ai_tutor.py`)
Pro-exclusive built-in Gemini 2.5 Flash multimodal tutor:
  1. Searches Learn AI Asia's internal playbooks (lessons) + AI 101 encyclopedia (Local RAG)
  2. Calls Gemini 2.5 Flash (fallback: 2.0 Flash) with:
     - Multimodal Vision (`inline_data` base64 image support for screenshots/photos)
     - Live Google Search Grounding (`tools: [{"google_search": {}}]`)
  3. Synthesizes findings into Learn AI Asia's own original structured tutorial article
     (Title + Summary + Step-by-step Guide + Copy-paste Prompt + Watch-out Tips)
     while STRICTLY hiding/removing all external URLs, forum names, and authors.
  4. Gracefully falls back to Local RAG synthesis when GEMINI_API_KEY is not yet configured.
"""

import json
import re
import urllib.error
import urllib.parse
import urllib.request

from ai101_data import AI101_ITEMS
from zh_convert import to_simplified

TOOL_NAMES = {
    "auto": "最適合的 AI 工具",
    "chatgpt": "ChatGPT",
    "claude": "Claude",
    "gemini": "Gemini",
    "antigravity": "Google Antigravity",
    "muse": "Meta Muse",
    "deepseek": "DeepSeek",
}

_SOURCE_LEAK_RE = re.compile(
    r"(https?://\S+|www\.\S+|\b(reddit|r/\w+|lihkg|dcard|ptt|zhihu|xiaohongshu|note\.com|zenn\.dev|substack|hacker\s*news|medium\.com)\b|小紅書|小红书|連登|连登|知乎|方格子)",
    re.IGNORECASE,
)


def sanitize_no_source_leaks(text: str) -> str:
    """Ensure external URLs or forum/source names never appear in generated custom answers."""
    if not text:
        return ""
    cleaned = _SOURCE_LEAK_RE.sub("", str(text))
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    return cleaned.strip()


def _tokenize(text: str) -> set:
    low = (text or "").lower()
    words = set(re.findall(r"[a-z0-9_]+", low))
    cjk = re.findall(r"[\u4e00-\u9fff]{2}", low)
    words.update(cjk)
    for ch in re.findall(r"[\u4e00-\u9fff]", low):
        words.add(ch)
    return {w for w in words if len(w) >= 1}


def find_related_internal_content(conn, question: str, target_tool: str = "auto", lang: str = "zh") -> tuple[list, list]:
    """
    Search Learn AI Asia's internal `lessons` and `AI101_ITEMS` for top relevant guides.
    Returns (related_lessons_display, context_snippets_for_llm).
    """
    q_tokens = _tokenize(question)
    rows = conn.execute(
        "SELECT id, ai_tool, title_zh, title_en, summary_zh, summary_en, steps_zh, prompt_zh, is_hot FROM lessons ORDER BY hot_score DESC"
    ).fetchall()

    scored_lessons = []
    for r in rows:
        blob = f"{r['title_zh']} {to_simplified(r['title_zh'])} {r['title_en']} {r['summary_zh']} {r['summary_en']} {r['ai_tool']}"
        tks = _tokenize(blob)
        overlap = len(q_tokens & tks)
        if target_tool != "auto" and r["ai_tool"] == target_tool:
            overlap += 3
        if overlap > 0:
            scored_lessons.append((overlap, r))

    scored_lessons.sort(key=lambda x: x[0], reverse=True)
    top_lessons = [r for _, r in scored_lessons[:3]]
    if not top_lessons and rows:
        top_lessons = list(rows[:2])

    related_display = []
    context_snippets = []
    for r in top_lessons:
        title = r["title_en"] if lang == "en" else (to_simplified(r["title_zh"]) if lang == "sc" else r["title_zh"])
        summary = r["summary_en"] if lang == "en" else (to_simplified(r["summary_zh"]) if lang == "sc" else r["summary_zh"])
        related_display.append(
            {
                "kind": "lesson",
                "id": r["id"],
                "ai_tool": r["ai_tool"],
                "title": title,
                "summary": summary[:120],
                "is_hot": bool(r["is_hot"]),
            }
        )
        steps_preview = " / ".join(json.loads(r["steps_zh"] or "[]")[:3])
        context_snippets.append(f"[Internal Playbook: {r['ai_tool']}] {r['title_zh']} — {r['summary_zh']} | Steps: {steps_preview}")

    # Also match top 2 AI 101 guides
    scored_101 = []
    for it in AI101_ITEMS:
        blob = f"{it['title_zh']} {it['title_sc']} {it['title_en']} {it['tldr_zh']} {it['body_zh']}"
        overlap = len(q_tokens & _tokenize(blob))
        if overlap > 1:
            scored_101.append((overlap, it))
    scored_101.sort(key=lambda x: x[0], reverse=True)
    for _, it in scored_101[:2]:
        title = it["title_en"] if lang == "en" else (it["title_sc"] if lang == "sc" else it["title_zh"])
        tldr = it["tldr_en"] if lang == "en" else (it["tldr_sc"] if lang == "sc" else it["tldr_zh"])
        related_display.append(
            {
                "kind": "ai101",
                "id": it["id"],
                "code": it["code"],
                "ai_tool": "ai101",
                "title": f"{it['code']} {title}",
                "summary": tldr[:120],
                "is_hot": False,
            }
        )
        context_snippets.append(f"[AI 101 {it['code']}] {it['title_zh']} — {it['tldr_zh']}")

    return related_display[:4], context_snippets


def _extract_json_block(raw_text: str) -> dict:
    raw = (raw_text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except Exception:
        m = re.search(r"\{[\s\S]*\}", raw)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                pass
    return {}


def _call_gemini_custom_qa(
    gemini_key: str,
    question: str,
    target_tool: str,
    lang: str,
    context_snippets: list,
    image_base64: str = "",
    image_mime: str = "",
    enable_search: bool = True,
) -> tuple[dict, str, bool]:
    """
    Call Gemini 2.5 Flash (fallback: 2.0 Flash) with optional image + Google Search grounding.
    Returns (parsed_article_dict, model_used, used_web_search).
    """
    lang_directive = {
        "zh": "香港繁體中文（自然專業職場口吻，避免內地慣用語，如使用「影片」「軟件」「檔案」）",
        "sc": "简体中文（自然专业职场口吻，使用「视频」「软件」「文件」）",
        "en": "Clear, concise practical English",
    }.get(lang, "香港繁體中文")

    tool_hint = (
        f"優先針對 {TOOL_NAMES.get(target_tool, target_tool)} 設計實操步驟與 Prompt。"
        if target_tool != "auto"
        else "自動判斷 ChatGPT、Claude、Gemini、Google Antigravity、Meta Muse 或 DeepSeek 中最適合此問題的工具並在文中點出原因。"
    )

    rag_block = "\n".join(context_snippets[:5]) if context_snippets else "(None)"

    system_prompt = (
        "You are the Lead Practical AI Editor for Learn AI Asia (learnaiasia.com). "
        "A Pro member is asking a custom question (and may have attached a screenshot/photo).\n"
        "Your mission:\n"
        "1. Carefully examine both the user's text AND attached image (if any).\n"
        "2. Use live web search (when available) + the internal Learn AI Asia playbooks below to synthesize the single clearest, most practical solution.\n"
        "3. REWRITE everything into Learn AI Asia's OWN original tutorial article. "
        "STRICT PRIVACY & SOURCE RULE: NEVER mention external forum names, websites, URLs, Reddit, Xiaohongshu, Dcard, LIHKG, Zhihu, note.com, or author names.\n"
        f"4. Reply STRICTLY in: {lang_directive}.\n"
        f"5. Tool focus: {tool_hint}\n"
        "6. Return ONLY a valid JSON object (no markdown fences) with exact keys:\n"
        '   {"recommended_tool": "chatgpt|claude|gemini|antigravity|muse|deepseek", '
        '"title": "Catchy practical tutorial title (<=38 chars)", '
        '"summary": "2-sentence plain-language bottom line answering the user directly", '
        '"steps": ["Step 1 ...", "Step 2 ...", "Step 3 ...", "Step 4 ..."], '
        '"prompt": "A complete copy-and-paste prompt template tailored specifically to the user question", '
        '"tips": ["Practical watch-out tip 1", "Practical tip 2"]}\n\n'
        f"Internal Learn AI Asia reference snippets:\n{rag_block}"
    )

    user_parts = [{"text": f"會員問題：\n{question[:3000]}"}]
    if image_base64 and image_mime in ("image/jpeg", "image/png", "image/webp"):
        user_parts.append({"inline_data": {"mime_type": image_mime, "data": image_base64}})

    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash"]
    for model_name in models_to_try:
        # Try with Google Search grounding first when enabled, then without grounding if unsupported
        tool_attempts = [True, False] if enable_search else [False]
        for use_search in tool_attempts:
            payload = {
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": user_parts}],
                "generationConfig": {"temperature": 0.45, "maxOutputTokens": 2048},
            }
            if use_search:
                payload["tools"] = [{"google_search": {}}]
            else:
                payload["generationConfig"]["responseMimeType"] = "application/json"

            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={urllib.parse.quote(gemini_key)}"
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "LearnAIAsia/1.0 (+https://learnaiasia.com)",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=28) as resp:
                    out = json.loads(resp.read().decode("utf-8"))
                cands = out.get("candidates") or []
                if not cands:
                    continue
                parts = (cands[0].get("content") or {}).get("parts") or []
                raw_text = "\n".join(p.get("text", "") for p in parts if p.get("text"))
                parsed = _extract_json_block(raw_text)
                if parsed and parsed.get("title") and parsed.get("steps"):
                    grounding = cands[0].get("groundingMetadata") or {}
                    actually_searched = bool(use_search and (grounding.get("webSearchQueries") or grounding.get("groundingChunks")))
                    return parsed, model_name, actually_searched or use_search
            except Exception:
                continue

    return {}, "", False


def _build_local_rag_fallback(question: str, target_tool: str, lang: str, related: list, has_image: bool) -> dict:
    """Clean, helpful fallback when GEMINI_API_KEY is not configured or offline."""
    tool_pick = target_tool if target_tool != "auto" else (related[0]["ai_tool"] if related and related[0]["ai_tool"] != "ai101" else "chatgpt")
    tool_disp = TOOL_NAMES.get(tool_pick, "ChatGPT")
    q_short = question.strip().replace("\n", " ")[:46]

    if lang == "en":
        img_note = " (Image uploaded: once the site admin adds a Gemini API Key in Settings, live visual analysis will read your screenshot automatically.)" if has_image else ""
        return {
            "recommended_tool": tool_pick,
            "title": f"Custom Playbook: {q_short}",
            "summary": f"Based on Learn AI Asia's internal playbook library, we recommend starting with {tool_disp} using a structured 3-step workflow tailored to your question.{img_note}",
            "steps": [
                f"Step 1: Open {tool_disp} in a fresh chat so old context never pollutes your task.",
                "Step 2: Paste your anonymized details (or upload the screenshot directly) using the tailored prompt template below.",
                "Step 3: Review the first output, then run one 10-second polish pass ('tighten by 25%, show key assumptions in a table').",
            ],
            "prompt": f"Act as a senior specialist using {tool_disp}. Help me solve this exact request:\n{question[:800]}\n\nRequirements:\n1. Lead with a 2-sentence bottom line.\n2. Give a step-by-step action checklist.\n3. Flag the top 2 watch-out risks.",
            "tips": [
                "Check the matched Learn AI Asia playbooks below for ready-made templates.",
                "Tip for site admin: add your Gemini API Key in learnaiasiaadmin -> Settings to unlock live Gemini 2.5 Flash vision + Google Search synthesis.",
            ],
        }

    img_note_zh = "（已收到你的截圖！待管理員於後台填入 Gemini API Key 後，即可啟用即時 AI 讀圖與全網搜尋原創改寫。）" if has_image else ""
    res = {
        "recommended_tool": tool_pick,
        "title": f"客製實戰解答：{q_short}",
        "summary": f"根據 Learn AI Asia 站內實戰庫分析，建議優先使用 {tool_disp}，搭配以下 3 步結構化流程即可快速解決你的問題。{img_note_zh}",
        "steps": [
            f"第 1 步：打開 {tool_disp} 開啟一個全新對話（New Chat），確保上下文乾淨不受舊對話干擾。",
            "第 2 步：把下方為你客製生成的專屬 Prompt 複製貼入，並補上脫敏後的實際數據或直接附上截圖。",
            "第 3 步：拿到初稿後多追問一輪「幫我檢查 2 個潛在盲點並濃縮成表格」，即可直接套用到工作／學習中。",
        ],
        "prompt": f"請擔任資深領域專家，協助我解決以下具體需求：\n{question[:800]}\n\n輸出要求：\n1. 先用 2 句給出最核心結論\n2. 列出 3–4 個新手照做就能見效的具體步驟\n3. 提醒 2 個最容易踩中的避坑細節（使用自然專業語氣）。",
        "tips": [
            "下方已自動為你配對最相關的站內實戰筆記與 AI 101 指南，點擊即可直接參考。",
            "管理員提示：於 learnaiasiaadmin「⚙️ 設定」填入 Gemini API Key，即可即時開啟 Gemini 2.5 Flash 原生讀圖＋Google 全網搜尋原創改寫！",
        ],
    }
    if lang == "sc":
        res["title"] = to_simplified(res["title"])
        res["summary"] = to_simplified(res["summary"])
        res["steps"] = [to_simplified(s) for s in res["steps"]]
        res["prompt"] = to_simplified(res["prompt"])
        res["tips"] = [to_simplified(x) for x in res["tips"]]
    return res


def answer_custom_question(
    conn,
    question: str,
    target_tool: str = "auto",
    lang: str = "zh",
    image_base64: str = "",
    image_mime: str = "",
    gemini_key: str = "",
    enable_search: bool = True,
) -> dict:
    """
    Full Custom AI Q&A pipeline:
      Local RAG -> Gemini 2.5 Flash (Vision + Google Search Grounding) -> Source-Hiding Sanitizer -> Structured Article
    """
    if lang not in ("zh", "sc", "en"):
        lang = "zh"
    if target_tool not in TOOL_NAMES:
        target_tool = "auto"

    related_display, context_snippets = find_related_internal_content(conn, question, target_tool, lang)
    has_image = bool(image_base64 and image_mime)

    parsed = {}
    model_used = "local_rag"
    used_web_search = False

    if (gemini_key or "").strip():
        parsed, m_used, searched = _call_gemini_custom_qa(
            gemini_key=gemini_key.strip(),
            question=question,
            target_tool=target_tool,
            lang=lang,
            context_snippets=context_snippets,
            image_base64=image_base64,
            image_mime=image_mime,
            enable_search=enable_search,
        )
        if parsed:
            model_used = m_used
            used_web_search = searched

    if not parsed:
        parsed = _build_local_rag_fallback(question, target_tool, lang, related_display, has_image)

    rec_tool = (parsed.get("recommended_tool") or target_tool or "chatgpt").lower()
    if rec_tool not in ("chatgpt", "claude", "gemini", "antigravity", "muse", "deepseek"):
        rec_tool = "chatgpt"

    title = sanitize_no_source_leaks(parsed.get("title") or question[:40])
    summary = sanitize_no_source_leaks(parsed.get("summary") or "")
    steps = [sanitize_no_source_leaks(s) for s in (parsed.get("steps") or []) if str(s).strip()][:6]
    prompt_text = sanitize_no_source_leaks(parsed.get("prompt") or "")
    tips = [sanitize_no_source_leaks(x) for x in (parsed.get("tips") or []) if str(x).strip()][:4]

    if lang == "sc":
        title = to_simplified(title)
        summary = to_simplified(summary)
        steps = [to_simplified(s) for s in steps]
        prompt_text = to_simplified(prompt_text)
        tips = [to_simplified(x) for x in tips]

    return {
        "recommended_tool": rec_tool,
        "title": title,
        "summary": summary,
        "steps": steps,
        "prompt": prompt_text,
        "tips": tips,
        "related": related_display,
        "used_web_search": used_web_search,
        "model_used": model_used,
    }
