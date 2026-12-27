(function () {
  "use strict";

  const I18N = {
    zh: {
      tab_all: "精選全部",
      tab_hot: "🔥 熱門",
      tab_ai101: "📘 AI 101問",
      tab_ai_tools: "AI 工具",
      tab_ai_tools_prefix: "AI：",
      ai101_free_badge: "✓ 100% 免費開放閱讀 · 不扣每日額度",
      ai101_heading: "📘 AI 101問：從零看懂 AI 的 101 篇白話百科",
      ai101_sub:
        "涵蓋「AI 係咩？」、「五大 AI 點揀？」、「Prompt 提問法」、「圖片／PDF／Excel」、「AI Agent」到「職場私隱避坑」，8 大章節逐篇拆解，中英雙語即時切換。",
      ai101_search_ph: "搜尋 101 問（例如：Claude、Token、洩密、Excel、Agent...）",
      nav_pricing: "會員方案 (US$1/月)",
      btn_login: "登入",
      btn_register: "免費註冊",
      btn_upgrade_short: "升級 US$1/月",
      btn_logout: "登出",
      btn_mark_read: "知道了",
      btn_enable_push: "🔔 開啟瀏覽器 08:00 推送",
      hero_eyebrow: "每日香港時間 08:00 自動更新 · 亞洲雙語 AI 實戰誌",
      hero_title: "每日 3 分鐘，把最實用的 AI 技巧直接變成職場生產力",
      hero_sub:
        "精選全球最新 ChatGPT、Gemini、Antigravity、Claude 與 Meta Muse 高互動實戰教學、即抄 Prompt 與 YouTube 影片，按 JobsDB 職場範疇清晰分類，舊文永久保存。",
      next_update_label: "下次更新",
      tiers_chip: "訪客 1條/日 · 免費 3條+熱門 · Pro US$1/月",
      hero_cta_read: "開始閱讀今日筆記",
      hero_cta_pro: "查看 US$1/月方案",
      spotlight_label: "★ 今日編輯首選",
      spotlight_go: "立即睇 →",
      prof_all: "全部職業",
      prof_worker: "打工仔",
      prof_specific: "個別職業",
      prof_specific_prefix: "個別職業：",
      prof_accounting_fin: "會計·銀行及金融",
      prof_admin_hr: "行政·HR及客服",
      prof_mgmt_consult: "管理·顧問及創業",
      prof_it_eng: "IT·工程及科研",
      prof_mkt_sales: "營銷·銷售及零售",
      prof_design_media: "設計·廣告及媒體",
      prof_legal_gov: "法律及公共服務",
      prof_edu_train: "教育及培訓",
      prof_healthcare: "醫療及保健",
      prof_ops_property: "地產·建造及物流",
      prof_student: "學生",
      prof_other: "其他行業",
      filter_bookmarks: "★ 我的收藏",
      search_placeholder: "搜尋實用 AI 教學、Excel、合約、Prompt...",
      date_all: "全部日期（含歷史檔案）",
      today_badge: "今日最新",
      hot_badge: "🔥 熱門",
      hot_gate_title: "🔥 「熱門」專區為免費註冊會員及以上專享",
      hot_gate_sub:
        "依據各渠道留言、讚好與轉載綜合熱度排序。免費註冊即可解鎖全部熱門帖＋每日 3 條閱讀額度＋個人收藏清單！",
      btn_register_unlock_hot: "免費註冊立即解鎖",
      lessons_heading: "精選 AI 實戰筆記",
      hot_heading: "🔥 熱門實用技巧",
      pricing_title: "簡單親民的 3 級會員方案",
      pricing_sub: "由 Stripe 安全加密收款，支援信用卡、Apple Pay 及 Google Pay，隨時可自助取消。",
      tier_guest_name: "訪客 Guest",
      per_forever: "/ 免註冊",
      per_month: "/ 月",
      per_month_usd: "/ 月",
      tier_guest_f1: "每日免費閱讀 1 條常規 AI 知識",
      tier_guest_f2: "瀏覽全部 AI 工具與 JobsDB 行業分類目錄",
      tier_guest_f3: "繁體中文 / English 雙語文章與圖片即時切換",
      tier_guest_cta: "以訪客瀏覽",
      tier_free_name: "免費註冊會員 Free",
      tier_free_f1: "每日可閱讀 3 條完整 AI 教學與指令",
      tier_free_f2: "解鎖「🔥 熱門」高互動精選分類",
      tier_free_f4: "個人收藏清單 + YouTube 影片教學",
      tier_free_cta: "免費註冊會員",
      tier_popular: "超值推薦",
      tier_pro_name: "訂閱會員 Pro Member",
      tier_pro_f1: "無限暢讀全部教學、「🔥 熱門」專區與所有歷史檔案",
      tier_pro_f2: "每日香港時間 08:00 三合一提醒（Email 早報 + 瀏覽器推送 + 站內）",
      tier_pro_f3: "解鎖全行業 JobsDB 職場與學生 Prompt 範本",
      tier_pro_f4: "Stripe 自動每月續費（支援信用卡 / Apple Pay），隨時可取消",
      tier_pro_cta: "立即訂閱（US$1/月）",
      footer_desc: "每日 08:00 HKT 整理全球實戰 AI 教學",
      mob_home: "精選",
      mob_hot: "熱門",
      mob_saved: "收藏",
      mob_pro: "US$1",
      mob_account: "登入",
      label_email: "電郵地址",
      label_email_req: "電郵地址 *",
      label_password: "密碼",
      btn_login_submit: "登入帳號",
      label_name: "稱呼 / 姓名 *",
      label_dob: "出生年月日 (Date of Birth) *",
      hint_dob: "用於會員統計分析與個人化學習體驗",
      label_password_8: "密碼（必須 8 位以上）*",
      hint_pw: "密碼長度需達 8 位或以上",
      label_profession: "職業範疇（參考 JobsDB 分類）",
      label_daily_reminder: "開啟每日香港時間 08:00 網站更新提醒（Email + 瀏覽器通知 + 站內）",
      btn_register_submit: "免費註冊（每日 3 條＋解鎖🔥熱門帖）",
      profile_title: "會員資料與每日 08:00 提醒設定",
      unlocked_read: "已解鎖",
      click_unlock: "點擊閱讀",
      pro_unlocked: "無限暢讀",
      hot_members_only: "🔒 註冊會員專享",
      steps_title: "簡單上手步驟",
      prompt_title: "可直接複製的實戰指令（Prompt）",
      copy_btn: "一鍵複製指令",
      copied_toast: "已複製指令到剪貼簿！",
      tips_title: "重點提示與避坑指南",
      yt_title: "相關 YouTube 教學影片",
      yt_watch_btn: "在 YouTube 觀看完整教學 ↗",
      empty_msg: "沒有符合目前篩選條件的教學，請嘗試切換分類或清空搜尋字詞。",
    },
    en: {
      tab_all: "All Notes",
      tab_hot: "🔥 Trending",
      tab_ai101: "📘 AI 101",
      tab_ai_tools: "AI Tools",
      tab_ai_tools_prefix: "AI: ",
      ai101_free_badge: "✓ 100% Free to Read · Zero Daily Quota Used",
      ai101_heading: "📘 AI 101: 101 Plain-English Beginner Guides to AI",
      ai101_sub:
        "From 'What is AI?' and comparing the Big 5 tools to prompting, multimodal workflows, AI Agents, and workplace privacy—8 structured chapters in Traditional Chinese & English.",
      ai101_search_ph: "Search all 101 guides (e.g. Claude, Token, Excel, Agent, privacy...)",
      nav_pricing: "Plans (US$1/mo)",
      btn_login: "Sign In",
      btn_register: "Register Free",
      btn_upgrade_short: "Go Pro US$1/mo",
      btn_logout: "Log Out",
      btn_mark_read: "Got it",
      btn_enable_push: "🔔 Enable 8 AM Push",
      hero_eyebrow: "Updated Daily 08:00 HKT · Asia's Bilingual AI Playbook",
      hero_title: "3-Minute AI Playbooks That Save Hours Every Workday",
      hero_sub:
        "Curated ChatGPT, Gemini, Antigravity, Claude & Meta Muse tips, copy-paste prompts, and YouTube guides organized by JobsDB career sectors. Full archive preserved forever.",
      next_update_label: "Next Sync",
      tiers_chip: "Guest 1/day · Free 3/day + Hot · Pro US$1/mo",
      hero_cta_read: "Browse Today's Notes",
      hero_cta_pro: "See US$1/mo Plan",
      spotlight_label: "★ EDITOR'S TOP PICK",
      spotlight_go: "Read Now →",
      prof_all: "All Professions",
      prof_worker: "Working Pros",
      prof_specific: "By Profession",
      prof_specific_prefix: "Profession: ",
      prof_accounting_fin: "Accounting & Finance",
      prof_admin_hr: "Admin, HR & Support",
      prof_mgmt_consult: "Management & Consulting",
      prof_it_eng: "IT, Engineering & Science",
      prof_mkt_sales: "Marketing, Sales & Retail",
      prof_design_media: "Design, Ads & Media",
      prof_legal_gov: "Legal & Public Sector",
      prof_edu_train: "Education & Training",
      prof_healthcare: "Healthcare & Medical",
      prof_ops_property: "Property, Build & Ops",
      prof_student: "Student",
      prof_other: "Other Industries",
      filter_bookmarks: "★ Saved",
      search_placeholder: "Search Excel, prompts, contracts, workflows...",
      date_all: "All Dates (Archive)",
      today_badge: "New Today",
      hot_badge: "🔥 HOT",
      hot_gate_title: "🔥 Trending Hot Posts Are Exclusive to Registered Members+",
      hot_gate_sub:
        "Ranked by engagement (likes, comments & shares). Register free to unlock all Hot posts, 3 reads/day, and personal bookmarks!",
      btn_register_unlock_hot: "Register Free to Unlock",
      lessons_heading: "Featured AI Notes",
      hot_heading: "🔥 Trending Practical Tips",
      pricing_title: "Ultra-Affordable 3-Tier Membership",
      pricing_sub: "Secure Stripe billing via Credit Card, Apple Pay & Google Pay — cancel anytime.",
      tier_guest_name: "Guest",
      per_forever: "/ No Signup",
      per_month: "/ month",
      per_month_usd: "/ month",
      tier_guest_f1: "1 regular AI tip per day",
      tier_guest_f2: "Browse all AI tools & JobsDB career categories",
      tier_guest_f3: "Instant Traditional Chinese / English text & cover artwork toggle",
      tier_guest_cta: "Browse as Guest",
      tier_free_name: "Free Member",
      tier_free_f1: "3 full AI tutorials & prompts per day",
      tier_free_f2: "Unlock the 🔥 Trending Hot category",
      tier_free_f4: "Bookmarks + YouTube video tutorials",
      tier_free_cta: "Register Free",
      tier_popular: "Best Value",
      tier_pro_name: "Pro Subscribed Member",
      tier_pro_f1: "Unlimited access to all notes, 🔥 Hot picks & full archive",
      tier_pro_f2: "Daily 08:00 HKT 3-in-1 Reminder (Email Digest + Browser Push + In-App)",
      tier_pro_f3: "Every JobsDB workplace & student prompt template included",
      tier_pro_f4: "Auto-renews via Stripe (Card / Apple Pay), cancel anytime",
      tier_pro_cta: "Subscribe (US$1/mo)",
      footer_desc: "Daily 08:00 HKT bilingual AI tips & practical workflows",
      mob_home: "Home",
      mob_hot: "Hot",
      mob_saved: "Saved",
      mob_pro: "US$1",
      mob_account: "Sign In",
      label_email: "Email Address",
      label_email_req: "Email Address *",
      label_password: "Password",
      btn_login_submit: "Sign In",
      label_name: "Display Name *",
      label_dob: "Date of Birth *",
      hint_dob: "Used for member analytics & personalized experience",
      label_password_8: "Password (min. 8 characters) *",
      hint_pw: "Must be at least 8 characters long",
      label_profession: "Career Sector (JobsDB Categories)",
      label_daily_reminder: "Enable daily 08:00 HKT reminders (Email + Browser Push + In-App)",
      btn_register_submit: "Register Free (3/day + 🔥 Hot Access)",
      profile_title: "Profile & Daily 08:00 HKT Reminder",
      unlocked_read: "Unlocked",
      click_unlock: "Read Note",
      pro_unlocked: "Pro Unlimited",
      hot_members_only: "🔒 Members Only",
      steps_title: "Simple Step-by-Step Guide",
      prompt_title: "Copy-and-Paste Prompt Template",
      copy_btn: "Copy Prompt",
      copied_toast: "Prompt copied to clipboard!",
      tips_title: "Key Tips & Watch-Outs",
      yt_title: "Matching YouTube Tutorial",
      yt_watch_btn: "Watch on YouTube ↗",
      empty_msg: "No tutorials match your current filter. Try clearing search or switching tabs.",
    },
    sc: {
      tab_all: "精选全部",
      tab_hot: "🔥 热门",
      tab_ai101: "📘 AI 101问",
      tab_ai_tools: "AI 工具",
      tab_ai_tools_prefix: "AI：",
      ai101_free_badge: "✓ 100% 免费开放阅读 · 不扣每日额度",
      ai101_heading: "📘 AI 101问：从零看懂 AI 的 101 篇白话百科",
      ai101_sub:
        "涵盖「AI 是什么？」、「五大 AI 怎么选？」、「Prompt 提问法」、「图片／PDF／Excel」、「AI Agent」到「职场隐私避坑」，8 大章节逐篇拆解，繁／简／英三语实时切换。",
      ai101_search_ph: "搜索 101 问（例如：Claude、Token、泄密、Excel、Agent...）",
      nav_pricing: "会员方案 (US$1/月)",
      btn_login: "登录",
      btn_register: "免费注册",
      btn_upgrade_short: "升级 US$1/月",
      btn_logout: "退出登录",
      btn_mark_read: "知道了",
      btn_enable_push: "🔔 开启浏览器 08:00 推送",
      hero_eyebrow: "每日北京时间 08:00 自动更新 · 亚洲多语 AI 实战志",
      hero_title: "每日 3 分钟，把最实用的 AI 技巧直接变成职场生产力",
      hero_sub:
        "精选全球最新 ChatGPT、Gemini、Antigravity、Claude 与 Meta Muse 高互动实战教学、即抄 Prompt 与 YouTube 视频，按职场与学生清晰分类，旧文永久保存。",
      next_update_label: "下次更新",
      tiers_chip: "访客 1条/日 · 免费 3条+热门 · Pro US$1/月",
      hero_cta_read: "开始阅读今日笔记",
      hero_cta_pro: "查看 US$1/月方案",
      spotlight_label: "★ 今日编辑首选",
      spotlight_go: "立即看 →",
      prof_all: "全部职业",
      prof_worker: "上班族",
      prof_specific: "个别职业",
      prof_specific_prefix: "个别职业：",
      prof_accounting_fin: "会计·银行及金融",
      prof_admin_hr: "行政·HR及客服",
      prof_mgmt_consult: "管理·顾问及创业",
      prof_it_eng: "IT·工程及科研",
      prof_mkt_sales: "营销·销售及零售",
      prof_design_media: "设计·广告及媒体",
      prof_legal_gov: "法律及公共服务",
      prof_edu_train: "教育及培训",
      prof_healthcare: "医疗及保健",
      prof_ops_property: "地产·建造及物流",
      prof_student: "学生",
      prof_other: "其他行业",
      filter_bookmarks: "★ 我的收藏",
      search_placeholder: "搜索实用 AI 教学、Excel、合同、Prompt...",
      date_all: "全部日期（含历史档案）",
      today_badge: "今日最新",
      hot_badge: "🔥 热门",
      hot_gate_title: "🔥 「热门」专区为免费注册会员及以上专享",
      hot_gate_sub:
        "依据各渠道评论、点赞与转发综合热度排序。免费注册即可解锁全部热门帖＋每日 3 条阅读额度＋个人收藏清单！",
      btn_register_unlock_hot: "免费注册立即解锁",
      lessons_heading: "精选 AI 实战笔记",
      hot_heading: "🔥 热门实用技巧",
      pricing_title: "简单亲民的 3 级会员方案",
      pricing_sub: "由 Stripe 安全加密收款，支持信用卡、Apple Pay 及 Google Pay，随时可自助取消。",
      tier_guest_name: "访客 Guest",
      per_forever: "/ 免注册",
      per_month: "/ 月",
      per_month_usd: "/ 月",
      tier_guest_f1: "每日免费阅读 1 条常规 AI 知识",
      tier_guest_f2: "浏览全部 AI 工具与行业分类目录",
      tier_guest_f3: "繁体／简体／English 三语文章与封面图实时切换",
      tier_guest_cta: "以访客浏览",
      tier_free_name: "免费注册会员 Free",
      tier_free_f1: "每日可阅读 3 条完整 AI 教学与指令",
      tier_free_f2: "解锁「🔥 热门」高互动精选分类",
      tier_free_f4: "个人收藏清单 + YouTube 视频教学",
      tier_free_cta: "免费注册会员",
      tier_popular: "超值推荐",
      tier_pro_name: "订阅会员 Pro Member",
      tier_pro_f1: "无限畅读全部教学、「🔥 热门」专区与所有历史档案",
      tier_pro_f2: "每日 08:00 三合一提醒（邮件早报 + 浏览器推送 + 站内）",
      tier_pro_f3: "解锁全行业职场与学生 Prompt 模板",
      tier_pro_f4: "Stripe 自动每月续费（支持信用卡 / Apple Pay），随时可取消",
      tier_pro_cta: "立即订阅（US$1/月）",
      footer_desc: "每日 08:00 整理全球实战 AI 教学",
      mob_home: "精选",
      mob_hot: "热门",
      mob_saved: "收藏",
      mob_pro: "US$1",
      mob_account: "登录",
      label_email: "邮箱地址",
      label_email_req: "邮箱地址 *",
      label_password: "密码",
      btn_login_submit: "登录账号",
      label_name: "称呼 / 姓名 *",
      label_dob: "出生年月日 (Date of Birth) *",
      hint_dob: "用于会员统计分析与个性化学习体验",
      label_password_8: "密码（必须 8 位以上）*",
      hint_pw: "密码长度需达 8 位或以上",
      label_profession: "职业范畴（参考行业分类）",
      label_daily_reminder: "开启每日 08:00 网站更新提醒（邮件 + 浏览器通知 + 站内）",
      btn_register_submit: "免费注册（每日 3 条＋解锁🔥热门帖）",
      profile_title: "会员资料与每日 08:00 提醒设置",
      unlocked_read: "已解锁",
      click_unlock: "点击阅读",
      pro_unlocked: "无限畅读",
      hot_members_only: "🔒 注册会员专享",
      steps_title: "简单上手步骤",
      prompt_title: "可直接复制的实战指令（Prompt）",
      copy_btn: "一键复制指令",
      copied_toast: "已复制指令到剪贴板！",
      tips_title: "重点提示与避坑指南",
      yt_title: "相关 YouTube 教学视频",
      yt_watch_btn: "在 YouTube 观看完整教学 ↗",
      empty_msg: "没有符合当前筛选条件的教学，请尝试切换分类或清空搜索词。",
    },
  };

  const TOOL_LABELS = { chatgpt: "ChatGPT", gemini: "Gemini", antigravity: "Antigravity", claude: "Claude", muse: "Meta Muse" };

  const state = {
    lang: localStorage.getItem("learnai_lang") || "zh",
    user: null,
    quota: { tier: "guest", used: 0, limit: 1, remaining: 1, unlocked_lesson_ids: [] },
    unreadReminders: [],
    pendingPayment: null,
    paymentConfig: null,
    schedule: null,
    lessons: [],
    ai101: { total: 101, chapters: [], items: [], loaded: false, chapter: "all", q: "" },
    activeAi101: null,
    spotlightLesson: null,
    dates: [],
    todayHkt: "",
    activeLesson: null,
    filters: {
      tab: "all",
      profession: "all",
      date: "all",
      q: "",
      bookmarked: false,
    },
  };

  const $ = (id) => document.getElementById(id);
  const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.zh[key] || key;
  const L = (zh, sc, en) => (state.lang === "en" ? en : state.lang === "sc" ? sc : zh);
  function pickLang(obj, base) {
    if (!obj) return "";
    if (state.lang === "en") return obj[base + "_en"] ?? obj[base + "_zh"] ?? "";
    if (state.lang === "sc") return obj[base + "_sc"] ?? obj[base + "_zh"] ?? "";
    return obj[base + "_zh"] ?? "";
  }

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function coverForLang(lesson) {
    if (!lesson) return "/static/covers/zh/chatgpt-triro-5c-universal-prompt-formula.svg";
    const baseCover = lesson.cover_image_zh || lesson.cover_image || "";
    if (state.lang === "en") {
      return lesson.cover_image_en || baseCover.replace("/static/covers/zh/", "/static/covers/en/");
    }
    if (state.lang === "sc") {
      return lesson.cover_image_sc || baseCover.replace("/static/covers/zh/", "/static/covers/sc/");
    }
    return baseCover.replace("/static/covers/en/", "/static/covers/zh/").replace("/static/covers/sc/", "/static/covers/zh/");
  }

  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => el.classList.remove("show"), 3000);
  }

  function openModal(id) { $(id).classList.add("open"); }
  function closeModal(id) { $(id).classList.remove("open"); }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
  }

  const LEGACY_PROF_MAP = {
    admin_clerk: "admin_hr",
    business_hr: "mgmt_consult",
    engineer: "it_eng",
    marketing: "mkt_sales",
    sales_mkt: "mkt_sales",
    design: "design_media",
    accounting: "accounting_fin",
    banking_fin: "accounting_fin",
    ops_logistics: "ops_property",
    healthcare_pro: "healthcare",
  };
  function profLabel(slug) {
    const mapped = LEGACY_PROF_MAP[slug] || slug;
    return I18N[state.lang]["prof_" + mapped] || mapped;
  }

  function updateMobileBottomNav() {
    $("mobHomeBtn").classList.toggle("active", !state.filters.bookmarked && state.filters.tab !== "hot");
    $("mobHotBtn").classList.toggle("active", !state.filters.bookmarked && state.filters.tab === "hot");
    $("mobSavedBtn").classList.toggle("active", state.filters.bookmarked);
    $("mobAccountLabel").textContent = state.user ? L("我的", "我的", "Me") : t("mob_account");
  }

  function applyLanguage() {
    if (!I18N[state.lang]) state.lang = "zh";
    document.documentElement.lang = state.lang === "en" ? "en" : state.lang === "sc" ? "zh-Hans" : "zh-Hant";
    document.querySelectorAll(".lang-btn").forEach((b) => b.classList.toggle("active", b.dataset.lang === state.lang));
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = I18N[state.lang][el.dataset.i18n];
      if (typeof val === "string") el.textContent = val;
    });
    $("searchInput").placeholder = t("search_placeholder");
    const ai101Search = $("ai101SearchInput");
    if (ai101Search) ai101Search.placeholder = t("ai101_search_ph");
    renderProfFilterState();
    renderAiTabState();
    renderDateOptions();
    renderHeaderAuth();
    renderReminderBanner();
    renderSpotlight();
    renderLessons();
    if (state.filters.tab === "ai101" && !state.filters.bookmarked) {
      renderAi101();
    }
    updateMobileBottomNav();
    const modalLangBtn = $("modalLangBtn");
    if (modalLangBtn) modalLangBtn.textContent = state.lang === "zh" ? "简体" : state.lang === "sc" ? "ENG" : "繁體";
    if ($("lessonModal").classList.contains("open")) {
      if (state.activeAi101) renderAi101Modal(state.activeAi101);
      else if (state.activeLesson) renderLessonModal(state.activeLesson);
    }
  }

  function renderSpotlight() {
    const hero = $("magazineHero");
    const showHero = !state.filters.bookmarked && state.filters.tab === "all" && state.filters.profession === "all" && !state.filters.q;
    hero.style.display = showHero ? "block" : "none";
    const sp = state.spotlightLesson || state.lessons[0];
    if (!sp) return;
    $("heroSpotlightImg").src = coverForLang(sp);
    $("heroSpotlightTitle").textContent = pickLang(sp, "title");
    $("heroSpotlightCard").onclick = () => handleOpenLesson(sp.id);
  }

  function renderHeaderAuth() {
    const badge = $("quotaBadge");
    const q = state.quota || { tier: "guest", used: 0, limit: 1 };
    badge.className = "quota-pill " + q.tier;

    if (q.tier === "subscribed") {
      badge.style.display = "inline-flex";
      badge.textContent = L("👑 Pro 無限", "👑 Pro 无限", "👑 Pro");
    } else if (q.tier === "free") {
      badge.style.display = "inline-flex";
      badge.textContent = L(`免費 ${q.used}/${q.limit}`, `免费 ${q.used}/${q.limit}`, `Free ${q.used}/${q.limit}`);
    } else {
      badge.style.display = "none";
      badge.textContent = "";
    }

    if (state.user) {
      $("guestActions").style.display = "none";
      $("memberActions").style.display = "flex";
      $("bookmarkFilterBtn").style.display = "inline-flex";
      const tierTag = state.user.tier === "subscribed" ? "PRO" : "FREE";
      $("openProfileBtn").textContent = `${state.user.display_name} (${tierTag})`;
      $("headerUpgradeBtn").style.display = state.user.tier === "subscribed" ? "none" : "inline-flex";
      $("bellReminderBtn").style.display = state.user.tier === "subscribed" ? "inline-flex" : "none";
      $("bellReminderBtn").textContent = state.user.daily_reminder ? "🔔 08:00" : "🔕 OFF";
      $("planFreeBtn").textContent =
        state.user.tier === "free"
          ? L("目前方案", "当前方案", "Current Plan")
          : L("已包含於 Pro", "已包含于 Pro", "Included in Pro");
      $("planProBtn").textContent =
        state.user.tier === "subscribed"
          ? L("✓ 已是訂閱會員", "✓ 已是订阅会员", "✓ Active Pro")
          : t("tier_pro_cta");
    } else {
      $("guestActions").style.display = "flex";
      $("memberActions").style.display = "none";
      $("bookmarkFilterBtn").style.display = "none";
      $("planFreeBtn").textContent = t("tier_free_cta");
      $("planProBtn").textContent = t("tier_pro_cta");
    }
    updateMobileBottomNav();
  }

  function renderReminderBanner() {
    const banner = $("reminderBanner");
    if (state.user && state.user.tier === "subscribed" && state.user.daily_reminder && state.unreadReminders.length > 0) {
      const latest = state.unreadReminders[0];
      $("reminderText").innerHTML = L(
        `☀️ <strong>每日 08:00 HKT 專屬提醒：</strong>今天（${escapeHtml(latest.reminder_date_hkt)}）已有 <strong>${latest.lesson_count}</strong> 條最新精選 AI 筆記與「🔥 熱門」內容上架！`,
        `☀️ <strong>每日 08:00 专属提醒：</strong>今天（${escapeHtml(latest.reminder_date_hkt)}）已有 <strong>${latest.lesson_count}</strong> 条最新精选 AI 笔记与「🔥 热门」内容上架！`,
        `☀️ <strong>Daily 08:00 HKT Briefing:</strong> <strong>${latest.lesson_count}</strong> fresh AI notes & 🔥 Hot picks are live for ${escapeHtml(latest.reminder_date_hkt)}!`
      );
      const pushBtn = $("enableWebPushQuickBtn");
      pushBtn.style.display =
        "Notification" in window && Notification.permission !== "granted" ? "inline-flex" : "none";
      banner.style.display = "block";
    } else {
      banner.style.display = "none";
    }
  }

  function renderDateOptions() {
    const sel = $("dateFilter");
    const cur = state.filters.date;
    sel.innerHTML = `<option value="all">${escapeHtml(t("date_all"))}</option>`;
    state.dates.forEach((d) => {
      const opt = document.createElement("option");
      opt.value = d;
      opt.textContent = d === state.todayHkt ? `${d} (${L("今日最新", "今日最新", "Today")})` : d;
      sel.appendChild(opt);
    });
    sel.value = cur;
  }

  function renderLessons() {
    const grid = $("lessonGrid");
    const empty = $("emptyState");
    const list = state.lessons;
    const isAi101Mode = state.filters.tab === "ai101" && !state.filters.bookmarked;
    const isHotTab = state.filters.tab === "hot" && !state.filters.bookmarked;
    const isBmMode = state.filters.bookmarked;
    const isGuest = !state.user;
    const isPro = state.quota && state.quota.tier === "subscribed";

    $("lessons").style.display = isAi101Mode ? "none" : "block";
    $("lessonsSection").style.display = isAi101Mode ? "none" : "block";
    $("ai101Section").style.display = isAi101Mode ? "block" : "none";
    if (isAi101Mode) {
      renderSpotlight();
      renderAi101();
      return;
    }

    $("profFilterGroup").style.display = isBmMode ? "none" : "flex";
    if (isBmMode) closeProfDropdown();
    $("dateFilter").style.display = isBmMode ? "none" : "inline-block";
    renderSpotlight();

    $("hotGateBanner").style.display = isHotTab && isGuest ? "flex" : "none";
    $("lessonsHeading").textContent = isBmMode
      ? L("★ 我的收藏", "★ 我的收藏", "★ My Saved Notes")
      : isHotTab ? t("hot_heading") : t("lessons_heading");
    $("lessonsMeta").textContent = isBmMode
      ? L(`已收藏 ${list.length} 篇筆記`, `已收藏 ${list.length} 篇笔记`, `${list.length} saved notes`)
      : L(
          `共 ${list.length} 篇筆記（舊文章永久保留）`,
          `共 ${list.length} 篇笔记（旧文章永久保留）`,
          `${list.length} notes (full archive preserved)`
        );

    if (!list.length) {
      grid.innerHTML = "";
      empty.textContent = isBmMode
        ? L(
            "你尚未收藏任何教學筆記，開啟教學後點擊右上角「☆ 收藏」即可加入！",
            "你尚未收藏任何教学笔记，打开教学后点击右上角「☆ 收藏」即可加入！",
            "You haven't saved any notes yet. Open a lesson and click '☆ Save' to bookmark it!"
          )
        : t("empty_msg");
      empty.style.display = "block";
      return;
    }
    empty.style.display = "none";

    grid.innerHTML = list
      .map((lesson, idx) => {
        const title = pickLang(lesson, "title");
        const summary = pickLang(lesson, "summary");
        const coverSrc = coverForLang(lesson);
        const isToday = lesson.published_date === state.todayHkt;
        const profHtml = (lesson.professions || [])
          .slice(0, 2)
          .map((p) => `<span class="prof-tag">${escapeHtml(profLabel(p))}</span>`)
          .join("");
        const ytHtml = lesson.has_youtube ? `<span class="yt-mini-tag">▶ YT</span>` : "";

        let lockHtml = "";
        if (lesson.hot_locked) {
          lockHtml = `<span class="lock-status hot-lock">${escapeHtml(t("hot_members_only"))}</span>`;
        } else if (isPro) {
          lockHtml = `<span class="lock-status unlocked">✓ ${escapeHtml(t("pro_unlocked"))}</span>`;
        } else if (!lesson.locked) {
          lockHtml = `<span class="lock-status unlocked">🔓 ${escapeHtml(t("unlocked_read"))}</span>`;
        } else {
          lockHtml = `<span class="lock-status locked">${escapeHtml(t("click_unlock"))} →</span>`;
        }

        const rankHtml = isHotTab && idx < 3 ? `<span class="cover-rank-badge">#${idx + 1} TOP</span>` : "";
        const coverOverlay = lesson.hot_locked
          ? `<div class="member-only-overlay">
               <span>🔒 ${L("免費註冊會員及以上專享熱門帖", "免费注册会员及以上专享热门帖", "Registered Members+ Only")}</span>
               <span>🔥 ${lesson.hot_score.toLocaleString()}</span>
             </div>`
          : "";

        return `
          <article class="note-card" data-lesson-id="${lesson.id}">
            <div class="note-cover-wrap">
              <img class="note-cover-img" src="${escapeHtml(coverSrc)}" alt="${escapeHtml(title)}" loading="lazy" />
              ${rankHtml}
              <div class="cover-top-right">
                ${lesson.is_hot ? `<span class="hot-float-pill">${escapeHtml(t("hot_badge"))}</span>` : ""}
                ${isToday ? `<span class="today-float-pill">${escapeHtml(t("today_badge"))}</span>` : ""}
              </div>
              ${coverOverlay}
            </div>
            <div class="note-card-body">
              <h3 class="note-card-title">${escapeHtml(title)}</h3>
              <p class="note-card-summary">${escapeHtml(summary)}</p>
              <div class="tag-row">
                <span class="tool-badge tool-${escapeHtml(lesson.ai_tool)}">${escapeHtml(TOOL_LABELS[lesson.ai_tool] || lesson.ai_tool)}</span>
                ${profHtml}
                ${ytHtml}
              </div>
              <div class="note-card-meta">
                <span class="hot-metrics" title="${state.lang === "zh" ? "熱度指標：讚好 / 留言 / 轉載" : "Engagement: Likes / Comments / Shares"}">
                  <span>👍 ${lesson.source_likes}</span>
                  <span>💬 ${lesson.source_comments}</span>
                  <span>🔁 ${lesson.source_shares}</span>
                </span>
                ${lockHtml}
              </div>
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll(".note-card").forEach((card) => {
      card.addEventListener("click", () => handleOpenLesson(Number(card.dataset.lessonId)));
    });
  }

  async function handleOpenLesson(lessonId) {
    const res = await api(`/api/lessons/${lessonId}/unlock`, { method: "POST", body: "{}" });
    if (res.status === 403 && (res.data.error_code === "QUOTA_EXCEEDED" || res.data.error_code === "HOT_MEMBERS_ONLY")) {
      state.quota = res.data.quota;
      renderHeaderAuth();
      showUpgradeModal(res.data);
      return;
    }
    if (!res.ok) {
      showToast(res.data.error || "Unable to load lesson");
      return;
    }
    state.quota = res.data.quota;
    state.activeAi101 = null;
    state.activeLesson = res.data.lesson;
    const idx = state.lessons.findIndex((x) => x.id === lessonId);
    if (idx !== -1) state.lessons[idx] = res.data.lesson;
    renderHeaderAuth();
    renderLessons();
    renderLessonModal(res.data.lesson);
    openModal("lessonModal");
  }

  function renderLessonModal(lesson) {
    const title = pickLang(lesson, "title");
    const summary = pickLang(lesson, "summary");
    const steps = pickLang(lesson, "steps") || [];
    const prompt = pickLang(lesson, "prompt");
    const tips = pickLang(lesson, "tips") || [];
    const ytTitle = pickLang(lesson, "youtube_title") || title;

    $("lessonModalBadges").innerHTML = `
      <span class="tool-badge tool-${escapeHtml(lesson.ai_tool)}">${escapeHtml(TOOL_LABELS[lesson.ai_tool] || lesson.ai_tool)}</span>
      ${lesson.is_hot ? `<span class="hot-float-pill">🔥 ${L("熱門", "热门", "Hot")} ${lesson.hot_score.toLocaleString()}</span>` : ""}
      <span style="font-size:12px; color:var(--text-muted); font-weight:600;">${escapeHtml(lesson.published_date)} · ${lesson.read_minutes || 3} min</span>
    `;

    const bmBtn = $("modalBookmarkBtn");
    if (state.user) {
      bmBtn.style.display = "inline-flex";
      bmBtn.textContent = lesson.is_bookmarked ? L("★ 已收藏", "★ 已收藏", "★ Saved") : L("☆ 收藏", "☆ 收藏", "☆ Save");
      bmBtn.onclick = async () => {
        const r = await api(`/api/lessons/${lesson.id}/bookmark`, { method: "POST", body: "{}" });
        if (r.ok) {
          lesson.is_bookmarked = r.data.bookmarked;
          renderLessonModal(lesson);
          if (state.filters.bookmarked) loadLessons();
          showToast(lesson.is_bookmarked ? L("已收藏筆記", "已收藏笔记", "Saved") : L("已取消收藏", "已取消收藏", "Removed"));
        }
      };
    } else {
      bmBtn.style.display = "none";
    }

    const profTags = (lesson.professions || [])
      .map((p) => `<span class="prof-tag">${escapeHtml(profLabel(p))}</span>`)
      .join("");
    const stepsHtml = (steps || [])
      .map((s, i) => `<li class="step-item"><span class="step-num">${i + 1}</span><div>${escapeHtml(s)}</div></li>`)
      .join("");
    const tipsHtml = (tips || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("");

    const ytUrl = lesson.youtube_video_id
      ? `https://www.youtube.com/watch?v=${encodeURIComponent(lesson.youtube_video_id)}`
      : `https://www.youtube.com/results?search_query=${encodeURIComponent(lesson.youtube_search_query || lesson.title_en)}`;

    const ytEmbedHtml = lesson.youtube_video_id
      ? `<div class="youtube-iframe-wrap">
           <iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(lesson.youtube_video_id)}"
             title="${escapeHtml(ytTitle)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
         </div>`
      : "";

    $("lessonModalBody").innerHTML = `
      <img src="${escapeHtml(coverForLang(lesson))}" alt="${escapeHtml(title)}" class="reader-cover" />
      <h2 style="margin:0 0 8px; font-size:21px; line-height:1.38;">${escapeHtml(title)}</h2>
      <p style="margin:0 0 12px; color:var(--text-secondary); font-size:14.8px;">${escapeHtml(summary)}</p>
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:20px;">
        <div class="tag-row" style="margin:0; padding:0;">${profTags}</div>
        <span class="hot-metrics" style="font-size:12.5px; color:var(--text-muted);">
          👍 ${lesson.source_likes} · 💬 ${lesson.source_comments} · 🔁 ${lesson.source_shares}
        </span>
      </div>

      <h3 style="margin:0 0 10px; font-size:16px;">🧭 ${escapeHtml(t("steps_title"))}</h3>
      <ol class="step-list">${stepsHtml}</ol>

      ${
        prompt
          ? `<div class="prompt-box">
               <div class="prompt-box-head">
                 <span>📋 ${escapeHtml(t("prompt_title"))}</span>
                 <button type="button" class="btn btn-secondary btn-sm" id="copyPromptBtn">${escapeHtml(t("copy_btn"))}</button>
               </div>
               <pre class="prompt-pre" id="promptPre"></pre>
             </div>`
          : ""
      }

      ${
        tipsHtml
          ? `<div class="tips-box">
               <strong style="font-size:14px; color:#92400e;">💡 ${escapeHtml(t("tips_title"))}</strong>
               <ul>${tipsHtml}</ul>
             </div>`
          : ""
      }

      ${
        lesson.has_youtube
          ? `<h3 style="margin:0 0 10px; font-size:16px;">🎬 ${escapeHtml(t("yt_title"))}</h3>
             <div class="youtube-box">
               ${ytEmbedHtml}
               <div class="youtube-card-body">
                 <div style="display:flex; align-items:center; gap:12px;">
                   <span class="yt-play-badge">▶</span>
                   <div>
                     <div style="font-weight:700; font-size:14px;">${escapeHtml(ytTitle)}</div>
                     <div style="font-size:12px; color:var(--text-muted);">${escapeHtml(lesson.youtube_channel || "YouTube Tutorial")}</div>
                   </div>
                 </div>
                 <a href="${ytUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">${escapeHtml(t("yt_watch_btn"))}</a>
               </div>
             </div>`
          : ""
      }
    `;

    if (prompt) {
      $("promptPre").textContent = prompt;
      $("copyPromptBtn").addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(prompt);
          showToast(t("copied_toast"));
        } catch {
          showToast("Copied");
        }
      });
    }
  }

  async function showUpgradeModal(quotaPayload = null) {
    const isZh = state.lang === "zh";
    const isGuest = !state.user;
    const reason = quotaPayload ? (isZh ? quotaPayload.error_zh : quotaPayload.error_en) : "";

    if (!state.paymentConfig) {
      const pc = await api("/api/payment-config");
      if (pc.ok) state.paymentConfig = pc.data;
    }
    const cfg = state.paymentConfig || {
      price_usd: 1,
      stripe_configured: false,
    };

    $("upgradeModalTitle").textContent = isGuest
      ? isZh ? "免費註冊解鎖「🔥 熱門」與更多教學" : "Register Free to Unlock 🔥 Hot & More"
      : isZh ? "升級訂閱會員 Pro（US$1 / 月）" : "Upgrade to Pro (US$1 / month)";

    if (isGuest) {
      $("upgradeModalBody").innerHTML = `
        ${reason ? `<div class="tips-box" style="margin-bottom:14px;"><strong>${escapeHtml(reason)}</strong></div>` : ""}
        <div style="display:flex; flex-direction:column; gap:12px;">
          <div class="panel-card" style="padding:16px;">
            <strong>${isZh ? "選項 1：免費註冊會員（US$0）" : "Option 1: Register Free (US$0)"}</strong>
            <p style="margin:6px 0 12px; font-size:13.5px; color:var(--text-secondary);">
              ${isZh ? "立即解鎖全部「🔥 熱門」帖 + 每日 3 條教學 + 個人收藏清單！" : "Unlock all 🔥 Hot posts + 3 lessons/day + personal bookmarks!"}
            </p>
            <button type="button" class="btn btn-primary" style="width:100%;" id="modalGoRegisterBtn">
              ${isZh ? "免費註冊（20 秒完成）" : "Register Free (20 sec)"}
            </button>
          </div>
          <div class="panel-card" style="padding:16px; border-color:var(--note-green);">
            <strong>${isZh ? "選項 2：訂閱會員 Pro（US$1 / 月）" : "Option 2: Pro Member (US$1 / mo)"}</strong>
            <p style="margin:6px 0 12px; font-size:13.5px; color:var(--text-secondary);">
              ${isZh ? "註冊後由 Stripe 安全結帳（支援信用卡 / Apple Pay），無限暢讀全部檔案庫！" : "Pay securely via Stripe (Card / Apple Pay) for unlimited archive access!"}
            </p>
            <button type="button" class="btn btn-pro" style="width:100%;" id="modalGoRegisterProBtn">
              ${isZh ? "先註冊並升級 US$1/月" : "Register & Go Pro (US$1/mo)"}
            </button>
          </div>
        </div>
      `;
      $("modalGoRegisterBtn").onclick = () => {
        closeModal("upgradeModal");
        openAuthModal("register");
      };
      $("modalGoRegisterProBtn").onclick = () => {
        closeModal("upgradeModal");
        window.__upgradeAfterRegister = true;
        openAuthModal("register");
      };
    } else {
      $("upgradeModalBody").innerHTML = `
        ${reason ? `<div class="tips-box" style="margin-bottom:14px;"><strong>${escapeHtml(reason)}</strong></div>` : ""}
        <div style="background:var(--primary-soft); border:1px solid #99f6e4; border-radius:14px; padding:14px 16px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center;">
          <div>
            <strong>Learn AI Asia Pro</strong>
            <div style="font-size:12.5px; color:var(--text-secondary);">${isZh ? "無限暢讀全站 + 歷史檔案 + 每日 08:00 提醒" : "Unlimited notes + archive + 8 AM reminders"}</div>
          </div>
          <div style="text-align:right;">
            <strong style="font-size:22px; color:var(--note-green-dark);">US$1</strong>
            <div style="font-size:11.5px; color:var(--text-muted);">/ ${isZh ? "月" : "month"}</div>
          </div>
        </div>

        <form id="stripePayForm">
          <p style="font-size:13px; color:var(--text-secondary); margin:0 0 12px;">
            ${
              cfg.stripe_configured
                ? isZh
                  ? "點擊後將安全跳轉至 Stripe 官方結帳頁，每月自動扣款 US$1（支援信用卡 / Apple Pay / Google Pay），隨時可於個人頁面自助取消。"
                  : "Redirects securely to Stripe Checkout (auto-renews US$1/mo via Card, Apple Pay or Google Pay; cancel anytime)."
                : isZh
                  ? "目前為 Stripe 測試體驗模式（管理員於後台填入 Stripe Secret Key 即自動切換真實扣款）。點擊下方即時開通測試！"
                  : "Stripe instant test mode active (add live Stripe Secret Key in admin to charge real cards)."
            }
          </p>
          <div class="form-group">
            <label class="form-label">${isZh ? "付款方式（Stripe 安全加密）" : "Payment Method (Stripe)"}</label>
            <select id="payMethod" class="select">
              <option value="stripe_card">Stripe — Visa / Mastercard</option>
              <option value="stripe_apple_pay">Stripe — Apple Pay / Google Pay</option>
            </select>
          </div>
          <button type="submit" class="btn btn-pro" style="width:100%;">
            ${isZh ? "以 Stripe 訂閱 US$1/月（即時解鎖）" : "Subscribe via Stripe (US$1/mo)"}
          </button>
        </form>
      `;

      $("stripePayForm").onsubmit = async (e) => {
        e.preventDefault();
        const r = await api("/api/stripe/create-checkout", {
          method: "POST",
          body: JSON.stringify({ payment_method: $("payMethod").value }),
        });
        if (!r.ok) {
          showToast(r.data.error || "Checkout failed");
          return;
        }
        if (r.data.checkout_url) {
          window.location.href = r.data.checkout_url;
          return;
        }
        state.user = r.data.user;
        state.quota = r.data.quota;
        closeModal("upgradeModal");
        showToast(isZh ? "🎉 訂閱成功！已解鎖全站無限 AI 筆記！" : "🎉 Welcome to Pro! All notes unlocked!");
        await loadLessons();
        renderHeaderAuth();
      };
    }

    openModal("upgradeModal");
  }

  function openAuthModal(tab = "login") {
    $("authError").classList.remove("show");
    const isReg = tab === "register";
    $("tabLoginBtn").classList.toggle("active", !isReg);
    $("tabRegisterBtn").classList.toggle("active", isReg);
    $("loginForm").style.display = isReg ? "none" : "block";
    $("registerForm").style.display = isReg ? "block" : "none";
    $("authModalTitle").textContent = isReg
      ? state.lang === "zh" ? "免費註冊（解鎖🔥熱門＋每日 3 條教學）" : "Create Free Account"
      : state.lang === "zh" ? "會員登入" : "Member Sign In";
    openModal("authModal");
  }

  async function requestBrowserPushPermission() {
    if (!("Notification" in window)) {
      showToast(state.lang === "zh" ? "此瀏覽器不支援系統桌面通知，仍可使用 Email 及站內提醒" : "Browser notifications unavailable; Email & in-app alerts remain active");
      return false;
    }
    const perm = await Notification.requestPermission();
    if (perm === "granted") {
      await api("/api/profile/preferences", {
        method: "POST",
        body: JSON.stringify({ web_push_enabled: true, daily_reminder: true }),
      });
      await loadMe();
      showToast(state.lang === "zh" ? "✅ 已開啟每日香港時間 08:00 瀏覽器通知！" : "✅ Daily 08:00 HKT browser push enabled!");
      return true;
    }
    showToast(state.lang === "zh" ? "未授予瀏覽器通知權限，系統仍會透過 Email 與站內橫幅提醒你" : "Permission declined; Email & in-app reminders stay active");
    return false;
  }

  async function triggerTest8amNotification() {
    const r = await api("/api/reminders/test-8am", { method: "POST", body: "{}" });
    if (!r.ok) return;
    const isZh = state.lang === "zh";
    const title = isZh ? r.data.title_zh : r.data.title_en;
    const body = isZh ? r.data.body_zh : r.data.body_en;
    if ("Notification" in window && Notification.permission === "granted") {
      new Notification(title, { body, icon: "/static/favicon.svg" });
    }
    showToast(`🔔 ${title} ${body}`);
  }

  function showProfileModal() {
    if (!state.user) return;
    const isZh = state.lang === "zh";
    const u = state.user;
    const pushSupported = "Notification" in window;
    const pushPerm = pushSupported ? Notification.permission : "unsupported";

    const isProUser = u.tier === "subscribed";
    const reminderBlockHtml = isProUser
      ? `<div style="margin-top:14px; padding:14px; background:var(--primary-soft); border:1px solid #99f6e4; border-radius:14px;">
          <strong style="font-size:13.5px; color:var(--note-green-dark);">⏰ ${isZh ? "每日香港時間 08:00 三合一提醒（Pro 專享）" : "Daily 08:00 HKT 3-in-1 Reminder (Pro)"}</strong>
          <label class="checkbox-row" style="margin:8px 0;">
            <input type="checkbox" id="profileReminderCheck" ${u.daily_reminder ? "checked" : ""} style="margin-top:3px;" />
            <span>${isZh ? "每日 08:00 發送 Email 早報及站內提示" : "Daily 08:00 HKT Email & in-app briefing"}</span>
          </label>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" class="btn btn-secondary btn-sm" id="modalEnablePushBtn">
              ${pushPerm === "granted" ? (isZh ? "✓ 瀏覽器通知已啟用" : "✓ Push Enabled") : isZh ? "🔔 開啟瀏覽器推送" : "🔔 Enable Push"}
            </button>
            <button type="button" class="btn btn-ghost btn-sm" id="modalTest8amBtn">${isZh ? "發送 08:00 測試提醒" : "Test 8 AM Alert"}</button>
          </div>
        </div>`
      : `<div style="margin-top:14px; padding:14px; background:var(--bg); border:1px solid var(--border); border-radius:14px;">
          <strong style="font-size:13.5px; color:var(--text);">🔒 ${isZh ? "每日香港時間 08:00 三合一提醒為 Pro 會員專享" : "Daily 08:00 HKT 3-in-1 Reminders Are Pro-Only"}</strong>
          <p style="margin:6px 0 0; font-size:12.5px; color:var(--text-secondary);">
            ${isZh ? "升級訂閱會員（US$1/月）即可解鎖每日 08:00 Email 早報、瀏覽器推送與站內更新提醒，兼享全站無限暢讀。" : "Upgrade to Pro (US$1/mo) for daily 08:00 HKT Email digests, browser push, in-app reminders & unlimited reading."}
          </p>
        </div>`;

    $("profileModalBody").innerHTML = `
      <div class="status-row"><span class="status-label">${isZh ? "稱呼" : "Name"}</span><span class="status-val">${escapeHtml(u.display_name)}</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "電郵" : "Email"}</span><span class="status-val">${escapeHtml(u.email)}</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "出生年月日" : "DOB"}</span><span class="status-val">${escapeHtml(u.date_of_birth)} (${u.age}${isZh ? "歲" : "y"})</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "職業範疇" : "Sector"}</span><span class="status-val">${escapeHtml(profLabel(u.profession))}</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "會員等級" : "Membership"}</span><span class="status-val">${isProUser ? "👑 Pro (US$1/mo)" : isZh ? "免費會員 (每日 3 條 + 🔥熱門)" : "Free (3/day + 🔥Hot)"}</span></div>
      ${u.subscription_expires_at ? `<div class="status-row"><span class="status-label">${isZh ? "訂閱有效至" : "Valid Until"}</span><span class="status-val">${escapeHtml(u.subscription_expires_at)}</span></div>` : ""}
      ${reminderBlockHtml}

      <div style="display:flex; gap:8px; margin-top:16px; flex-wrap:wrap;">
        ${isProUser ? `<button type="button" class="btn btn-primary" id="saveProfileBtn" style="flex:1;">${isZh ? "儲存設定" : "Save"}</button>` : ""}
        ${
          !isProUser
            ? `<button type="button" class="btn btn-pro" id="profileUpgradeBtn" style="flex:1;">${isZh ? "升級 US$1/月（解鎖 08:00 提醒＋無限暢讀）" : "Go Pro US$1/mo (Unlock 8 AM Alerts)"}</button>`
            : `<button type="button" class="btn btn-secondary" id="manageStripePortalBtn">${isZh ? "管理 Stripe 訂閱" : "Manage Billing"}</button>`
        }
        <button type="button" class="btn btn-danger btn-sm" id="profileLogoutBtn" style="width:100%; margin-top:4px;">${isZh ? "登出帳號" : "Log Out"}</button>
      </div>
    `;

    const enablePushBtn = $("modalEnablePushBtn");
    if (enablePushBtn) enablePushBtn.onclick = async () => { await requestBrowserPushPermission(); showProfileModal(); };
    const test8amBtn = $("modalTest8amBtn");
    if (test8amBtn) test8amBtn.onclick = triggerTest8amNotification;
    const saveBtn = $("saveProfileBtn");
    if (saveBtn) {
      saveBtn.onclick = async () => {
        const r = await api("/api/profile/preferences", {
          method: "POST",
          body: JSON.stringify({
            daily_reminder: $("profileReminderCheck").checked,
            web_push_enabled: Notification && Notification.permission === "granted",
            preferred_lang: state.lang,
            profession: u.profession,
          }),
        });
        if (r.ok) {
          state.user = r.data.user;
          renderHeaderAuth();
          renderReminderBanner();
          closeModal("profileModal");
          showToast(isZh ? "✅ 已儲存每日 08:00 提醒設定！" : "✅ Reminder settings saved!");
        }
      };
    }
    const upBtn = $("profileUpgradeBtn");
    if (upBtn) {
      upBtn.onclick = () => { closeModal("profileModal"); showUpgradeModal(); };
    }
    const portalBtn = $("manageStripePortalBtn");
    if (portalBtn) {
      portalBtn.onclick = async () => {
        const r = await api("/api/stripe/portal", { method: "POST", body: "{}" });
        if (r.ok && r.data.portal_url) window.location.href = r.data.portal_url;
        else showToast(r.data.error || "Unable to open billing portal");
      };
    }
    $("profileLogoutBtn").onclick = async () => {
      closeModal("profileModal");
      await performLogout();
    };
    openModal("profileModal");
  }

  async function performLogout() {
    await api("/api/auth/logout", { method: "POST", body: "{}" });
    state.user = null;
    state.filters.bookmarked = false;
    $("bookmarkFilterBtn").classList.remove("active");
    showToast(state.lang === "zh" ? "已安全登出" : "Signed out");
    await loadMe();
    await loadLessons();
  }

  function startClient8amWatcher() {
    setInterval(() => {
      if (!state.user || state.user.tier !== "subscribed" || !state.user.daily_reminder) return;
      const nowHkt = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Hong_Kong" }));
      const key = `learnai_8am_notified_${nowHkt.toISOString().slice(0, 10)}`;
      if (nowHkt.getHours() === 8 && nowHkt.getMinutes() <= 5 && !localStorage.getItem(key)) {
        localStorage.setItem(key, "1");
        triggerTest8amNotification();
      }
    }, 60000);
  }

  async function loadMe() {
    const res = await api("/api/me");
    if (res.ok) {
      state.user = res.data.user;
      state.quota = res.data.quota;
      state.unreadReminders = res.data.unread_reminders || [];
      state.pendingPayment = res.data.pending_payment || null;
      state.schedule = res.data.schedule;
      if (state.schedule) $("nextSyncVal").textContent = state.schedule.next_update_hkt;
      renderHeaderAuth();
      renderReminderBanner();
    }
  }

  async function loadLessons() {
    const params = new URLSearchParams();
    if (state.filters.bookmarked) {
      params.set("bookmarked", "1");
    } else {
      if (state.filters.tab === "hot") {
        params.set("category", "hot");
      } else if (state.filters.tab !== "all") {
        params.set("ai_tool", state.filters.tab);
      }
      if (state.filters.profession !== "all") params.set("profession", state.filters.profession);
      if (state.filters.date !== "all") params.set("date", state.filters.date);
    }
    if (state.filters.q) params.set("q", state.filters.q);

    const res = await api("/api/lessons?" + params.toString());
    if (res.ok) {
      state.lessons = res.data.lessons || [];
      if (!state.spotlightLesson && state.lessons.length) {
        // Pick highest-engagement regular or featured lesson for spotlight
        state.spotlightLesson = state.lessons.find((l) => !l.is_hot) || state.lessons[0];
      }
      state.quota = res.data.quota;
      state.dates = res.data.dates || [];
      state.todayHkt = res.data.today_hkt || "";
      const tc = res.data.tool_counts || {};
      ["all", "hot", "chatgpt", "gemini", "antigravity", "claude", "muse"].forEach((k) => {
        const el = $("count-" + k);
        if (el) el.textContent = tc[k] ?? 0;
      });
      renderDateOptions();
      renderHeaderAuth();
      renderLessons();
      updateMobileBottomNav();
    }
  }

  function closeProfDropdown() {
    const menu = $("profDropdownMenu");
    const btn = $("profSpecificBtn");
    if (menu) menu.classList.remove("open");
    if (btn) btn.setAttribute("aria-expanded", "false");
  }

  function renderProfFilterState() {
    const cur = state.filters.profession;
    const isAll = cur === "all";
    const isWorker = cur === "worker";
    const isStudent = cur === "student";
    const isSpecific = !isAll && !isWorker && !isStudent;

    const allBtn = $("profAllBtn");
    const workerBtn = $("profWorkerBtn");
    const studentBtn = $("profStudentBtn");
    const specBtn = $("profSpecificBtn");
    const specLabel = $("profSpecificLabel");

    if (allBtn) allBtn.classList.toggle("active", isAll);
    if (workerBtn) workerBtn.classList.toggle("active", isWorker);
    if (studentBtn) studentBtn.classList.toggle("active", isStudent);
    if (specBtn) specBtn.classList.toggle("active", isSpecific);
    if (specLabel) {
      specLabel.textContent = isSpecific
        ? `${t("prof_specific_prefix")}${profLabel(cur)}`
        : t("prof_specific");
    }
    const menu = $("profDropdownMenu");
    if (menu) {
      menu.querySelectorAll(".prof-option").forEach((opt) => {
        const selected = isSpecific && opt.dataset.prof === cur;
        opt.classList.toggle("selected", selected);
        opt.setAttribute("aria-selected", selected ? "true" : "false");
      });
    }
  }

  async function loadAi101() {
    const params = new URLSearchParams();
    if (state.ai101.chapter !== "all") params.set("chapter", state.ai101.chapter);
    const q = (state.ai101.q || state.filters.q || "").trim();
    if (q) params.set("q", q);
    const res = await api("/api/ai101?" + params.toString());
    if (res.ok) {
      state.ai101.total = res.data.total || 101;
      state.ai101.chapters = res.data.chapters || [];
      state.ai101.items = res.data.items || [];
      state.ai101.loaded = true;
      const cntEl = $("count-ai101");
      if (cntEl) cntEl.textContent = state.ai101.total;
      if (state.filters.tab === "ai101" && !state.filters.bookmarked) renderAi101();
    }
  }

  function renderAi101() {
    const bar = $("ai101ChapterBar");
    const grid = $("ai101Grid");
    const empty = $("ai101Empty");
    if (!bar || !grid) return;

    const chapLabel = (c) => (state.lang === "en" ? c.en : state.lang === "sc" ? (c.sc || c.zh) : c.zh);
    const allLabel = L(`全部 ${state.ai101.total} 問`, `全部 ${state.ai101.total} 问`, `All ${state.ai101.total} Guides`);
    const chapBtns = [
      `<button type="button" class="pill-btn ${state.ai101.chapter === "all" ? "active" : ""}" data-chap="all">${escapeHtml(allLabel)}</button>`,
      ...state.ai101.chapters.map(
        (c) =>
          `<button type="button" class="pill-btn ${state.ai101.chapter === c.id ? "active" : ""}" data-chap="${escapeHtml(c.id)}">${escapeHtml(c.icon)} ${escapeHtml(chapLabel(c))} (${c.count})</button>`
      ),
    ];
    bar.innerHTML = chapBtns.join("");
    bar.querySelectorAll(".pill-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.ai101.chapter = btn.dataset.chap;
        loadAi101();
      });
    });

    const activeChap = state.ai101.chapters.find((c) => c.id === state.ai101.chapter);
    $("ai101ListHeading").textContent = activeChap
      ? `${activeChap.icon} ${chapLabel(activeChap)}`
      : allLabel;
    $("ai101Meta").textContent = L(
      `顯示 ${state.ai101.items.length} / ${state.ai101.total} 篇 · 全部免費免扣額度`,
      `显示 ${state.ai101.items.length} / ${state.ai101.total} 篇 · 全部免费免扣额度`,
      `Showing ${state.ai101.items.length} / ${state.ai101.total} guides · 100% Free`
    );

    if (!state.ai101.items.length) {
      grid.innerHTML = "";
      empty.textContent = L(
        "沒有符合的 AI 101 問答，請嘗試其他關鍵字或切換章節。",
        "没有符合的 AI 101 问答，请尝试其他关键字或切换章节。",
        "No matching AI 101 guides found. Try another keyword or chapter."
      );
      empty.style.display = "block";
      return;
    }
    empty.style.display = "none";

    grid.innerHTML = state.ai101.items
      .map((item) => {
        const title = pickLang(item, "title");
        const tldr = pickLang(item, "tldr");
        const chapName = pickLang(item, "chapter");
        const toolBadge =
          item.recommended_tool && item.recommended_tool !== "all"
            ? `<span class="tool-badge tool-${escapeHtml(item.recommended_tool)}">${escapeHtml(TOOL_LABELS[item.recommended_tool] || item.recommended_tool)}</span>`
            : `<span style="color:#047857;">✓ ${L("免費開放", "免费开放", "Free")}</span>`;
        return `
          <article class="ai101-card" data-qid="${item.id}">
            <div class="ai101-card-top">
              <span class="ai101-q-code">${escapeHtml(item.code)}</span>
              <span class="ai101-chap-tag">${escapeHtml(item.chapter_icon)} ${escapeHtml(chapName)}</span>
            </div>
            <h4 class="ai101-card-title">${escapeHtml(title)}</h4>
            <p class="ai101-card-tldr">${escapeHtml(tldr)}</p>
            <div class="ai101-card-foot">
              ${toolBadge}
              <span style="color:#4338ca;">${L("閱讀完整解說 →", "阅读完整解说 →", "Read Guide →")}</span>
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll(".ai101-card").forEach((card) => {
      card.addEventListener("click", () => {
        const qid = Number(card.dataset.qid);
        const found = state.ai101.items.find((x) => x.id === qid);
        if (found) openAi101Modal(found);
      });
    });
  }

  function openAi101Modal(item) {
    state.activeLesson = null;
    state.activeAi101 = item;
    renderAi101Modal(item);
    openModal("lessonModal");
  }

  function renderAi101Modal(item) {
    const title = pickLang(item, "title");
    const tldr = pickLang(item, "tldr");
    const body = pickLang(item, "body");
    const example = pickLang(item, "example");
    const takeaway = pickLang(item, "takeaway");
    const chapName = pickLang(item, "chapter");

    $("modalBookmarkBtn").style.display = "none";
    $("lessonModalBadges").innerHTML = `
      <span class="ai101-q-code" style="font-size:13px;">📘 ${escapeHtml(item.code)}</span>
      <span class="prof-tag">${escapeHtml(item.chapter_icon)} ${escapeHtml(chapName)}</span>
      <span class="lock-status unlocked">✓ ${L("100% 免費開放 · 不扣額度", "100% 免费开放 · 不扣额度", "100% Free · No Quota Used")}</span>
    `;

    const bodyHtml = escapeHtml(body)
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\n/g, "<br/>");

    const curIdx = state.ai101.items.findIndex((x) => x.id === item.id);
    const prevItem = curIdx > 0 ? state.ai101.items[curIdx - 1] : null;
    const nextItem = curIdx !== -1 && curIdx < state.ai101.items.length - 1 ? state.ai101.items[curIdx + 1] : null;

    $("lessonModalBody").innerHTML = `
      <h2 style="margin:0 0 14px; font-size:21px; line-height:1.4;">${escapeHtml(item.code)}｜${escapeHtml(title)}</h2>

      <div class="ai101-tldr-box">
        <div style="font-size:12px; font-weight:800; color:#4338ca; margin-bottom:4px;">⚡ ${L("一句話重點（TL;DR）", "一句话重点（TL;DR）", "Quick Answer (TL;DR)")}</div>
        <strong>${escapeHtml(tldr)}</strong>
      </div>

      <h3 style="margin:0 0 10px; font-size:16px;">📖 ${L("白話深入淺出解說", "白话深入浅出解说", "Plain-English Explanation")}</h3>
      <div style="font-size:15px; line-height:1.8; color:var(--text); margin-bottom:16px;">${bodyHtml}</div>

      <div class="ai101-example-box">
        <div style="font-size:12.5px; font-weight:800; color:#0f766e; margin-bottom:4px;">🎯 ${L("實際應用例子", "实际应用例子", "Real-World Example")}</div>
        <div>${escapeHtml(example)}</div>
      </div>

      <div class="tips-box">
        <strong style="font-size:14px; color:#92400e;">💡 ${L("新手必記重點", "新手必记重点", "Key Takeaway")}</strong>
        <p style="margin:6px 0 0; font-size:14.2px; color:#78350f;">${escapeHtml(takeaway)}</p>
      </div>

      ${
        !state.user
          ? `<div style="background:var(--obsidian); color:#fff; border-radius:14px; padding:14px 16px; display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;">
               <div style="font-size:13.5px;">
                 <strong>${L("睇完概念想落手試實戰 Prompt？", "看完概念想动手试实战 Prompt？", "Ready to try hands-on prompts?")}</strong>
                 <div style="font-size:12px; color:#cbd5e1; margin-top:2px;">${L("免費註冊即享每日 3 條實戰筆記＋解鎖 🔥 熱門實用技巧！", "免费注册即享每日 3 条实战笔记＋解锁 🔥 热门实用技巧！", "Register free for 3 practical playbooks/day + 🔥 Trending tips!")}</div>
               </div>
               <button type="button" class="btn btn-primary btn-sm" id="ai101RegisterCta">${L("免費註冊", "免费注册", "Register Free")}</button>
             </div>`
          : ""
      }

      <div class="ai101-nav-row">
        ${prevItem ? `<button type="button" class="btn btn-secondary btn-sm" id="ai101PrevBtn">← ${escapeHtml(prevItem.code)} ${L("上一問", "上一问", "Prev")}</button>` : `<span></span>`}
        ${nextItem ? `<button type="button" class="btn btn-primary btn-sm" id="ai101NextBtn">${L("下一問", "下一问", "Next")} ${escapeHtml(nextItem.code)} →</button>` : `<span></span>`}
      </div>
    `;

    const regCta = $("ai101RegisterCta");
    if (regCta) {
      regCta.onclick = () => { closeModal("lessonModal"); openAuthModal("register"); };
    }
    const prevBtn = $("ai101PrevBtn");
    if (prevBtn && prevItem) {
      prevBtn.onclick = () => { openAi101Modal(prevItem); $("lessonModal").querySelector(".modal").scrollTop = 0; };
    }
    const nextBtn = $("ai101NextBtn");
    if (nextBtn && nextItem) {
      nextBtn.onclick = () => { openAi101Modal(nextItem); $("lessonModal").querySelector(".modal").scrollTop = 0; };
    }
  }

  function closeAiDropdown() {
    const menu = $("aiToolDropdownMenu");
    const btn = $("aiToolDropdownBtn");
    if (menu) menu.classList.remove("open");
    if (btn) btn.setAttribute("aria-expanded", "false");
  }

  function renderAiTabState() {
    const tab = state.filters.tab;
    const isSpecificAi = Boolean(TOOL_LABELS[tab]);
    $("toolFilterGroup").querySelectorAll(".note-tab[data-tool]").forEach((b) => {
      b.classList.toggle("active", b.dataset.tool === tab);
    });
    const aiBtn = $("aiToolDropdownBtn");
    const aiLabel = $("aiToolDropdownLabel");
    if (aiBtn) aiBtn.classList.toggle("active", isSpecificAi);
    if (aiLabel) {
      aiLabel.textContent = isSpecificAi
        ? `${t("tab_ai_tools_prefix")}${TOOL_LABELS[tab]}`
        : t("tab_ai_tools");
    }
    const menu = $("aiToolDropdownMenu");
    if (menu) {
      menu.querySelectorAll(".ai-tool-option").forEach((opt) => {
        const selected = isSpecificAi && opt.dataset.tool === tab;
        opt.classList.toggle("selected", selected);
        opt.setAttribute("aria-selected", selected ? "true" : "false");
      });
    }
  }

  function switchMainTab(tabName) {
    state.filters.bookmarked = false;
    $("bookmarkFilterBtn").classList.remove("active");
    state.filters.tab = tabName;
    closeAiDropdown();
    renderAiTabState();
    if (tabName === "ai101") {
      if (!state.ai101.loaded) loadAi101();
      renderLessons();
    } else {
      loadLessons();
    }
  }

  function bindEvents() {
    document.querySelectorAll(".lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.lang = btn.dataset.lang;
        localStorage.setItem("learnai_lang", state.lang);
        applyLanguage();
      });
    });

    const modalLangBtn = $("modalLangBtn");
    if (modalLangBtn) {
      modalLangBtn.addEventListener("click", () => {
        state.lang = state.lang === "zh" ? "sc" : state.lang === "sc" ? "en" : "zh";
        localStorage.setItem("learnai_lang", state.lang);
        applyLanguage();
      });
    }

    $("mobileSearchBtn").addEventListener("click", () => {
      const wrap = $("headerSearchWrap");
      wrap.classList.toggle("open");
      if (wrap.classList.contains("open")) $("searchInput").focus();
    });

    document.querySelectorAll("[data-close]").forEach((btn) => {
      btn.addEventListener("click", () => closeModal(btn.dataset.close));
    });
    document.querySelectorAll(".modal-backdrop").forEach((bd) => {
      bd.addEventListener("click", (e) => { if (e.target === bd) bd.classList.remove("open"); });
    });

    $("openLoginBtn").addEventListener("click", () => openAuthModal("login"));
    $("openRegisterBtn").addEventListener("click", () => openAuthModal("register"));
    $("hotGateRegisterBtn").addEventListener("click", () => openAuthModal("register"));
    $("tabLoginBtn").addEventListener("click", () => openAuthModal("login"));
    $("tabRegisterBtn").addEventListener("click", () => openAuthModal("register"));
    $("openProfileBtn").addEventListener("click", showProfileModal);
    $("bellReminderBtn").addEventListener("click", showProfileModal);
    $("enableWebPushQuickBtn").addEventListener("click", requestBrowserPushPermission);
    $("headerUpgradeBtn").addEventListener("click", () => showUpgradeModal());
    $("logoutBtn").addEventListener("click", performLogout);

    // Mobile Bottom App Navigation
    $("mobHomeBtn").addEventListener("click", () => {
      switchMainTab("all");
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("mobHotBtn").addEventListener("click", () => {
      switchMainTab("hot");
      $("lessons").scrollIntoView({ behavior: "smooth" });
    });
    $("mobSavedBtn").addEventListener("click", () => {
      if (!state.user) { openAuthModal("login"); return; }
      state.filters.bookmarked = true;
      $("bookmarkFilterBtn").classList.add("active");
      loadLessons();
      $("lessons").scrollIntoView({ behavior: "smooth" });
    });
    $("mobProBtn").addEventListener("click", () => {
      if (state.user && state.user.tier === "subscribed") showProfileModal();
      else showUpgradeModal();
    });
    $("mobAccountBtn").addEventListener("click", () => {
      if (state.user) showProfileModal();
      else openAuthModal("login");
    });

    $("planFreeBtn").addEventListener("click", () => { if (!state.user) openAuthModal("register"); });
    $("planProBtn").addEventListener("click", () => {
      if (state.user && state.user.tier === "subscribed") return;
      showUpgradeModal();
    });

    $("regPassword").addEventListener("input", (e) => {
      const len = e.target.value.length;
      const meter = $("pwMeter");
      if (len === 0) {
        meter.className = "pw-meter";
        meter.textContent = t("hint_pw");
      } else if (len < 8) {
        meter.className = "pw-meter bad";
        meter.textContent = state.lang === "zh" ? `目前 ${len} 位，仍需至少 ${8 - len} 位` : `${len}/8 chars — need ${8 - len} more`;
      } else {
        meter.className = "pw-meter ok";
        meter.textContent = state.lang === "zh" ? `✓ 密碼長度合格（${len} 位）` : `✓ Valid length (${len} chars)`;
      }
    });

    $("registerForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = $("authError");
      errEl.classList.remove("show");
      const pw = $("regPassword").value;
      if (pw.length < 8) {
        errEl.textContent = state.lang === "zh" ? "密碼必須為 8 位或以上！" : "Password must be at least 8 characters!";
        errEl.classList.add("show");
        return;
      }
      const res = await api("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          display_name: $("regName").value.trim(),
          email: $("regEmail").value.trim(),
          date_of_birth: $("regDob").value,
          password: pw,
          profession: $("regProfession").value,
          preferred_lang: state.lang,
          daily_reminder: false,
        }),
      });
      if (!res.ok) {
        errEl.textContent = res.data.error || "Registration failed";
        errEl.classList.add("show");
        return;
      }
      state.user = res.data.user;
      state.quota = res.data.quota;
      closeModal("authModal");
      $("registerForm").reset();
      showToast(
        state.lang === "zh"
          ? "🎉 註冊成功！已解鎖「🔥 熱門」專區＋每日 3 條教學！"
          : "🎉 Account created! 🔥 Hot posts & 3 reads/day unlocked!"
      );
      await loadMe();
      await loadLessons();
      if (window.__upgradeAfterRegister) {
        window.__upgradeAfterRegister = false;
        showUpgradeModal();
      }
    });

    $("loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = $("authError");
      errEl.classList.remove("show");
      const res = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: $("loginEmail").value.trim(),
          password: $("loginPassword").value,
        }),
      });
      if (!res.ok) {
        errEl.textContent = res.data.error || "Sign in failed";
        errEl.classList.add("show");
        return;
      }
      closeModal("authModal");
      $("loginForm").reset();
      showToast(state.lang === "zh" ? "歡迎回來！" : "Welcome back!");
      await loadMe();
      await loadLessons();
    });

    $("dismissReminderBtn").addEventListener("click", async () => {
      await api("/api/reminders/read", { method: "POST", body: "{}" });
      state.unreadReminders = [];
      renderReminderBanner();
    });

    $("toolFilterGroup").querySelectorAll(".note-tab[data-tool]").forEach((btn) => {
      btn.addEventListener("click", () => switchMainTab(btn.dataset.tool));
    });

    const aiDropBtn = $("aiToolDropdownBtn");
    if (aiDropBtn) {
      aiDropBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        closeProfDropdown();
        const menu = $("aiToolDropdownMenu");
        const willOpen = !menu.classList.contains("open");
        menu.classList.toggle("open", willOpen);
        aiDropBtn.setAttribute("aria-expanded", willOpen ? "true" : "false");
      });
    }

    const aiDropMenu = $("aiToolDropdownMenu");
    if (aiDropMenu) {
      aiDropMenu.querySelectorAll(".ai-tool-option").forEach((opt) => {
        opt.addEventListener("click", () => switchMainTab(opt.dataset.tool));
      });
    }

    $("profAllBtn").addEventListener("click", () => {
      state.filters.profession = "all";
      closeProfDropdown();
      renderProfFilterState();
      loadLessons();
    });

    const profWorkerBtn = $("profWorkerBtn");
    if (profWorkerBtn) {
      profWorkerBtn.addEventListener("click", () => {
        state.filters.profession = "worker";
        closeProfDropdown();
        renderProfFilterState();
        loadLessons();
      });
    }

    const profStudentBtn = $("profStudentBtn");
    if (profStudentBtn) {
      profStudentBtn.addEventListener("click", () => {
        state.filters.profession = "student";
        closeProfDropdown();
        renderProfFilterState();
        loadLessons();
      });
    }

    $("profSpecificBtn").addEventListener("click", (e) => {
      e.stopPropagation();
      const menu = $("profDropdownMenu");
      const willOpen = !menu.classList.contains("open");
      menu.classList.toggle("open", willOpen);
      $("profSpecificBtn").setAttribute("aria-expanded", willOpen ? "true" : "false");
    });

    $("profDropdownMenu").querySelectorAll(".prof-option").forEach((opt) => {
      opt.addEventListener("click", () => {
        state.filters.profession = opt.dataset.prof;
        closeProfDropdown();
        renderProfFilterState();
        loadLessons();
      });
    });

    document.addEventListener("click", (e) => {
      const wrap = $("profDropdownWrap");
      if (wrap && !wrap.contains(e.target)) closeProfDropdown();
      const aiWrap = $("aiToolDropdownWrap");
      if (aiWrap && !aiWrap.contains(e.target)) closeAiDropdown();
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeProfDropdown();
        closeAiDropdown();
      }
    });

    $("dateFilter").addEventListener("change", (e) => {
      state.filters.date = e.target.value;
      loadLessons();
    });

    $("bookmarkFilterBtn").addEventListener("click", () => {
      state.filters.bookmarked = !state.filters.bookmarked;
      $("bookmarkFilterBtn").classList.toggle("active", state.filters.bookmarked);
      loadLessons();
    });

    let searchTimer;
    $("searchInput").addEventListener("input", (e) => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.filters.q = e.target.value.trim();
        if (state.filters.tab === "ai101" && !state.filters.bookmarked) {
          state.ai101.q = state.filters.q;
          const sub = $("ai101SearchInput");
          if (sub && sub.value !== state.ai101.q) sub.value = state.ai101.q;
          loadAi101();
        } else {
          loadLessons();
        }
      }, 200);
    });

    const ai101SearchInput = $("ai101SearchInput");
    if (ai101SearchInput) {
      let ai101Timer;
      ai101SearchInput.addEventListener("input", (e) => {
        clearTimeout(ai101Timer);
        ai101Timer = setTimeout(() => {
          state.ai101.q = e.target.value.trim();
          loadAi101();
        }, 160);
      });
    }
  }

  async function init() {
    bindEvents();
    applyLanguage();
    await loadMe();
    await loadLessons();
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get("stripe") === "success") {
      showToast(state.lang === "zh" ? "🎉 Stripe 付款成功！已為你解鎖全站 Pro 無限閱讀！" : "🎉 Stripe payment succeeded! Pro unlimited access unlocked!");
      window.history.replaceState({}, "", "/");
    } else if (urlParams.get("stripe") === "cancel") {
      showToast(state.lang === "zh" ? "已取消 Stripe 結帳，隨時可再次升級。" : "Stripe checkout cancelled.");
      window.history.replaceState({}, "", "/");
    } else if (urlParams.get("ai101")) {
      const qid = Number(urlParams.get("ai101"));
      switchMainTab("ai101");
      await loadAi101();
      const found = state.ai101.items.find((x) => x.id === qid);
      if (found) openAi101Modal(found);
    } else if (urlParams.get("lesson")) {
      const targetId = Number(urlParams.get("lesson"));
      if (Number.isInteger(targetId) && targetId > 0) {
        await handleOpenLesson(targetId);
      }
    }
    startClient8amWatcher();
  }

  init();
})();
