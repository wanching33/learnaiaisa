/* ============================================================================
   Learn AI Asia — Reusable ArticleCover Component (Swiss Technical Brutalism)
   7:3 Typography-First Layout · Dynamic Props · Auto AI Color Coding
   Generic 01 -> 02 -> 03 Vertical Schematic · Zero Hardcoded Post Content
   Zero Drop-Shadows · Zero Gradients · Zero System Emojis
   ============================================================================ */
(function (global) {
  "use strict";

  const DEFAULT_ACCENT = "#FF4F00";

  // 3. Dynamic AI Color Coding System
  const AI_TOOL_THEMES = {
    "meta muse": { label: "Meta Muse", accent: "#00D2FF", defaultCategory: "VISION AI" },
    muse: { label: "Meta Muse", accent: "#00D2FF", defaultCategory: "VISION AI" },
    claude: { label: "Claude", accent: "#D97757", defaultCategory: "CODE & TEXT" },
    gemini: { label: "Gemini", accent: "#38BDF8", defaultCategory: "MULTIMODAL" },
    chatgpt: { label: "ChatGPT", accent: "#10A37F", defaultCategory: "AGENT & API" },
    openai: { label: "OpenAI", accent: "#10A37F", defaultCategory: "AGENT & API" },
    "openai / chatgpt": { label: "ChatGPT", accent: "#10A37F", defaultCategory: "AGENT & API" },
    antigravity: { label: "Antigravity", accent: "#8B5CF6", defaultCategory: "AI IDE" },
    "google antigravity": { label: "Antigravity", accent: "#8B5CF6", defaultCategory: "AI IDE" },
  };

  // 4. Unified Geometric SVG Technical Icons (viewBox 0 0 24 24, strokeWidth 1.5, sharp square/miter)
  const STEP_ICONS = {
    chart:
      '<path d="M3 20h18M6 20v-6h3v6M11 20V8h3v12M16 20v-9h3v9"/><rect x="11" y="4" width="3" height="2" fill="var(--ac-accent)" stroke="none"/>',
    code:
      '<path d="M8 7L3 12l5 5M16 7l5 5-5 5M13.5 5l-3 14"/>',
    image:
      '<rect x="3" y="4" width="18" height="16"/><path d="M3 16l5-5 4 4 3-3 6 4"/><rect x="7" y="8" width="2.5" height="2.5" fill="var(--ac-accent)" stroke="none"/>',
    text:
      '<path d="M4 5h16M4 10h12M4 15h16M4 20h9"/><rect x="16" y="18" width="4" height="2" fill="var(--ac-accent)" stroke="none"/>',
    api:
      '<rect x="3" y="4" width="6" height="6"/><rect x="15" y="14" width="6" height="6"/><path d="M9 7h6v7M6 10v7h9"/><rect x="16.5" y="5.5" width="3" height="3" fill="var(--ac-accent)" stroke="none"/>',
    workflow:
      '<rect x="4" y="3" width="16" height="5"/><rect x="4" y="16" width="16" height="5"/><path d="M12 8v8M9 13l3 3 3-3"/><rect x="16.5" y="4.5" width="2" height="2" fill="var(--ac-accent)" stroke="none"/>',
  };

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function resolveToolTheme(aiTool) {
    const key = String(aiTool || "").trim().toLowerCase();
    if (AI_TOOL_THEMES[key]) return AI_TOOL_THEMES[key];
    for (const k in AI_TOOL_THEMES) {
      if (key.includes(k)) return AI_TOOL_THEMES[k];
    }
    return {
      label: aiTool ? String(aiTool) : "AI Tool",
      accent: DEFAULT_ACCENT,
      defaultCategory: "AUTOMATION",
    };
  }

  function renderStepIcon(iconType) {
    const key = String(iconType || "workflow").toLowerCase();
    const body = STEP_ICONS[key] || STEP_ICONS.workflow;
    return (
      '<svg class="ac-step-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">' +
      body +
      "</svg>"
    );
  }

  function inferIconType(text, idx) {
    const s = String(text || "").toLowerCase();
    if (/chart|excel|sql|csv|data|budget|finance|數據|数据|報表|报表|預算|预算|對帳|对账|儲錢|储钱|格價|格价|開支|开支/.test(s)) return "chart";
    if (/code|debug|script|formula|prompt|sql|程式|程序|指令|公式|代碼|代码|沙盒|sandbox|claude\.md/.test(s)) return "code";
    if (/image|vision|photo|slide|design|screenshot|圖|图|截圖|截图|視覺|视觉|照片|簡報|简报|海報|海报/.test(s)) return "image";
    if (/api|agent|automate|sync|webhook|schedule|自動|自动|代理|串聯|串联|排程|行程|路線|路线/.test(s)) return "api";
    if (/write|email|summary|translate|doc|pdf|contract|寫|写|電郵|电邮|合約|合约|摘要|翻譯|翻译|批改|文章/.test(s)) return "text";
    const fallbacks = ["text", "api", "workflow"];
    return fallbacks[idx % fallbacks.length];
  }

  function smartTrim(str, maxLen, isEn, addEllipsis) {
    const s = String(str || "").trim();
    if (s.length <= maxLen) return s;
    if (isEn) {
      const cut = s.slice(0, maxLen);
      const lastSpace = cut.lastIndexOf(" ");
      const clean = lastSpace >= Math.floor(maxLen * 0.55) ? cut.slice(0, lastSpace) : cut;
      return clean.replace(/[\s,;:\-–—]+$/, "") + (addEllipsis ? "…" : "");
    }
    // Avoid slicing mid-ASCII word inside CJK text (e.g. "Excel" -> "Ex", "App" -> "Ap")
    let idx = maxLen;
    if (/[A-Za-z0-9]/.test(s[idx - 1] || "") && /[A-Za-z0-9]/.test(s[idx] || "")) {
      let wordEnd = idx;
      while (wordEnd < s.length && /[A-Za-z0-9]/.test(s[wordEnd])) wordEnd++;
      if (wordEnd <= maxLen + 4) {
        idx = wordEnd;
      } else {
        while (idx > 2 && /[A-Za-z0-9]/.test(s[idx - 1])) idx--;
      }
    }
    const trimmed = s.slice(0, idx).replace(/[\s／/，,：:；;、]+$/, "");
    return trimmed + (addEllipsis && idx < s.length ? "…" : "");
  }

  function shortenStepLabel(rawStep, lang, idx) {
    const fallbackZh = ["輸入需求", "結構處理", "即時輸出"];
    const fallbackSc = ["输入需求", "结构处理", "即时输出"];
    const fallbackEn = ["INPUT SPEC", "AI PROCESS", "OUTPUT"];
    let s = String(rawStep || "").trim();
    if (!s) {
      return lang === "en" ? fallbackEn[idx % 3] : lang === "sc" ? fallbackSc[idx % 3] : fallbackZh[idx % 3];
    }
    // Strip leading step numbering ("第 1 步：", "Step 1:", "1. ")
    s = s.replace(/^(?:第\s*[1-9一二三四五]\s*步|Step\s*\d+|\d+[\.\)])\s*[:：\-\s]*/i, "").trim();
    // Take crisp core phrase before punctuation
    const head = s.split(/[，,。；;（(：:]/)[0].trim() || s;
    if (lang === "en") {
      const words = head.split(/\s+/).slice(0, 3).join(" ");
      return smartTrim(words, 16, true, true).toUpperCase();
    }
    return smartTrim(head, 7, false, false);
  }

  function splitHeadlineAndSubtitle(rawTitle, rawSummary, lang) {
    const title = String(rawTitle || "").trim();
    const summary = String(rawSummary || "").trim();
    if (!title) {
      return {
        headline: lang === "en" ? "AI Practical Playbook" : lang === "sc" ? "AI 实战工作流" : "AI 實戰工作流",
        subtitle: smartTrim(summary, 26, lang === "en", true),
      };
    }

    // Split on explicit separators (！ / ! / ： / : / ｜ / | / —)
    const parts = title
      .split(/[！!：:｜|—]+/)
      .map((p) => p.trim())
      .filter(Boolean);

    if (parts.length >= 2) {
      if (lang === "en") {
        const h = smartTrim(parts[0], 28, true, false);
        const sub = smartTrim(parts[1], 42, true, true);
        return { headline: h, subtitle: sub };
      }
      const h = smartTrim(parts[0], 13, false, false);
      const sub = smartTrim(parts[1], 22, false, true);
      return { headline: h, subtitle: sub };
    }

    if (lang === "en") {
      const words = title.split(/\s+/);
      if (words.length <= 4) {
        return { headline: title, subtitle: smartTrim(summary, 42, true, true) };
      }
      return {
        headline: words.slice(0, 4).join(" "),
        subtitle: smartTrim(words.slice(4).join(" "), 42, true, true),
      };
    }

    if (title.length <= 12) {
      return {
        headline: title,
        subtitle: summary ? smartTrim(summary, 22, false, true) : "實戰步驟與即抄指令",
      };
    }
    const h = smartTrim(title, 11, false, false);
    const rest = title.slice(h.length).replace(/^[\s，,：:！!｜|]+/, "");
    return {
      headline: h,
      subtitle: smartTrim(rest || summary, 22, false, true),
    };
  }

  function extractHighlight(rawSummary, tips, lang) {
    const firstTip = Array.isArray(tips) && tips[0] ? String(tips[0]).trim() : "";
    const base = String(rawSummary || firstTip || "").replace(/\s+/g, " ").trim();
    if (!base) {
      return lang === "en" ? "Ready-to-copy prompt & 3-step workflow" : lang === "sc" ? "即抄指令与三步实操流程" : "即抄指令與三步實操流程";
    }
    const maxLen = lang === "en" ? 56 : 26;
    const firstSentence = base.split(/[。！？!?\.](?:\s|$)/)[0].trim() || base;
    if (firstSentence.length <= maxLen) return firstSentence;
    return firstSentence.slice(0, maxLen - 1).trim() + "…";
  }

  /**
   * Core Reusable Component: ArticleCover.render(props)
   *
   * Props:
   * - aiTool: string ("Meta Muse", "Claude", "Gemini", "ChatGPT", "Antigravity", ...)
   * - category?: string (e.g. "VISION AI", "CODE & TEXT", "AUTOMATION", "AI IDE")
   * - headline: string (large primary title, ~8-12 CJK chars)
   * - subtitle?: string (high-contrast subtitle, defaults to #FF4F00 or tool accent)
   * - highlight?: string (bottom feature highlight box text)
   * - issueDate?: string (JetBrains Mono metadata)
   * - readTime?: string (JetBrains Mono metadata)
   * - steps?: Array<{ label: string, iconType?: "chart"|"code"|"image"|"text"|"api"|"workflow" }> (max 3)
   * - subtitleAccent?: "orange" | "tool" (default "orange" -> #FF4F00, or "tool" -> AI accent)
   * - size?: "card" | "hero" | "lead" | "modal"
   * - className?: string
   */
  function render(props) {
    const p = props || {};
    const theme = resolveToolTheme(p.aiTool);
    const accent = p.accentColor || theme.accent || DEFAULT_ACCENT;
    const subtitleColor = p.subtitleAccent === "tool" ? accent : DEFAULT_ACCENT;
    const category = String(p.category || theme.defaultCategory || "AUTOMATION").toUpperCase();
    const headline = String(p.headline || "AI Workflow").trim();
    const subtitle = String(p.subtitle || "").trim();
    const highlight = String(p.highlight || "").trim();
    const issueDate = String(p.issueDate || "").trim();
    const readTime = String(p.readTime || "").trim();
    const sizeCls = p.size ? " ac-size-" + esc(p.size) : "";
    const extraCls = p.className ? " " + esc(p.className) : "";

    const rawSteps = Array.isArray(p.steps) && p.steps.length
      ? p.steps.slice(0, 3)
      : [
          { label: "INPUT", iconType: "text" },
          { label: "PROCESS", iconType: "api" },
          { label: "OUTPUT", iconType: "workflow" },
        ];

    const stepsHtml = rawSteps
      .map((st, idx) => {
        const num = "0" + (idx + 1);
        const isLast = idx === rawSteps.length - 1;
        const connector = isLast
          ? ""
          : '<div class="ac-step-arrow" aria-hidden="true">' +
            '<svg viewBox="0 0 12 16" fill="none" stroke="currentColor" stroke-width="1.2">' +
            '<line x1="6" y1="0" x2="6" y2="12" stroke-dasharray="2 2"/>' +
            '<path d="M3 9.5L6 13L9 9.5"/>' +
            "</svg>" +
            "</div>";

        return (
          '<div class="ac-step-node' + (isLast ? " ac-step-final" : "") + '">' +
            '<div class="ac-step-icon">' + renderStepIcon(st.iconType) + "</div>" +
            '<div class="ac-step-meta">' +
              '<span class="ac-step-num">' + num + "</span>" +
              '<span class="ac-step-label">' + esc(st.label || ("STEP " + num)) + "</span>" +
            "</div>" +
          "</div>" +
          connector
        );
      })
      .join("");

    const metaBits = [];
    if (issueDate) metaBits.push('<span class="ac-meta-item">' + esc(issueDate) + "</span>");
    if (readTime) metaBits.push('<span class="ac-meta-item">' + esc(readTime) + "</span>");

    return (
      '<div class="article-cover' + sizeCls + extraCls + '" style="--ac-accent:' + esc(accent) + '; --ac-sub:' + esc(subtitleColor) + ';" role="img" aria-label="' + esc(headline) + '">' +
        // 4-Corner Calibration Crosshair Marks (+)
        '<span class="ac-crosshair ac-ch-tl" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-tr" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-bl" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-br" aria-hidden="true">+</span>' +

        '<div class="ac-grid">' +
          // LEFT 70%: Typography-First Editorial Core
          '<div class="ac-left">' +
            '<div class="ac-top-meta">' +
              '<span class="ac-tool-badge">' +
                '<span class="ac-tool-dot"></span>' +
                '<span>' + esc(theme.label) + "</span>" +
              "</span>" +
              '<span class="ac-cat-tag">[' + esc(category) + "]</span>" +
              (metaBits.length ? '<span class="ac-meta-right">' + metaBits.join('<span class="ac-meta-sep">/</span>') + "</span>" : "") +
            "</div>" +

            '<div class="ac-typo-block">' +
              '<div class="ac-headline">' + esc(headline) + "</div>" +
              (subtitle ? '<div class="ac-subtitle">' + esc(subtitle) + "</div>" : "") +
            "</div>" +

            '<div class="ac-bottom">' +
              (highlight
                ? '<div class="ac-highlight">' +
                    '<span class="ac-highlight-dot"></span>' +
                    '<span class="ac-highlight-text">' + esc(highlight) + "</span>" +
                  "</div>"
                : "") +
              '<div class="ac-brand">Learn AI Asia · learnaiasia.com</div>' +
            "</div>" +
          "</div>" +

          // RIGHT 30%: Compact 01 -> 02 -> 03 Vertical Technical Schematic
          '<div class="ac-right">' +
            '<div class="ac-schematic-head">' +
              '<span class="ac-schematic-title">FLOW // 01–0' + rawSteps.length + "</span>" +
              '<span class="ac-schematic-dot"></span>' +
            "</div>" +
            '<div class="ac-steps">' + stepsHtml + "</div>" +
          "</div>" +
        "</div>" +
      "</div>"
    );
  }

  /**
   * Build dynamic props from any Learn AI Asia lesson or draft object (trilingual ZH / SC / EN).
   */
  function buildPropsFromLesson(lesson, lang, overrides) {
    const l = lesson || {};
    const activeLang = lang === "en" ? "en" : lang === "sc" ? "sc" : "zh";
    const pick = (base) => {
      if (activeLang === "en") return l[base + "_en"] ?? l[base + "_zh"] ?? "";
      if (activeLang === "sc") return l[base + "_sc"] ?? l[base + "_zh"] ?? "";
      return l[base + "_zh"] ?? "";
    };

    const rawTitle = pick("title");
    const rawSummary = pick("summary");
    const rawSteps = pick("steps");
    const coverSteps = pick("cover_steps");
    const rawTips = pick("tips");
    const stepsArr = Array.isArray(rawSteps) && rawSteps.length
      ? rawSteps
      : Array.isArray(coverSteps) && coverSteps.length
        ? coverSteps
        : [];
    const split = splitHeadlineAndSubtitle(rawTitle, rawSummary, activeLang);

    // Build 3 dynamic steps from lesson steps (or contextual fallback from title/summary)
    const steps = [0, 1, 2].map((idx) => {
      const stepSource = stepsArr[idx] || "";
      const label = shortenStepLabel(stepSource, activeLang, idx);
      const iconType = inferIconType((stepSource || rawTitle || "") + " " + (l.topic_key || ""), idx);
      return { label: label, iconType: iconType };
    });

    const theme = resolveToolTheme(l.ai_tool);
    let category = theme.defaultCategory;
    if (l.content_track === "life") {
      category = "LIFE AI";
    }

    const readMin = l.read_minutes || 3;
    const readTime = activeLang === "en" ? readMin + " MIN" : readMin + "M";

    return Object.assign(
      {
        aiTool: l.ai_tool || "chatgpt",
        category: category,
        headline: split.headline,
        subtitle: split.subtitle,
        highlight: extractHighlight(rawSummary, rawTips, activeLang),
        issueDate: l.published_date || l.collected_date_hkt || "",
        readTime: readTime,
        steps: steps,
        subtitleAccent: "orange",
      },
      overrides || {}
    );
  }

  function fromLesson(lesson, lang, overrides) {
    return render(buildPropsFromLesson(lesson, lang, overrides));
  }

  global.ArticleCover = {
    AI_TOOL_THEMES: AI_TOOL_THEMES,
    STEP_ICONS: STEP_ICONS,
    resolveToolTheme: resolveToolTheme,
    buildPropsFromLesson: buildPropsFromLesson,
    render: render,
    fromLesson: fromLesson,
  };
})(window);
