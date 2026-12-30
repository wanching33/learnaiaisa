/* ============================================================================
   Learn AI Asia — Reusable ArticleCover Component (Swiss Technical Brutalism)
   60:40 Editorial Poster + Blueprint UI Micro-Scene Architecture
   - Left 60%: Extreme Subtraction (AI Badge -> Giant Headline -> 1-Line Subtitle -> Brand)
   - Right 40%: Dynamic Topic-Matched Swiss Blueprint UI Micro-Scene (10 Reusable Vector Scenes)
   - Dynamic Props API · Auto AI Color Coding · Zero Gradients · Zero Drop-Shadows · Zero Emojis
   ============================================================================ */
(function (global) {
  "use strict";

  const DEFAULT_ACCENT = "#FF4F00";

  // Dynamic AI Color Coding System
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

  // 10 Reusable Swiss Blueprint UI Micro-Scenes (viewBox="0 0 220 180", sharp engineering vectors)
  const BLUEPRINT_SCENES = {
    spreadsheet: {
      tag: "DATA GRID",
      svg:
        // Outer sheet window
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // Formula bar
        '<rect x="14" y="14" width="192" height="24" fill="#18181B" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="24" y="22" width="18" height="8" fill="var(--ac-accent)"/>' +
        '<line x1="50" y1="26" x2="152" y2="26" stroke="#A1A1AA" stroke-width="1.5"/>' +
        '<rect x="186" y="22" width="10" height="8" fill="#FF4F00"/>' +
        // Grid columns & rows
        '<line x1="62" y1="38" x2="62" y2="166" stroke="#27272A" stroke-width="1"/>' +
        '<line x1="118" y1="38" x2="118" y2="166" stroke="#27272A" stroke-width="1"/>' +
        '<line x1="164" y1="38" x2="164" y2="166" stroke="#27272A" stroke-width="1"/>' +
        '<line x1="14" y1="68" x2="206" y2="68" stroke="#27272A" stroke-width="1"/>' +
        '<line x1="14" y1="98" x2="206" y2="98" stroke="#27272A" stroke-width="1"/>' +
        '<line x1="14" y1="128" x2="206" y2="128" stroke="#27272A" stroke-width="1"/>' +
        // Cell value bars
        '<rect x="24" y="49" width="26" height="6" fill="#3F3F46"/>' +
        '<rect x="72" y="49" width="34" height="6" fill="#52525B"/>' +
        '<rect x="128" y="49" width="26" height="6" fill="#52525B"/>' +
        '<rect x="24" y="79" width="24" height="6" fill="#3F3F46"/>' +
        '<rect x="72" y="79" width="36" height="6" fill="#71717A"/>' +
        '<rect x="24" y="109" width="28" height="6" fill="#3F3F46"/>' +
        '<rect x="72" y="109" width="30" height="6" fill="#52525B"/>' +
        '<rect x="24" y="141" width="26" height="6" fill="#52525B"/>' +
        '<rect x="72" y="141" width="38" height="6" fill="#A1A1AA"/>' +
        // Active formula highlight cell + checkmark
        '<rect x="118" y="68" width="46" height="30" fill="var(--ac-accent)" fill-opacity="0.16" stroke="var(--ac-accent)" stroke-width="1.6"/>' +
        '<rect x="126" y="79" width="30" height="7" fill="var(--ac-accent)"/>' +
        '<rect x="164" y="128" width="42" height="38" fill="#18181B" stroke="#FF4F00" stroke-width="1.4"/>' +
        '<path d="M177 147l5 5 11-12" stroke="#FF4F00" stroke-width="2" fill="none"/>',
    },

    travel: {
      tag: "ROUTE MAP",
      svg:
        // Map grid lines
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        '<path d="M54 14v152M110 14v152M166 14v152M14 54h192M14 96h192M14 136h192" stroke="#1E1E24" stroke-width="1"/>' +
        // Secondary transit line
        '<path d="M28 134 L74 134 L110 96 L184 96" stroke="#52525B" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>' +
        // Primary optimized route path
        '<path d="M40 132 L40 76 L110 76 L110 46 L176 46" stroke="var(--ac-accent)" stroke-width="2.2" fill="none"/>' +
        // Station nodes
        '<rect x="34" y="126" width="12" height="12" fill="#0D0D0F" stroke="#F5F5F7" stroke-width="1.8"/>' +
        '<rect x="35" y="71" width="10" height="10" fill="#0D0D0F" stroke="var(--ac-accent)" stroke-width="1.6"/>' +
        '<rect x="104" y="70" width="12" height="12" fill="var(--ac-accent)"/>' +
        '<rect x="105" y="41" width="10" height="10" fill="#0D0D0F" stroke="var(--ac-accent)" stroke-width="1.6"/>' +
        // Destination target crosshair
        '<rect x="166" y="36" width="20" height="20" fill="#FF4F00" fill-opacity="0.16" stroke="#FF4F00" stroke-width="1.5"/>' +
        '<rect x="173" y="43" width="6" height="6" fill="#FF4F00"/>' +
        // Mini route summary card inside map
        '<rect x="122" y="114" width="74" height="42" fill="#141417" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="130" y="123" width="24" height="5" fill="var(--ac-accent)"/>' +
        '<rect x="130" y="134" width="54" height="5" fill="#71717A"/>' +
        '<rect x="130" y="144" width="40" height="5" fill="#52525B"/>',
    },

    finance: {
      tag: "ANALYTICS",
      svg:
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // Subtle horizontal chart guides
        '<line x1="26" y1="48" x2="194" y2="48" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>' +
        '<line x1="26" y1="84" x2="194" y2="84" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>' +
        '<line x1="26" y1="120" x2="194" y2="120" stroke="#1F1F24" stroke-width="1" stroke-dasharray="3 3"/>' +
        '<line x1="26" y1="148" x2="194" y2="148" stroke="#3F3F46" stroke-width="1.4"/>' +
        // Bars
        '<rect x="34" y="106" width="22" height="42" fill="#27272A" stroke="#52525B" stroke-width="1"/>' +
        '<rect x="66" y="88" width="22" height="60" fill="#27272A" stroke="#52525B" stroke-width="1"/>' +
        '<rect x="98" y="96" width="22" height="52" fill="#27272A" stroke="#71717A" stroke-width="1"/>' +
        '<rect x="130" y="64" width="22" height="84" fill="var(--ac-accent)" fill-opacity="0.28" stroke="var(--ac-accent)" stroke-width="1.4"/>' +
        '<rect x="162" y="42" width="22" height="106" fill="var(--ac-accent)"/>' +
        // Trend polyline
        '<polyline points="45,94 77,74 109,80 141,50 173,28" stroke="#FF4F00" stroke-width="2" fill="none"/>' +
        '<rect x="42" y="91" width="6" height="6" fill="#0D0D0F" stroke="#FF4F00" stroke-width="1.5"/>' +
        '<rect x="138" y="47" width="6" height="6" fill="#0D0D0F" stroke="#FF4F00" stroke-width="1.5"/>' +
        '<rect x="170" y="25" width="7" height="7" fill="#FF4F00"/>',
    },

    contract: {
      tag: "DOC AUDIT",
      svg:
        // Stacked document sheet
        '<rect x="34" y="14" width="136" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="48" y="28" width="54" height="8" fill="#F5F5F7"/>' +
        '<rect x="48" y="44" width="104" height="5" fill="#3F3F46"/>' +
        '<rect x="48" y="55" width="92" height="5" fill="#3F3F46"/>' +
        // Flagged clause highlight box + laser scan line
        '<rect x="44" y="70" width="116" height="32" fill="#FF4F00" fill-opacity="0.14" stroke="#FF4F00" stroke-width="1.4"/>' +
        '<rect x="52" y="79" width="78" height="5" fill="#F5F5F7"/>' +
        '<rect x="52" y="90" width="60" height="5" fill="#FF4F00"/>' +
        '<line x1="20" y1="86" x2="200" y2="86" stroke="var(--ac-accent)" stroke-width="1.2" stroke-dasharray="3 2"/>' +
        // Lower normal clauses
        '<rect x="48" y="114" width="102" height="5" fill="#52525B"/>' +
        '<rect x="48" y="125" width="84" height="5" fill="#3F3F46"/>' +
        '<rect x="48" y="136" width="94" height="5" fill="#3F3F46"/>' +
        // Audit callout reticle badge
        '<rect x="148" y="116" width="54" height="44" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.5"/>' +
        '<path d="M164 138l6 6 14-14" stroke="var(--ac-accent)" stroke-width="2" fill="none"/>',
    },

    code: {
      tag: "TERMINAL IDE",
      svg:
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // IDE top bar
        '<rect x="14" y="14" width="192" height="22" fill="#18181B" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="23" y="22" width="6" height="6" fill="#FF4F00"/>' +
        '<rect x="34" y="22" width="6" height="6" fill="#52525B"/>' +
        '<rect x="45" y="22" width="6" height="6" fill="#3F3F46"/>' +
        '<rect x="150" y="22" width="46" height="6" fill="#27272A"/>' +
        // Gutter line
        '<line x1="40" y1="36" x2="40" y2="166" stroke="#27272A" stroke-width="1"/>' +
        // Code lines
        '<rect x="24" y="48" width="8" height="4" fill="#52525B"/>' +
        '<rect x="50" y="47" width="42" height="6" fill="var(--ac-accent)"/>' +
        '<rect x="98" y="47" width="64" height="6" fill="#71717A"/>' +
        '<rect x="24" y="65" width="8" height="4" fill="#52525B"/>' +
        '<rect x="60" y="64" width="86" height="6" fill="#E4E4E7"/>' +
        '<rect x="24" y="82" width="8" height="4" fill="#52525B"/>' +
        '<rect x="60" y="81" width="54" height="6" fill="#A1A1AA"/>' +
        '<rect x="120" y="81" width="48" height="6" fill="var(--ac-accent)"/>' +
        '<rect x="24" y="99" width="8" height="4" fill="#52525B"/>' +
        '<rect x="50" y="98" width="76" height="6" fill="#52525B"/>' +
        // Execution output panel
        '<rect x="24" y="120" width="172" height="34" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.3"/>' +
        '<path d="M34 132l6 5-6 5" stroke="#FF4F00" stroke-width="1.8" fill="none"/>' +
        '<rect x="48" y="134" width="74" height="6" fill="#F5F5F7"/>' +
        '<rect x="164" y="132" width="22" height="10" fill="var(--ac-accent)"/>',
    },

    vision: {
      tag: "VISION SCAN",
      svg:
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // Inner image composition
        '<rect x="28" y="28" width="114" height="124" fill="#141417" stroke="#27272A" stroke-width="1"/>' +
        '<path d="M28 124 L62 84 L92 110 L114 90 L142 124 Z" fill="#27272A" stroke="#52525B" stroke-width="1.2"/>' +
        '<rect x="44" y="44" width="18" height="18" fill="var(--ac-accent)" fill-opacity="0.25" stroke="var(--ac-accent)" stroke-width="1.4"/>' +
        // Target detection bounding box corners
        '<path d="M68 62 H82 M68 62 V76 M132 62 H118 M132 62 V76 M68 134 H82 M68 134 V120 M132 134 H118 M132 134 V120" stroke="#FF4F00" stroke-width="2" fill="none"/>' +
        // Center crosshair
        '<line x1="94" y1="98" x2="106" y2="98" stroke="var(--ac-accent)" stroke-width="1.5"/>' +
        '<line x1="100" y1="92" x2="100" y2="104" stroke="var(--ac-accent)" stroke-width="1.5"/>' +
        // Extracted visual reasoning nodes on right
        '<line x1="132" y1="74" x2="156" y2="52" stroke="var(--ac-accent)" stroke-width="1.2" stroke-dasharray="2 2"/>' +
        '<line x1="132" y1="112" x2="156" y2="122" stroke="#FF4F00" stroke-width="1.2" stroke-dasharray="2 2"/>' +
        '<rect x="156" y="36" width="38" height="32" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.3"/>' +
        '<rect x="163" y="46" width="24" height="5" fill="var(--ac-accent)"/>' +
        '<rect x="163" y="55" width="16" height="4" fill="#71717A"/>' +
        '<rect x="156" y="106" width="38" height="32" fill="#141417" stroke="#FF4F00" stroke-width="1.3"/>' +
        '<rect x="163" y="116" width="24" height="5" fill="#FF4F00"/>' +
        '<rect x="163" y="125" width="18" height="4" fill="#71717A"/>',
    },

    slides: {
      tag: "SLIDE DECK",
      svg:
        // Main active slide canvas
        '<rect x="14" y="14" width="192" height="104" fill="#0D0D0F" stroke="var(--ac-accent)" stroke-width="1.5"/>' +
        '<rect x="26" y="28" width="64" height="10" fill="#F5F5F7"/>' +
        '<rect x="26" y="45" width="84" height="6" fill="var(--ac-accent)"/>' +
        '<rect x="26" y="62" width="72" height="5" fill="#52525B"/>' +
        '<rect x="26" y="74" width="60" height="5" fill="#3F3F46"/>' +
        '<rect x="26" y="86" width="68" height="5" fill="#3F3F46"/>' +
        // Visual chart block inside slide
        '<rect x="122" y="28" width="70" height="76" fill="#141417" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="134" y="68" width="12" height="24" fill="#3F3F46"/>' +
        '<rect x="152" y="52" width="12" height="40" fill="var(--ac-accent)"/>' +
        '<rect x="170" y="40" width="12" height="52" fill="#FF4F00"/>' +
        // 3 Storyboard thumbnail slides below
        '<rect x="14" y="128" width="58" height="38" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.4"/>' +
        '<rect x="22" y="138" width="24" height="5" fill="var(--ac-accent)"/>' +
        '<rect x="22" y="148" width="36" height="4" fill="#52525B"/>' +
        '<rect x="81" y="128" width="58" height="38" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="89" y="138" width="28" height="5" fill="#71717A"/>' +
        '<rect x="89" y="148" width="38" height="4" fill="#3F3F46"/>' +
        '<rect x="148" y="128" width="58" height="38" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="156" y="138" width="26" height="5" fill="#71717A"/>' +
        '<rect x="156" y="148" width="34" height="4" fill="#3F3F46"/>',
    },

    email: {
      tag: "COPY & MAIL",
      svg:
        // Message window
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // Envelope header
        '<rect x="26" y="26" width="168" height="42" fill="#141417" stroke="#27272A" stroke-width="1.2"/>' +
        '<path d="M26 26 L110 56 L194 26" stroke="var(--ac-accent)" stroke-width="1.5" fill="none"/>' +
        // Message draft body
        '<rect x="26" y="80" width="94" height="7" fill="#F5F5F7"/>' +
        '<rect x="26" y="96" width="156" height="5" fill="#52525B"/>' +
        '<rect x="26" y="108" width="138" height="5" fill="#3F3F46"/>' +
        '<rect x="26" y="120" width="112" height="5" fill="#3F3F46"/>' +
        // Send CTA bar
        '<rect x="26" y="138" width="56" height="16" fill="var(--ac-accent)" fill-opacity="0.2" stroke="var(--ac-accent)" stroke-width="1.2"/>' +
        '<rect x="144" y="136" width="50" height="20" fill="#FF4F00"/>' +
        '<path d="M161 146h16M171 141l6 5-6 5" stroke="#0D0D0F" stroke-width="1.8" fill="none"/>',
    },

    agent: {
      tag: "AGENT FLOW",
      svg:
        '<rect x="14" y="14" width="192" height="152" fill="#0D0D0F" stroke="#27272A" stroke-width="1.2"/>' +
        // Circuit traces
        '<path d="M110 66 V36 M110 114 V144 M82 90 H38 M138 90 H182" stroke="#3F3F46" stroke-width="1.4" stroke-dasharray="3 3"/>' +
        '<path d="M56 54 H86 V74 M164 54 H134 V74 M56 126 H86 V106 M164 126 H134 V106" stroke="var(--ac-accent)" stroke-width="1.3" fill="none"/>' +
        // Central AI Orchestrator Hub
        '<rect x="82" y="66" width="56" height="48" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.8"/>' +
        '<rect x="96" y="78" width="28" height="24" fill="var(--ac-accent)" fill-opacity="0.18" stroke="var(--ac-accent)" stroke-width="1.2"/>' +
        '<rect x="106" y="86" width="8" height="8" fill="#FF4F00"/>' +
        // 4 Satellite module nodes
        '<rect x="26" y="38" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>' +
        '<rect x="36" y="48" width="12" height="12" fill="var(--ac-accent)"/>' +
        '<rect x="162" y="38" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>' +
        '<rect x="172" y="48" width="12" height="12" fill="#F5F5F7"/>' +
        '<rect x="26" y="110" width="32" height="32" fill="#141417" stroke="#52525B" stroke-width="1.3"/>' +
        '<rect x="36" y="120" width="12" height="12" fill="#71717A"/>' +
        '<rect x="162" y="110" width="32" height="32" fill="#141417" stroke="#FF4F00" stroke-width="1.4"/>' +
        '<rect x="172" y="120" width="12" height="12" fill="#FF4F00"/>',
    },

    study: {
      tag: "SMART CARDS",
      svg:
        // Stacked flashcard / study checklist cards
        '<rect x="36" y="22" width="154" height="114" fill="#141417" stroke="#27272A" stroke-width="1.2"/>' +
        '<rect x="24" y="34" width="154" height="114" fill="#0D0D0F" stroke="var(--ac-accent)" stroke-width="1.5"/>' +
        // Top tag + checklist items
        '<rect x="38" y="48" width="44" height="8" fill="var(--ac-accent)"/>' +
        '<rect x="38" y="68" width="14" height="14" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.4"/>' +
        '<path d="M41 75l3 3 6-6" stroke="var(--ac-accent)" stroke-width="1.6" fill="none"/>' +
        '<rect x="60" y="72" width="96" height="6" fill="#E4E4E7"/>' +
        '<rect x="38" y="92" width="14" height="14" fill="#141417" stroke="var(--ac-accent)" stroke-width="1.4"/>' +
        '<path d="M41 99l3 3 6-6" stroke="var(--ac-accent)" stroke-width="1.6" fill="none"/>' +
        '<rect x="60" y="96" width="82" height="6" fill="#A1A1AA"/>' +
        '<rect x="38" y="116" width="14" height="14" fill="#FF4F00"/>' +
        '<rect x="60" y="120" width="68" height="6" fill="#FF4F00"/>',
    },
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

  function inferSceneType(blob) {
    const s = String(blob || "").toLowerCase();
    if (/travel|trip|japan|route|itinerary|行程|路線|路线|日本|旅遊|旅游|自由行|機票|酒店/.test(s)) return "travel";
    if (/vision|visual|screenshot|photo|diagram|fridge|recipe|meal|讀圖|读图|視覺|视觉|截圖|截图|雪櫃|雪柜|食譜|食谱|減脂|减脂/.test(s)) return "vision";
    if (/excel|csv|sheet|receipt|invoice|ledger|vba|power-query|表格|收據|收据|對帳|对账|報銷|报销/.test(s)) return "spreadsheet";
    if (/finance|budget|credit|savings|chart|competitor|swot|analytics|sql|數據|数据|理財|理财|儲錢|储钱|開支|开支|競品|竞品|月光族/.test(s)) return "finance";
    if (/contract|policy|pdf|clause|rent|legal|audit|手冊|手册|合約|合约|租約|租约|違約|违约|條款|条款/.test(s)) return "contract";
    if (/slide|deck|powerpoint|prototype|artifact|design|ui|簡報|简报|投影片|原型|設計|设计/.test(s)) return "slides";
    if (/code|bug|refactor|sandbox|vm|claude\.md|browser|程式|程序|沙盒|重構|重构|測試|测试|除錯|除错/.test(s)) return "code";
    if (/email|mail|collection|writing|ielts|copy|xhs|ig|fb|marketing|voice|meeting|電郵|电邮|催款|寫作|写作|文案|語音|语音|會議|会议/.test(s)) return "email";
    if (/exam|student|flashcard|study|paper|溫習|温习|考前|記憶|记忆|測驗|测验|學生|学生/.test(s)) return "study";
    return "agent";
  }

  function smartTrim(str, maxLen, isEn) {
    const s = String(str || "").trim();
    if (s.length <= maxLen) return s;
    if (isEn) {
      const cut = s.slice(0, maxLen);
      const lastSpace = cut.lastIndexOf(" ");
      const clean = lastSpace >= Math.floor(maxLen * 0.55) ? cut.slice(0, lastSpace) : cut;
      return clean.replace(/[\s,;:\-–—]+$/, "");
    }
    let idx = maxLen;
    if (/[A-Za-z0-9]/.test(s[idx - 1] || "") && /[A-Za-z0-9]/.test(s[idx] || "")) {
      let wordEnd = idx;
      while (wordEnd < s.length && /[A-Za-z0-9]/.test(s[wordEnd])) wordEnd++;
      if (wordEnd <= maxLen + 4) idx = wordEnd;
      else while (idx > 2 && /[A-Za-z0-9]/.test(s[idx - 1])) idx--;
    }
    return s.slice(0, idx).replace(/[\s／/，,：:；;、]+$/, "");
  }

  function visualLen(text) {
    const s = String(text || "");
    let w = 0;
    for (let i = 0; i < s.length; i++) {
      w += s.charCodeAt(i) > 127 ? 1.0 : 0.56;
    }
    return w;
  }

  function cleanCompleteClause(text, maxUnits, isEn) {
    const s = String(text || "").replace(/\s+/g, " ").trim();
    if (!s) return "";
    if (visualLen(s) <= maxUnits) return s;
    const clauses = isEn
      ? s.split(/(?:[.;!?]|\s+[—–-]\s+|\s*\|\s*)/)
      : s.split(/[。！？!?；;｜|]/);
    for (let i = 0; i < clauses.length; i++) {
      const part = clauses[i].trim();
      if (part && visualLen(part) <= maxUnits) return part;
    }
    return s;
  }

  function splitHeadlineAndSubtitle(rawTitle, rawSummary, lang) {
    const title = String(rawTitle || "").trim();
    const summary = String(rawSummary || "").trim();
    const isEn = lang === "en";
    if (!title) {
      return {
        headline: isEn ? "AI Practical Playbook" : lang === "sc" ? "AI 实战工作流" : "AI 實戰工作流",
        subtitle: cleanCompleteClause(summary, 28, isEn),
      };
    }

    // Split ONLY on clear headline/subtitle dividers — NEVER slice words or quotes in half!
    const match = title.match(/^(.+?)([！!？?：:｜|]|—{1,2}|\s+-\s+)(.+)$/);
    if (match) {
      const keepMark = match[2] === "？" || match[2] === "?" ? match[2] : "";
      const head = (match[1].trim() + keepMark).trim();
      const sub = match[3].trim();
      if (head && sub) {
        return { headline: head, subtitle: sub };
      }
    }

    // Single continuous title with no divider: display the ENTIRE title intact without chopping!
    const showShortSub = visualLen(title) <= 13 ? cleanCompleteClause(summary, 24, isEn) : "";
    return {
      headline: title,
      subtitle: showShortSub,
    };
  }

  /**
   * Core Reusable Component: ArticleCover.render(props)
   *
   * Props:
   * - aiTool: string ("Meta Muse", "Claude", "Gemini", "ChatGPT", "Antigravity", ...)
   * - category?: string (e.g. "VISION AI", "CODE & TEXT", "AUTOMATION", "AI IDE")
   * - headline: string (large bold display title)
   * - subtitle?: string (1-line high-contrast subtitle, defaults to #FF4F00 or AI accent)
   * - sceneType?: "spreadsheet"|"travel"|"finance"|"contract"|"code"|"vision"|"slides"|"email"|"agent"|"study"
   * - sceneLabel?: string (optional custom footer label inside the right Blueprint window)
   * - issueDate?: string (optional JetBrains Mono metadata)
   * - readTime?: string (optional JetBrains Mono metadata)
   * - subtitleAccent?: "orange" | "tool"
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
    const issueDate = String(p.issueDate || "").trim();
    const readTime = String(p.readTime || "").trim();
    const sizeCls = p.size ? " ac-size-" + esc(p.size) : "";
    const extraCls = p.className ? " " + esc(p.className) : "";

    const sceneKey = (p.sceneType && BLUEPRINT_SCENES[p.sceneType]) ? p.sceneType : inferSceneType(headline + " " + subtitle + " " + category);
    const scene = BLUEPRINT_SCENES[sceneKey] || BLUEPRINT_SCENES.agent;
    const sceneTag = String(p.sceneLabel || scene.tag || "WORKFLOW").toUpperCase();

    const metaBits = [];
    if (issueDate) metaBits.push('<span class="ac-meta-item">' + esc(issueDate) + "</span>");
    if (readTime) metaBits.push('<span class="ac-meta-item">' + esc(readTime) + "</span>");

    const hlUnits = visualLen(headline);
    const subUnits = visualLen(subtitle);
    const totalUnits = hlUnits + subUnits * 0.65;
    // Preserve full bold Swiss poster headline size for normal titles; only step down for extra-long headlines
    const hlCls =
      hlUnits > 26 || totalUnits > 48
        ? " ac-hl-xs"
        : hlUnits > 17 || totalUnits > 38
          ? " ac-hl-sm"
          : hlUnits > 12
            ? " ac-hl-md"
            : " ac-hl-lg";
    const subCls =
      totalUnits > 46 || subUnits > 34
        ? " ac-sub-xs"
        : totalUnits > 34 || subUnits > 24
          ? " ac-sub-sm"
          : " ac-sub-md";

    return (
      '<div class="article-cover' + sizeCls + hlCls + subCls + extraCls + '" style="--ac-accent:' + esc(accent) + '; --ac-sub:' + esc(subtitleColor) + ';" role="img" aria-label="' + esc(headline) + '">' +
        // 4-Corner Calibration Crosshair Marks (+)
        '<span class="ac-crosshair ac-ch-tl" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-tr" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-bl" aria-hidden="true">+</span>' +
        '<span class="ac-crosshair ac-ch-br" aria-hidden="true">+</span>' +

        '<div class="ac-grid">' +
          // LEFT 60%: Extreme Subtraction Editorial Poster (Badge -> Giant Headline -> 1-Line Subtitle -> Brand)
          '<div class="ac-left">' +
            '<div class="ac-top-meta">' +
              '<span class="ac-tool-badge">' +
                '<span class="ac-tool-dot"></span>' +
                '<span>' + esc(theme.label) + "</span>" +
              "</span>" +
              '<span class="ac-cat-tag">[' + esc(category) + "]</span>" +
            "</div>" +

            '<div class="ac-typo-block">' +
              '<div class="ac-headline">' + esc(headline) + "</div>" +
              (subtitle ? '<div class="ac-subtitle">' + esc(subtitle) + "</div>" : "") +
            "</div>" +

            '<div class="ac-bottom-bar">' +
              '<span class="ac-brand">Learn AI Asia · learnaiasia.com</span>' +
              (metaBits.length ? '<span class="ac-meta-right">' + metaBits.join('<span class="ac-meta-sep">/</span>') + "</span>" : "") +
            "</div>" +
          "</div>" +

          // RIGHT 40%: Pure Swiss Blueprint UI Micro-Scene Window (Zero Text Clutter)
          '<div class="ac-right ac-scene-window">' +
            '<div class="ac-scene-canvas" aria-hidden="true">' +
              '<svg class="ac-scene-svg" viewBox="0 0 220 180" fill="none" stroke-linecap="square" stroke-linejoin="miter">' +
                scene.svg +
              "</svg>" +
            "</div>" +
            '<div class="ac-scene-status">' +
              '<span class="ac-scene-label">SCENE // ' + esc(sceneTag) + "</span>" +
              '<span class="ac-schematic-dot"></span>' +
            "</div>" +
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
    const split = splitHeadlineAndSubtitle(rawTitle, rawSummary, activeLang);
    const theme = resolveToolTheme(l.ai_tool);
    const category = l.content_track === "life" ? "LIFE AI" : theme.defaultCategory;
    const readMin = l.read_minutes || 3;
    const readTime = activeLang === "en" ? readMin + " MIN" : readMin + "M";
    const sceneType = inferSceneType((l.topic_key || "") + " " + (l.title_zh || "") + " " + (l.title_en || ""));

    return Object.assign(
      {
        aiTool: l.ai_tool || "chatgpt",
        category: category,
        headline: split.headline,
        subtitle: split.subtitle,
        sceneType: sceneType,
        issueDate: l.published_date || l.collected_date_hkt || "",
        readTime: readTime,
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
    BLUEPRINT_SCENES: BLUEPRINT_SCENES,
    resolveToolTheme: resolveToolTheme,
    inferSceneType: inferSceneType,
    buildPropsFromLesson: buildPropsFromLesson,
    render: render,
    fromLesson: fromLesson,
  };
})(window);
