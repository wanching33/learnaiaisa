(function () {
  "use strict";

  const I18N = {
    zh: {
      sys_online: "系統運作中",
      read_3min: "3 分鐘",
      qa_sample_label: "範例輸出預覽",
      pricing_eyebrow: "會員權限分級",
      tab_all: "精選全部",
      tab_life: "生活",
      tab_work: "返工",
      tab_hot: "熱門",
      tab_ai101: "AI 101問",
      tab_ai_tools: "AI 工具",
      tab_ai_tools_prefix: "AI：",
      tab_custom_qa: "客製解答",
      qa_pro_badge: "免費會員送 1 次體驗 · Pro 每日 10 次讀圖＋全網搜尋原創改寫",
      qa_heading: "客製化 AI 實戰解答：貼問題或截圖，即時為你寫一篇專屬教學",
      qa_sub:
        "遇到 Excel 報錯、難搞電郵、合約截圖或 AI 工具難題？直接輸入問題並上傳截圖，系統會自動搜尋站內與全網解法、吸收理解後改寫成 Learn AI Asia 原創實操步驟與即抄 Prompt！",
      qa_gate_title: "免費註冊即送 1 次「客製化 AI 解答」體驗；升級 Pro（首月 US$1）每日 10 次",
      qa_gate_f1: "支援上傳或 Ctrl/Cmd+V 貼上截圖（Excel 錯誤、表格、UI 設計、文件皆可讀）",
      qa_gate_f2: "自動檢索站內 127+ 篇實戰與百科＋全網最新解法，原創改寫隱藏雜亂來源",
      qa_gate_f3: "每次提問直接交付「核心結論＋實操步驟＋一鍵複製專屬 Prompt＋避坑貼士」",
      qa_gate_f4: "自動保存個人過往提問紀錄，支援繁體／简体／ENG 三語切換；Pro 每日高達 10 次！",
      qa_gate_free_cta: "免費註冊領取 1 次體驗",
      qa_gate_cta: "以 US$1 開始首月試用",
      qa_gate_login: "已有帳號？立即登入",
      qa_mock_q: "「我呢張 Excel XLOOKUP 出 #N/A（附截圖），點先可以忽略前後空格配對？」",
      qa_mock_a:
        "→ AI 自動睇懂截圖欄位 → 綜合實戰解法 → 輸出完整 3 步修正指南 ＋ 可直接複製公式與 Prompt ＋ 推薦站內相關教學！",
      qa_input_label: "輸入你想解決的工作／學習問題（愈具體愈精準）",
      qa_tool_auto: "自動推薦最適合 AI",
      qa_input_ph: "例如：我係香港會計，呢份 Excel 報表用 XLOOKUP 成日出 #N/A（見附圖），點樣用 AI 一鍵清理兼寫準確公式？",
      qa_upload_hint: "點擊上傳圖片／拖放到此／或直接 Cmd+V 貼上截圖（選填，自動壓縮）",
      qa_remove_img: "移除圖片",
      qa_privacy_note: "私隱提醒：上傳截圖前請先遮蔽密碼、身份證或銀行帳號；圖片僅作即時分析，不會永久儲存於伺服器。",
      qa_submit_btn: "生成專屬原創解答",
      qa_loading_title: "正在為你客製化撰寫專屬原創教學...",
      qa_loading_sub: "同步分析你的問題與截圖 → 搜尋站內外實戰解法 → 整理成步驟與可複製 Prompt（約需 5–12 秒）",
      qa_history_title: "我的客製解答紀錄",
      ai101_free_badge: "100% 免費開放閱讀 · 不扣每日額度",
      ai101_heading: "AI 101問：從零看懂 AI 的 101 篇白話百科",
      ai101_sub:
        "涵蓋「AI 係咩？」、「五大 AI 點揀？」、「Prompt 提問法」、「圖片／PDF／Excel」、「AI Agent」到「職場私隱避坑」，8 大章節逐篇拆解，中英雙語即時切換。",
      ai101_search_ph: "搜尋 101 問（例如：Claude、Token、洩密、Excel、Agent...）",
      nav_pricing: "會員方案 (首月 US$1)",
      btn_login: "登入",
      btn_register: "免費註冊",
      btn_upgrade_short: "首月 US$1 試用",
      btn_logout: "登出",
      btn_mark_read: "知道了",
      btn_enable_push: "開啟瀏覽器 08:00 推送",
      hero_eyebrow: "每日香港時間 08:00 自動更新 · 亞洲雙語 AI 實戰誌",
      hero_title: "每日 3 分鐘，把最實用的 AI 技巧直接變成職場生產力",
      hero_sub:
        "精選全球最新 ChatGPT、Gemini、Antigravity、Claude 與 Meta Muse 高互動實戰教學、即抄 Prompt 與 YouTube 影片，按 JobsDB 職場範疇清晰分類，舊文永久保存。",
      next_update_label: "下次更新",
      tiers_chip: "訪客 1篇/日(含熱門) · 免費 2篇/日+送1次客製解答 · Pro 首月 US$1 全庫解鎖",
      hero_cta_read: "開始閱讀今日筆記",
      hero_cta_qa: "免費貼截圖問 AI（送 1 次）",
      hero_cta_pro: "以 US$1 開始首月試用",
      packs_eyebrow: "CURATED SKILL PACKS // 即抄即用專題武器庫",
      packs_title: "3 大高回報實戰專題包（按場景打包 · 第 1 篇免費試讀）",
      mob_qa: "問 AI",
      label_name_opt: "稱呼（選填，留空將自動設定）",
      reg_fast_trust: "免填出生日期 · 絕無垃圾電郵 · 註冊即送 1 次免費貼截圖問 AI",
      spotlight_label: "今日編輯首選",
      spotlight_go: "立即睇",
      prof_all: "全部職業",
      prof_worker: "打工仔",
      prof_specific: "其他專業人士",
      prof_specific_prefix: "其他專業人士：",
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
      filter_bookmarks: "我的收藏",
      search_placeholder: "搜尋實用 AI 教學、Excel、合約、Prompt...",
      date_all: "全部日期（含歷史檔案）",
      today_badge: "今日最新",
      hot_badge: "熱門",
      hot_gate_title: "免費註冊享每日 2 篇＋送 1 次客製化 AI 解答",
      hot_gate_sub:
        "訪客每日免費試睇 1 篇近 7 日文章（含熱門）；免費註冊即時升級至每日 2 篇＋個人收藏書籤＋終身 1 次 AI 客製解答體驗！",
      btn_register_unlock_hot: "免費註冊立即解鎖",
      lessons_heading: "精選 AI 實戰筆記",
      life_heading: "生活 AI 實戰指南（日常·旅遊·理財·生活大小事）",
      work_heading: "返工 AI 效率實戰（職場·專業·學習）",
      hot_heading: "熱門實用技巧",
      pricing_title: "簡單親民的 3 級會員方案",
      pricing_sub: "Pro 方案首月 US$1 試用，次月起自動按正價 US$4.99/月續訂；由 Stripe 安全加密收款，隨時可自助取消。",
      tier_guest_name: "01 / 訪客",
      per_forever: "/ 免註冊",
      per_month: "/ 月",
      per_month_usd: "/ 月",
      per_first_month: "/ 首月試用",
      tier_pro_renew_note: "其後每月 US$4.99（可隨時取消）",
      tier_guest_f1: "每日免費完整試睇 1 篇近 7 日 AI 實戰（開放熱門帖）",
      tier_guest_f2: "100% 免費閱讀全套「AI 101問」白話入門百科",
      tier_guest_f3: "繁體／简体／英文三語文章與封面圖即時切換",
      tier_guest_cta: "以訪客瀏覽",
      tier_free_name: "02 / 免費註冊會員",
      tier_free_f1: "每日閱讀 2 篇近 7 日完整 AI 實戰與即抄 Prompt（含熱門）",
      tier_free_f2: "終身贈送 1 次「客製化 AI 解答」免費體驗（可上載截圖）",
      tier_free_f4: "個人收藏書籤清單 ＋ AI 101 問百科 ＋ YouTube 教學",
      tier_free_cta: "免費註冊會員",
      tier_popular: "首月 US$1 試用",
      tier_pro_name: "03 / 訂閱會員 Pro",
      tier_pro_f1: "無限暢讀全站所有教學，解鎖全部「7 日前歷史精華檔案庫」",
      tier_pro_f2: "每日香港時間 08:00 三合一提醒（Email 早報 + 瀏覽器推送 + 站內）",
      tier_pro_f3: "解鎖全行業 JobsDB 職場、生活與學生完整 Prompt 範本庫",
      tier_pro_f4: "首月 US$1 試用，次月起由 Stripe 自動按正價 US$4.99/月續訂（支援信用卡 / Apple Pay），隨時可取消",
      tier_pro_f5: "「客製化 AI 解答」升級每日 10 次（讀圖＋全網搜尋改寫）",
      tier_pro_cta: "以 US$1 開始首月試用",
      footer_desc: "每日 08:00 HKT 整理全球實戰 AI 教學",
      mob_home: "精選",
      mob_hot: "熱門",
      mob_saved: "收藏",
      mob_pro: "首月$1",
      mob_account: "登入",
      label_email: "電郵地址",
      label_email_req: "電郵地址 *",
      label_password: "密碼",
      btn_login_submit: "登入帳號",
      label_name: "稱呼 / 姓名 *",
      label_dob: "出生年月日 *",
      hint_dob: "用於會員統計分析與個人化學習體驗",
      label_password_8: "密碼（必須 8 位以上）*",
      hint_pw: "密碼長度需達 8 位或以上",
      label_profession: "職業範疇（參考 JobsDB 分類）",
      label_daily_reminder: "開啟每日香港時間 08:00 網站更新提醒（Email + 瀏覽器通知 + 站內）",
      btn_register_submit: "10 秒免費註冊（每日 2 篇＋送 1 次客製 AI 解答）",
      profile_title: "會員資料與每日 08:00 提醒設定",
      unlocked_read: "已解鎖",
      click_unlock: "點擊閱讀",
      pro_unlocked: "無限暢讀",
      hot_members_only: "PRO 檔案庫",
      archive_pro_only: "PRO 檔案庫",
      steps_title: "簡單上手步驟",
      prompt_title: "可直接複製的實戰指令（Prompt）",
      copy_btn: "一鍵複製指令",
      copied_toast: "COPIED [OK]",
      tips_title: "重點提示與避坑指南",
      yt_title: "相關 YouTube 教學影片",
      yt_watch_btn: "在 YouTube 觀看完整教學 ↗",
      empty_msg: "沒有符合目前篩選條件的教學，請嘗試切換分類或清空搜尋字詞。",
      pwa_header_btn: "裝 App",
      pwa_title: "安裝主畫面捷徑",
      pwa_install_btn: "安裝",
      pwa_android_desc: "一鍵加到主畫面 · 全螢幕即時同步每日 08:00 更新",
      pwa_ios_prefix: "點下方",
      pwa_ios_suffix: "「分享」→「加入主畫面」",
      pwa_installed_toast: "已安裝至主畫面 [OK]",
    },
    en: {
      sys_online: "SYSTEM ONLINE",
      read_3min: "3 MIN",
      qa_sample_label: "SAMPLE OUTPUT",
      pricing_eyebrow: "MEMBERSHIP TIERS",
      tab_all: "All Notes",
      tab_life: "Life",
      tab_work: "Work",
      tab_hot: "Trending",
      tab_ai101: "AI 101",
      tab_ai_tools: "AI Tools",
      tab_ai_tools_prefix: "AI: ",
      tab_custom_qa: "Custom Q&A",
      qa_pro_badge: "1 FREE TRIAL FOR MEMBERS · PRO 10/DAY VISION + WEB SEARCH",
      qa_heading: "Custom AI Playbook Studio: Ask Any Question or Paste a Screenshot",
      qa_sub:
        "Stuck on an Excel error, tricky email, screenshot, or AI workflow? Ask with an optional image and get an original Learn AI Asia step-by-step tutorial + copy-paste Prompt.",
      qa_gate_title: "Register Free for 1 Custom AI Q&A Trial — Upgrade to Pro (US$1 1st Mo) for 10/Day",
      qa_gate_f1: "Upload or paste screenshots (Excel errors, UI mockups, tables & documents)",
      qa_gate_f2: "Searches all 127+ internal guides + live web solutions, rewritten cleanly with sources hidden",
      qa_gate_f3: "Every answer delivers a TL;DR, step-by-step playbook, copyable Prompt & watch-out tips",
      qa_gate_f4: "Saves your personal Q&A archive in Traditional / Simplified / English — Pro gets 10/day!",
      qa_gate_free_cta: "Register Free for 1 Trial",
      qa_gate_cta: "Start US$1 First Month",
      qa_gate_login: "Already Have an Account? Sign In",
      qa_mock_q: "“My Excel XLOOKUP returns #N/A (screenshot attached)—how do I ignore extra spaces?”",
      qa_mock_a:
        "→ Vision reads your columns → Synthesizes best workflow → Outputs a 3-step fix + copyable formula/prompt + related internal guides!",
      qa_input_label: "Describe the work or study problem you want to solve",
      qa_tool_auto: "Auto-Pick Best AI Tool",
      qa_input_ph: "e.g., My Excel report XLOOKUP keeps throwing #N/A (see screenshot). How can I clean it up and generate a reliable formula?",
      qa_upload_hint: "Click to upload, drag & drop, or Cmd/Ctrl+V paste a screenshot (optional, auto-compressed)",
      qa_remove_img: "Remove Image",
      qa_privacy_note: "Privacy tip: blur passwords, IDs or bank numbers before uploading. Images are analyzed in-memory and never saved on disk.",
      qa_submit_btn: "Generate Custom Playbook",
      qa_loading_title: "Writing your custom original playbook...",
      qa_loading_sub: "Analyzing your question & screenshot → Searching internal & web solutions → Crafting steps & Prompt (5–12 sec)",
      qa_history_title: "My Custom Q&A History",
      ai101_free_badge: "100% Free to Read · Zero Daily Quota Used",
      ai101_heading: "AI 101: 101 Plain-English Beginner Guides to AI",
      ai101_sub:
        "From 'What is AI?' and comparing the Big 5 tools to prompting, multimodal workflows, AI Agents, and workplace privacy—8 structured chapters in Traditional Chinese & English.",
      ai101_search_ph: "Search all 101 guides (e.g. Claude, Token, Excel, Agent, privacy...)",
      nav_pricing: "Plans (US$1 Trial)",
      btn_login: "Sign In",
      btn_register: "Register Free",
      btn_upgrade_short: "Try US$1 / 1st Mo",
      btn_logout: "Log Out",
      btn_mark_read: "Got it",
      btn_enable_push: "Enable 8 AM Push",
      hero_eyebrow: "Updated Daily 08:00 HKT · Asia's Bilingual AI Playbook",
      hero_title: "3-Minute AI Playbooks That Save Hours Every Workday",
      hero_sub:
        "Curated ChatGPT, Gemini, Antigravity, Claude & Meta Muse tips, copy-paste prompts, and YouTube guides organized by JobsDB career sectors. Full archive preserved forever.",
      next_update_label: "Next Sync",
      tiers_chip: "Guest 1/day (incl. Hot) · Free 2/day + 1 Q&A Trial · Pro US$1 Full Vault",
      hero_cta_read: "Browse Today's Notes",
      hero_cta_qa: "Free Screenshot AI Q&A (1 Trial)",
      hero_cta_pro: "Start US$1 First Month",
      packs_eyebrow: "CURATED SKILL PACKS // OUTCOME-FIRST PLAYBOOKS",
      packs_title: "3 High-ROI Skill Packs (Bundled by Goal · #1 Free to Try)",
      mob_qa: "Ask AI",
      label_name_opt: "Display Name (Optional)",
      reg_fast_trust: "10-sec signup · No DOB needed · 1 Free Screenshot AI Q&A included",
      spotlight_label: "EDITOR'S TOP PICK",
      spotlight_go: "Read Now",
      prof_all: "All Professions",
      prof_worker: "Working Pros",
      prof_specific: "Other Professionals",
      prof_specific_prefix: "Other Pros: ",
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
      filter_bookmarks: "Saved",
      search_placeholder: "Search Excel, prompts, contracts, workflows...",
      date_all: "All Dates (Archive)",
      today_badge: "New Today",
      hot_badge: "HOT",
      hot_gate_title: "Register Free for 2/Day + 1 Custom AI Q&A Trial",
      hot_gate_sub:
        "Guests read 1 recent-7-day playbook/day (incl. Hot). Register free for 2/day, personal bookmarks & 1 free Custom AI Q&A trial!",
      btn_register_unlock_hot: "Register Free to Unlock",
      lessons_heading: "Featured AI Notes",
      life_heading: "Everyday Life AI Guides (Travel, Finance & Daily Living)",
      work_heading: "Work & Career AI Playbooks",
      hot_heading: "Trending Practical Tips",
      pricing_title: "Ultra-Affordable 3-Tier Membership",
      pricing_sub: "Pro starts at US$1 for your first month, then auto-renews at US$4.99/mo via Stripe (Card, Apple Pay & Google Pay) — cancel anytime.",
      tier_guest_name: "Guest",
      per_forever: "/ No Signup",
      per_month: "/ month",
      per_month_usd: "/ month",
      per_first_month: "/ 1st month",
      tier_pro_renew_note: "Then US$4.99/mo (cancel anytime)",
      tier_guest_f1: "1 full recent-7-day AI playbook/day (incl. Trending Hot)",
      tier_guest_f2: "100% free access to all 101 AI beginner encyclopedia guides",
      tier_guest_f3: "Instant Traditional / Simplified / English text & cover toggle",
      tier_guest_cta: "Browse as Guest",
      tier_free_name: "Free Member",
      tier_free_f1: "2 full recent-7-day AI playbooks & prompts/day (incl. Hot)",
      tier_free_f2: "1 free lifetime Custom AI Q&A trial (with screenshot analysis)",
      tier_free_f4: "Personal bookmarks + AI 101 encyclopedia + YouTube guides",
      tier_free_cta: "Register Free",
      tier_popular: "US$1 First Month",
      tier_pro_name: "Pro Subscribed Member",
      tier_pro_f1: "Unlimited reads + full 7+ Day Pro Archive Vault unlocked",
      tier_pro_f2: "Daily 08:00 HKT 3-in-1 Reminder (Email Digest + Browser Push + In-App)",
      tier_pro_f3: "Every JobsDB workplace, life & student prompt template included",
      tier_pro_f4: "US$1 first month, then auto-renews at US$4.99/mo via Stripe (Card / Apple Pay), cancel anytime",
      tier_pro_f5: "Custom AI Q&A Studio upgraded to 10/day (Vision + Live Search)",
      tier_pro_cta: "Start US$1 First Month",
      footer_desc: "Daily 08:00 HKT bilingual AI tips & practical workflows",
      mob_home: "Home",
      mob_hot: "Hot",
      mob_saved: "Saved",
      mob_pro: "$1 Trial",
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
      btn_register_submit: "10-Sec Free Signup (2/day + 1 AI Q&A Trial)",
      profile_title: "Profile & Daily 08:00 HKT Reminder",
      unlocked_read: "Unlocked",
      click_unlock: "Read Note",
      pro_unlocked: "Pro Unlimited",
      hot_members_only: "PRO VAULT",
      archive_pro_only: "PRO VAULT",
      steps_title: "Simple Step-by-Step Guide",
      prompt_title: "Copy-and-Paste Prompt Template",
      copy_btn: "Copy Prompt",
      copied_toast: "COPIED [OK]",
      tips_title: "Key Tips & Watch-Outs",
      yt_title: "Matching YouTube Tutorial",
      yt_watch_btn: "Watch on YouTube ↗",
      empty_msg: "No tutorials match your current filter. Try clearing search or switching tabs.",
      pwa_header_btn: "App",
      pwa_title: "INSTALL APP",
      pwa_install_btn: "INSTALL",
      pwa_android_desc: "Full-screen mode · Instant daily 08:00 HKT sync",
      pwa_ios_prefix: "TAP",
      pwa_ios_suffix: "SHARE -> ADD TO HOME SCREEN",
      pwa_installed_toast: "INSTALLED [OK]",
    },
    sc: {
      sys_online: "系统运行中",
      read_3min: "3 分钟",
      qa_sample_label: "示例输出预览",
      pricing_eyebrow: "会员权限分级",
      tab_all: "精选全部",
      tab_life: "生活",
      tab_work: "职场",
      tab_hot: "热门",
      tab_ai101: "AI 101问",
      tab_ai_tools: "AI 工具",
      tab_ai_tools_prefix: "AI：",
      tab_custom_qa: "定制解答",
      qa_pro_badge: "免费会员送 1 次体验 · Pro 每日 10 次读图＋全网搜索原创改写",
      qa_heading: "定制化 AI 实战解答：贴问题或截图，即时为你写一篇专属教学",
      qa_sub:
        "遇到 Excel 报错、棘手邮件、合同截图或 AI 工具难题？直接输入问题并上传截图，系统会自动搜索站内与全网解法、吸收理解后改写成 Learn AI Asia 原创实操步骤与即抄 Prompt！",
      qa_gate_title: "免费注册即送 1 次「定制化 AI 解答」体验；升级 Pro（首月 US$1）每日 10 次",
      qa_gate_f1: "支持上传或 Ctrl/Cmd+V 粘贴截图（Excel 错误、表格、UI 设计、文档皆可读）",
      qa_gate_f2: "自动检索站内 127+ 篇实战与百科＋全网最新解法，原创改写隐藏杂乱来源",
      qa_gate_f3: "每次提问直接交付「核心结论＋实操步骤＋一键复制专属 Prompt＋避坑贴士」",
      qa_gate_f4: "自动保存个人过往提问记录，支持繁体／简体／ENG 三语切换；Pro 每日高达 10 次！",
      qa_gate_free_cta: "免费注册领取 1 次体验",
      qa_gate_cta: "以 US$1 开始首月试用",
      qa_gate_login: "已有账号？立即登录",
      qa_mock_q: "「我这张 Excel XLOOKUP 出 #N/A（附截图），怎么才能忽略前后空格匹配？」",
      qa_mock_a:
        "→ AI 自动读懂截图字段 → 综合实战解法 → 输出完整 3 步修正指南 ＋ 可直接复制公式与 Prompt ＋ 推荐站内相关教学！",
      qa_input_label: "输入你想解决的工作／学习问题（越具体越精准）",
      qa_tool_auto: "自动推荐最适合 AI",
      qa_input_ph: "例如：我是会计，这份 Excel 报表用 XLOOKUP 总是出 #N/A（见附图），怎么用 AI 一键清理并写出准确公式？",
      qa_upload_hint: "点击上传图片／拖放到此／或直接 Cmd+V 粘贴截图（选填，自动压缩）",
      qa_remove_img: "移除图片",
      qa_privacy_note: "隐私提醒：上传截图前请先遮蔽密码、身份证或银行账号；图片仅作即时分析，不会永久保存于服务器。",
      qa_submit_btn: "生成专属原创解答",
      qa_loading_title: "正在为你定制化撰写专属原创教学...",
      qa_loading_sub: "同步分析你的问题与截图 → 搜索站内外实战解法 → 整理成步骤与可复制 Prompt（约需 5–12 秒）",
      qa_history_title: "我的定制解答记录",
      ai101_free_badge: "100% 免费开放阅读 · 不扣每日额度",
      ai101_heading: "AI 101问：从零看懂 AI 的 101 篇白话百科",
      ai101_sub:
        "涵盖「AI 是什么？」、「五大 AI 怎么选？」、「Prompt 提问法」、「图片／PDF／Excel」、「AI Agent」到「职场隐私避坑」，8 大章节逐篇拆解，繁／简／英三语实时切换。",
      ai101_search_ph: "搜索 101 问（例如：Claude、Token、泄密、Excel、Agent...）",
      nav_pricing: "会员方案 (首月 US$1)",
      btn_login: "登录",
      btn_register: "免费注册",
      btn_upgrade_short: "首月 US$1 试用",
      btn_logout: "退出登录",
      btn_mark_read: "知道了",
      btn_enable_push: "开启浏览器 08:00 推送",
      hero_eyebrow: "每日北京时间 08:00 自动更新 · 亚洲多语 AI 实战志",
      hero_title: "每日 3 分钟，把最实用的 AI 技巧直接变成职场生产力",
      hero_sub:
        "精选全球最新 ChatGPT、Gemini、Antigravity、Claude 与 Meta Muse 高互动实战教学、即抄 Prompt 与 YouTube 视频，按职场与学生清晰分类，旧文永久保存。",
      next_update_label: "下次更新",
      tiers_chip: "访客 1篇/日(含热门) · 免费 2篇/日+送1次定制解答 · Pro 首月 US$1 全库解锁",
      hero_cta_read: "开始阅读今日笔记",
      hero_cta_qa: "免费贴截图问 AI（送 1 次）",
      hero_cta_pro: "以 US$1 开始首月试用",
      packs_eyebrow: "CURATED SKILL PACKS // 即抄即用专题武器库",
      packs_title: "3 大高回报实战专题包（按场景打包 · 第 1 篇免费试读）",
      mob_qa: "问 AI",
      label_name_opt: "称呼（选填，留空将自动设置）",
      reg_fast_trust: "免填出生日期 · 绝无垃圾邮件 · 注册即送 1 次免费贴截图问 AI",
      spotlight_label: "今日编辑首选",
      spotlight_go: "立即看",
      prof_all: "全部职业",
      prof_worker: "上班族",
      prof_specific: "其他专业人士",
      prof_specific_prefix: "其他专业人士：",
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
      filter_bookmarks: "我的收藏",
      search_placeholder: "搜索实用 AI 教学、Excel、合同、Prompt...",
      date_all: "全部日期（含历史档案）",
      today_badge: "今日最新",
      hot_badge: "热门",
      hot_gate_title: "免费注册享每日 2 篇＋送 1 次定制化 AI 解答",
      hot_gate_sub:
        "访客每日免费试看 1 篇近 7 日文章（含热门）；免费注册即时升级至每日 2 篇＋个人收藏书签＋终身 1 次 AI 定制解答体验！",
      btn_register_unlock_hot: "免费注册立即解锁",
      lessons_heading: "精选 AI 实战笔记",
      life_heading: "生活 AI 实战指南（日常·旅游·理财·生活大小事）",
      work_heading: "职场 AI 效率实战（上班·专业·学习）",
      hot_heading: "热门实用技巧",
      pricing_title: "简单亲民的 3 级会员方案",
      pricing_sub: "Pro 方案首月 US$1 试用，次月起自动按正价 US$4.99/月续订；由 Stripe 安全加密收款，随时可自助取消。",
      tier_guest_name: "01 / 访客",
      per_forever: "/ 免注册",
      per_month: "/ 月",
      per_month_usd: "/ 月",
      per_first_month: "/ 首月试用",
      tier_pro_renew_note: "其后每月 US$4.99（可随时取消）",
      tier_guest_f1: "每日免费完整试看 1 篇近 7 日 AI 实战（开放热门帖）",
      tier_guest_f2: "100% 免费阅读全套「AI 101问」白话入门百科",
      tier_guest_f3: "繁体／简体／英文三语文章与封面图实时切换",
      tier_guest_cta: "以访客浏览",
      tier_free_name: "02 / 免费注册会员",
      tier_free_f1: "每日阅读 2 篇近 7 日完整 AI 实战与即抄 Prompt（含热门）",
      tier_free_f2: "终身赠送 1 次「定制化 AI 解答」免费体验（可上传截图）",
      tier_free_f4: "个人收藏书签清单 ＋ AI 101 问百科 ＋ YouTube 教学",
      tier_free_cta: "免费注册会员",
      tier_popular: "首月 US$1 试用",
      tier_pro_name: "03 / 订阅会员 Pro",
      tier_pro_f1: "无限畅读全站所有教学，解锁全部「7 日前历史精华档案库」",
      tier_pro_f2: "每日 08:00 三合一提醒（邮件早报 + 浏览器推送 + 站内）",
      tier_pro_f3: "解锁全行业职场、生活与学生完整 Prompt 模板库",
      tier_pro_f4: "首月 US$1 试用，次月起由 Stripe 自动按正价 US$4.99/月续订（支持信用卡 / Apple Pay），随时可取消",
      tier_pro_f5: "「定制化 AI 解答」升级每日 10 次（读图＋全网搜索改写）",
      tier_pro_cta: "以 US$1 开始首月试用",
      footer_desc: "每日 08:00 整理全球实战 AI 教学",
      mob_home: "精选",
      mob_hot: "热门",
      mob_saved: "收藏",
      mob_pro: "首月$1",
      mob_account: "登录",
      label_email: "邮箱地址",
      label_email_req: "邮箱地址 *",
      label_password: "密码",
      btn_login_submit: "登录账号",
      label_name: "称呼 / 姓名 *",
      label_dob: "出生年月日 *",
      hint_dob: "用于会员统计分析与个性化学习体验",
      label_password_8: "密码（必须 8 位以上）*",
      hint_pw: "密码长度需达 8 位或以上",
      label_profession: "职业范畴（参考行业分类）",
      label_daily_reminder: "开启每日 08:00 网站更新提醒（邮件 + 浏览器通知 + 站内）",
      btn_register_submit: "10 秒免费注册（每日 2 篇＋送 1 次定制 AI 解答）",
      profile_title: "会员资料与每日 08:00 提醒设置",
      unlocked_read: "已解锁",
      click_unlock: "点击阅读",
      pro_unlocked: "无限畅读",
      hot_members_only: "PRO 档案库",
      archive_pro_only: "PRO 档案库",
      steps_title: "简单上手步骤",
      prompt_title: "可直接复制的实战指令（Prompt）",
      copy_btn: "一键复制指令",
      copied_toast: "COPIED [OK]",
      tips_title: "重点提示与避坑指南",
      yt_title: "相关 YouTube 教学视频",
      yt_watch_btn: "在 YouTube 观看完整教学 ↗",
      empty_msg: "没有符合当前筛选条件的教学，请尝试切换分类或清空搜索词。",
      pwa_header_btn: "装 App",
      pwa_title: "安装主屏幕快捷方式",
      pwa_install_btn: "安装",
      pwa_android_desc: "一键添加到主屏幕 · 全屏即时同步每日 08:00 更新",
      pwa_ios_prefix: "点下方",
      pwa_ios_suffix: "「分享」→「添加到主屏幕」",
      pwa_installed_toast: "已安装到主屏幕 [OK]",
    },
  };

  const TOOL_LABELS = { chatgpt: "ChatGPT", gemini: "Gemini", antigravity: "Antigravity", claude: "Claude", muse: "Meta Muse" };

  function resolveInitialLang() {
    // 4-Layer Smart Auto-Language Priority:
    // 1. Explicit URL ?lang=zh|sc|en (e.g. from bilingual Threads deep links)
    // 2. Saved manual user preference in localStorage
    // 3. Server-injected Geo-IP (CF-IPCountry) + Accept-Language smart match
    // 4. Fallback 'zh'
    try {
      const urlLang = (new URLSearchParams(window.location.search).get("lang") || "").trim().toLowerCase();
      if (urlLang === "zh" || urlLang === "sc" || urlLang === "en") {
        localStorage.setItem("learnai_lang", urlLang);
        return urlLang;
      }
    } catch (_) {}
    const saved = (localStorage.getItem("learnai_lang") || "").trim().toLowerCase();
    if (saved === "zh" || saved === "sc" || saved === "en") return saved;
    const geoLang = window.__LEARNAI_GEO__ && window.__LEARNAI_GEO__.autoLang;
    if (geoLang === "zh" || geoLang === "sc" || geoLang === "en") return geoLang;
    return "zh";
  }

  const state = {
    lang: resolveInitialLang(),
    user: null,
    quota: { tier: "guest", used: 0, limit: 1, remaining: 1, unlocked_lesson_ids: [] },
    unreadReminders: [],
    pendingPayment: null,
    paymentConfig: null,
    schedule: null,
    publicStats: null,
    lessons: [],
    ai101: { total: 101, chapters: [], items: [], loaded: false, chapter: "all", q: "" },
    activeAi101: null,
    customQa: {
      loaded: false,
      allowed: false,
      canAsk: false,
      isFreeTrial: false,
      freeTrialLimit: 1,
      freeTrialUsed: 0,
      freeTrialRemaining: 1,
      proDailyLimit: 10,
      dailyLimit: 10,
      usedToday: 0,
      remainingToday: 0,
      geminiConfigured: false,
      history: [],
      activeAnswer: null,
      imageBase64: "",
      imageMime: "",
    },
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

  const icon = (name, sz = 14) => (window.techIcon ? window.techIcon(name, sz) : "");

  function lessonSpecMeta(lesson) {
    const blob = ((lesson.title_zh || "") + " " + (lesson.title_en || "") + " " + (lesson.topic_key || "")).toLowerCase();
    if (/excel|csv|sql|數據|報表|財報|對帳|會計|budget|finance/.test(blob)) {
      return { icon: "data", tag: L("數據", "数据", "DATA") };
    }
    if (/ig|threads|fb|小紅書|行銷|貼文|social|copy|簡報|slide|deck/.test(blob)) {
      return { icon: "social", tag: L("社群", "社群", "SOCIAL") };
    }
    if (/prompt|指令|公式|煞車|寫作|writing|triro/.test(blob)) {
      return { icon: "prompt", tag: L("指令", "指令", "PROMPT") };
    }
    if (/agent|代理|自動|workflow|antigravity|muse|vm|沙盒|skills/.test(blob)) {
      return { icon: "automation", tag: L("自動化", "自动化", "AUTOMATION") };
    }
    return { icon: "fast", tag: L("工作流", "工作流", "WORKFLOW") };
  }

  function ai101ChapIcon(chapId) {
    const map = {
      basics: "book",
      tools: "automation",
      prompting: "prompt",
      multimodal: "image",
      workplace: "data",
      agents: "spark",
      safety: "shield",
      future: "globe",
    };
    return map[chapId] || "book";
  }

  function bindCopyButton(btnEl, promptText, onCopied = null) {
    if (!btnEl) return;
    btnEl.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(promptText);
      } catch {}
      const origHtml = btnEl.innerHTML;
      const okTxt = L("已複製 [完成]", "已复制 [完成]", "COPIED [OK]");
      btnEl.classList.add("btn-copied");
      btnEl.textContent = okTxt;
      showToast(okTxt);
      if (typeof onCopied === "function") onCopied();
      setTimeout(() => {
        btnEl.classList.remove("btn-copied");
        btnEl.innerHTML = origHtml;
      }, 1800);
    });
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
  function closeModal(id) {
    const el = $(id);
    if (!el) return;
    el.querySelectorAll("video").forEach((v) => { try { v.pause(); } catch {} });
    el.classList.remove("open");
  }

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
    $("mobHomeBtn").classList.toggle("active", !state.filters.bookmarked && state.filters.tab !== "hot" && state.filters.tab !== "custom_qa");
    $("mobHotBtn").classList.toggle("active", !state.filters.bookmarked && state.filters.tab === "hot");
    const qaBtn = $("mobQaBtn");
    if (qaBtn) qaBtn.classList.toggle("active", !state.filters.bookmarked && state.filters.tab === "custom_qa");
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
    const qaInput = $("qaQuestionInput");
    if (qaInput) qaInput.placeholder = t("qa_input_ph");
    renderProfFilterState();
    renderAiTabState();
    renderPwaInstallBar();
    renderPricingTrustBar();
    renderSkillPacks();
    renderDateOptions();
    renderHeaderAuth();
    renderReminderBanner();
    renderSpotlight();
    renderLessons();
    if (state.filters.tab === "ai101" && !state.filters.bookmarked) {
      renderAi101();
    } else if (state.filters.tab === "custom_qa" && !state.filters.bookmarked) {
      renderCustomQa();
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
    const spSlot = $("heroSpotlightCover");
    if (spSlot && window.ArticleCover) {
      spSlot.innerHTML = window.ArticleCover.fromLesson(sp, state.lang, { size: "hero" });
    }
    $("heroSpotlightTitle").textContent = pickLang(sp, "title");
    $("heroSpotlightCard").onclick = () => handleOpenLesson(sp.id);
  }

  function renderHeaderAuth() {
    const badge = $("quotaBadge");
    const q = state.quota || { tier: "guest", used: 0, limit: 1 };
    badge.className = "quota-pill " + q.tier;

    if (q.tier === "subscribed") {
      badge.style.display = "inline-flex";
      badge.innerHTML = `${icon("pro", 12)} <span>${L("Pro 無限", "Pro 无限", "PRO UNLIMITED")}</span>`;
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
      $("bellReminderBtn").innerHTML = `${icon("bell", 13)} <span>${state.user.daily_reminder ? "08:00 ON" : "08:00 OFF"}</span>`;
      $("planFreeBtn").textContent =
        state.user.tier === "free"
          ? L("目前方案", "当前方案", "Current Plan")
          : L("已包含於 Pro", "已包含于 Pro", "Included in Pro");
      $("planProBtn").textContent =
        state.user.tier === "subscribed"
          ? L("已是訂閱會員", "已是订阅会员", "Active Pro")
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
      $("reminderText").innerHTML = `<span class="status-square"></span><span>` + L(
        `<strong>08:00 HKT 每日簡報 //</strong> 今日（${escapeHtml(latest.reminder_date_hkt)}）已更新 <strong>${latest.lesson_count}</strong> 條實戰 AI 工作流與熱門精選。`,
        `<strong>08:00 每日简报 //</strong> 今日（${escapeHtml(latest.reminder_date_hkt)}）已更新 <strong>${latest.lesson_count}</strong> 条实战 AI 工作流与热门精选。`,
        `<strong>08:00 HKT BRIEFING //</strong> <strong>${latest.lesson_count}</strong> new AI workflows live for ${escapeHtml(latest.reminder_date_hkt)}.`
      ) + `</span>`;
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

  const SKILL_PACKS = [
    {
      id: "work_promo",
      code: "PACK 01 // WORKPLACE",
      icon: "automation",
      title_zh: "香港打工仔升職慳時間包",
      title_sc: "上班族升职省时武器包",
      title_en: "Workplace Productivity & Raise Pack",
      desc_zh: "涵蓋跨年 Appraisal 自評、Excel 自動對帳、高情商催款電郵、10 分鐘簡報大綱與會議紀錄自動化。",
      desc_sc: "涵盖年终自评、Excel 自动对账、高情商催款邮件、10 分钟简报大纲与会议纪要自动化。",
      desc_en: "Year-end STAR appraisals, Excel formulas, polite AR follow-ups, 10-min slide decks & meeting notes.",
      keywords: ["appraisal", "excel", "polite-ar", "powerpoint", "meeting", "boss-executive", "kpi"],
    },
    {
      id: "career_study",
      code: "PACK 02 // CAREER & STUDY",
      icon: "book",
      title_zh: "轉工面試＋英文寫作必贏包",
      title_sc: "跳槽面试＋英文写作必赢包",
      title_en: "Job Hunt, Interview & English Writing Pack",
      desc_zh: "把平淡履歷改寫成高分 STAR 量化戰績、AI 壓迫模擬面試、Native 英文批改與論文研究加速。",
      desc_sc: "把平淡简历改写成高分 STAR 量化战绩、AI 模拟面试、地道英文批改与论文研究加速。",
      desc_en: "STAR CV rewrites, tough mock interviews, native English red-pen coaching & faster research notes.",
      keywords: ["interview", "english-ielts", "student-paper", "exam-active", "literature-review", "deep-research"],
    },
    {
      id: "smart_life",
      code: "PACK 03 // SMART LIFE",
      icon: "spark",
      title_zh: "精明生活慳錢旅遊包",
      title_sc: "精明生活省钱旅游包",
      title_en: "Smart Tax, Travel & Everyday Savings Pack",
      desc_zh: "香港扣稅三寶試算、新春／日本零繞路行程、租約魔鬼條款掃描、信用卡回贈與外語餐牌翻譯。",
      desc_sc: "扣税试算、日本/假期零绕路行程、租约魔鬼条款扫描、信用卡回赠与外语菜单翻译。",
      desc_en: "HK tax deduction planning, zero-backtracking trips, lease red-flag checks, cashback & menu translation.",
      keywords: ["hk-tax", "cny-family", "japan-trip", "rent-tenancy", "credit-card", "foreign-menu", "fridge", "personal-finance"],
    },
  ];

  function resolvePackLessons(pack) {
    const all = state.lessons || [];
    const matched = [];
    const seen = new Set();
    for (const kw of pack.keywords) {
      const hit = all.find((l) => !seen.has(l.id) && String(l.topic_key || "").toLowerCase().includes(kw));
      if (hit) {
        matched.push(hit);
        seen.add(hit.id);
      }
      if (matched.length >= 5) break;
    }
    if (matched.length < 4) {
      for (const l of all) {
        if (seen.has(l.id)) continue;
        const okTrack = pack.id === "smart_life" ? l.content_track === "life" : l.content_track !== "life";
        if (okTrack) {
          matched.push(l);
          seen.add(l.id);
        }
        if (matched.length >= 4) break;
      }
    }
    return matched;
  }

  function renderSkillPacks() {
    const sec = $("skillPacksSection");
    const grid = $("skillPacksGrid");
    if (!sec || !grid) return;
    const showPacks =
      !state.filters.bookmarked &&
      state.filters.tab === "all" &&
      state.filters.profession === "all" &&
      state.filters.date === "all" &&
      !state.filters.q &&
      state.lessons.length >= 6;
    sec.style.display = showPacks ? "block" : "none";
    if (!showPacks) return;

    grid.innerHTML = SKILL_PACKS.map((pk) => {
      const items = resolvePackLessons(pk);
      return `
        <article class="skill-pack-card" data-pack-id="${pk.id}">
          <div class="skill-pack-head">
            <span class="skill-pack-code">${icon(pk.icon, 13)} ${escapeHtml(pk.code)}</span>
            <span class="skill-pack-count">${items.length} ${L("篇實戰", "篇实战", "PLAYBOOKS")}</span>
          </div>
          <h3 class="skill-pack-title">${escapeHtml(pickLang(pk, "title"))}</h3>
          <p class="skill-pack-desc">${escapeHtml(pickLang(pk, "desc"))}</p>
          <div class="skill-pack-foot">
            <span>${L("第 1 篇免費試讀 · Pro 全解鎖", "第 1 篇免费试读 · Pro 全解锁", "#1 Free · Unlock All w/ Pro")}</span>
            <span>${L("打開專題包", "打开专题包", "OPEN PACK")} ${icon("arrowRight", 12)}</span>
          </div>
        </article>
      `;
    }).join("");

    grid.querySelectorAll(".skill-pack-card").forEach((card) => {
      card.addEventListener("click", () => openSkillPackModal(card.dataset.packId));
    });
  }

  function openSkillPackModal(packId) {
    const pk = SKILL_PACKS.find((x) => x.id === packId);
    if (!pk) return;
    const items = resolvePackLessons(pk);
    const isPro = state.user && state.user.tier === "subscribed";

    $("skillPackModalTitle").textContent = `${pk.code} — ${pickLang(pk, "title")}`;
    $("skillPackModalBody").innerHTML = `
      <p style="margin:0 0 12px; font-size:13.5px; color:var(--text-secondary); line-height:1.6;">
        ${escapeHtml(pickLang(pk, "desc"))}
      </p>
      <div class="skill-pack-list">
        ${items
          .map((l, idx) => {
            const badge =
              idx === 0
                ? `<span class="today-float-pill">${L("免費試讀", "免费试读", "FREE SAMPLE")}</span>`
                : l.archive_locked && !isPro
                  ? `<span class="lock-status archive-lock">${icon("lock", 11)} ${L("PRO 解鎖", "PRO 解锁", "PRO")}</span>`
                  : `<span class="lock-status unlocked">${L("點擊閱讀", "点击阅读", "READ")} ${icon("arrowRight", 11)}</span>`;
            return `
              <div class="skill-pack-row" data-pack-lesson="${l.id}">
                <div style="min-width:0;">
                  <div class="mono" style="font-size:10.5px; color:var(--accent); font-weight:700; margin-bottom:3px;">
                    STEP 0${idx + 1} // ${escapeHtml(TOOL_LABELS[l.ai_tool] || l.ai_tool || "AI")} · ${l.read_minutes || 3} ${L("分鐘", "分钟", "MIN")}
                  </div>
                  <div style="font-weight:800; font-size:14px; line-height:1.4; color:var(--text);">${escapeHtml(pickLang(l, "title"))}</div>
                </div>
                <div style="flex-shrink:0;">${badge}</div>
              </div>
            `;
          })
          .join("")}
      </div>
      ${
        !isPro
          ? `<div class="reader-conversion-bar" style="margin-top:6px;">
               <div class="reader-conversion-copy">
                 <div class="reader-conversion-kicker"><span class="status-square"></span><span>${L("首月約 HK$7.8（US$1）解鎖全套專題武器庫", "首月约 HK$7.8（US$1）解锁全套专题武器库", "UNLOCK FULL PACKS · US$1 FIRST MONTH")}</span></div>
                 <div class="reader-conversion-text">${L("即時無限閱讀所有專題包、全部 7 日前歷史檔案庫 ＋ 每日 10 次貼截圖客製 AI 解答，個人頁面 1 鍵隨時取消。", "即时无限阅读所有专题包、全部 7 日前历史档案库 ＋ 每日 10 次贴截图定制 AI 解答，个人页面 1 键随时取消。", "Unlock all packs, the full 7+ day archive & 10/day Custom AI Q&A. Cancel anytime in 1 click.")}</div>
               </div>
               <button type="button" class="btn btn-pro btn-sm" id="packUnlockProBtn" style="flex-shrink:0;">${L("以 US$1 試用 Pro", "以 US$1 试用 Pro", "Start US$1 Trial")}</button>
             </div>`
          : ""
      }
    `;

    $("skillPackModalBody").querySelectorAll(".skill-pack-row").forEach((row) => {
      row.addEventListener("click", async () => {
        const lid = Number(row.dataset.packLesson);
        closeModal("skillPackModal");
        if (lid) await handleOpenLesson(lid);
      });
    });
    const upBtn = $("packUnlockProBtn");
    if (upBtn) {
      upBtn.onclick = () => {
        closeModal("skillPackModal");
        showUpgradeModal();
      };
    }
    openModal("skillPackModal");
  }

  function renderPricingTrustBar() {
    const bar = $("pricingTrustBar");
    if (!bar) return;
    const ps = state.publicStats || { total_lessons: Math.max(46, state.lessons.length || 46), total_ai101: 101, total_engagements: 0 };
    const totalPlays = ps.total_lessons + ps.total_ai101;
    bar.innerHTML = `
      <div class="trust-stat-item">
        <span class="trust-stat-val accent">${totalPlays}+ ${L("篇實戰與百科", "篇实战与百科", "PLAYBOOKS & GUIDES")}</span>
        <span class="trust-stat-lbl">${L(`${ps.total_lessons} 篇實操指令庫 ＋ ${ps.total_ai101} 篇 AI 101 問，每日 08:00 自動擴充`, `${ps.total_lessons} 篇实操指令库 ＋ ${ps.total_ai101} 篇 AI 101 问，每日 08:00 自动扩充`, `${ps.total_lessons} workflows + ${ps.total_ai101} AI 101 guides, updated 08:00 HKT daily`)}</span>
      </div>
      <div class="trust-stat-item">
        <span class="trust-stat-val">${L("首月約 HK$7.8", "首月约 HK$7.8", "US$1 FIRST MONTH")}</span>
        <span class="trust-stat-lbl">${L("平過一罐汽水試晒成個月；次月約 HK$39/月（一杯咖啡換每月慳 20+ 小時）", "低于一罐汽水试用整月；次月约 HK$39/月（一杯咖啡换每月省 20+ 小时）", "Try everything for US$1, then US$4.99/mo (1 coffee to save 20+ hrs/mo)")}</span>
      </div>
      <div class="trust-stat-item">
        <span class="trust-stat-val">${L("內置讀圖 AI 教練", "内置读图 AI 教练", "BUILT-IN VISION AI")}</span>
        <span class="trust-stat-lbl">${L("免費會員即送 1 次免費貼截圖問難題，Pro 升級每日 10 次專屬解答", "免费会员即送 1 次免费贴截图问难题，Pro 升级每日 10 次专属解答", "Free members get 1 screenshot Q&A trial; Pro unlocks 10 custom answers/day")}</span>
      </div>
      <div class="trust-stat-item">
        <span class="trust-stat-val">${L("1 鍵隨時取消", "1 键随时取消", "1-CLICK CANCEL")}</span>
        <span class="trust-stat-lbl">${L("Stripe 官方安全加密收款，個人頁面隨時自助取消，絕無隱藏合約", "Stripe 官方安全加密收款，个人页面随时自助取消，绝无隐藏合约", "Secured by Stripe. Self-serve 1-click cancel in Profile, zero lock-in")}</span>
      </div>
    `;
  }

  function renderLessons() {
    const grid = $("lessonGrid");
    const empty = $("emptyState");
    const list = state.lessons;
    const isAi101Mode = state.filters.tab === "ai101" && !state.filters.bookmarked;
    const isCustomQaMode = state.filters.tab === "custom_qa" && !state.filters.bookmarked;
    const isLifeTab = state.filters.tab === "life" && !state.filters.bookmarked;
    const isWorkTab = state.filters.tab === "work" && !state.filters.bookmarked;
    const isHotTab = state.filters.tab === "hot" && !state.filters.bookmarked;
    const isBmMode = state.filters.bookmarked;
    const isGuest = !state.user;
    const isPro = state.quota && state.quota.tier === "subscribed";

    $("lessons").style.display = isAi101Mode || isCustomQaMode || isLifeTab ? "none" : "block";
    $("lessonsSection").style.display = isAi101Mode || isCustomQaMode ? "none" : "block";
    $("ai101Section").style.display = isAi101Mode ? "block" : "none";
    const qaSec = $("customQaSection");
    if (qaSec) qaSec.style.display = isCustomQaMode ? "block" : "none";
    if (isAi101Mode) {
      renderSpotlight();
      renderAi101();
      return;
    }
    if (isCustomQaMode) {
      renderSpotlight();
      renderCustomQa();
      return;
    }

    $("profFilterGroup").style.display = isBmMode || isLifeTab ? "none" : "flex";
    if (isBmMode || isLifeTab) closeProfDropdown();
    $("dateFilter").style.display = isBmMode || isLifeTab ? "none" : "inline-block";
    renderSpotlight();
    renderSkillPacks();

    $("hotGateBanner").style.display = "none";
    $("lessonsHeading").textContent = isBmMode
      ? L("我的收藏", "我的收藏", "My Saved Notes")
      : isLifeTab ? t("life_heading")
      : isWorkTab ? t("work_heading")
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
            "你尚未收藏任何教學筆記，開啟教學後點擊右上角「收藏」即可加入！",
            "你尚未收藏任何教学笔记，打开教学后点击右上角「收藏」即可加入！",
            "You haven't saved any notes yet. Open a lesson and click 'Save' to bookmark it!"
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
        const spec = lessonSpecMeta(lesson);
        const idxNum = String(idx + 1).padStart(2, "0");
        const bentoCls = idx === 0 ? " bento-lead" : idx === 1 ? " bento-side" : (idx === 5 || idx === 6) ? " bento-half" : "";
        const ytHtml = lesson.has_youtube ? `<span class="yt-mini-tag">${icon("video", 11)} ${L("影片", "视频", "YT")}</span>` : "";
        const demoHtml = lesson.has_demo_video ? `<span class="demo-mini-tag">${icon("video", 11)} ${L("13秒短片", "13秒短片", "13S DEMO")}</span>` : "";

        let lockHtml = "";
        if (lesson.archive_locked) {
          lockHtml = `<span class="lock-status archive-lock">${icon("lock", 12)} ${escapeHtml(t("archive_pro_only"))}</span>`;
        } else if (isPro) {
          lockHtml = `<span class="lock-status unlocked">${icon("check", 12)} ${escapeHtml(t("pro_unlocked"))}</span>`;
        } else if (!lesson.locked) {
          lockHtml = `<span class="lock-status unlocked">${icon("unlock", 12)} ${escapeHtml(t("unlocked_read"))}</span>`;
        } else {
          lockHtml = `<span class="lock-status locked">${escapeHtml(t("click_unlock"))} ${icon("arrowRight", 12)}</span>`;
        }

        const rankHtml = isHotTab && idx < 3 && !lesson.is_hot ? `<span class="cover-rank-badge">${L(`熱門 #${idx + 1}`, `热门 #${idx + 1}`, `TOP 0${idx + 1}`)}</span>` : "";
        const coverMarkup = window.ArticleCover
          ? window.ArticleCover.fromLesson(lesson, state.lang, { size: idx === 0 ? "lead" : "card" })
          : `<img class="note-cover-img" src="${escapeHtml(coverSrc)}" alt="${escapeHtml(title)}" loading="lazy" />`;
        const coverOverlay = lesson.archive_locked
          ? `<div class="member-only-overlay">
               <span style="display:inline-flex; align-items:center; gap:6px;">${icon("lock", 14)} ${L("7 日前歷史精華庫 · PRO 專享", "7 日前历史精华库 · PRO 专享", "7+ DAY ARCHIVE · PRO")}</span>
               <span style="color:var(--accent);">${escapeHtml(lesson.published_date)}</span>
             </div>`
          : "";

        return `
          <article class="note-card${bentoCls}" data-lesson-id="${lesson.id}">
            <div class="card-spec-bar">
              <span class="card-spec-left">
                ${icon(spec.icon, 14)}
                <span class="card-spec-index">${idxNum}</span>
                <span>/ ${spec.tag}</span>
              </span>
              <span class="card-spec-right">
                ${lesson.is_hot ? `<span class="hot-float-pill">${icon("fast", 10)} ${escapeHtml(t("hot_badge"))}</span>` : ""}
                ${isToday ? `<span class="today-float-pill">${escapeHtml(t("today_badge"))}</span>` : ""}
                <span>${lesson.read_minutes || 3} ${L("分鐘", "分钟", "MIN")}</span>
              </span>
            </div>
            <div class="note-cover-wrap">
              ${coverMarkup}
              ${rankHtml}
              ${coverOverlay}
            </div>
            <div class="note-card-body">
              <h3 class="note-card-title">${escapeHtml(title)}</h3>
              <p class="note-card-summary">${escapeHtml(summary)}</p>
              <div class="tag-row">
                <span class="tool-badge tool-${escapeHtml(lesson.ai_tool)}">${escapeHtml(TOOL_LABELS[lesson.ai_tool] || lesson.ai_tool)}</span>
                ${profHtml}
                ${demoHtml}
                ${ytHtml}
              </div>
              <div class="note-card-meta">
                <span class="hot-metrics" title="${state.lang === "zh" ? "熱度指標：讚好 / 留言 / 轉載" : "Engagement: Likes / Comments / Shares"}">
                  <span>${icon("up", 11)} ${lesson.source_likes}</span>
                  <span>${icon("comment", 11)} ${lesson.source_comments}</span>
                  <span>${icon("share", 11)} ${lesson.source_shares}</span>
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
    if (res.status === 403 && (res.data.error_code === "QUOTA_EXCEEDED" || res.data.error_code === "ARCHIVE_PRO_ONLY" || res.data.error_code === "HOT_MEMBERS_ONLY")) {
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
      ${lesson.is_hot ? `<span class="hot-float-pill">${icon("fast", 11)} ${L("熱門", "热门", "HOT")} ${lesson.hot_score.toLocaleString()}</span>` : ""}
      <span style="font-size:12px; color:var(--text-muted); font-weight:600;">${escapeHtml(lesson.published_date)} · ${lesson.read_minutes || 3} ${L("分鐘", "分钟", "MIN")}</span>
    `;

    const bmBtn = $("modalBookmarkBtn");
    if (state.user) {
      bmBtn.style.display = "inline-flex";
      bmBtn.innerHTML = lesson.is_bookmarked ? `${icon("bookmarkFilled", 13)} ${L("已收藏", "已收藏", "SAVED")}` : `${icon("bookmark", 13)} ${L("收藏", "收藏", "SAVE")}`;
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

    const modalCoverMarkup = window.ArticleCover
      ? window.ArticleCover.fromLesson(lesson, state.lang, { size: "modal" })
      : `<img src="${escapeHtml(coverForLang(lesson))}" alt="${escapeHtml(title)}" class="reader-cover" />`;

    const mediaHeroHtml = lesson.demo_video
      ? `<div class="reader-demo-wrap">
           <div class="reader-demo-head">
             <span style="display:inline-flex; align-items:center; gap:7px;">${icon("video", 14)} ${L("13 秒實戰短片 · 終端機指令 → 即時成果", "13 秒实战短片 · 终端机指令 → 即时成果", "13S DEMO // PROMPT TO RESULT")}</span>
             <button type="button" class="btn btn-secondary btn-sm" id="toggleDemoCoverBtn" style="padding:3px 10px; font-size:11.5px;">${L("睇封面圖", "看封面图", "VIEW COVER")}</button>
           </div>
           <video id="lessonDemoVideo" class="reader-demo-video" controls autoplay muted loop playsinline preload="metadata" poster="${escapeHtml(coverForLang(lesson))}">
             <source src="${escapeHtml(lesson.demo_video)}" type="video/mp4" />
           </video>
           <div id="lessonCoverAlt" style="display:none; width:100%;">${modalCoverMarkup}</div>
         </div>`
      : `<div style="margin-bottom:18px;">${modalCoverMarkup}</div>`;

    $("lessonModalBody").innerHTML = `
      ${mediaHeroHtml}
      <h2 style="margin:0 0 8px; font-size:21px; line-height:1.38;">${escapeHtml(title)}</h2>
      <p style="margin:0 0 12px; color:var(--text-secondary); font-size:14.8px;">${escapeHtml(summary)}</p>
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:20px;">
        <div class="tag-row" style="margin:0; padding:0;">${profTags}</div>
        <span class="hot-metrics" style="font-size:12.5px; color:var(--text-muted);">
          ${icon("up", 12)} ${lesson.source_likes} &nbsp; ${icon("comment", 12)} ${lesson.source_comments} &nbsp; ${icon("share", 12)} ${lesson.source_shares}
        </span>
      </div>

      <h3 style="margin:0 0 10px; font-size:15.5px; display:flex; align-items:center; gap:8px;">${icon("automation", 15)} ${escapeHtml(t("steps_title"))}</h3>
      <ol class="step-list">${stepsHtml}</ol>

      ${
        prompt
          ? `<div class="prompt-box">
               <div class="prompt-box-head">
                 <span style="display:inline-flex; align-items:center; gap:7px;">${icon("prompt", 14)} ${escapeHtml(t("prompt_title"))}</span>
                 <button type="button" class="btn btn-secondary btn-sm" id="copyPromptBtn">${escapeHtml(t("copy_btn"))}</button>
               </div>
               <pre class="prompt-pre" id="promptPre"></pre>
               ${
                 !state.user
                   ? `<div id="promptCopyNudge" class="prompt-copy-nudge">
                        <div style="font-size:12.5px; color:var(--text); line-height:1.45;">
                          <strong style="color:var(--accent);">${escapeHtml(L("已複製指令 [OK]！", "已复制指令 [OK]！", "PROMPT COPIED [OK]!"))}</strong>
                          ${escapeHtml(L("想永久收藏呢條範本，再免費領取 1 次「貼截圖問 AI 教練」？10 秒免費註冊，唔使填生日！", "想永久收藏这条模板，再免费领取 1 次「贴截图问 AI 教练」？10 秒免费注册，免填生日！", "Want to bookmark this template & claim 1 free Screenshot AI Q&A trial? 10-sec free signup!"))}
                        </div>
                        <button type="button" class="btn btn-primary btn-sm" id="promptNudgeRegBtn" style="flex-shrink:0;">
                          ${escapeHtml(L("10 秒免費註冊 →", "10 秒免费注册 →", "10s Free Signup →"))}
                        </button>
                      </div>`
                   : ""
               }
             </div>`
          : ""
      }

      ${
        tipsHtml
          ? `<div class="tips-box">
               <strong class="mono" style="font-size:12.5px; color:var(--accent); display:inline-flex; align-items:center; gap:7px;">${icon("warning", 14)} ${escapeHtml(t("tips_title"))}</strong>
               <ul>${tipsHtml}</ul>
             </div>`
          : ""
      }

      ${
        lesson.has_youtube
          ? `<h3 style="margin:0 0 10px; font-size:15.5px; display:flex; align-items:center; gap:8px;">${icon("video", 15)} ${escapeHtml(t("yt_title"))}</h3>
             <div class="youtube-box">
               ${ytEmbedHtml}
               <div class="youtube-card-body">
                 <div style="display:flex; align-items:center; gap:12px;">
                   <span class="yt-play-badge">${icon("video", 16)}</span>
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

      ${
        !state.user
          ? `<div class="reader-conversion-bar">
               <div class="reader-conversion-copy">
                 <div class="reader-conversion-kicker">
                   <span class="status-square"></span>
                   <span>${escapeHtml(L("訪客每日額度 1/1 已使用 · 20 秒免費升級", "访客每日额度 1/1 已使用 · 20 秒免费升级", "GUEST DAILY LIMIT 1/1 USED · FREE 20S SIGNUP"))}</span>
                 </div>
                 <div class="reader-conversion-text">
                   ${escapeHtml(L(
                     "覺得實用？免費註冊即時升級至每日 2 篇（近 7 日任睇）、個人收藏書籤，再免費送你 1 次「客製化 AI 解答」體驗！",
                     "觉得实用？免费注册即时升级至每日 2 篇（近 7 日任看）、个人收藏书签，再免费送你 1 次「定制化 AI 解答」体验！",
                     "Found this useful? Register free for 2 playbooks/day, personal bookmarks & 1 free Custom AI Q&A trial!"
                   ))}
                 </div>
               </div>
               <button type="button" class="btn btn-primary btn-sm" id="readerSoftRegBtn" style="flex-shrink:0;">
                 ${escapeHtml(L("免費註冊解鎖", "免费注册解锁", "Register Free"))}
               </button>
             </div>`
          : state.user.tier === "free" && state.quota && state.quota.remaining === 0
            ? `<div class="reader-conversion-bar">
                 <div class="reader-conversion-copy">
                   <div class="reader-conversion-kicker">
                     <span class="status-square"></span>
                     <span>${escapeHtml(L("今日免費會員 2/2 篇額度已使用", "今日免费会员 2/2 篇额度已使用", "TODAY'S 2/2 FREE READS USED"))}</span>
                   </div>
                   <div class="reader-conversion-text">
                     ${escapeHtml(L(
                       "想繼續追睇今日新文、翻查全部 7 日前歷史精華庫，兼享每日 10 次 AI 客製解答？首月只需 US$1 試用（隨時可取消）。",
                       "想继续追看今日新文、翻查全部 7 日前历史精华库，兼享每日 10 次 AI 定制解答？首月只需 US$1 试用（随时可取消）。",
                       "Want unlimited reads, the full 7+ Day Pro Archive Vault & 10/day Custom AI Q&A? Try Pro for US$1 first month."
                     ))}
                   </div>
                 </div>
                 <button type="button" class="btn btn-pro btn-sm" id="readerSoftProBtn" style="flex-shrink:0;">
                   ${escapeHtml(L("以 US$1 試用 Pro", "以 US$1 试用 Pro", "Try Pro US$1"))}
                 </button>
               </div>`
            : ""
      }
    `;

    const readerSoftRegBtn = $("readerSoftRegBtn");
    if (readerSoftRegBtn) {
      readerSoftRegBtn.onclick = () => {
        closeModal("lessonModal");
        openAuthModal("register");
      };
    }
    const readerSoftProBtn = $("readerSoftProBtn");
    if (readerSoftProBtn) {
      readerSoftProBtn.onclick = () => {
        closeModal("lessonModal");
        showUpgradeModal();
      };
    }

    const toggleDemoBtn = $("toggleDemoCoverBtn");
    if (toggleDemoBtn) {
      let showingCover = false;
      toggleDemoBtn.addEventListener("click", () => {
        showingCover = !showingCover;
        const vid = $("lessonDemoVideo");
        const img = $("lessonCoverAlt");
        if (vid) {
          vid.style.display = showingCover ? "none" : "block";
          if (showingCover) vid.pause(); else vid.play().catch(() => {});
        }
        if (img) img.style.display = showingCover ? "block" : "none";
        toggleDemoBtn.textContent = showingCover
          ? L("播 13 秒短片", "播 13 秒短片", "PLAY 13S DEMO")
          : L("睇封面圖", "看封面图", "VIEW COVER");
      });
    }

    if (prompt) {
      $("promptPre").textContent = prompt;
      bindCopyButton($("copyPromptBtn"), prompt, () => {
        const nudge = $("promptCopyNudge");
        if (nudge) nudge.classList.add("show");
      });
      const nudgeRegBtn = $("promptNudgeRegBtn");
      if (nudgeRegBtn) {
        nudgeRegBtn.onclick = () => {
          closeModal("lessonModal");
          openAuthModal("register");
        };
      }
    }
  }

  async function showUpgradeModal(quotaPayload = null) {
    const isZh = state.lang === "zh";
    const isGuest = !state.user;
    const reason = quotaPayload
      ? (state.lang === "sc"
          ? (quotaPayload.error_sc || quotaPayload.error_zh || "")
          : state.lang === "en"
            ? (quotaPayload.error_en || quotaPayload.error_zh || "")
            : (quotaPayload.error_zh || quotaPayload.error_en || ""))
      : "";
    const isArchiveGate = Boolean(quotaPayload && quotaPayload.error_code === "ARCHIVE_PRO_ONLY");
    const preview = isArchiveGate && quotaPayload.preview ? quotaPayload.preview : null;

    if (!state.paymentConfig) {
      const pc = await api("/api/payment-config");
      if (pc.ok) state.paymentConfig = pc.data;
    }
    const cfg = state.paymentConfig || {
      trial_price_usd: 1,
      price_usd: 4.99,
      stripe_configured: false,
    };

    const previewHtml = preview
      ? `<div class="archive-teaser-box">
           <div class="archive-teaser-meta">
             <span class="tool-badge tool-${escapeHtml(preview.ai_tool || "chatgpt")}">${escapeHtml(TOOL_LABELS[preview.ai_tool] || preview.ai_tool || "AI")}</span>
             <span>${escapeHtml(L("PRO 歷史精華庫", "PRO 历史精华库", "PRO ARCHIVE VAULT"))} · ${escapeHtml(preview.published_date || "")}</span>
           </div>
           <h4 class="archive-teaser-title">${escapeHtml(pickLang(preview, "title"))}</h4>
           <p class="archive-teaser-summary">${escapeHtml(pickLang(preview, "summary"))}</p>
           <div class="archive-teaser-includes">
             ${preview.step_count ? `<span class="archive-teaser-chip">${escapeHtml(L(`內含 ${preview.step_count} 步實操教學`, `内含 ${preview.step_count} 步实操教学`, `${preview.step_count} ACTION STEPS`))}</span>` : ""}
             ${preview.has_prompt ? `<span class="archive-teaser-chip">${escapeHtml(L("附即抄完整 Prompt 範本", "附即抄完整 Prompt 模板", "COPY-PASTE PROMPT INCLUDED"))}</span>` : ""}
             <span class="archive-teaser-chip">${escapeHtml(L(`${preview.read_minutes || 3} 分鐘精讀`, `${preview.read_minutes || 3} 分钟精读`, `${preview.read_minutes || 3} MIN READ`))}</span>
           </div>
         </div>`
      : "";

    $("upgradeModalTitle").textContent = isArchiveGate
      ? L("解鎖 7 日前歷史精華庫（Pro 首月 US$1）", "解锁 7 日前历史精华库（Pro 首月 US$1）", "Unlock 7+ Day Pro Archive Vault (US$1 1st Mo)")
      : isGuest
        ? L("免費註冊：每日 2 篇＋送 1 次客製 AI 解答", "免费注册：每日 2 篇＋送 1 次定制 AI 解答", "Register Free: 2/Day + 1 Custom AI Q&A Trial")
        : L("升級 Pro 會員（首月 US$1 試用）", "升级 Pro 会员（首月 US$1 试用）", "Upgrade to Pro (US$1 First Month)");

    if (isGuest) {
      $("upgradeModalBody").innerHTML = `
        ${previewHtml}
        ${reason ? `<div class="tips-box" style="margin-bottom:14px;"><strong>${escapeHtml(reason)}</strong></div>` : ""}
        <div style="display:flex; flex-direction:column; gap:12px;">
          ${
            !isArchiveGate
              ? `<div class="panel-card" style="padding:16px;">
                   <strong>${L("選項 1：免費註冊會員（US$0）", "选项 1：免费注册会员（US$0）", "Option 1: Register Free (US$0)")}</strong>
                   <p style="margin:6px 0 12px; font-size:13.5px; color:var(--text-secondary);">
                     ${L("立即升級每日 2 篇（近 7 日任睇，含熱門）+ 個人收藏書籤 + 免費送 1 次「客製化 AI 解答」體驗！", "立即升级每日 2 篇（近 7 日任看，含热门）+ 个人收藏书签 + 免费送 1 次「定制化 AI 解答」体验！", "Get 2 playbooks/day (last 7 days incl. Hot) + personal bookmarks + 1 free Custom AI Q&A trial!")}
                   </p>
                   <button type="button" class="btn btn-primary" style="width:100%;" id="modalGoRegisterBtn">
                     ${L("免費註冊（20 秒完成）", "免费注册（20 秒完成）", "Register Free (20 sec)")}
                   </button>
                 </div>`
              : ""
          }
          <div class="panel-card" style="padding:16px; border-color:var(--accent);">
            <strong>${L(isArchiveGate ? "訂閱會員 Pro（首月 US$1 試用，其後每月 US$4.99）" : "選項 2：訂閱會員 Pro（首月 US$1 試用，其後每月 US$4.99）", isArchiveGate ? "订阅会员 Pro（首月 US$1 试用，其后每月 US$4.99）" : "选项 2：订阅会员 Pro（首月 US$1 试用，其后每月 US$4.99）", isArchiveGate ? "Pro Member (US$1 1st Month, Then US$4.99/mo)" : "Option 2: Pro Member (US$1 1st Month, Then US$4.99/mo)")}</strong>
            <p style="margin:6px 0 12px; font-size:13.5px; color:var(--text-secondary);">
              ${L("解鎖全部 7 日前歷史精華庫 + 無限閱讀 + 每日 10 次客製化 AI 解答 + 每日 08:00 提醒。Stripe 安全結帳，隨時可取消。", "解锁全部 7 日前历史精华库 + 无限阅读 + 每日 10 次定制化 AI 解答 + 每日 08:00 提醒。Stripe 安全结账，随时可取消。", "Unlock the full 7+ Day Archive Vault + unlimited reads + 10/day Custom AI Q&A + 08:00 HKT reminders. Cancel anytime via Stripe.")}
            </p>
            <button type="button" class="btn btn-pro" style="width:100%;" id="modalGoRegisterProBtn">
              ${L("先註冊並以 US$1 開始首月試用", "先注册并以 US$1 开始首月试用", "Register & Start US$1 First Month")}
            </button>
          </div>
          ${
            isArchiveGate
              ? `<button type="button" class="btn btn-secondary" style="width:100%;" id="modalGoRegisterBtn">
                   ${L("先免費註冊（每日 2 篇近 7 日新文＋送 1 次客製解答）", "先免费注册（每日 2 篇近 7 日新文＋送 1 次定制解答）", "Or Register Free First (2/day Recent + 1 Q&A Trial)")}
                 </button>`
              : ""
          }
        </div>
      `;
      if ($("modalGoRegisterBtn")) {
        $("modalGoRegisterBtn").onclick = () => {
          closeModal("upgradeModal");
          openAuthModal("register");
        };
      }
      $("modalGoRegisterProBtn").onclick = () => {
        closeModal("upgradeModal");
        window.__upgradeAfterRegister = true;
        openAuthModal("register");
      };
    } else {
      $("upgradeModalBody").innerHTML = `
        ${previewHtml}
        ${reason ? `<div class="tips-box" style="margin-bottom:14px;"><strong>${escapeHtml(reason)}</strong></div>` : ""}
        <div style="background:var(--bg-inset); border:1px solid var(--accent); padding:14px 16px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:center; gap:12px;">
          <div>
            <strong>Learn AI Asia Pro</strong>
            <div style="font-size:12.5px; color:var(--text-secondary); margin-top:2px;">${L("無限暢讀 + 全部 7 日前歷史精華庫 + 每日 10 次客製解答 + 08:00 提醒", "无限畅读 + 全部 7 日前历史精华库 + 每日 10 次定制解答 + 08:00 提醒", "Unlimited reads + 7+ Day Archive Vault + 10/day Custom Q&A + 8 AM alerts")}</div>
            <div class="mono" style="font-size:11.5px; color:var(--text-muted); margin-top:4px;">${L("次月起正價 US$4.99/月 · 隨時可取消", "次月起正价 US$4.99/月 · 随时可取消", "Then US$4.99/mo · Cancel anytime")}</div>
          </div>
          <div style="text-align:right; flex-shrink:0;">
            <strong class="mono" style="font-size:24px; color:var(--accent);">US$1</strong>
            <div class="mono" style="font-size:11px; color:var(--text-muted);">${L("首月試用", "首月试用", "1st Month")}</div>
          </div>
        </div>

        <form id="stripePayForm">
          <p style="font-size:13px; color:var(--text-secondary); margin:0 0 12px; line-height:1.6;">
            ${
              cfg.stripe_configured
                ? L(
                    "點擊後將安全跳轉至 Stripe 官方結帳頁：首月享 US$1 試用價（自動套用 US$3.99 首月折扣），次月起自動按正價 US$4.99/月續訂（支援信用卡 / Apple Pay / Google Pay），隨時可於個人頁面自助取消。",
                    "点击后将安全跳转至 Stripe 官方结账页：首月享 US$1 试用价（自动套用 US$3.99 首月折扣），次月起自动按正价 US$4.99/月续订（支持信用卡 / Apple Pay / Google Pay），随时可于个人页面自助取消。",
                    "Redirects securely to Stripe Checkout: US$1.00 for your first month (US$3.99 trial discount applied automatically), then auto-renews at US$4.99/mo via Card, Apple Pay or Google Pay. Cancel anytime from your profile."
                  )
                : L(
                    "目前為 Stripe 測試體驗模式（管理員於後台或 Render 填入 Stripe 金鑰與 Price ID 即自動切換真實扣款）。點擊下方即時開通測試！",
                    "目前为 Stripe 测试体验模式（管理员于后台或 Render 填入 Stripe 密钥与 Price ID 即自动切换真实扣款）。点击下方即时开通测试！",
                    "Stripe instant test mode active (add live Stripe key & STRIPE_MONTHLY_PRICE_ID in Render or Admin to charge real cards)."
                  )
            }
          </p>
          <div class="form-group">
            <label class="form-label">${L("付款方式（Stripe 安全加密）", "付款方式（Stripe 安全加密）", "Payment Method (Stripe)")}</label>
            <select id="payMethod" class="select">
              <option value="stripe_card">Stripe — Visa / Mastercard</option>
              <option value="stripe_apple_pay">Stripe — Apple Pay / Google Pay</option>
            </select>
          </div>
          <button type="submit" class="btn btn-pro" style="width:100%;">
            ${L("以 US$1 開始首月試用（Stripe 結帳）", "以 US$1 开始首月试用（Stripe 结账）", "Start US$1 First Month via Stripe")}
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
        showToast(isZh ? "訂閱成功！已解鎖全站無限 AI 筆記！" : "Welcome to Pro! All notes unlocked!");
        await loadLessons();
        renderHeaderAuth();
        if (state.filters.tab === "custom_qa") await loadCustomQa();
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
      ? L("免費註冊（每日 2 篇＋送 1 次客製解答）", "免费注册（每日 2 篇＋送 1 次定制解答）", "Register Free (2/day + 1 AI Q&A Trial)")
      : L("會員登入", "会员登录", "Member Sign In");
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
      showToast(state.lang === "zh" ? "已開啟每日香港時間 08:00 瀏覽器通知！" : "Daily 08:00 HKT browser push enabled!");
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
    showToast(`${title} ${body}`);
  }

  function showProfileModal() {
    if (!state.user) return;
    const isZh = state.lang === "zh";
    const u = state.user;
    const pushSupported = "Notification" in window;
    const pushPerm = pushSupported ? Notification.permission : "unsupported";

    const isProUser = u.tier === "subscribed";
    const reminderBlockHtml = isProUser
      ? `<div style="margin-top:14px; padding:14px; background:var(--primary-soft); border:1px solid var(--accent-border); border-radius:14px;">
          <strong style="font-size:13.5px; color:var(--note-green-dark);">${isZh ? "每日香港時間 08:00 三合一提醒（Pro 專享）" : "Daily 08:00 HKT 3-in-1 Reminder (Pro)"}</strong>
          <label class="checkbox-row" style="margin:8px 0;">
            <input type="checkbox" id="profileReminderCheck" ${u.daily_reminder ? "checked" : ""} style="margin-top:3px;" />
            <span>${isZh ? "每日 08:00 發送 Email 早報及站內提示" : "Daily 08:00 HKT Email & in-app briefing"}</span>
          </label>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" class="btn btn-secondary btn-sm" id="modalEnablePushBtn">
              ${pushPerm === "granted" ? (isZh ? "瀏覽器通知已啟用" : "Push Enabled") : isZh ? "開啟瀏覽器推送" : "Enable Push"}
            </button>
            <button type="button" class="btn btn-ghost btn-sm" id="modalTest8amBtn">${isZh ? "發送 08:00 測試提醒" : "Test 8 AM Alert"}</button>
          </div>
        </div>`
      : `<div style="margin-top:14px; padding:14px; background:var(--bg); border:1px solid var(--border); border-radius:14px;">
          <strong style="font-size:13.5px; color:var(--text);">${isZh ? "每日香港時間 08:00 三合一提醒為 Pro 會員專享" : "Daily 08:00 HKT 3-in-1 Reminders Are Pro-Only"}</strong>
          <p style="margin:6px 0 0; font-size:12.5px; color:var(--text-secondary);">
            ${L(
              "升級 Pro 會員（首月 US$1 試用，其後每月 US$4.99，隨時可取消）即可解鎖每日 08:00 Email 早報、瀏覽器推送與站內更新提醒，兼享全站無限暢讀。",
              "升级 Pro 会员（首月 US$1 试用，其后每月 US$4.99，随时可取消）即可解锁每日 08:00 邮件早报、浏览器推送与站内更新提醒，兼享全站无限畅读。",
              "Start Pro at US$1 for your first month (then US$4.99/mo, cancel anytime) for daily 08:00 HKT Email digests, browser push, in-app reminders & unlimited reading."
            )}
          </p>
        </div>`;

    $("profileModalBody").innerHTML = `
      <div class="status-row"><span class="status-label">${isZh ? "稱呼" : "Name"}</span><span class="status-val">${escapeHtml(u.display_name)}</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "電郵" : "Email"}</span><span class="status-val">${escapeHtml(u.email)}</span></div>
      ${u.date_of_birth ? `<div class="status-row"><span class="status-label">${isZh ? "出生年月日" : "DOB"}</span><span class="status-val">${escapeHtml(u.date_of_birth)}${u.age ? ` (${u.age}${isZh ? "歲" : "y"})` : ""}</span></div>` : ""}
      <div class="status-row"><span class="status-label">${isZh ? "職業範疇" : "Sector"}</span><span class="status-val">${escapeHtml(profLabel(u.profession))}</span></div>
      <div class="status-row"><span class="status-label">${isZh ? "會員等級" : "Membership"}</span><span class="status-val">${isProUser ? L("Pro 訂閱會員（首月 US$1 · 正價 US$4.99/月）", "Pro 订阅会员（首月 US$1 · 正价 US$4.99/月）", "Pro (US$1 1st mo · then US$4.99/mo)") : L("免費會員 (每日 2 篇近 7 日＋1 次客製解答)", "免费会员 (每日 2 篇近 7 日＋1 次定制解答)", "Free (2/day Recent + 1 Q&A Trial)")}</span></div>
      ${u.subscription_expires_at ? `<div class="status-row"><span class="status-label">${isZh ? "訂閱有效至" : "Valid Until"}</span><span class="status-val">${escapeHtml(u.subscription_expires_at)}</span></div>` : ""}
      ${reminderBlockHtml}

      <div style="display:flex; gap:8px; margin-top:16px; flex-wrap:wrap;">
        ${isProUser ? `<button type="button" class="btn btn-primary" id="saveProfileBtn" style="flex:1;">${isZh ? "儲存設定" : "Save"}</button>` : ""}
        ${
          !isProUser
            ? `<button type="button" class="btn btn-pro" id="profileUpgradeBtn" style="flex:1;">${L("以 US$1 開始首月試用（解鎖 08:00 提醒＋無限暢讀）", "以 US$1 开始首月试用（解锁 08:00 提醒＋无限畅读）", "Start US$1 First Month (Unlock 8 AM Alerts)")}</button>`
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
          showToast(isZh ? "已儲存每日 08:00 提醒設定！" : "Reminder settings saved!");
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
    if (state.filters.tab === "custom_qa") await loadCustomQa();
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
      state.publicStats = res.data.public_stats || null;
      if (state.schedule) $("nextSyncVal").textContent = state.schedule.next_update_hkt;
      renderHeaderAuth();
      renderReminderBanner();
      renderPricingTrustBar();
    }
  }

  async function loadLessons() {
    const params = new URLSearchParams();
    if (state.filters.bookmarked) {
      params.set("bookmarked", "1");
    } else {
      if (state.filters.tab === "hot") {
        params.set("category", "hot");
      } else if (state.filters.tab === "life") {
        params.set("category", "life");
      } else if (state.filters.tab === "work") {
        params.set("category", "work");
      } else if (state.filters.tab !== "all") {
        params.set("ai_tool", state.filters.tab);
      }
      if (state.filters.tab !== "life" && state.filters.profession !== "all") {
        params.set("profession", state.filters.profession);
      }
      if (state.filters.tab !== "life" && state.filters.date !== "all") {
        params.set("date", state.filters.date);
      }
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
      ["all", "life", "work", "hot", "chatgpt", "gemini", "antigravity", "claude", "muse"].forEach((k) => {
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
          `<button type="button" class="pill-btn ${state.ai101.chapter === c.id ? "active" : ""}" data-chap="${escapeHtml(c.id)}">${icon(ai101ChapIcon(c.id), 13)} ${escapeHtml(chapLabel(c))} [${c.count}]</button>`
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
      ? chapLabel(activeChap)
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
            : `<span style="color:var(--status-ok);">${L("免費開放", "免费开放", "Free")}</span>`;
        return `
          <article class="ai101-card" data-qid="${item.id}">
            <div class="ai101-card-top">
              <span class="ai101-q-code">${escapeHtml(item.code)}</span>
              <span class="ai101-chap-tag">${icon(ai101ChapIcon(item.chapter_id), 12)} ${escapeHtml(chapName)}</span>
            </div>
            <h4 class="ai101-card-title">${escapeHtml(title)}</h4>
            <p class="ai101-card-tldr">${escapeHtml(tldr)}</p>
            <div class="ai101-card-foot">
              ${toolBadge}
              <span style="color:var(--accent);">${L("閱讀完整解說 →", "阅读完整解说 →", "Read Guide →")}</span>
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
      <span class="ai101-q-code" style="font-size:13px;">${escapeHtml(item.code)}</span>
      <span class="prof-tag">${icon(ai101ChapIcon(item.chapter_id), 12)} ${escapeHtml(chapName)}</span>
      <span class="lock-status unlocked">${L("100% 免費開放 · 不扣額度", "100% 免费开放 · 不扣额度", "100% Free · No Quota Used")}</span>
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
        <div style="font-size:12px; font-weight:800; color:var(--accent); margin-bottom:4px;">${L("一句話重點（TL;DR）", "一句话重点（TL;DR）", "Quick Answer (TL;DR)")}</div>
        <strong>${escapeHtml(tldr)}</strong>
      </div>

      <h3 style="margin:0 0 10px; font-size:16px;">${L("白話深入淺出解說", "白话深入浅出解说", "Plain-English Explanation")}</h3>
      <div style="font-size:15px; line-height:1.8; color:var(--text); margin-bottom:16px;">${bodyHtml}</div>

      <div class="ai101-example-box">
        <div style="font-size:12.5px; font-weight:800; color:var(--status-ok); margin-bottom:4px;">${L("實際應用例子", "实际应用例子", "Real-World Example")}</div>
        <div>${escapeHtml(example)}</div>
      </div>

      <div class="tips-box">
        <strong style="font-size:14px; color:var(--accent);">${L("新手必記重點", "新手必记重点", "Key Takeaway")}</strong>
        <p style="margin:6px 0 0; font-size:14.2px; color:var(--text-secondary);">${escapeHtml(takeaway)}</p>
      </div>

      ${
        !state.user
          ? `<div style="background:var(--bg-inset); color:var(--text); border:1px solid var(--border-strong); border-radius:14px; padding:14px 16px; display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap;">
               <div style="font-size:13.5px;">
                 <strong>${L("睇完概念想落手試實戰 Prompt？", "看完概念想动手试实战 Prompt？", "Ready to try hands-on prompts?")}</strong>
                 <div style="font-size:12px; color:var(--text-secondary); margin-top:2px;">${L("免費註冊即享每日 2 篇近 7 日實戰（含熱門）＋ 收藏書籤 ＋ 送 1 次 AI 客製解答體驗！", "免费注册即享每日 2 篇近 7 日实战（含热门）＋ 收藏书签 ＋ 送 1 次 AI 定制解答体验！", "Register free for 2 recent playbooks/day (incl. Hot) + Bookmarks + 1 Custom AI Q&A trial!")}</div>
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

  async function loadCustomQa() {
    const res = await api("/api/custom-qa");
    if (res.ok) {
      state.customQa.loaded = true;
      state.customQa.allowed = Boolean(res.data.allowed);
      state.customQa.canAsk = Boolean(res.data.can_ask);
      state.customQa.isFreeTrial = Boolean(res.data.is_free_trial);
      state.customQa.freeTrialLimit = res.data.free_trial_limit || 1;
      state.customQa.freeTrialUsed = res.data.free_trial_used || 0;
      state.customQa.freeTrialRemaining = res.data.free_trial_remaining || 0;
      state.customQa.proDailyLimit = res.data.pro_daily_limit || 10;
      state.customQa.dailyLimit = res.data.daily_limit || 10;
      state.customQa.usedToday = res.data.used_today || 0;
      state.customQa.remainingToday = res.data.remaining_today || 0;
      state.customQa.geminiConfigured = Boolean(res.data.gemini_configured);
      state.customQa.history = res.data.history || [];
      renderCustomQa();
    }
  }

  function renderCustomQa() {
    const quotaBox = $("qaQuotaBox");
    const gateCard = $("qaGateCard");
    const workspace = $("qaWorkspace");
    const loginBtn = $("qaGateLoginBtn");
    const freeTrialBtn = $("qaGateFreeTrialBtn");
    const trialBanner = $("qaTrialBanner");
    const trialExhausted = $("qaTrialExhaustedCard");
    const composerCard = $("qaComposerCard");
    if (!quotaBox || !gateCard || !workspace) return;

    const cq = state.customQa;
    if (!cq.allowed) {
      quotaBox.innerHTML = `
        <div class="qa-quota-num" style="display:inline-flex; align-items:center; gap:6px;">${icon("spark", 18)} 1 FREE</div>
        <div class="qa-quota-label">${L("免費註冊送 1 次體驗 · Pro 每日 10 次", "免费注册送 1 次体验 · Pro 每日 10 次", "1 Free Trial on Signup · Pro 10/Day")}</div>
      `;
      gateCard.style.display = "block";
      workspace.style.display = "none";
      if (freeTrialBtn) freeTrialBtn.style.display = state.user ? "none" : "inline-flex";
      if (loginBtn) loginBtn.style.display = state.user ? "none" : "inline-flex";
      return;
    }

    const modeBadge = cq.geminiConfigured
      ? L("Gemini 讀圖＋全網搜尋已就緒", "Gemini 读图＋全网搜索已就绪", "Gemini Vision + Web Search Live")
      : L("站內原創引擎模式（填入 Gemini Key 升級讀圖）", "站内原创引擎模式（填入 Gemini Key 升级读图）", "Built-in RAG Mode (Add Gemini Key for Vision)");

    if (cq.isFreeTrial) {
      quotaBox.innerHTML = `
        <div class="qa-quota-num">${cq.freeTrialRemaining} / ${cq.freeTrialLimit}</div>
        <div class="qa-quota-label">${L("免費會員終身體驗額度", "免费会员终身体验额度", "Free Member Trial Quota")}</div>
        <div style="font-size:11px; color:var(--text-secondary); margin-top:4px;">${escapeHtml(cq.canAsk ? modeBadge : L("升級 Pro 即解鎖每日 10 次", "升级 Pro 即解锁每日 10 次", "Upgrade to Pro for 10/day"))}</div>
      `;
    } else {
      quotaBox.innerHTML = `
        <div class="qa-quota-num">${cq.remainingToday} / ${cq.dailyLimit}</div>
        <div class="qa-quota-label">${L("今日剩餘客製提問額度", "今日剩余定制提问额度", "Custom Q&A Left Today")}</div>
        <div style="font-size:11px; color:var(--text-secondary); margin-top:4px;">${escapeHtml(modeBadge)}</div>
      `;
    }

    gateCard.style.display = "none";
    workspace.style.display = "block";

    if (cq.isFreeTrial && cq.canAsk) {
      if (trialBanner) {
        trialBanner.style.display = "flex";
        trialBanner.innerHTML = `
          <div style="display:flex; align-items:center; gap:8px;">
            <span class="status-square"></span>
            <span>${L(
              "<strong>免費會員專享 1 次體驗</strong>：而家就試下輸入你真實返工難題或貼上截圖，親身體驗專屬 AI 教學！",
              "<strong>免费会员专享 1 次体验</strong>：现在就试试输入你真实工作难题或贴上截图，亲身体验专属 AI 教学！",
              "<strong>1 Free Member Trial Active</strong>: Ask a real work question or paste a screenshot below to experience your custom playbook!"
            )}</span>
          </div>
          <span class="mono" style="font-size:11px; color:var(--accent); font-weight:700;">TRIAL 1 / 1</span>
        `;
      }
      if (trialExhausted) trialExhausted.style.display = "none";
      if (composerCard) composerCard.style.display = "block";
    } else if (cq.isFreeTrial && !cq.canAsk) {
      if (trialBanner) trialBanner.style.display = "none";
      if (composerCard) composerCard.style.display = "none";
      if (trialExhausted) {
        trialExhausted.style.display = "flex";
        trialExhausted.innerHTML = `
          <div style="flex:1; min-width:220px;">
            <div class="mono" style="font-size:11px; font-weight:700; color:var(--accent); margin-bottom:6px;">
              ${escapeHtml(L("FREE TRIAL COMPLETED // 1 / 1 已使用", "FREE TRIAL COMPLETED // 1 / 1 已使用", "FREE TRIAL COMPLETED // 1 / 1 USED"))}
            </div>
            <h3 style="margin:0 0 6px; font-size:17px;">${escapeHtml(L("鍾意剛才嘅專屬 AI 解答？升級 Pro 每日解鎖 10 次！", "喜欢刚才的专属 AI 解答？升级 Pro 每日解锁 10 次！", "Loved your custom playbook? Unlock 10/day with Pro!"))}</h3>
            <p style="margin:0; font-size:13px; color:var(--text-secondary); line-height:1.55;">
              ${escapeHtml(L(
                "你過往生成嘅專屬教學紀錄已永久保留於下方。首月僅需 US$1 試用 Pro（其後每月 US$4.99，隨時可取消），即享每日 10 次讀圖＋全網搜尋客製解答、全歷史精華庫及每日 08:00 提醒！",
                "你过往生成的专属教学记录已永久保留于下方。首月仅需 US$1 试用 Pro（其后每月 US$4.99，随时可取消），即享每日 10 次读图＋全网搜索定制解答、全历史精华库及每日 08:00 提醒！",
                "Your saved custom answer remains readable below. Start Pro at US$1 for your first month (then US$4.99/mo, cancel anytime) for 10/day Custom Q&A, the full 7+ Day Archive Vault & 08:00 HKT alerts."
              ))}
            </p>
          </div>
          <button type="button" class="btn btn-pro" id="qaTrialUpgradeBtn" style="flex-shrink:0;">
            ${escapeHtml(L("以 US$1 開始首月試用", "以 US$1 开始首月试用", "Start US$1 First Month"))}
          </button>
        `;
        const upBtn = $("qaTrialUpgradeBtn");
        if (upBtn) upBtn.onclick = () => showUpgradeModal();
      }
    } else {
      if (trialBanner) trialBanner.style.display = "none";
      if (trialExhausted) trialExhausted.style.display = "none";
      if (composerCard) composerCard.style.display = "block";
    }

    const submitBtn = $("qaSubmitBtn");
    if (submitBtn) {
      submitBtn.disabled = !cq.canAsk;
      submitBtn.textContent = !cq.canAsk
        ? L("今日額度已用完（明日 00:00 重置）", "今日额度已用完（明日 00:00 重置）", "Daily Limit Reached (Resets 00:00 HKT)")
        : cq.isFreeTrial
          ? L("立即使用我的 1 次免費體驗", "立即使用我的 1 次免费体验", "Use My 1 Free Trial Now")
          : t("qa_submit_btn");
    }

    if (cq.activeAnswer) renderCustomQaResult(cq.activeAnswer);
    renderCustomQaHistory();
  }

  function renderCustomQaResult(ans) {
    const wrap = $("qaResultContainer");
    if (!wrap || !ans) return;
    wrap.style.display = "block";

    const toolLabel = TOOL_LABELS[ans.target_tool] || ans.target_tool || "AI";
    const stepsHtml = (ans.steps || [])
      .map((s, i) => `<li class="step-item"><span class="step-num">${i + 1}</span><div>${escapeHtml(s)}</div></li>`)
      .join("");
    const tipsHtml = (ans.tips || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("");
    const relatedHtml = (ans.related || [])
      .map(
        (rel) => `
          <div class="qa-rel-card" data-rel-kind="${escapeHtml(rel.kind || "lesson")}" data-rel-id="${Number(rel.id || 0)}">
            <div style="font-size:11.5px; font-weight:800; color:var(--accent); margin-bottom:4px;">
              ${rel.kind === "ai101" ? "AI 101" : escapeHtml(TOOL_LABELS[rel.ai_tool] || rel.ai_tool || "Playbook")}
            </div>
            <div style="font-weight:800; font-size:13.5px; line-height:1.4; margin-bottom:4px;">${escapeHtml(rel.title)}</div>
            <div style="font-size:12px; color:var(--text-secondary); line-height:1.45;">${escapeHtml(rel.summary || "")}</div>
          </div>
        `
      )
      .join("");

    const modeTag = ans.used_web_search
      ? L("已結合全網最新解法＋站內原創改寫", "已结合全网最新解法＋站内原创改写", "Synthesized from Live Web + Internal Playbooks")
      : L("Learn AI Asia 原創知識庫即時合成", "Learn AI Asia 原创知识库即时合成", "Learn AI Asia Original Knowledge Synthesis");

    wrap.innerHTML = `
      <article class="qa-result-article">
        <div class="qa-result-head">
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            <span class="tool-badge tool-${escapeHtml(ans.target_tool || "chatgpt")}">${escapeHtml(toolLabel)}</span>
            ${ans.has_image ? `<span class="prof-tag">${L("已分析截圖", "已分析截图", "Screenshot Analyzed")}</span>` : ""}
            <span style="font-size:12px; color:var(--text-muted); font-weight:700;">${escapeHtml(modeTag)}</span>
          </div>
          <span style="font-size:12px; color:var(--text-muted);">${escapeHtml((ans.created_at || "").slice(0, 16).replace("T", " "))}</span>
        </div>

        <h3 style="margin:0 0 10px; font-size:21px; line-height:1.38;">${escapeHtml(ans.title)}</h3>
        <div class="ai101-tldr-box" style="margin-bottom:18px;">
          <div style="font-size:12px; font-weight:800; color:var(--accent); margin-bottom:4px;">${L("專屬核心解法", "专属核心解法", "Tailored Solution Summary")}</div>
          <strong>${escapeHtml(ans.summary)}</strong>
        </div>

        <h4 style="margin:0 0 10px; font-size:15.5px; display:flex; align-items:center; gap:8px;">${icon("automation", 15)} ${escapeHtml(t("steps_title"))}</h4>
        <ol class="step-list">${stepsHtml}</ol>

        ${
          ans.prompt
            ? `<div class="prompt-box">
                 <div class="prompt-box-head">
                   <span style="display:inline-flex; align-items:center; gap:7px;">${icon("prompt", 14)} ${escapeHtml(t("prompt_title"))}</span>
                   <button type="button" class="btn btn-secondary btn-sm" id="qaCopyPromptBtn">${escapeHtml(t("copy_btn"))}</button>
                 </div>
                 <pre class="prompt-pre" id="qaPromptPre"></pre>
               </div>`
            : ""
        }

        ${
          tipsHtml
            ? `<div class="tips-box">
                 <strong class="mono" style="font-size:12.5px; color:var(--accent); display:inline-flex; align-items:center; gap:7px;">${icon("warning", 14)} ${escapeHtml(t("tips_title"))}</strong>
                 <ul>${tipsHtml}</ul>
               </div>`
            : ""
        }

        ${
          relatedHtml
            ? `<div style="margin-top:18px;">
                 <strong class="mono" style="font-size:12.5px; display:flex; align-items:center; gap:7px; margin-bottom:8px; color:var(--text-secondary);">${icon("book", 14)} ${L("站內延伸閱讀推薦", "站内延伸阅读推荐", "RELATED PLAYBOOKS")}</strong>
                 <div class="qa-related-grid">${relatedHtml}</div>
               </div>`
            : ""
        }

        ${
          state.customQa.isFreeTrial
            ? `<div class="qa-post-trial-cta">
                 <div style="flex:1; min-width:210px;">
                   <div class="mono" style="font-size:11px; color:var(--accent); font-weight:700; margin-bottom:4px;">${escapeHtml(L("剛剛呢份專屬解答幫你慳咗至少 30 分鐘！", "刚刚这份专属解答帮你省下至少 30 分钟！", "JUST SAVED YOU 30+ MINUTES!"))}</div>
                   <div style="font-size:13px; color:var(--text-secondary); line-height:1.5;">${escapeHtml(L("用首月 US$1（約 HK$7.8）開通 Pro，即時升級每日 10 次貼截圖問 AI ＋ 解鎖全部 7 日前歷史檔案庫（1 鍵隨時取消）。", "用首月 US$1（约 HK$7.8）开通 Pro，即时升级每日 10 次贴截图问 AI ＋ 解锁全部 7 日前历史档案库（1 键随时取消）。", "Upgrade to Pro for US$1 your first month: 10 screenshot Q&As/day + full 7+ day archive (cancel in 1 click)."))}</div>
                 </div>
                 <button type="button" class="btn btn-pro btn-sm" id="qaResultUpgradeBtn" style="flex-shrink:0;">${escapeHtml(L("以 US$1 試用 Pro", "以 US$1 试用 Pro", "Try Pro US$1"))}</button>
               </div>`
            : ""
        }
      </article>
    `;

    const qaResUpBtn = $("qaResultUpgradeBtn");
    if (qaResUpBtn) qaResUpBtn.onclick = () => showUpgradeModal();

    if (ans.prompt) {
      $("qaPromptPre").textContent = ans.prompt;
      bindCopyButton($("qaCopyPromptBtn"), ans.prompt);
    }

    wrap.querySelectorAll(".qa-rel-card").forEach((card) => {
      card.addEventListener("click", async () => {
        const kind = card.dataset.relKind;
        const rid = Number(card.dataset.relId);
        if (!rid) return;
        if (kind === "ai101") {
          if (!state.ai101.loaded) await loadAi101();
          const found = state.ai101.items.find((x) => x.id === rid);
          if (found) openAi101Modal(found);
        } else {
          await handleOpenLesson(rid);
        }
      });
    });
  }

  function renderCustomQaHistory() {
    const list = $("qaHistoryList");
    const meta = $("qaHistoryMeta");
    if (!list) return;
    const items = state.customQa.history || [];
    if (meta) {
      meta.textContent = L(`共 ${items.length} 條過往解答`, `共 ${items.length} 条过往解答`, `${items.length} saved answers`);
    }
    if (!items.length) {
      list.innerHTML = `<div style="grid-column:1/-1; text-align:center; padding:24px; color:var(--text-muted); font-size:13.5px; background:var(--surface); border:1px dashed var(--border); border-radius:14px;">${L("你暫時未有提問紀錄，在上方輸入任何工作或 AI 難題即可即時生成專屬原創教學！", "你暂时没有提问记录，在上方输入任何工作或 AI 难题即可即时生成专属原创教学！", "No custom Q&A history yet. Ask your first question above to generate a tailored playbook!")}</div>`;
      return;
    }
    list.innerHTML = items
      .map(
        (it) => `
          <div class="qa-hist-card" data-qa-id="${it.id}">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:6px;">
              <span class="tool-badge tool-${escapeHtml(it.target_tool || "chatgpt")}">${escapeHtml(TOOL_LABELS[it.target_tool] || it.target_tool || "AI")}</span>
              <span style="font-size:11.5px; color:var(--text-muted);">${it.has_image ? "· " : ""}${escapeHtml(it.ask_date_hkt || "")}</span>
            </div>
            <div style="font-weight:800; font-size:14px; line-height:1.4; margin-bottom:4px;">${escapeHtml(it.title)}</div>
            <div style="font-size:12.5px; color:var(--text-secondary); line-height:1.45; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden;">${escapeHtml(it.question_text)}</div>
          </div>
        `
      )
      .join("");

    list.querySelectorAll(".qa-hist-card").forEach((card) => {
      card.addEventListener("click", () => {
        const qid = Number(card.dataset.qaId);
        const found = state.customQa.history.find((x) => x.id === qid);
        if (found) {
          state.customQa.activeAnswer = found;
          renderCustomQaResult(found);
          $("qaResultContainer").scrollIntoView({ behavior: "smooth", block: "start" });
        }
      });
    });
  }

  function clearQaImage() {
    state.customQa.imageBase64 = "";
    state.customQa.imageMime = "";
    const input = $("qaImageInput");
    if (input) input.value = "";
    const wrap = $("qaImagePreviewWrap");
    if (wrap) wrap.style.display = "none";
    const preview = $("qaImagePreview");
    if (preview) preview.src = "";
  }

  function handleQaImageFile(file) {
    if (!file || !file.type || !file.type.startsWith("image/")) {
      showToast(L("請選擇 PNG、JPG 或 WebP 圖片檔案", "请选择 PNG、JPG 或 WebP 图片文件", "Please choose a PNG, JPG, or WebP image"));
      return;
    }
    const reader = new FileReader();
    reader.onload = (ev) => {
      const img = new Image();
      img.onload = () => {
        const maxSide = 1280;
        let w = img.width;
        let h = img.height;
        if (w > maxSide || h > maxSide) {
          if (w >= h) {
            h = Math.round((h * maxSide) / w);
            w = maxSide;
          } else {
            w = Math.round((w * maxSide) / h);
            h = maxSide;
          }
        }
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, w);
        canvas.height = Math.max(1, h);
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        const dataUrl = canvas.toDataURL("image/jpeg", 0.82);
        const parts = dataUrl.split(",");
        state.customQa.imageMime = "image/jpeg";
        state.customQa.imageBase64 = parts[1] || "";
        const preview = $("qaImagePreview");
        if (preview) preview.src = dataUrl;
        const wrap = $("qaImagePreviewWrap");
        if (wrap) wrap.style.display = "flex";
        showToast(L("已附加並自動壓縮圖片！", "已附加并自动压缩图片！", "Screenshot attached & compressed!"));
      };
      img.src = ev.target.result;
    };
    reader.readAsDataURL(file);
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
    } else if (tabName === "custom_qa") {
      renderLessons();
      loadCustomQa();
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

    const heroQaBtn = $("heroCustomQaBtn");
    if (heroQaBtn) {
      heroQaBtn.addEventListener("click", () => {
        switchMainTab("custom_qa");
        const qaSec = $("customQaSection");
        if (qaSec) qaSec.scrollIntoView({ behavior: "smooth" });
      });
    }

    // Mobile Bottom App Navigation
    $("mobHomeBtn").addEventListener("click", () => {
      switchMainTab("all");
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("mobHotBtn").addEventListener("click", () => {
      switchMainTab("hot");
      $("lessons").scrollIntoView({ behavior: "smooth" });
    });
    const mobQaBtn = $("mobQaBtn");
    if (mobQaBtn) {
      mobQaBtn.addEventListener("click", () => {
        switchMainTab("custom_qa");
        const qaSec = $("customQaSection");
        if (qaSec) qaSec.scrollIntoView({ behavior: "smooth" });
      });
    }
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
        meter.textContent = state.lang === "zh" ? `密碼長度合格（${len} 位）` : `Valid length (${len} chars)`;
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
          display_name: $("regName") ? $("regName").value.trim() : "",
          email: $("regEmail").value.trim(),
          date_of_birth: $("regDob") ? $("regDob").value : "",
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
        L(
          "註冊成功！已解鎖每日 2 篇（近 7 日任睇）＋ 收藏 ＋ 1 次 AI 客製解答體驗！",
          "注册成功！已解锁每日 2 篇（近 7 日任看）＋ 收藏 ＋ 1 次 AI 定制解答体验！",
          "Account created! 2 recent playbooks/day + Bookmarks + 1 Custom AI Q&A trial unlocked!"
        )
      );
      await loadMe();
      await loadLessons();
      if (state.filters.tab === "custom_qa") await loadCustomQa();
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
      if (state.filters.tab === "custom_qa") await loadCustomQa();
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

    // Custom AI Q&A Studio events
    const qaGateFreeTrialBtn = $("qaGateFreeTrialBtn");
    if (qaGateFreeTrialBtn) qaGateFreeTrialBtn.addEventListener("click", () => openAuthModal("register"));
    const qaUnlockProBtn = $("qaUnlockProBtn");
    if (qaUnlockProBtn) qaUnlockProBtn.addEventListener("click", () => showUpgradeModal());
    const qaGateLoginBtn = $("qaGateLoginBtn");
    if (qaGateLoginBtn) qaGateLoginBtn.addEventListener("click", () => openAuthModal("login"));
    const qaClearImageBtn = $("qaClearImageBtn");
    if (qaClearImageBtn) qaClearImageBtn.addEventListener("click", clearQaImage);

    const qaImageInput = $("qaImageInput");
    if (qaImageInput) {
      qaImageInput.addEventListener("change", (e) => {
        const f = e.target.files && e.target.files[0];
        if (f) handleQaImageFile(f);
      });
    }

    const qaUploadZone = $("qaUploadZone");
    if (qaUploadZone) {
      qaUploadZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        qaUploadZone.classList.add("dragover");
      });
      qaUploadZone.addEventListener("dragleave", () => qaUploadZone.classList.remove("dragover"));
      qaUploadZone.addEventListener("drop", (e) => {
        e.preventDefault();
        qaUploadZone.classList.remove("dragover");
        const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
        if (f) handleQaImageFile(f);
      });
    }

    document.addEventListener("paste", (e) => {
      if (state.filters.tab !== "custom_qa" || !state.customQa.allowed) return;
      const items = (e.clipboardData && e.clipboardData.items) || [];
      for (let i = 0; i < items.length; i++) {
        if (items[i].type && items[i].type.startsWith("image/")) {
          const f = items[i].getAsFile();
          if (f) {
            e.preventDefault();
            handleQaImageFile(f);
            break;
          }
        }
      }
    });

    const customQaForm = $("customQaForm");
    if (customQaForm) {
      customQaForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const qText = ($("qaQuestionInput").value || "").trim();
        if (qText.length < 4) {
          showToast(L("請輸入至少 4 個字的問題描述！", "请输入至少 4 个字的问题描述！", "Please enter at least 4 characters."));
          return;
        }
        const submitBtn = $("qaSubmitBtn");
        const loadingCard = $("qaLoadingCard");
        submitBtn.disabled = true;
        loadingCard.style.display = "flex";
        try {
          const r = await api("/api/custom-qa/ask", {
            method: "POST",
            body: JSON.stringify({
              question: qText,
              target_tool: $("qaToolSelect").value || "auto",
              lang: state.lang,
              image_base64: state.customQa.imageBase64 || "",
              image_mime: state.customQa.imageMime || "",
            }),
          });
          if (!r.ok) {
            if (r.status === 401 || r.status === 403) showUpgradeModal(r.data);
            showToast(r.data.error || "Unable to generate answer");
            return;
          }
          state.customQa.isFreeTrial = Boolean(r.data.is_free_trial);
          state.customQa.canAsk = Boolean(r.data.can_ask);
          if (typeof r.data.free_trial_used === "number") state.customQa.freeTrialUsed = r.data.free_trial_used;
          if (typeof r.data.free_trial_remaining === "number") state.customQa.freeTrialRemaining = r.data.free_trial_remaining;
          state.customQa.dailyLimit = r.data.daily_limit;
          state.customQa.usedToday = r.data.used_today;
          state.customQa.remainingToday = r.data.remaining_today;
          state.customQa.activeAnswer = r.data.answer;
          state.customQa.history = [r.data.answer, ...(state.customQa.history || [])].slice(0, 20);
          $("qaQuestionInput").value = "";
          clearQaImage();
          renderCustomQa();
          showToast(L("已生成你的專屬原創教學！", "已生成你的专属原创教学！", "Your custom playbook is ready!"));
          $("qaResultContainer").scrollIntoView({ behavior: "smooth", block: "start" });
        } finally {
          loadingCard.style.display = "none";
          renderCustomQa();
        }
      });
    }
  }

  // ==========================================================================
  // ==========================================================================
  // PWA: Service Worker Registration + Non-Intrusive Top-Header Install Button
  // (0px post obstruction · Auto-hides once installed · Handles Android / iOS / IG & Threads WebView)
  // ==========================================================================
  const pwaState = {
    deferredPrompt: null,
  };

  function isStandalonePwa() {
    return (
      (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) ||
      window.navigator.standalone === true
    );
  }

  function isMobileViewportOrUa() {
    const ua = window.navigator.userAgent || "";
    const mobileUa = /Android|iPhone|iPad|iPod|Mobile/i.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    const narrow = window.matchMedia && window.matchMedia("(max-width: 960px)").matches;
    return mobileUa || narrow;
  }

  function isInAppBrowser() {
    const ua = window.navigator.userAgent || "";
    return /Instagram|Barcelona|Threads|FBAN|FBAV|FB_IAB|Line\/|MicroMessenger|WeChat/i.test(ua);
  }

  function isIosDevice() {
    const ua = window.navigator.userAgent || "";
    return /iPad|iPhone|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  }

  function isIosSafari() {
    const ua = window.navigator.userAgent || "";
    const isWebkit = /WebKit/i.test(ua);
    const isOtherIosBrowser = /CriOS|FxiOS|EdgiOS|OPiOS/i.test(ua);
    return isIosDevice() && isWebkit && !isOtherIosBrowser && !isInAppBrowser();
  }

  function renderPwaInstallBar() {
    const btn = $("headerPwaBtn");
    if (!btn) return;
    if (isStandalonePwa()) {
      btn.style.display = "none";
      return;
    }
    // Always visible on mobile/tablet (zero post obstruction) and on desktop whenever native install prompt is available
    const shouldShow = isMobileViewportOrUa() || Boolean(pwaState.deferredPrompt);
    btn.style.display = shouldShow ? "inline-flex" : "none";
  }

  function openPwaGuideModal() {
    const body = $("pwaGuideBody");
    const titleEl = $("pwaGuideTitle");
    if (!body) return;

    if (titleEl) {
      titleEl.innerHTML = `${icon("device", 14)}<span>${escapeHtml(L("安裝 LearnAI 至手機主畫面", "安装 LearnAI 至手机主屏幕", "INSTALL LEARNAI APP"))}</span>`;
    }

    let html = "";
    if (isInAppBrowser()) {
      html = `
        <p style="margin:0 0 8px; font-size:13px; color:var(--text-secondary); line-height:1.55;">
          ${escapeHtml(L(
            "偵測到你正使用 Threads／IG 內置瀏覽器，只需先用系統瀏覽器開啟即可一鍵安裝成全螢幕 App：",
            "检测到你正使用 Threads／IG 内置浏览器，只需先用系统浏览器打开即可一键安装成全屏 App：",
            "You're viewing inside an in-app browser (Threads / IG). Open in Safari or Chrome first to install:"
          ))}
        </p>
        <div class="pwa-guide-steps">
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">01</span>
            <div>${L("點右上角（或右下角）<strong>「⋯」選單</strong>，選擇 <strong>「在瀏覽器／Safari／Chrome 中開啟」</strong>。", "点右上角（或右下角）<strong>「⋯」菜单</strong>，选择 <strong>「在浏览器／Safari／Chrome 中打开」</strong>。", "Tap the <strong>⋯ menu</strong> and choose <strong>Open in Safari / Chrome</strong>.")}</div>
          </div>
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">02</span>
            <div>${L("打開後再點頂部 <strong>「裝 App」</strong>，即可全螢幕免網址列開啟並即時同步每日 08:00 更新！", "打开后再点顶部 <strong>「装 App」</strong>，即可全屏无地址栏打开并实时同步每日 08:00 更新！", "Then tap <strong>App</strong> in the header for full-screen mode & instant daily 08:00 HKT updates.")}</div>
          </div>
        </div>
        <button type="button" class="btn btn-primary" id="pwaCopyUrlBtn" style="width:100%;">
          ${escapeHtml(L("一鍵複製網址（貼入 Safari / Chrome）", "一键复制网址（贴入 Safari / Chrome）", "Copy URL for Safari / Chrome"))}
        </button>
      `;
    } else if (isIosSafari()) {
      html = `
        <p style="margin:0 0 8px; font-size:13px; color:var(--text-secondary); line-height:1.55;">
          ${escapeHtml(L(
            "3 秒裝上 iPhone 主畫面，全螢幕睇 Post 無網址列，每日 08:00 新教學自動同步：",
            "3 秒装上 iPhone 主屏幕，全屏看帖无地址栏，每日 08:00 新教学自动同步：",
            "Add LearnAI to your iPhone Home Screen in 3 taps for full-screen reading & daily 08:00 HKT sync:"
          ))}
        </p>
        <div class="pwa-guide-steps">
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">01</span>
            <div>${L("點 Safari 底部中央嘅", "点 Safari 底部中央的", "Tap Safari's bottom")}${icon("iosShare", 15)}<strong>${escapeHtml(L("「分享」按鈕", "「分享」按钮", "Share button"))}</strong></div>
          </div>
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">02</span>
            <div>${L("向下輕掃，點選 <strong>「加入主畫面」</strong>（Add to Home Screen）", "向下轻扫，点选 <strong>「添加到主屏幕」</strong>（Add to Home Screen）", "Scroll down and tap <strong>Add to Home Screen</strong>")}</div>
          </div>
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">03</span>
            <div>${L("按右上角 <strong>「新增」</strong>，桌面就會出現 LearnAI 圖示！", "按右上角 <strong>「添加」</strong>，桌面就会出现 LearnAI 图标！", "Tap <strong>Add</strong> in the top-right corner — done!")}</div>
          </div>
        </div>
        <button type="button" class="btn btn-secondary" data-close="pwaGuideModal" style="width:100%;">
          ${escapeHtml(L("知道了，立即去操作", "知道了，立即去操作", "Got it"))}
        </button>
      `;
    } else {
      html = `
        <p style="margin:0 0 8px; font-size:13px; color:var(--text-secondary); line-height:1.55;">
          ${escapeHtml(L(
            "將 Learn AI Asia 加入主畫面，全螢幕開啟並自動同步每日 08:00 更新：",
            "将 Learn AI Asia 添加到主屏幕，全屏打开并自动同步每日 08:00 更新：",
            "Add Learn AI Asia to your home screen for full-screen access and instant daily 08:00 HKT updates:"
          ))}
        </p>
        <div class="pwa-guide-steps">
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">01</span>
            <div>${L("點瀏覽器右上角（或右下角）<strong>「⋮ / 分享」選單</strong>。", "点浏览器右上角（或右下角）<strong>「⋮ / 分享」菜单</strong>。", "Open your browser's <strong>⋮ or Share menu</strong>.")}</div>
          </div>
          <div class="pwa-guide-step">
            <span class="pwa-guide-num">02</span>
            <div>${L("選擇 <strong>「安裝應用程式」</strong> 或 <strong>「加入主畫面」</strong> 即可完成！", "选择 <strong>「安装应用」</strong> 或 <strong>「添加到主屏幕」</strong> 即可完成！", "Select <strong>Install App</strong> or <strong>Add to Home Screen</strong>.")}</div>
          </div>
        </div>
        <button type="button" class="btn btn-secondary" data-close="pwaGuideModal" style="width:100%;">
          ${escapeHtml(L("知道了", "知道了", "Got it"))}
        </button>
      `;
    }

    body.innerHTML = html;
    const copyBtn = $("pwaCopyUrlBtn");
    if (copyBtn) {
      copyBtn.onclick = async () => {
        try {
          await navigator.clipboard.writeText(window.location.href);
        } catch (_) {}
        showToast(L("已複製網址，貼入 Safari / Chrome 即可裝 App [OK]", "已复制网址，贴入 Safari / Chrome 即可装 App [OK]", "URL COPIED [OK]"));
      };
    }
    body.querySelectorAll("[data-close]").forEach((el) => {
      el.onclick = () => closeModal(el.dataset.close);
    });
    openModal("pwaGuideModal");
  }

  function initPwa() {
    // 1. Register Service Worker (Network-First for HTML/APIs, Cache for static assets)
    if ("serviceWorker" in navigator) {
      const registerSw = () => {
        navigator.serviceWorker
          .register("/service-worker.js", { scope: "/" })
          .then((reg) => {
            reg.update().catch(() => {});
            document.addEventListener("visibilitychange", () => {
              if (document.visibilityState === "visible") {
                reg.update().catch(() => {});
              }
            });
          })
          .catch(() => {});
      };
      if (document.readyState === "complete") registerSw();
      else window.addEventListener("load", registerSw);
    }

    // 2. Wire sleek non-intrusive Top-Header "裝 App" button
    const headerPwaBtn = $("headerPwaBtn");
    if (headerPwaBtn) {
      headerPwaBtn.addEventListener("click", async () => {
        // Android / Desktop Chrome native one-tap install
        if (pwaState.deferredPrompt) {
          const promptEvt = pwaState.deferredPrompt;
          pwaState.deferredPrompt = null;
          try {
            await promptEvt.prompt();
            const choice = await promptEvt.userChoice;
            if (choice && choice.outcome === "accepted") {
              renderPwaInstallBar();
            }
          } catch (_err) {
            openPwaGuideModal();
          }
          return;
        }
        // iOS Safari / Threads·IG In-App Browser / Fallback -> open sleek on-demand guide modal
        openPwaGuideModal();
      });
    }

    window.addEventListener("beforeinstallprompt", (e) => {
      e.preventDefault();
      if (isStandalonePwa()) return;
      pwaState.deferredPrompt = e;
      renderPwaInstallBar();
    });

    window.addEventListener("appinstalled", () => {
      pwaState.deferredPrompt = null;
      renderPwaInstallBar();
      closeModal("pwaGuideModal");
      showToast(t("pwa_installed_toast"));
    });

    window.addEventListener("resize", renderPwaInstallBar);
    renderPwaInstallBar();
  }

  async function init() {
    if (window.hydrateStaticIcons) window.hydrateStaticIcons();
    bindEvents();
    applyLanguage();
    initPwa();
    await loadMe();
    await loadLessons();
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get("stripe") === "success") {
      showToast(state.lang === "zh" ? "Stripe 付款成功！已為你解鎖全站 Pro 無限閱讀！" : "Stripe payment succeeded! Pro unlimited access unlocked!");
      window.history.replaceState({}, "", "/");
    } else if (urlParams.get("stripe") === "cancel") {
      showToast(state.lang === "zh" ? "已取消 Stripe 結帳，隨時可再次升級。" : "Stripe checkout cancelled.");
      window.history.replaceState({}, "", "/");
    } else if (urlParams.get("tab") === "custom_qa") {
      switchMainTab("custom_qa");
      await loadCustomQa();
      const qaSec = $("customQaSection");
      if (qaSec) qaSec.scrollIntoView({ behavior: "smooth" });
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
