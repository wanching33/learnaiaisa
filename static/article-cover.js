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

  // Semantic 3-4 char action distiller for generic dynamic steps (zero awkward mid-sentence chopping)
  const STEP_ACTION_RULES = [
    { re: /截圖|截图|圖片|图片|拍照|相片|收據|收据|image|screenshot|photo|receipt/i, zh: "匯入圖片", sc: "导入图片", en: "LOAD IMAGE", icon: "image" },
    { re: /excel|csv|表格|報表|报表|數據|数据|對帳|对账|開支|开支|預算|预算|記帳|记账|sheet|data|budget|ledger/i, zh: "整理數據", sc: "整理数据", en: "CLEAN DATA", icon: "chart" },
    { re: /行程|路線|路线|旅遊|旅游|景點|景点|交通|trip|route|travel|itinerary/i, zh: "規劃路線", sc: "规划路线", en: "MAP ROUTE", icon: "api" },
    { re: /合約|合约|條款|条款|風險|风险|法務|法务|違約|违约|contract|clause|risk|audit/i, zh: "審查風險", sc: "审查风险", en: "AUDIT RISK", icon: "text" },
    { re: /sql|查詢|查询|資料庫|数据库|索引|schema|query/i, zh: "生成查詢", sc: "生成查询", en: "BUILD SQL", icon: "code" },
    { re: /測試|测试|bug|除錯|除错|重構|重构|驗證|验证|驗收|验收|test|debug|refactor|verify/i, zh: "自動測試", sc: "自动测试", en: "AUTO TEST", icon: "code" },
    { re: /原型|ui|設計|设计|介面|界面|版面|簡報|简报|投影片|slide|deck|prototype|layout/i, zh: "生成介面", sc: "生成界面", en: "BUILD UI", icon: "image" },
    { re: /語音|语音|口述|逐字稿|會議|会议|錄音|录音|voice|transcript|meeting/i, zh: "整理重點", sc: "整理重点", en: "DISTILL", icon: "text" },
    { re: /電郵|电邮|信件|催款|回覆|回复|語氣|语气|寫作|写作|批改|email|mail|tone|write|draft/i, zh: "優化文案", sc: "优化文案", en: "REFINE COPY", icon: "text" },
    { re: /pdf|手冊|手册|文件|頁碼|页码|資料|资料|背景|規格|规格|doc|policy|context|spec/i, zh: "輸入資料", sc: "输入资料", en: "INPUT SPEC", icon: "text" },
    { re: /指令|prompt|公式|角色|範本|范本|規則|规则|skill|rule|formula/i, zh: "套用指令", sc: "套用指令", en: "RUN PROMPT", icon: "code" },
    { re: /自動|自动|排程|代理|串聯|串联|沙盒|api|agent|automate|sync|sandbox|workflow/i, zh: "自動執行", sc: "自动执行", en: "AUTO FLOW", icon: "api" },
    { re: /圖表|图表|趨勢|趋势|對比|对比|分析|比較|比较|格價|格价|chart|insight|compare|swot/i, zh: "拆解分析", sc: "拆解分析", en: "ANALYZE", icon: "chart" },
    { re: /測驗|测验|溫習|温习|複習|复习|記憶|记忆|錯題|错题|quiz|flashcard|study|recall/i, zh: "生成測驗", sc: "生成测验", en: "BUILD QUIZ", icon: "text" },
    { re: /匯出|导出|輸出|输出|複製|复制|檢查|检查|完成|落地|清單|清单|export|output|checklist|deliver|ship/i, zh: "輸出成品", sc: "输出成品", en: "EXPORT", icon: "workflow" },
  ];

  function distillStepNode(rawStep, lang, idx, usedLabels) {
    const fbZh = ["輸入需求", "結構處理", "輸出成品"];
    const fbSc = ["输入需求", "结构处理", "输出成品"];
    const fbEn = ["INPUT SPEC", "AI PROCESS", "OUTPUT"];
    const s = String(rawStep || "").trim();

    // If already a concise pre-distilled short label (<= 5 CJK chars or <= 11 EN chars without long sentence punctuation), keep verbatim!
    const cleanDirect = s.replace(/^(?:第\s*[1-9一二三四五]\s*步|Step\s*\d+|\d+[\.\)])\s*[:：\-\s]*/i, "").trim();
    if (cleanDirect && !/[，,。；;：:]/.test(cleanDirect)) {
      if (lang === "en" && cleanDirect.length <= 12) {
        return { label: cleanDirect.toUpperCase(), iconType: inferIconType(cleanDirect, idx) };
      }
      if (lang !== "en" && cleanDirect.length <= 5) {
        return { label: cleanDirect, iconType: inferIconType(cleanDirect, idx) };
      }
    }

    // Match semantic concise 4-char action label without repeating an already used step label
    for (let i = 0; i < STEP_ACTION_RULES.length; i++) {
      const rule = STEP_ACTION_RULES[i];
      if (rule.re.test(s)) {
        const lbl = lang === "en" ? rule.en : lang === "sc" ? rule.sc : rule.zh;
        if (!usedLabels.has(lbl)) {
          usedLabels.add(lbl);
          return { label: lbl, iconType: rule.icon };
        }
      }
    }

    const fallback = lang === "en" ? fbEn[idx % 3] : lang === "sc" ? fbSc[idx % 3] : fbZh[idx % 3];
    usedLabels.add(fallback);
    return { label: fallback, iconType: inferIconType(s, idx) };
  }

  function cleanCompleteClause(text, maxLen, isEn) {
    const s = String(text || "").replace(/\s+/g, " ").trim();
    if (!s) return "";
    if (s.length <= maxLen) return s;
    // Prefer stopping cleanly at a natural clause boundary (no awkward mid-sentence ellipsis!)
    const clauses = isEn
      ? s.split(/(?:[.;!?]|\s+[—–-]\s+|\s*\|\s*|,\s+)/)
      : s.split(/[。！？!?；;，,｜|]/);
    let acc = "";
    for (let i = 0; i < clauses.length; i++) {
      const part = clauses[i].trim();
      if (!part) continue;
      const joined = acc ? (isEn ? acc + ", " + part : acc + "，" + part) : part;
      if (joined.length <= maxLen) {
        acc = joined;
      } else if (!acc) {
        return smartTrim(part, maxLen, isEn, false);
      } else {
        break;
      }
    }
    return acc || smartTrim(s, maxLen, isEn, false);
  }

  function splitHeadlineAndSubtitle(rawTitle, rawSummary, lang) {
    const title = String(rawTitle || "").trim();
    const summary = String(rawSummary || "").trim();
    const isEn = lang === "en";
    if (!title) {
      return {
        headline: isEn ? "AI Practical Playbook" : lang === "sc" ? "AI 实战工作流" : "AI 實戰工作流",
        subtitle: cleanCompleteClause(summary, isEn ? 38 : 18, isEn),
      };
    }

    // Split on explicit separators (！ / ! / ： / : / ｜ / | / —)
    const parts = title
      .split(/[！!：:｜|—]+/)
      .map((p) => p.trim())
      .filter(Boolean);

    if (parts.length >= 2) {
      if (isEn) {
        return {
          headline: smartTrim(parts[0], 26, true, false),
          subtitle: cleanCompleteClause(parts[1], 38, true),
        };
      }
      return {
        headline: smartTrim(parts[0], 12, false, false),
        subtitle: cleanCompleteClause(parts[1], 19, false),
      };
    }

    if (isEn) {
      const words = title.split(/\s+/);
      if (words.length <= 4) {
        return { headline: title, subtitle: cleanCompleteClause(summary, 38, true) };
      }
      return {
        headline: words.slice(0, 4).join(" "),
        subtitle: cleanCompleteClause(words.slice(4).join(" "), 38, true),
      };
    }

    if (title.length <= 12) {
      return {
        headline: title,
        subtitle: cleanCompleteClause(summary, 19, false) || "實戰步驟與即抄指令",
      };
    }
    const h = smartTrim(title, 11, false, false);
    const rest = title.slice(h.length).replace(/^[\s，,：:！!｜|]+/, "");
    return {
      headline: h,
      subtitle: cleanCompleteClause(rest || summary, 19, false),
    };
  }

  function extractHighlight(rawSummary, tips, lang) {
    const isEn = lang === "en";
    const firstTip = Array.isArray(tips) && tips[0] ? String(tips[0]).trim() : "";
    const base = String(rawSummary || firstTip || "").replace(/\s+/g, " ").trim();
    if (!base) {
      return isEn ? "Ready-to-copy prompt & 3-step workflow" : lang === "sc" ? "即抄指令与三步实操流程" : "即抄指令與三步實操流程";
    }
    return cleanCompleteClause(base, isEn ? 48 : 22, isEn);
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
            '<div class="ac-step-top">' +
              '<span class="ac-step-num">' + num + "</span>" +
              '<span class="ac-step-icon">' + renderStepIcon(st.iconType) + "</span>" +
            "</div>" +
            '<div class="ac-step-label">' + esc(st.label || ("STEP " + num)) + "</div>" +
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

    // Build 3 crisp, complete dynamic steps (zero awkward mid-sentence truncation!)
    const usedLabels = new Set();
    const steps = [0, 1, 2].map((idx) => {
      const stepSource = stepsArr[idx] || "";
      return distillStepNode(stepSource || rawTitle, activeLang, idx, usedLabels);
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
