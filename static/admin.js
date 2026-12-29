(function () {
  "use strict";

  const PROF_LABELS = {
    zh: {
      accounting_fin: "會計·銀行及金融",
      admin_hr: "行政·HR及客服",
      mgmt_consult: "管理·顧問及創業",
      it_eng: "IT·工程及科研",
      mkt_sales: "營銷·銷售及零售",
      design_media: "設計·廣告及媒體",
      legal_gov: "法律及公共服務",
      edu_train: "教育及培訓",
      healthcare: "醫療及保健",
      ops_property: "地產·建造及物流",
      student: "學生",
      other: "其他行業",
      admin_clerk: "行政·HR及客服",
      business_hr: "管理·顧問及創業",
      engineer: "IT·工程及科研",
      marketing: "營銷·銷售及零售",
      sales_mkt: "營銷·銷售及零售",
      design: "設計·廣告及媒體",
      accounting: "會計·銀行及金融",
      banking_fin: "會計·銀行及金融",
      ops_logistics: "地產·建造及物流",
      healthcare_pro: "醫療及保健",
    },
    en: {
      accounting_fin: "Accounting & Finance",
      admin_hr: "Admin, HR & Support",
      mgmt_consult: "Management & Consulting",
      it_eng: "IT, Engineering & Science",
      mkt_sales: "Marketing, Sales & Retail",
      design_media: "Design, Ads & Media",
      legal_gov: "Legal & Public Sector",
      edu_train: "Education & Training",
      healthcare: "Healthcare & Medical",
      ops_property: "Property, Build & Ops",
      student: "Student",
      other: "Other Industries",
      admin_clerk: "Admin, HR & Support",
      business_hr: "Management & Consulting",
      engineer: "IT, Engineering & Science",
      marketing: "Marketing, Sales & Retail",
      sales_mkt: "Marketing, Sales & Retail",
      design: "Design, Ads & Media",
      accounting: "Accounting & Finance",
      banking_fin: "Accounting & Finance",
      ops_logistics: "Property, Build & Ops",
      healthcare_pro: "Healthcare & Medical",
    },
  };

  const state = {
    lang: "zh", // 後台一律固定顯示繁體中文版本
    analytics: null,
    members: [],
    lessons: [],
    payments: [],
    threads: [],
    drafts: [],
    sources: [],
    customQa: [],
    settings: {},
  };

  const $ = (id) => document.getElementById(id);

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => el.classList.remove("show"), 3000);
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

  function renderBars(containerId, items, labelFn, valueKey, color = "#FF4F00") {
    const maxVal = Math.max(1, ...items.map((x) => x[valueKey] || 0));
    $(containerId).innerHTML = items
      .map((item) => {
        const val = item[valueKey] || 0;
        const pct = Math.round((val / maxVal) * 100);
        return `
          <div class="bar-row">
            <span class="bar-label">${escapeHtml(labelFn(item))}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%; background:${color};"></div></div>
            <span class="bar-val">${val}</span>
          </div>`;
      })
      .join("");
  }

  function renderTrendSvg(trend) {
    const w = 520, h = 185, padL = 34, padB = 26, padT = 16, padR = 14;
    const maxReads = Math.max(4, ...trend.map((d) => d.reads));
    const maxSignups = Math.max(2, ...trend.map((d) => d.signups));
    const innerW = w - padL - padR, innerH = h - padT - padB;
    const stepX = innerW / Math.max(1, trend.length - 1);

    const readPts = trend
      .map((d, i) => `${(padL + i * stepX).toFixed(1)},${(padT + innerH - (d.reads / maxReads) * innerH).toFixed(1)}`)
      .join(" ");

    const bars = trend
      .map((d, i) => {
        const x = padL + i * stepX - 6;
        const bh = (d.signups / maxSignups) * (innerH * 0.62);
        return `<rect x="${x.toFixed(1)}" y="${(padT + innerH - bh).toFixed(1)}" width="12" height="${bh.toFixed(1)}" rx="3" fill="#27272A" />`;
      })
      .join("");

    const labels = trend
      .map((d, i) => (i % 2 === 0 || i === trend.length - 1 ? `<text x="${(padL + i * stepX).toFixed(1)}" y="${h - 7}" text-anchor="middle" font-size="10" fill="#71717a">${escapeHtml(d.label)}</text>` : ""))
      .join("");

    $("trendChart").innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" style="width:100%; height:auto; display:block;">
        <line x1="${padL}" y1="${padT + innerH}" x2="${w - padR}" y2="${padT + innerH}" stroke="#27272A" />
        ${bars}
        <polyline fill="none" stroke="#FF4F00" stroke-width="2.5" points="${readPts}" />
        ${trend.map((d, i) => `<circle cx="${(padL + i * stepX).toFixed(1)}" cy="${(padT + innerH - (d.reads / maxReads) * innerH).toFixed(1)}" r="3.2" fill="#FF4F00" />`).join("")}
        ${labels}
      </svg>
    `;
  }

  function renderAnalytics() {
    const a = state.analytics;
    if (!a) return;
    const isZh = state.lang === "zh";
    const k = a.kpis;

    $("adminClock").textContent = isZh
      ? `香港時間：${a.schedule.hkt_now} ｜ 下次 08:00 自動更新＋Threads 生成：${a.schedule.next_update_hkt}`
      : `HKT: ${a.schedule.hkt_now} | Next 08:00 Auto Sync: ${a.schedule.next_update_hkt}`;

    const cards = [
      { label: isZh ? "註冊會員總數" : "Total Members", val: k.total_members, sub: `Free ${k.free_members} · Pro ${k.subscribed_members}` },
      { label: isZh ? "預估正價月費收入 (US$4.99/月)" : "Est. Regular MRR (US$4.99/mo)", val: `US$${k.mrr_usd}`, sub: isZh ? `付費轉化率 ${k.conversion_rate}%` : `Conversion ${k.conversion_rate}%` },
      { label: isZh ? "今日 / 累計閱讀" : "Today / Total Reads", val: `${k.reads_today} / ${k.total_views}`, sub: isZh ? "全站教學互動量" : "Lesson engagement" },
      { label: isZh ? "熱門精選 / 總篇數" : "Hot / Total Notes", val: `${k.hot_lessons} / ${k.total_lessons}`, sub: isZh ? "每日 08:00 持續累積" : "Daily archive" },
      { label: isZh ? "會員平均年齡" : "Avg Member Age", val: `${k.avg_age}${isZh ? " 歲" : "y"}`, sub: isZh ? "依出生年月日計算" : "From DOB" },
      { label: isZh ? "08:00 提醒開啟率" : "8 AM Reminder Rate", val: `${k.reminder_rate}%`, sub: `${k.reminder_opt_in} ${isZh ? "位會員啟用" : "opted in"}` },
    ];

    $("kpiGrid").innerHTML = cards
      .map(
        (c) => `
        <div class="kpi-card">
          <div class="kpi-label">${escapeHtml(c.label)}</div>
          <div class="kpi-value">${escapeHtml(c.val)}</div>
          <div class="kpi-sub">${escapeHtml(c.sub)}</div>
        </div>`
      )
      .join("");

    renderBars("ageChart", a.age_distribution, (x) => x.bucket, "count", "#FF4F00");
    renderBars("profChart", a.profession_distribution, (x) => PROF_LABELS[state.lang][x.profession] || x.profession, "count", "#A1A1AA");
    renderTrendSvg(a.daily_trend);
    renderBars("toolChart", a.tool_stats, (x) => `${x.ai_tool.toUpperCase()} (${x.lesson_count})`, "views", "#FF4F00");

    // Website Traffic & Click-Source Attribution
    const tr = a.traffic || { pv_today: 0, uv_today: 0, pv_7d: 0, uv_7d: 0, pv_total: 0, uv_total: 0, mobile_pct: 0, desktop_pct: 0, sources: [], recent_referrals: [], daily_traffic: [] };
    const SOURCE_LABELS = {
      threads: "Threads",
      instagram: "Instagram",
      google: "Google 搜尋",
      email: "08:00 Email 早報",
      facebook: "Facebook",
      youtube: "YouTube",
      whatsapp: "WhatsApp",
      xiaohongshu: "小紅書",
      x_twitter: "𝕏 X / Twitter",
      lihkg: "LIHKG 連登",
      dcard: "Dcard",
      linkedin: "LinkedIn",
      search_other: "其他搜尋引擎",
      messaging: "即時通訊轉發",
      other_web: "其他外部網站",
      direct: "直接輸入網址 / 書籤",
    };
    const fmtSource = (ch) => {
      if (SOURCE_LABELS[ch]) return SOURCE_LABELS[ch];
      if (ch && ch.startsWith("utm:")) return `UTM: ${ch.slice(4)}`;
      return ch || "直接訪問";
    };

    const devPill = $("deviceRatioPill");
    if (devPill) devPill.textContent = `手機 ${tr.mobile_pct}% · 電腦 ${tr.desktop_pct}%`;

    const asiaPill = $("asiaRatioPill");
    if (asiaPill) {
      asiaPill.textContent =
        (tr.asia_pv || 0) + (tr.global_pv || 0) > 0
          ? `亞洲 ${tr.asia_pct || 0}% · 歐美其他 ${tr.global_pct || 0}%`
          : "亞洲國家偵測就緒（上線 Render 自動統計）";
    }

    const trKpiEl = $("trafficKpiGrid");
    if (trKpiEl) {
      const trCards = [
        { label: isZh ? "今日網站瀏覽 (PV)" : "Today Pageviews", val: tr.pv_today, sub: isZh ? "今日總開啟次數" : "Pageviews today" },
        { label: isZh ? "今日不重複訪客 (UV)" : "Today Unique Visitors", val: tr.uv_today, sub: isZh ? "獨立瀏覽器／帳號" : "Unique visitors" },
        { label: isZh ? "近 7 日瀏覽量 (PV)" : "7-Day Pageviews", val: tr.pv_7d, sub: `${tr.uv_7d} ${isZh ? "位不重複訪客" : "unique visitors"}` },
        { label: isZh ? "累計總瀏覽 / 總訪客" : "All-Time PV / UV", val: `${tr.pv_total} / ${tr.uv_total}`, sub: isZh ? "已排除爬蟲流量" : "Human traffic only" },
      ];
      trKpiEl.innerHTML = trCards
        .map(
          (c) => `
          <div class="kpi-card">
            <div class="kpi-label">${escapeHtml(c.label)}</div>
            <div class="kpi-value">${escapeHtml(c.val)}</div>
            <div class="kpi-sub">${escapeHtml(c.sub)}</div>
          </div>`
        )
        .join("");
    }

    const srcChart = $("trafficSourceChart");
    if (srcChart) {
      if (tr.sources && tr.sources.length) {
        renderBars(
          "trafficSourceChart",
          tr.sources,
          (x) => `${fmtSource(x.channel)}${x.channel === "other_web" && x.sample_host ? ` (${x.sample_host})` : ""} · ${x.pct}%`,
          "visits",
          "#FF4F00"
        );
      } else {
        srcChart.innerHTML = `<div style="padding:18px; text-align:center; color:var(--text-muted); font-size:13px;">暫未有訪客瀏覽紀錄，打開主頁 <code>learnaiasia.com</code> 後即時開始統計！</div>`;
      }
    }

    const countryChart = $("countryChart");
    if (countryChart) {
      if (tr.countries && tr.countries.length) {
        renderBars(
          "countryChart",
          tr.countries,
          (x) => `${x.country_label} · ${x.pct}% (${x.unique_visitors} UV)`,
          "visits",
          "#38BDF8"
        );
      } else {
        countryChart.innerHTML = `<div style="padding:18px; text-align:center; color:var(--text-muted); font-size:13px;">暫未有訪客地區紀錄，正式上線 Render 後自動辨識香港、台灣、新加坡、馬來西亞、日韓及歐美訪客。</div>`;
      }
    }

    const trTrendEl = $("trafficTrendChart");
    if (trTrendEl && tr.daily_traffic && tr.daily_traffic.length) {
      const w = 520, h = 170, padL = 34, padB = 24, padT = 14, padR = 14;
      const maxPv = Math.max(4, ...tr.daily_traffic.map((d) => d.pv));
      const innerW = w - padL - padR, innerH = h - padT - padB;
      const stepX = innerW / Math.max(1, tr.daily_traffic.length - 1);
      const pvPts = tr.daily_traffic
        .map((d, i) => `${(padL + i * stepX).toFixed(1)},${(padT + innerH - (d.pv / maxPv) * innerH).toFixed(1)}`)
        .join(" ");
      const uvBars = tr.daily_traffic
        .map((d, i) => {
          const x = padL + i * stepX - 6;
          const bh = (d.uv / maxPv) * innerH;
          return `<rect x="${x.toFixed(1)}" y="${(padT + innerH - bh).toFixed(1)}" width="12" height="${bh.toFixed(1)}" rx="3" fill="#27272A" />`;
        })
        .join("");
      const lbls = tr.daily_traffic
        .map((d, i) => (i % 2 === 0 || i === tr.daily_traffic.length - 1 ? `<text x="${(padL + i * stepX).toFixed(1)}" y="${h - 6}" text-anchor="middle" font-size="10" fill="#71717a">${escapeHtml(d.label)}</text>` : ""))
        .join("");
      trTrendEl.innerHTML = `
        <svg viewBox="0 0 ${w} ${h}" style="width:100%; height:auto; display:block;">
          <line x1="${padL}" y1="${padT + innerH}" x2="${w - padR}" y2="${padT + innerH}" stroke="#27272A" />
          ${uvBars}
          <polyline fill="none" stroke="#FF4F00" stroke-width="2.5" points="${pvPts}" />
          ${tr.daily_traffic.map((d, i) => `<circle cx="${(padL + i * stepX).toFixed(1)}" cy="${(padT + innerH - (d.pv / maxPv) * innerH).toFixed(1)}" r="3.2" fill="#FF4F00" />`).join("")}
          ${lbls}
        </svg>`;
    }

    const refBody = $("recentReferralsBody");
    if (refBody) {
      if (tr.recent_referrals && tr.recent_referrals.length) {
        refBody.innerHTML = tr.recent_referrals
          .map((r) => {
            const utmBits = [
              r.utm_source ? `source=${r.utm_source}` : "",
              r.utm_medium ? `medium=${r.utm_medium}` : "",
              r.utm_campaign ? `campaign=${r.utm_campaign}` : "",
            ].filter(Boolean).join(" · ");
            const detail = [r.referrer_host, utmBits].filter(Boolean).join(" | ") || "直接輸入 / 書籤";
            const langMap = { zh: "繁體", sc: "简体", en: "ENG" };
            return `
              <tr>
                <td style="font-size:12px; white-space:nowrap;">${escapeHtml((r.created_at || "").slice(5, 16).replace("T", " "))}</td>
                <td style="font-size:12px; white-space:nowrap;"><span class="prof-tag">${escapeHtml(r.country_label || r.country_code || "未知")}</span></td>
                <td style="font-size:12px; font-family:var(--font-mono);">${escapeHtml(langMap[r.landing_lang] || "繁體")}</td>
                <td><span class="prof-tag">${escapeHtml(fmtSource(r.source_channel))}</span></td>
                <td style="font-size:12.5px; color:var(--text-secondary);">${escapeHtml(detail)}</td>
                <td style="font-size:12px;"><code>${escapeHtml(r.path || "/")}</code></td>
                <td style="font-size:12px;">${r.device_type === "mobile" ? "手機" : "電腦"}</td>
              </tr>`;
          })
          .join("");
      } else {
        refBody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--text-muted); padding:16px;">暫無點擊紀錄</td></tr>`;
      }
    }

    renderTopClickedPosts();

    $("topLessonsBody").innerHTML = a.top_lessons
      .map(
        (l) => `
        <tr>
          <td><span class="tool-badge tool-${escapeHtml(l.ai_tool)}">${escapeHtml(l.ai_tool.toUpperCase())}</span></td>
          <td><strong>${escapeHtml(l.title_zh)}</strong></td>
          <td><strong style="color:#dc2626;">${l.hot_score.toLocaleString()}</strong></td>
          <td style="white-space:nowrap;">${escapeHtml(l.published_date)}</td>
          <td>${l.view_count}</td>
        </tr>`
      )
      .join("");

    $("schedulerSummary").innerHTML = `
      <div>• <strong>目前香港時間：</strong>${escapeHtml(a.schedule.hkt_now)}</div>
      <div>• <strong>下次自動檢查：</strong>${escapeHtml(a.schedule.next_update_hkt)}（自動更新 AI 教學、計算熱門度、發送 Pro 會員 08:00 提醒、並自動生成 Threads＋IG 推廣草稿）</div>
      <div>• <strong>目前 Threads 推廣貼文數：</strong>${k.threads_count} 篇</div>
    `;

    const triggerZhMap = {
      scheduler_0800_hkt: "每日 08:00 自動排程",
      scheduler_0800_catchup: "開機補發 08:00 排程",
      admin_manual: "管理員手動觸發",
      scheduled_social_publish: "預約自動雙發 Threads＋IG",
      cli: "命令列排程",
    };
    const localizeSyncNote = (raw, s) => {
      const txt = String(raw || "").trim();
      if (/[\u4e00-\u9fff]/.test(txt)) return txt;
      if (/auto-published/i.test(txt)) {
        return `08:00 HKT 自動發佈 ${s.lessons_added} 篇新教學（合併 ${s.lessons_merged} 篇）上網站，發送 ${s.reminders_queued} 則 Pro 提醒，並生成社群推廣草稿。`;
      }
      if (/collector|queued/i.test(txt)) {
        return `08:00 HKT 收集完成：新增 ${s.lessons_added} 篇待審批草稿（合併候選 ${s.lessons_merged} 篇），發送 ${s.reminders_queued} 則 Pro 提醒，並生成社群推廣草稿。`;
      }
      if (/Scheduled social publish/i.test(txt)) {
        return "已執行預約 Threads＋IG 自動雙發任務。";
      }
      return txt || "排程執行完成。";
    };

    $("syncLogsBody").innerHTML = (a.sync_logs || [])
      .map(
        (s) => `
        <tr>
          <td style="white-space:nowrap;"><strong>${escapeHtml(s.run_date_hkt)}</strong></td>
          <td style="white-space:nowrap;"><code>${escapeHtml(triggerZhMap[s.triggered_by] || s.triggered_by)}</code></td>
          <td>+${s.lessons_added}</td>
          <td>${s.lessons_merged}</td>
          <td>${s.reminders_queued}</td>
          <td style="font-size:12px; color:var(--text-secondary);">${escapeHtml(localizeSyncNote(s.notes, s))}</td>
        </tr>`
      )
      .join("");

    renderAutomationLogs();
  }

  let clickRankPeriod = "all";
  function renderTopClickedPosts() {
    const body = $("topClickedBody");
    if (!body || !state.analytics) return;
    const raw = (state.analytics.top_clicked_lessons || []).slice();
    const getVal = (x) =>
      clickRankPeriod === "today" ? (x.clicks_today || 0) : clickRankPeriod === "7d" ? (x.clicks_7d || 0) : (x.click_count || 0);

    raw.sort((a, b) => getVal(b) - getVal(a) || (b.click_count || 0) - (a.click_count || 0) || b.id - a.id);
    const top15 = raw.slice(0, 15);
    const periodTotal = raw.reduce((acc, x) => acc + getVal(x), 0);
    const maxClicks = Math.max(1, ...top15.map(getVal));

    const pill = $("totalPostClicksPill");
    if (pill) {
      const lbl = clickRankPeriod === "today" ? "今日" : clickRankPeriod === "7d" ? "近 7 日" : "累計";
      pill.textContent = `${lbl} ${periodTotal.toLocaleString()} 次點擊`;
    }

    if (!top15.length) {
      body.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:20px; color:var(--text-muted);">暫無文章點擊紀錄</td></tr>`;
      return;
    }

    body.innerHTML = top15
      .map((l, idx) => {
        const clicks = getVal(l);
        const pct = periodTotal > 0 ? ((clicks / periodTotal) * 100).toFixed(1) : "0.0";
        const barW = clicks > 0 ? Math.max(4, Math.round((clicks / maxClicks) * 100)) : 0;
        const rankBadge =
          idx < 3
            ? `<span class="hot-float-pill">#0${idx + 1}</span>`
            : `<span class="mono" style="color:var(--text-muted); font-weight:700;">#${String(idx + 1).padStart(2, "0")}</span>`;
        const trackTag = l.content_track === "life" ? "生活" : "返工";
        return `
          <tr>
            <td style="white-space:nowrap;">${rankBadge}</td>
            <td style="white-space:nowrap;">
              <span class="prof-tag" style="margin-right:4px;">${trackTag}</span>
              <span class="tool-badge tool-${escapeHtml(l.ai_tool)}">${escapeHtml(l.ai_tool.toUpperCase())}</span>
            </td>
            <td style="font-size:13px;">
              <strong>${escapeHtml(l.title_zh)}</strong>
              <div style="font-size:11px; color:var(--text-muted);">${escapeHtml(l.published_date || "")} · Post #${l.id}</div>
            </td>
            <td style="min-width:150px;">
              <div style="display:flex; justify-content:space-between; font-size:12px; font-family:var(--font-mono); margin-bottom:4px;">
                <strong style="color:${idx === 0 && clicks > 0 ? "var(--accent)" : "var(--text)"};">${clicks.toLocaleString()}</strong>
                <span style="color:var(--text-muted);">${pct}%</span>
              </div>
              <div style="height:6px; background:var(--bg); border:1px solid var(--border); overflow:hidden;">
                <div style="height:100%; width:${barW}%; background:${idx === 0 ? "var(--accent)" : "#38BDF8"};"></div>
              </div>
            </td>
            <td class="mono" style="font-size:12.5px;">${l.unique_clickers || 0}</td>
            <td class="mono" style="font-size:12.5px;">${l.bookmarks || 0}</td>
            <td class="mono" style="font-size:12.5px; color:${(l.paywall_hits || 0) > 0 ? "var(--accent)" : "var(--text-muted)"};">${l.paywall_hits || 0}</td>
          </tr>`;
      })
      .join("");
  }

  let autoLogFilterStatus = "all";
  function renderAutomationLogs() {
    const body = $("automationLogsBody");
    if (!body) return;
    const allLogs = (state.analytics && state.analytics.automation_logs) || [];

    const cnts = { all: allLogs.length, failed: 0, rejected: 0, skipped: 0, success: 0 };
    allLogs.forEach((l) => {
      if (l.status === "failed" || l.status === "warning") cnts.failed += 1;
      else if (l.status === "rejected") cnts.rejected += 1;
      else if (l.status === "skipped") cnts.skipped += 1;
      else if (l.status === "success") cnts.success += 1;
    });
    if ($("alCntAll")) $("alCntAll").textContent = cnts.all;
    if ($("alCntFailed")) $("alCntFailed").textContent = cnts.failed;
    if ($("alCntRejected")) $("alCntRejected").textContent = cnts.rejected;
    if ($("alCntSkipped")) $("alCntSkipped").textContent = cnts.skipped;
    if ($("alCntSuccess")) $("alCntSuccess").textContent = cnts.success;

    const catFilter = $("autoLogCatFilter") ? $("autoLogCatFilter").value : "all";
    const q = ($("autoLogSearch") ? $("autoLogSearch").value : "").trim().toLowerCase();

    const CAT_LABELS = {
      threads_zh: "Threads 中文主帖",
      threads_reply_zh: "Threads 中文第 1 樓",
      threads_en: "Threads 英文 (20:00)",
      threads_reply_en: "Threads 英文第 1 樓",
      instagram: "Instagram",
      collector: "內容收集與審查",
      harvester: "生活提問收集",
      publish: "網站自動上架",
      email: "08:00 早報電郵",
      scheduler: "背景排程核心",
    };
    const STATUS_META = {
      success: { label: "成功 OK", cls: "subscribed" },
      rejected: { label: "被拒攔截", cls: "guest" },
      skipped: { label: "重複跳過", cls: "free" },
      warning: { label: "警告", cls: "guest" },
      failed: { label: "失敗 ERROR", cls: "guest" },
    };

    const filtered = allLogs.filter((l) => {
      if (autoLogFilterStatus === "failed") {
        if (l.status !== "failed" && l.status !== "warning") return false;
      } else if (autoLogFilterStatus !== "all" && l.status !== autoLogFilterStatus) {
        return false;
      }
      if (catFilter !== "all" && l.category !== catFilter) return false;
      if (q) {
        const blob = `${l.category} ${l.target_label} ${l.summary} ${l.detail}`.toLowerCase();
        if (!blob.includes(q)) return false;
      }
      return true;
    });

    if (!filtered.length) {
      body.innerHTML = `<tr><td colspan="5" style="text-align:center; padding:22px; color:var(--text-muted);">目前條件下暫無自動化日誌紀錄（下次排程、收集或發佈 Threads / IG 時會即時寫入並顯示於此）。</td></tr>`;
      return;
    }

    body.innerHTML = filtered
      .map((l) => {
        const st = STATUS_META[l.status] || { label: l.status, cls: "free" };
        const isErr = l.status === "failed" || l.status === "rejected" || l.status === "warning";
        const detailBlock = l.detail
          ? `<details style="margin-top:4px;">
               <summary style="cursor:pointer; font-size:11.5px; color:${isErr ? "var(--accent)" : "var(--text-muted)"}; font-family:var(--font-mono);">查看詳細內容 / API 錯誤原文</summary>
               <pre style="margin:6px 0 0; padding:8px 10px; background:var(--bg); border:1px solid var(--border); font-size:11.5px; white-space:pre-wrap; word-break:break-all; max-height:180px; overflow:auto; color:var(--text-secondary);">${escapeHtml(l.detail)}</pre>
             </details>`
          : "";
        return `
          <tr>
            <td style="font-size:12px; white-space:nowrap; font-family:var(--font-mono);">${escapeHtml((l.created_at || "").slice(5, 19).replace("T", " "))}</td>
            <td style="white-space:nowrap;"><span class="prof-tag">${escapeHtml(CAT_LABELS[l.category] || l.category)}</span></td>
            <td style="white-space:nowrap;"><span class="quota-pill ${st.cls}" style="${l.status === "failed" ? "border-color:#EF4444; color:#F87171;" : l.status === "rejected" ? "border-color:var(--accent); color:var(--accent);" : ""}">${escapeHtml(st.label)}</span></td>
            <td style="font-size:12.5px; max-width:200px; word-break:break-word;"><strong>${escapeHtml(l.target_label || "—")}</strong></td>
            <td style="font-size:12.5px; color:var(--text-secondary);">
              <div style="color:${l.status === "failed" ? "#F87171" : "var(--text)"}; font-weight:${isErr ? "600" : "400"};">${escapeHtml(l.summary)}</div>
              ${detailBlock}
            </td>
          </tr>`;
      })
      .join("");
  }

  function renderMembersTable() {
    const adminCnt = state.members.filter((x) => x.role === "admin").length;
    const memberCnt = state.members.length - adminCnt;
    $("memberCountLabel").textContent = `共 ${memberCnt} 位會員 · ${adminCnt} 位管理員`;
    $("membersTableBody").innerHTML = state.members
      .map((m) => {
        const isPro = m.tier === "subscribed";
        const isAdmin = m.role === "admin";
        const isPrimaryAdmin = m.email === "admin";
        const expText = m.subscription_expires_at === "2099-12-31" ? "永久 (免付費)" : (m.subscription_expires_at || (isAdmin ? "永久 (Admin)" : "—"));
        return `
          <tr>
            <td>#${m.id}</td>
            <td>
              <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                <strong>${escapeHtml(m.display_name)}</strong>
                ${isAdmin ? '<span class="hot-float-pill">ADMIN</span>' : ""}
              </div>
              <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(m.email)}</div>
            </td>
            <td><strong>${escapeHtml(m.date_of_birth)}</strong> <span style="color:var(--text-muted);">(${m.age}歲)</span></td>
            <td>${escapeHtml(PROF_LABELS[state.lang][m.profession] || m.profession)}</td>
            <td><span class="quota-pill ${isPro ? "subscribed" : "free"}">${isAdmin ? "Admin · Pro 免付費" : isPro ? "Pro 訂閱會員" : "免費會員"}</span></td>
            <td style="font-size:12px; white-space:nowrap;">${escapeHtml(expText)}</td>
            <td><strong>${m.reads_today}</strong> / ${m.total_reads}</td>
            <td>${m.daily_reminder ? "ON" : "OFF"}</td>
            <td style="white-space:nowrap;">
              ${
                !isPrimaryAdmin && !isAdmin
                  ? `<button type="button" class="btn ${isPro ? "btn-secondary" : "btn-pro"} btn-sm quick-tier-btn" data-id="${m.id}" data-next="${isPro ? "free" : "subscribed"}">${isPro ? "降為免費" : "免費升 Pro"}</button>`
                  : ""
              }
              <button type="button" class="btn btn-secondary btn-sm edit-member-btn" data-id="${m.id}">編輯</button>
              ${
                !isPrimaryAdmin
                  ? `<button type="button" class="btn btn-danger btn-sm del-member-btn" data-id="${m.id}">刪除</button>`
                  : ""
              }
            </td>
          </tr>`;
      })
      .join("");

    document.querySelectorAll(".quick-tier-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const nextTier = b.dataset.next;
        const msg =
          nextTier === "subscribed"
            ? "確定免收費將此會員升級為 Pro 訂閱會員（預設永久免付費 2099-12-31，不經 Stripe 扣款）？"
            : "確定將此會員降級為免費會員（Free）？";
        if (!confirm(msg)) return;
        const r = await api(`/api/admin/members/${b.dataset.id}/tier`, {
          method: "POST",
          body: JSON.stringify({ tier: nextTier }),
        });
        if (r.ok) {
          showToast(nextTier === "subscribed" ? "已免收費升級為 Pro 訂閱會員！" : "已降級為免費會員！");
          await refreshAll();
        } else {
          showToast(r.data.error || "更新級別失敗");
        }
      });
    });

    document.querySelectorAll(".edit-member-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const m = state.members.find((x) => x.id === Number(b.dataset.id));
        if (!m) return;
        $("editMemberId").value = m.id;
        $("emName").value = m.display_name;
        $("emEmail").value = m.email;
        $("emDob").value = m.date_of_birth;
        if ($("emRole")) $("emRole").value = m.role || "member";
        $("emTier").value = m.tier;
        $("emProf").value = m.profession;
        $("emExpires").value = m.subscription_expires_at || "";
        $("emPassword").value = "";
        $("emReminder").checked = !!m.daily_reminder;
        $("memberEditModal").classList.add("open");
      });
    });

    document.querySelectorAll(".del-member-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        if (!confirm("確定刪除此帳號？此操作不可復原。")) return;
        const r = await api(`/api/admin/members/${b.dataset.id}`, { method: "DELETE" });
        if (r.ok) {
          showToast("已刪除帳號");
          await refreshAll();
        } else {
          showToast(r.data.error || "刪除失敗");
        }
      });
    });
  }

  function renderLessonsTable() {
    $("lessonsTableBody").innerHTML = state.lessons
      .map(
        (l) => {
          const zhCover = l.topic_key ? `/static/covers/zh/${l.topic_key}.svg` : l.cover_image;
          const trackLabel = l.content_track === "life" ? "生活" : "返工";
          return `
        <tr>
          <td><img src="${escapeHtml(zhCover)}" alt="" style="width:76px; height:43px; object-fit:cover; border-radius:2px; border:1px solid var(--border); display:block;" /></td>
          <td><span class="tool-badge tool-${escapeHtml(l.ai_tool)}">${escapeHtml(l.ai_tool.toUpperCase())}</span></td>
          <td>
            <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:2px;">
              <span class="prof-tag" style="font-size:10.5px;">${trackLabel}</span>
              <strong>${escapeHtml(l.title_zh)}</strong>
            </div>
            <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml((l.summary_zh || "").slice(0, 68))}${(l.summary_zh || "").length > 68 ? "…" : ""}</div>
          </td>
          <td style="font-size:12px; white-space:nowrap;">
            <strong>${l.hot_score.toLocaleString()}</strong>
            <div style="color:var(--text-muted);">讚 ${l.source_likes} · 留 ${l.source_comments} · 轉 ${l.source_shares}</div>
          </td>
          <td style="white-space:nowrap;">${l.is_hot ? '<span class="hot-float-pill">熱門</span>' : "一般"}</td>
          <td style="font-size:12px; white-space:nowrap;">${escapeHtml(l.published_date)}</td>
          <td style="white-space:nowrap;">
            <button type="button" class="btn btn-secondary btn-sm edit-lesson-btn" data-id="${l.id}">編輯</button>
            <button type="button" class="btn btn-danger btn-sm del-lesson-btn" data-id="${l.id}">刪除</button>
          </td>
        </tr>`;
        }
      )
      .join("");

    document.querySelectorAll(".edit-lesson-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const lesson = state.lessons.find((x) => x.id === Number(b.dataset.id));
        if (lesson) openLessonEditor(lesson);
      });
    });
    document.querySelectorAll(".del-lesson-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        if (!confirm("確定刪除此教學？")) return;
        const r = await api(`/api/admin/lessons/${b.dataset.id}`, { method: "DELETE" });
        if (r.ok) {
          showToast("已刪除教學");
          await refreshAll();
        }
      });
    });
  }

  function renderPaymentsTable() {
    if (!state.payments.length) {
      $("paymentsTableBody").innerHTML = `<tr><td colspan="8" style="text-align:center; padding:28px; color:var(--text-muted);">暫無 FPS / PayMe 手動付款紀錄</td></tr>`;
      return;
    }
    $("paymentsTableBody").innerHTML = state.payments
      .map(
        (p) => `
        <tr>
          <td>#${p.id}</td>
          <td><strong>${escapeHtml(p.display_name)}</strong><div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(p.email)}</div></td>
          <td><strong>${escapeHtml(p.method.toUpperCase())}</strong></td>
          <td><strong>${p.amount_hkd ? `HK$${p.amount_hkd}` : "US$4.99"}</strong></td>
          <td><code>${escapeHtml(p.reference_note)}</code></td>
          <td><span class="quota-pill ${p.status === "approved" ? "subscribed" : p.status === "pending" ? "free" : "guest"}">${escapeHtml(p.status)}</span></td>
          <td style="font-size:12px;">${escapeHtml((p.created_at || "").slice(0, 16))}</td>
          <td style="white-space:nowrap;">
            ${
              p.status === "pending"
                ? `<button type="button" class="btn btn-primary btn-sm pay-rev-btn" data-id="${p.id}" data-act="approve">批核開通 30日</button>
                   <button type="button" class="btn btn-danger btn-sm pay-rev-btn" data-id="${p.id}" data-act="reject">拒絕</button>`
                : `<span style="font-size:12px; color:var(--text-muted);">已處理</span>`
            }
          </td>
        </tr>`
      )
      .join("");

    document.querySelectorAll(".pay-rev-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const r = await api(`/api/admin/payments/${btn.dataset.id}/review`, {
          method: "POST",
          body: JSON.stringify({ action: btn.dataset.act }),
        });
        if (r.ok) {
          showToast(btn.dataset.act === "approve" ? "已批核並開通 30 日 Pro 會員！" : "已拒絕該付款請求");
          await refreshAll();
        }
      });
    });
  }

  async function downloadSlideAsPng(slideObj, filename, width = 1080, height = 1350) {
    if (slideObj.png) {
      const a = document.createElement("a");
      a.href = slideObj.png;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      return;
    }
    const resp = await fetch(slideObj.svg);
    const svgText = await resp.text();
    const blob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    await new Promise((resolve) => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement("canvas");
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, width, height);
        URL.revokeObjectURL(url);
        canvas.toBlob((pngBlob) => {
          const dlUrl = URL.createObjectURL(pngBlob);
          const a = document.createElement("a");
          a.href = dlUrl;
          a.download = filename;
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(() => URL.revokeObjectURL(dlUrl), 1000);
          resolve();
        }, "image/png");
      };
      img.onerror = () => { URL.revokeObjectURL(url); resolve(); };
      img.src = url;
    });
  }

  function renderThreadsStudio() {
    if (!state.threads.length) {
      $("threadsGrid").innerHTML = `<div class="panel-card">尚未有 Threads / IG 推廣包，請點擊右上角「+ 立即生成新 Threads＋IG 推廣包」。</div>`;
      return;
    }
    $("threadsGrid").innerHTML = state.threads
      .map((tp) => {
        let slides = [];
        try { slides = JSON.parse(tp.ig_slides_json || "[]"); } catch { slides = []; }
        let xhsSlides = [];
        try { xhsSlides = JSON.parse(tp.xhs_slides_json || "[]"); } catch { xhsSlides = []; }
        const xhsSlidesHtml = xhsSlides.length
          ? `<div style="display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:10px;">
               ${xhsSlides
                 .map(
                   (s) =>
                     `<a href="${escapeHtml(s.png || s.svg)}" target="_blank" rel="noopener" title="點擊放大第 ${s.slide} 頁（3:4 小紅書豎圖）">
                        <img src="${escapeHtml(s.png || s.svg)}" onerror="if(this.dataset.fb&&this.src!==this.dataset.fb){this.src=this.dataset.fb;}" data-fb="${escapeHtml(s.svg || "")}" alt="XHS Slide ${s.slide}" style="width:100%; aspect-ratio:3/4; object-fit:cover; border:1px solid var(--border); display:block;" />
                      </a>`
                 )
                 .join("")}
             </div>`
          : "";
        const slidesHtml = slides.length
          ? `<div style="display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:8px;">
               ${slides
                 .map(
                   (s) =>
                     `<a href="${escapeHtml(s.png || s.svg)}" target="_blank" rel="noopener" title="點擊放大第 ${s.slide} 頁">
                        <img src="${escapeHtml(s.png || s.svg)}" onerror="if(this.dataset.fb&&this.src!==this.dataset.fb){this.src=this.dataset.fb;}" data-fb="${escapeHtml(s.svg || "")}" alt="IG Slide ${s.slide}" style="width:100%; aspect-ratio:4/5; object-fit:cover; border-radius:10px; border:1px solid var(--border); display:block;" />
                      </a>`
                 )
                 .join("")}
             </div>`
          : tp.cover_image
            ? `<img src="${escapeHtml(tp.cover_image)}" alt="Cover" style="width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:10px; border:1px solid var(--border);" />`
            : "";

        const rawCid = (tp.threads_container_id || "").trim();
        const hasReplyPublished = rawCid.includes(":");
        const canBackfillReply = tp.status === "published" && rawCid && !rawCid.startsWith("demo_") && !hasReplyPublished;
        const enStatus = tp.threads_en_status || "draft";
        const rawEnCid = (tp.threads_en_container_id || "").trim();
        const hasEnReplyPublished = rawEnCid.includes(":");
        const canBackfillEnReply = enStatus === "published" && rawEnCid && !rawEnCid.startsWith("demo_") && !hasEnReplyPublished;
        return `
        <div class="panel-card threads-card" data-tid="${tp.id}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
              <strong>${escapeHtml(tp.scheduled_date_hkt)}</strong>
              <span class="quota-pill ${tp.status === "published" ? "subscribed" : "free"}">
                Threads 中文 (08:00)：${tp.status === "published" ? "已發佈" : "草稿"}
              </span>
              ${
                tp.status === "published"
                  ? `<span class="quota-pill ${hasReplyPublished ? "subscribed" : "guest"}">中文第 1 樓：${hasReplyPublished ? "已留言" : "未留言"}</span>`
                  : ""
              }
              <span class="quota-pill ${enStatus === "published" ? "subscribed" : "free"}">
                Threads 英文 (20:00)：${enStatus === "published" ? "已發佈" : "待發"}
              </span>
              ${
                enStatus === "published"
                  ? `<span class="quota-pill ${hasEnReplyPublished ? "subscribed" : "guest"}">英文第 1 樓：${hasEnReplyPublished ? "已留言" : "未留言"}</span>`
                  : ""
              }
              <span class="quota-pill ${tp.ig_status === "published" ? "subscribed" : "free"}">
                IG Reels：${tp.ig_status === "published" ? "已發佈" : "草稿"}
              </span>
              ${tp.threads_topic_tag ? `<span class="prof-tag">#${escapeHtml(tp.threads_topic_tag)}</span>` : ""}
            </div>
            <div style="display:flex; gap:8px; align-items:center;">
              <button type="button" class="btn btn-secondary btn-sm save-thread-btn" data-id="${tp.id}">儲存全部修改</button>
              <button type="button" class="btn btn-ghost btn-sm del-thread-btn" data-id="${tp.id}">刪除</button>
            </div>
          </div>

          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(340px, 1fr)); gap:18px; margin-top:6px;">
            <!-- LEFT: THREADS 2-PART ANTI-THROTTLING THREAD -->
            <div style="background:var(--bg); border:1px solid var(--border); border-radius:14px; padding:14px; display:flex; flex-direction:column; gap:10px;">
              <strong style="font-size:14.5px;">Threads 雙軌防降權串文（一三五日純文字引留言 · 二四六配 13s 豎屏短片吸收藏）</strong>
              <div class="form-group" style="margin:0;">
                <label class="form-label">① 主帖正文（0 外部連結 · 痛點鉤子＋3 點乾貨＋互動提問）</label>
                <textarea class="textarea thread-caption-zh" rows="7">${escapeHtml(tp.caption_zh)}</textarea>
              </div>
              <div class="form-group" style="margin:0;">
                <label class="form-label">② 自動第 1 樓留言（承接文章直達連結＋UTM · 平日純免費衝流量／週日透明試用）</label>
                <textarea class="textarea thread-reply-zh" rows="4">${escapeHtml(tp.threads_reply_zh || "")}</textarea>
              </div>
              <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:auto;">
                <button type="button" class="btn btn-secondary btn-sm copy-thread-btn" data-id="${tp.id}">複製主帖</button>
                <button type="button" class="btn btn-secondary btn-sm copy-reply-btn" data-id="${tp.id}">複製第 1 樓</button>
                <button type="button" class="btn btn-pro btn-sm pub-thread-btn" data-id="${tp.id}">經 Threads API 發佈兩段</button>
                ${
                  canBackfillReply
                    ? `<button type="button" class="btn btn-primary btn-sm pub-thread-reply-btn" data-id="${tp.id}">補發第 1 樓留言</button>`
                    : ""
                }
              </div>
              ${tp.threads_permalink ? `<div style="font-size:12px; color:var(--text-muted);">中文 Threads 連結：<a href="${escapeHtml(tp.threads_permalink)}" target="_blank" rel="noopener">${escapeHtml(tp.threads_permalink)}</a></div>` : ""}

              <div style="border-top:1px dashed var(--border); margin-top:8px; padding-top:10px; display:flex; flex-direction:column; gap:8px;">
                <strong style="font-size:13.5px; color:var(--accent);">第 2 帖｜20:00 HKT 國際英文版 Threads（亞太晚間＋美東 08:00＋英國 12:00）</strong>
                <div class="form-group" style="margin:0;">
                  <label class="form-label">① 英文主帖（純文字 0 連結 · 500 字內）</label>
                  <textarea class="textarea thread-caption-en" rows="5">${escapeHtml(tp.caption_en || "")}</textarea>
                </div>
                <div class="form-group" style="margin:0;">
                  <label class="form-label">② 英文自動第 1 樓留言（帶 ?lang=en 直達英文版）</label>
                  <textarea class="textarea thread-reply-en" rows="3">${escapeHtml(tp.threads_reply_en || "")}</textarea>
                </div>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                  <button type="button" class="btn btn-secondary btn-sm pub-thread-en-btn" data-id="${tp.id}">發佈英文版（20:00 檔）</button>
                  ${
                    canBackfillEnReply
                      ? `<button type="button" class="btn btn-primary btn-sm pub-thread-en-reply-btn" data-id="${tp.id}">補發英文第 1 樓</button>`
                      : ""
                  }
                </div>
                ${tp.threads_en_permalink ? `<div style="font-size:12px; color:var(--text-muted);">英文 Threads 連結：<a href="${escapeHtml(tp.threads_en_permalink)}" target="_blank" rel="noopener">${escapeHtml(tp.threads_en_permalink)}</a></div>` : ""}
              </div>
            </div>

            <!-- RIGHT: INSTAGRAM 9:16 REELS VIDEO + 4:5 CAROUSEL FALLBACK + SOCIAL SEO -->
            <div style="background:var(--bg); border:1px solid var(--border); border-radius:14px; padding:14px; display:flex; flex-direction:column; gap:10px;">
              <strong style="font-size:14.5px;">Instagram 9:16 豎屏 Reels 短片（1080×1920 含音效）＋ Social SEO</strong>
              ${
                tp.lesson_id && tp.has_reel
                  ? `<div style="display:flex; gap:12px; align-items:center; background:#070b14; border-radius:12px; padding:10px;">
                       <video src="/static/social/reels/lesson-${tp.lesson_id}-reel.mp4" controls muted loop playsinline preload="metadata" style="width:92px; height:164px; border-radius:8px; background:#000; flex-shrink:0;"></video>
                       <div style="color:#e2e8f0; font-size:12.5px; line-height:1.55;">
                         <div style="font-weight:800; color:#6ee7b7; margin-bottom:4px;">每日 08:00 優先發佈 9:16 Reels 短片（已就緒）</div>
                         <div>符合 IG Reels 安全區（1080×1920・12–13秒・含音效），並同步分享至主頁 Feed＋附完整 SEO 文案。</div>
                         <a href="/static/social/reels/lesson-${tp.lesson_id}-reel.mp4" download="learnaiasia-reel-${tp.lesson_id}.mp4" class="btn btn-secondary btn-sm" style="margin-top:8px;">下載 9:16 Reel MP4</a>
                       </div>
                     </div>`
                  : tp.lesson_id
                    ? `<div style="background:var(--surface); border:1px dashed var(--border-strong); padding:10px 12px; font-size:12.5px; color:var(--text-secondary); line-height:1.55;">
                         <strong style="color:var(--accent);">IG 自動發佈模式：3 頁 4:5 輪播圖（Render 部署 ffmpeg 後自動生成 9:16 Reels）</strong>
                         <div>此篇文章為新生成文章，如伺服器尚未生成 MP4 短片，IG API 會自動改用下方 3 張 1080×1350 JPEG 輪播圖發佈，絕不中斷！</div>
                       </div>`
                    : ""
              }
              ${slidesHtml}
              <div class="form-group" style="margin:0;">
                <label class="form-label">IG Social SEO 文案（首 125 字關鍵字＋收藏引導＋5 精準標籤）</label>
                <textarea class="textarea ig-caption-zh" rows="6">${escapeHtml(tp.ig_caption_zh || "")}</textarea>
              </div>
              <div class="form-group" style="margin:0;">
                <label class="form-label">IG SEO Alt Text（供 IG 搜尋引擎與 Google 收錄）</label>
                <input type="text" class="input ig-alt-zh" value="${escapeHtml(tp.ig_alt_text_zh || "")}" />
              </div>
              <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:auto;">
                <button type="button" class="btn btn-secondary btn-sm copy-ig-btn" data-id="${tp.id}">複製 IG 文案</button>
                <button type="button" class="btn btn-secondary btn-sm copy-alt-btn" data-id="${tp.id}">複製 Alt Text</button>
                ${slides.length ? `<button type="button" class="btn btn-secondary btn-sm dl-ig-png-btn" data-id="${tp.id}">下載 3 張 PNG</button>` : ""}
                <button type="button" class="btn btn-primary btn-sm pub-ig-btn" data-id="${tp.id}">經 IG API 發佈 9:16 Reels</button>
              </div>
              ${
                tp.ig_status === "published"
                  ? `<div style="font-size:12px; color:var(--text-muted); margin-top:4px;">
                       IG 已發佈${tp.ig_published_at ? `（${escapeHtml(tp.ig_published_at.slice(0, 16))}）` : ""}${tp.ig_media_id ? ` · Media ID: <span class="mono">${escapeHtml(tp.ig_media_id)}</span>` : ""}${tp.ig_permalink ? ` · <a href="${escapeHtml(tp.ig_permalink)}" target="_blank" rel="noopener">查看 IG 貼文 ↗</a>` : ""}
                     </div>`
                  : ""
              }
            </div>
          </div>

          <!-- BOTTOM FULL-WIDTH: XIAOHONGSHU (RED) 3:4 SAFE SCHEDULING PACK -->
          <div style="margin-top:14px; background:var(--bg); border:1px solid rgba(255,79,0,0.45); padding:14px; display:flex; flex-direction:column; gap:12px;">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
              <div>
                <strong style="font-size:14.5px; color:var(--accent);">小紅書專版素材包（3:4 豎圖 1080×1440 · 簡體避限流 0 網址版）</strong>
                <div style="font-size:12px; color:var(--text-secondary); margin-top:2px;">
                  安全零封號建議：每週花 5 分鐘打開小紅書官方創作者中心「定時發佈」（支援提前 14 日排程），直接貼圖＋複製下方標題正文即可自動 08:00 發佈。
                </div>
              </div>
              <a href="https://creator.xiaohongshu.com/publish/publish" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">打開小紅書創作者中心（定時發佈）↗</a>
            </div>
            <div style="display:grid; grid-template-columns:minmax(260px, 1.05fr) minmax(300px, 1.35fr); gap:16px; align-items:start;">
              <div style="display:flex; flex-direction:column; gap:8px;">
                ${xhsSlidesHtml}
                ${xhsSlides.length ? `<button type="button" class="btn btn-secondary btn-sm dl-xhs-png-btn" data-id="${tp.id}" style="width:100%;">一鍵下載 3 張 3:4 小紅書 PNG（1080×1440）</button>` : ""}
              </div>
              <div style="display:flex; flex-direction:column; gap:10px;">
                <div class="form-group" style="margin:0;">
                  <label class="form-label">小紅書爆款標題（限 20 字內 · 目前 ${(tp.xhs_title || "").length} 字）</label>
                  <input type="text" class="input xhs-title-input" maxlength="20" value="${escapeHtml(tp.xhs_title || "")}" />
                </div>
                <div class="form-group" style="margin:0;">
                  <label class="form-label">小紅書避限流簡體正文 ＋ 精選話題標籤（已自動清走外部網址，改為評論區扣「指令」安全引流）</label>
                  <textarea class="textarea xhs-caption-input" rows="7">${escapeHtml(tp.xhs_caption || "")}</textarea>
                </div>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                  <button type="button" class="btn btn-secondary btn-sm copy-xhs-title-btn" data-id="${tp.id}">複製小紅書標題</button>
                  <button type="button" class="btn btn-primary btn-sm copy-xhs-caption-btn" data-id="${tp.id}">一鍵複製小紅書正文＋標籤</button>
                </div>
              </div>
            </div>
          </div>
        </div>`;
      })
      .join("");

    document.querySelectorAll(".copy-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".thread-caption-zh").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製 Threads 主帖（0 連結防降權版）！");
      });
    });

    document.querySelectorAll(".copy-reply-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".thread-reply-zh").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製 Threads 第 1 樓導流留言！");
      });
    });

    document.querySelectorAll(".copy-ig-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".ig-caption-zh").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製 Instagram Social SEO 文案！");
      });
    });

    document.querySelectorAll(".copy-alt-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".ig-alt-zh").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製 Instagram Alt Text！");
      });
    });

    document.querySelectorAll(".dl-ig-png-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const tp = state.threads.find((x) => x.id === Number(b.dataset.id));
        if (!tp) return;
        let slides = [];
        try { slides = JSON.parse(tp.ig_slides_json || "[]"); } catch { slides = []; }
        showToast("正在匯出 3 張 1080×1350 PNG 輪播圖...");
        for (const s of slides) {
          await downloadSlideAsPng(s, `learnaiasia-${tp.scheduled_date_hkt}-slide${s.slide}.png`, 1080, 1350);
        }
      });
    });

    document.querySelectorAll(".copy-xhs-title-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".xhs-title-input").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製小紅書 20 字爆款標題 [OK]");
      });
    });

    document.querySelectorAll(".copy-xhs-caption-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const txt = b.closest(".threads-card").querySelector(".xhs-caption-input").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("已複製小紅書避限流正文＋話題標籤 [OK]");
      });
    });

    document.querySelectorAll(".dl-xhs-png-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const tp = state.threads.find((x) => x.id === Number(b.dataset.id));
        if (!tp) return;
        let xhsSlides = [];
        try { xhsSlides = JSON.parse(tp.xhs_slides_json || "[]"); } catch { xhsSlides = []; }
        showToast("正在匯出 3 張 1080×1440 小紅書 3:4 豎圖 PNG...");
        for (const s of xhsSlides) {
          await downloadSlideAsPng(s, `learnaiasia-xhs-${tp.scheduled_date_hkt}-slide${s.slide}.png`, 1080, 1440);
        }
      });
    });

    document.querySelectorAll(".save-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const card = b.closest(".threads-card");
        const tp = state.threads.find((x) => x.id === Number(b.dataset.id));
        const r = await api(`/api/admin/threads/${b.dataset.id}`, {
          method: "PUT",
          body: JSON.stringify({
            caption_zh: card.querySelector(".thread-caption-zh").value,
            caption_en: card.querySelector(".thread-caption-en") ? card.querySelector(".thread-caption-en").value : (tp ? tp.caption_en : ""),
            threads_reply_zh: card.querySelector(".thread-reply-zh").value,
            threads_reply_en: card.querySelector(".thread-reply-en") ? card.querySelector(".thread-reply-en").value : (tp ? tp.threads_reply_en || "" : ""),
            threads_topic_tag: tp ? tp.threads_topic_tag || "" : "",
            ig_caption_zh: card.querySelector(".ig-caption-zh").value,
            ig_caption_en: tp ? tp.ig_caption_en || "" : "",
            ig_alt_text_zh: card.querySelector(".ig-alt-zh").value,
            ig_alt_text_en: tp ? tp.ig_alt_text_en || "" : "",
            xhs_title: card.querySelector(".xhs-title-input") ? card.querySelector(".xhs-title-input").value : (tp ? tp.xhs_title || "" : ""),
            xhs_caption: card.querySelector(".xhs-caption-input") ? card.querySelector(".xhs-caption-input").value : (tp ? tp.xhs_caption || "" : ""),
            xhs_tags: tp ? tp.xhs_tags || "" : "",
            cover_image: tp ? tp.cover_image : "",
          }),
        });
        if (r.ok) showToast("已儲存 Threads、IG 與小紅書文案修改！");
      });
    });

    document.querySelectorAll(".pub-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        b.disabled = true;
        showToast("正在發佈 Threads 主帖並自動補上第 1 樓留言（約 6–10 秒）...");
        const r = await api(`/api/admin/threads/${b.dataset.id}/publish`, { method: "POST", body: "{}" });
        b.disabled = false;
        if (r.ok) {
          showToast(r.data.message || "已成功發佈兩段串文至 Threads！");
          if (r.data.reply_published === false && r.data.reply_error) {
            window.alert("主帖已發佈，但自動第 1 樓留言失敗：\n" + r.data.reply_error);
          }
          await refreshAll();
        } else {
          const errDetail = r.data.error || "Threads 發佈失敗";
          showToast("Threads 發佈失敗");
          window.alert(errDetail);
        }
      });
    });

    document.querySelectorAll(".pub-thread-reply-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        b.disabled = true;
        showToast("正在補發 Threads 第 1 樓導流留言...");
        const r = await api(`/api/admin/threads/${b.dataset.id}/reply`, { method: "POST", body: "{}" });
        b.disabled = false;
        if (r.ok) {
          showToast(r.data.message || "已成功補發第 1 樓留言！");
          await refreshAll();
        } else {
          const errDetail = r.data.error || "補發第 1 樓留言失敗";
          showToast("補發第 1 樓留言失敗");
          window.alert(errDetail);
        }
      });
    });

    document.querySelectorAll(".pub-thread-en-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        b.disabled = true;
        showToast("正在發佈英文版 Threads 主帖＋自動第 1 樓留言（帶 ?lang=en）...");
        const r = await api(`/api/admin/threads/${b.dataset.id}/publish-en`, { method: "POST", body: "{}" });
        b.disabled = false;
        if (r.ok) {
          showToast(r.data.message || "已成功發佈英文版 Threads 兩段串文！");
          if (r.data.reply_published === false && r.data.reply_error) {
            window.alert("英文版主帖已發佈，但自動第 1 樓留言失敗：\n" + r.data.reply_error);
          }
          await refreshAll();
        } else {
          const errDetail = r.data.error || "英文版 Threads 發佈失敗";
          showToast("英文版 Threads 發佈失敗");
          window.alert(errDetail);
        }
      });
    });

    document.querySelectorAll(".pub-thread-en-reply-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        b.disabled = true;
        showToast("正在補發英文版 Threads 第 1 樓留言...");
        const r = await api(`/api/admin/threads/${b.dataset.id}/reply-en`, { method: "POST", body: "{}" });
        b.disabled = false;
        if (r.ok) {
          showToast(r.data.message || "已成功補發英文第 1 樓留言！");
          await refreshAll();
        } else {
          const errDetail = r.data.error || "補發英文第 1 樓留言失敗";
          showToast("補發英文第 1 樓留言失敗");
          window.alert(errDetail);
        }
      });
    });

    document.querySelectorAll(".pub-ig-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const r = await api(`/api/admin/threads/${b.dataset.id}/publish-ig`, { method: "POST", body: "{}" });
        if (r.ok) {
          showToast(r.data.message || "已成功發佈 3 頁輪播至 Instagram！");
          await refreshAll();
        } else {
          const errDetail = r.data.error || "Instagram 發佈失敗";
          console.error("[IG Publish Error]", errDetail);
          showToast("Instagram 發佈失敗（已顯示完整 Meta 錯誤詳情）");
          window.alert(errDetail);
        }
      });
    });

    document.querySelectorAll(".del-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const r = await api(`/api/admin/threads/${b.dataset.id}`, { method: "DELETE" });
        if (r.ok) {
          showToast("已刪除推廣包");
          await refreshAll();
        }
      });
    });
  }

  function renderDraftsQueue() {
    const pendingCount = state.drafts.filter((d) => d.status === "pending").length;
    const qBtn = $("queueTabBtn");
    if (qBtn) qBtn.textContent = pendingCount > 0 ? `待審批 (${pendingCount}) 與來源管理` : "待審批與來源管理";

    if (!state.drafts.length) {
      $("draftsGrid").innerHTML = `<div class="panel-card" style="grid-column:1/-1; color:var(--text-secondary);">目前沒有待審批草稿。點擊右上角「立即收集 2–3 篇爆款草稿」或於下方貼入原文即可生成！</div>`;
      return;
    }

    const originZhMap = {
      "Global / JP / HK-TW Curated": "全區精選整理（海外／日本／港台）",
      "Curated": "全區精選整理",
    };

    $("draftsGrid").innerHTML = state.drafts
      .map((d) => {
        const isPending = d.status === "pending";
        const zhCover = d.topic_key ? `/static/covers/zh/${d.topic_key}.svg` : (d.cover_image || "");
        const trackLabel = d.content_track === "life" ? "生活" : "返工";
        const stepsPreview = Array.isArray(d.steps_zh) && d.steps_zh.length
          ? `<div style="background:var(--bg-inset); border:1px solid var(--border); padding:9px 11px; font-size:12px; color:var(--text-secondary);">
               <div style="font-weight:700; color:var(--text); margin-bottom:4px;">繁體實操步驟預覽（已翻譯 · 準備就緒）</div>
               <ol style="margin:0; padding-left:18px; display:flex; flex-direction:column; gap:3px;">
                 ${d.steps_zh.slice(0, 3).map((st) => `<li>${escapeHtml(st)}</li>`).join("")}
               </ol>
             </div>`
          : "";
        const promptPreview = d.prompt_zh
          ? `<div style="background:var(--bg-inset); border:1px solid var(--border); border-left:2px solid var(--accent); padding:9px 11px; font-size:12px;">
               <div style="font-weight:700; color:var(--accent); margin-bottom:4px;">繁體實戰指令預覽</div>
               <div style="color:#D4D4D8; white-space:pre-wrap; line-height:1.5; max-height:76px; overflow:hidden;">${escapeHtml(d.prompt_zh.trim().slice(0, 160))}${d.prompt_zh.trim().length > 160 ? "…" : ""}</div>
             </div>`
          : "";
        const mergeBadge = d.will_merge_with
          ? `<div style="font-size:12px; background:var(--bg-inset); border:1px solid var(--accent-border); color:var(--accent); padding:6px 10px;">偵測到相似主題，批核後將<strong>自動綜合至現有教學</strong>：《${escapeHtml(d.will_merge_with)}》</div>`
          : "";
        const originLabel = originZhMap[d.internal_origin] || d.internal_origin || "全區精選整理";
        return `
          <div class="threads-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
                <span class="tool-badge tool-${escapeHtml(d.ai_tool)}">${escapeHtml(d.ai_tool.toUpperCase())}</span>
                <span class="prof-tag">${trackLabel}</span>
                ${d.is_hot ? `<span class="hot-float-pill">熱門 ${d.hot_score.toLocaleString()}</span>` : `<span class="prof-tag">熱度 ${d.hot_score.toLocaleString()}</span>`}
              </div>
              <span class="quota-pill ${isPending ? "free" : d.status === "approved" ? "subscribed" : "guest"}">
                ${isPending ? "繁體就緒 · 待審批" : d.status === "approved" ? "繁體就緒 · 已上架" : "已略過"}
              </span>
            </div>
            ${window.ArticleCover ? window.ArticleCover.fromLesson(d, "zh", { size: "card" }) : `<img src="${escapeHtml(zhCover)}" alt="${escapeHtml(d.title_zh)}" style="width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:2px; border:1px solid var(--border);" />`}
            <div>
              <strong style="font-size:15.5px; display:block; margin-bottom:6px; line-height:1.45;">${escapeHtml(d.title_zh)}</strong>
              <p style="margin:0; font-size:13px; color:var(--text-secondary); line-height:1.6;">${escapeHtml(d.summary_zh)}</p>
            </div>
            ${stepsPreview}
            ${promptPreview}
            <div style="font-size:12px; color:var(--text-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px;">
              <span>內部來源（上架自動隱藏）：<strong>${escapeHtml(originLabel)}</strong></span>
              <span>讚好 ${d.source_likes} · 留言 ${d.source_comments} · 轉載 ${d.source_shares}</span>
            </div>
            ${mergeBadge}
            ${
              isPending
                ? `<div style="display:flex; gap:8px; margin-top:auto;">
                     <button type="button" class="btn btn-primary btn-sm draft-rev-btn" data-id="${d.id}" data-act="approve" style="flex:1;">批核上架（隱藏來源＋發提醒）</button>
                     <button type="button" class="btn btn-danger btn-sm draft-rev-btn" data-id="${d.id}" data-act="reject">略過</button>
                   </div>`
                : `<div style="font-size:12px; color:var(--text-muted);">已審核發佈於 ${escapeHtml((d.reviewed_at || "").slice(0, 16))}</div>`
            }
          </div>`;
      })
      .join("");

    document.querySelectorAll(".draft-rev-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        btn.disabled = true;
        const r = await api(`/api/admin/drafts/${btn.dataset.id}/review`, {
          method: "POST",
          body: JSON.stringify({ action: btn.dataset.act }),
        });
        if (r.ok) {
          showToast(
            btn.dataset.act === "approve"
              ? `已批核上架（${r.data.outcome === "merged" ? "已自動綜合進現有教學" : "全新筆記發佈"}，已隱藏來源並生成 Threads 草稿）！`
              : "已略過該草稿"
          );
          await refreshAll();
        } else {
          btn.disabled = false;
        }
      });
    });
  }

  function renderSourcesTable() {
    const regionMap = { global: "海外", japan: "日本", hk_tw: "港台", cn: "內地" };
    const typeMap = { rss: "RSS 訂閱", json_api: "JSON 介面", search: "搜尋引擎", manual_paste: "手動貼入" };
    $("sourcesTableBody").innerHTML = state.sources
      .map(
        (s) => `
        <tr>
          <td style="white-space:nowrap;"><strong>${regionMap[s.region] || s.region}</strong></td>
          <td><strong>${escapeHtml(s.name)}</strong></td>
          <td><code>${escapeHtml(typeMap[s.feed_type] || s.feed_type)}</code></td>
          <td style="font-size:12.5px; color:var(--text-secondary);">${escapeHtml(s.focus_note || s.feed_url || "—")}</td>
          <td><span class="quota-pill ${s.enabled ? "free" : "guest"}">${s.enabled ? "啟用中" : "已停用"}</span></td>
          <td>
            <button type="button" class="btn btn-secondary btn-sm toggle-src-btn" data-id="${s.id}">
              ${s.enabled ? "停用" : "啟用"}
            </button>
          </td>
        </tr>`
      )
      .join("");

    document.querySelectorAll(".toggle-src-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const r = await api(`/api/admin/sources/${b.dataset.id}/toggle`, { method: "POST", body: "{}" });
        if (r.ok) {
          showToast(r.data.enabled ? "已啟用收集來源" : "已停用該收集來源");
          await refreshAll();
        }
      });
    });
  }

  function renderAdminCustomQa() {
    const box = $("adminCustomQaList");
    if (!box) return;
    if (!state.customQa.length) {
      box.innerHTML = `<div style="font-size:13px; color:var(--text-muted);">目前尚未有 Pro 會員提交客製提問。會員提問後會自動顯示於此供靈感參考。</div>`;
      return;
    }
    box.innerHTML = state.customQa
      .map(
        (q) => `
        <div style="background:var(--bg); border:1px solid var(--border); border-radius:12px; padding:12px 14px; display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap;">
          <div style="flex:1; min-width:240px;">
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap; margin-bottom:4px;">
              <span class="tool-badge tool-${escapeHtml(q.target_tool)}">${escapeHtml((q.target_tool || "chatgpt").toUpperCase())}</span>
              <span style="font-size:12px; color:var(--text-muted);">${escapeHtml(q.ask_date_hkt)} · ${q.has_image ? "附圖分析（未存原圖）" : "純文字"} · ${escapeHtml(q.model_used)}</span>
            </div>
            <strong style="font-size:14px; display:block; margin-bottom:3px;">${escapeHtml(q.title)}</strong>
            <div style="font-size:12.5px; color:var(--text-secondary);">提問：${escapeHtml(q.question_text.slice(0, 140))}${q.question_text.length > 140 ? "…" : ""}</div>
          </div>
          <div>
            ${
              q.promoted_draft_id
                ? `<span class="quota-pill free">已轉草稿 #${q.promoted_draft_id}</span>`
                : `<button type="button" class="btn btn-pro btn-sm promote-qa-btn" data-id="${q.id}">轉成公開教學草稿</button>`
            }
          </div>
        </div>`
      )
      .join("");

    box.querySelectorAll(".promote-qa-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        btn.disabled = true;
        const r = await api(`/api/admin/custom-qa/${btn.dataset.id}/to-draft`, { method: "POST", body: "{}" });
        if (r.ok) {
          showToast("已匿名轉成公開教學草稿並送入上方待審批區！");
          await refreshAll();
        } else {
          btn.disabled = false;
          showToast(r.data.error || "轉換失敗");
        }
      });
    });
  }

  function renderThreadsHarvestList() {
    const box = $("threadsHarvestList");
    if (!box) return;
    const items = state.threadsHarvest || [];
    if (!items.length) {
      box.innerHTML = `<div style="font-size:12.5px; color:var(--text-muted); padding:10px 0;">暫未有收集紀錄。點擊右上角「立即收集 Threads 生活提問並發佈」即可即時生成並上架純生活 AI 教學！</div>`;
      return;
    }
    const chLabel = {
      gemini_search: "Gemini 搜尋 Threads",
      threads_keyword_api: "Threads 關鍵字搜尋",
      threads_replies: "Threads 留言與提及",
      curated_life_pool: "港台生活提問庫",
    };
    box.innerHTML = items
      .map(
        (it) => `
        <div style="background:var(--bg-inset); border:1px solid var(--border); padding:11px 13px; display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap;">
          <div style="flex:1; min-width:260px;">
            <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap; margin-bottom:5px;">
              <span class="tool-badge tool-${escapeHtml(it.detected_tool || "chatgpt")}">${escapeHtml((it.detected_tool || "chatgpt").toUpperCase())}</span>
              <span class="prof-tag">${escapeHtml(chLabel[it.source_channel] || it.source_channel)}</span>
              <span class="mono" style="font-size:11px; color:var(--text-muted);">${escapeHtml(it.harvested_date_hkt || "")}</span>
            </div>
            <div style="font-size:13px; color:var(--text-secondary); margin-bottom:4px;">匿名提問：${escapeHtml(it.raw_question_anonymized)}</div>
            <div style="font-size:13.5px; font-weight:700; color:var(--text);">已發佈文章：${escapeHtml(it.lesson_title_zh || ("#" + it.lesson_id))}</div>
          </div>
          <span class="quota-pill subscribed">已自動發佈</span>
        </div>`
      )
      .join("");
  }

  function renderSettingsForm() {
    const s = state.settings || {};
    const keys = [
      "site_domain",
      "stripe_secret_key",
      "stripe_monthly_price_id",
      "stripe_first_month_coupon_id",
      "stripe_webhook_secret",
      "resend_api_key",
      "email_from",
      "hot_threshold",
      "gemini_api_key",
      "daily_draft_limit",
      "threads_harvest_keywords",
      "threads_harvest_daily_limit",
      "qa_pro_daily_limit",
      "threads_user_id",
      "threads_access_token",
      "ig_user_id",
      "ig_access_token",
    ];
    keys.forEach((k) => {
      const el = $("set_" + k);
      if (el) el.value = s[k] || "";
    });
    const autoPubEl = $("set_auto_publish_daily_lessons");
    if (autoPubEl) autoPubEl.checked = (s.auto_publish_daily_lessons || "1") === "1";
    const thHarvEl = $("set_threads_harvest_enabled");
    if (thHarvEl) thHarvEl.checked = (s.threads_harvest_enabled || "1") === "1";
    const qaSearchEl = $("set_qa_enable_google_search");
    if (qaSearchEl) qaSearchEl.checked = (s.qa_enable_google_search || "1") === "1";
    $("set_threads_auto_publish").checked = s.threads_auto_publish === "1";
    const thEnAuto = $("set_threads_en_auto_publish");
    if (thEnAuto) thEnAuto.checked = (s.threads_en_auto_publish || "1") === "1";
    const igAuto = $("set_ig_auto_publish");
    if (igAuto) igAuto.checked = s.ig_auto_publish === "1";
    const schedInput = $("scheduleSocialAtInput");
    if (schedInput) {
      if (s.social_test_publish_at_hkt) {
        schedInput.value = s.social_test_publish_at_hkt;
      } else if (!schedInput.value) {
        const nextDt = new Date(Date.now() + 86400000 + 8 * 3600000);
        const yyyy = nextDt.getUTCFullYear();
        const mm = String(nextDt.getUTCMonth() + 1).padStart(2, "0");
        const dd = String(nextDt.getUTCDate()).padStart(2, "0");
        schedInput.value = `${yyyy}-${mm}-${dd} 08:00`;
      }
    }
    const schedSt = $("scheduleSocialStatus");
    if (schedSt) {
      schedSt.textContent = s.social_test_publish_at_hkt
        ? `已預約於 ${s.social_test_publish_at_hkt} HKT 自動經 API 雙發 Threads＋IG（觸發後會記錄於「08:00 排程紀錄」）`
        : "提示：於「設定」填入 Threads 與 IG Token 後，可點上方「預約此時間試發」定時自動直發。";
    }
  }

  function openLessonEditor(lesson = null) {
    const profs = [
      "accounting_fin",
      "admin_hr",
      "mgmt_consult",
      "it_eng",
      "mkt_sales",
      "design_media",
      "legal_gov",
      "edu_train",
      "healthcare",
      "ops_property",
      "student",
    ];
    const selected = new Set(lesson ? lesson.professions : ["admin_hr"]);
    $("editProfChecks").innerHTML = profs
      .map(
        (p) => `
        <label style="display:inline-flex; gap:5px; align-items:center;">
          <input type="checkbox" value="${p}" ${selected.has(p) ? "checked" : ""} />
          <span>${escapeHtml(PROF_LABELS[state.lang][p])}</span>
        </label>`
      )
      .join("");

    $("editLessonId").value = lesson ? lesson.id : "";
    $("lessonEditTitle").textContent = lesson ? "編輯 AI 教學（全權修改）" : "新增 AI 教學筆記";
    $("editTool").value = lesson ? lesson.ai_tool : "chatgpt";
    $("editDifficulty").value = lesson ? lesson.difficulty : "beginner";
    $("editIsHot").value = lesson ? (lesson.is_hot ? "true" : "false") : "auto";
    $("editLikes").value = lesson ? lesson.source_likes : 950;
    $("editComments").value = lesson ? lesson.source_comments : 140;
    $("editShares").value = lesson ? lesson.source_shares : 220;
    $("editCover").value = lesson ? lesson.cover_image : "/static/covers/chatgpt-triro-5c-universal-prompt-formula.svg";
    $("editTitleZh").value = lesson ? lesson.title_zh : "";
    $("editTitleEn").value = lesson ? lesson.title_en : "";
    $("editSummaryZh").value = lesson ? lesson.summary_zh : "";
    $("editSummaryEn").value = lesson ? lesson.summary_en : "";
    $("editStepsZh").value = lesson ? (lesson.steps_zh || []).join("\n") : "";
    $("editStepsEn").value = lesson ? (lesson.steps_en || []).join("\n") : "";
    $("editPromptZh").value = lesson ? lesson.prompt_zh : "";
    $("editPromptEn").value = lesson ? lesson.prompt_en : "";
    $("editYtUrl").value = lesson ? lesson.youtube_video_id : "";
    $("editYtQuery").value = lesson ? lesson.youtube_search_query : "";
    $("lessonEditModal").classList.add("open");
  }

  async function loadMembers() {
    const q = encodeURIComponent($("memberSearch").value.trim());
    const tier = encodeURIComponent($("memberTierFilter").value);
    const res = await api(`/api/admin/members?tier=${tier}&q=${q}`);
    if (res.ok) {
      state.members = res.data.members || [];
      renderMembersTable();
    }
  }

  async function refreshAll() {
    const [aRes, lRes, tRes, sRes, dRes, srcRes, qaRes, thHarvRes] = await Promise.all([
      api("/api/admin/analytics"),
      api("/api/admin/lessons"),
      api("/api/admin/threads"),
      api("/api/admin/settings"),
      api("/api/admin/drafts"),
      api("/api/admin/sources"),
      api("/api/admin/custom-qa"),
      api("/api/admin/threads-harvest"),
    ]);
    if (aRes.ok) { state.analytics = aRes.data; renderAnalytics(); }
    if (lRes.ok) { state.lessons = lRes.data.lessons || []; renderLessonsTable(); }
    if (tRes.ok) { state.threads = tRes.data.posts || []; renderThreadsStudio(); }
    if (sRes.ok) { state.settings = sRes.data.settings || {}; renderSettingsForm(); }
    if (dRes.ok) { state.drafts = dRes.data.drafts || []; renderDraftsQueue(); }
    if (srcRes.ok) { state.sources = srcRes.data.sources || []; renderSourcesTable(); }
    if (qaRes.ok) { state.customQa = qaRes.data.items || []; renderAdminCustomQa(); }
    if (thHarvRes.ok) { state.threadsHarvest = thHarvRes.data.items || []; renderThreadsHarvestList(); }
    await loadMembers();
  }

  async function checkAuth() {
    const res = await api("/api/admin/me");
    if (res.ok && res.data.authenticated) {
      $("adminLoginCard").style.display = "none";
      $("adminApp").style.display = "block";
      $("adminLogoutBtn").style.display = "inline-flex";
      await refreshAll();
    } else {
      $("adminLoginCard").style.display = "block";
      $("adminApp").style.display = "none";
      $("adminLogoutBtn").style.display = "none";
    }
  }

  function bindEvents() {
    document.querySelectorAll("[data-close]").forEach((b) => {
      b.addEventListener("click", () => $(b.dataset.close).classList.remove("open"));
    });

    $("adminLoginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const err = $("adminLoginErr");
      err.classList.remove("show");
      const res = await api("/api/admin/login", {
        method: "POST",
        body: JSON.stringify({
          email: $("adminEmail").value.trim(),
          password: $("adminPassword").value,
        }),
      });
      if (!res.ok) {
        err.textContent = res.data.error || "Login failed";
        err.classList.add("show");
        return;
      }
      showToast("已登入 learnaiasiaadmin Super Admin！");
      await checkAuth();
    });

    $("adminLogoutBtn").addEventListener("click", async () => {
      await api("/api/admin/logout", { method: "POST", body: "{}" });
      await checkAuth();
    });

    $("adminTabs").querySelectorAll(".tab-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        $("adminTabs").querySelectorAll(".tab-btn").forEach((x) => x.classList.remove("active"));
        btn.classList.add("active");
        const target = btn.dataset.tab;
        ["analytics", "queue", "members", "lessons", "threads", "settings", "scheduler"].forEach((tName) => {
          $("tab-" + tName).style.display = tName === target ? "block" : "none";
        });
      });
    });

    let mTimer;
    $("memberSearch").addEventListener("input", () => { clearTimeout(mTimer); mTimer = setTimeout(loadMembers, 180); });
    $("memberTierFilter").addEventListener("change", loadMembers);

    async function triggerDailyCollector(btn) {
      btn.disabled = true;
      const res = await api("/api/admin/sync-now", { method: "POST", body: "{}" });
      btn.disabled = false;
      if (res.ok) {
        const d = res.data;
        showToast(
          d.auto_published
            ? `08:00 更新完成：已自動發佈 ${d.lessons_added} 篇新教學（合併 ${d.lessons_merged || 0} 篇）上網站，並生成社群推廣！`
            : `08:00 收集完成：已將 ${d.drafts_queued ?? d.lessons_added} 篇爆款草稿送入「待審批區」，並生成社群推廣！`
        );
        await refreshAll();
      }
    }
    $("syncNowBtn").addEventListener("click", () => triggerDailyCollector($("syncNowBtn")));
    $("collectNowBtn").addEventListener("click", () => triggerDailyCollector($("collectNowBtn")));

    $("pasteDraftForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const r = await api("/api/admin/drafts/paste", {
        method: "POST",
        body: JSON.stringify({
          ai_tool: $("pasteTool").value,
          professions: [$("pasteProf").value],
          internal_origin: $("pasteOrigin").value.trim(),
          source_likes: Number($("pasteLikes").value || 1000),
          raw_text: $("pasteRawText").value.trim(),
        }),
      });
      if (r.ok) {
        $("pasteRawText").value = "";
        showToast("已去除來源並轉化為雙語草稿，送入上方待審批區！");
        await refreshAll();
      } else {
        showToast(r.data.error || "轉化失敗");
      }
    });

    $("addSourceForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const r = await api("/api/admin/sources", {
        method: "POST",
        body: JSON.stringify({
          region: $("newSrcRegion").value,
          name: $("newSrcName").value.trim(),
          feed_type: $("newSrcType").value,
          feed_url: $("newSrcUrl").value.trim(),
        }),
      });
      if (r.ok) {
        $("addSourceForm").reset();
        showToast("已新增收集來源網站！");
        await refreshAll();
      }
    });

    const schedBtn = $("scheduleSocialBtn");
    if (schedBtn) {
      schedBtn.addEventListener("click", async () => {
        const val = ($("scheduleSocialAtInput").value || "").trim();
        if (!/^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}$/.test(val)) {
          showToast("請輸入正確格式，例如：2026-12-27 10:00");
          return;
        }
        const r = await api("/api/admin/settings", {
          method: "PUT",
          body: JSON.stringify({ social_test_publish_at_hkt: val }),
        });
        if (r.ok) {
          showToast(`已預約於 ${val} HKT 自動雙發 Threads＋IG！`);
          await refreshAll();
        }
      });
    }

    $("genThreadsBtn").addEventListener("click", async () => {
      const r = await api("/api/admin/threads/generate", { method: "POST", body: "{}" });
      if (r.ok) {
        showToast("已生成最新熱門 Threads 推廣貼文！");
        await refreshAll();
      }
    });

    const clickPeriodBar = $("clickRankPeriodBar");
    if (clickPeriodBar) {
      clickPeriodBar.querySelectorAll("[data-click-period]").forEach((btn) => {
        btn.addEventListener("click", () => {
          clickRankPeriod = btn.dataset.clickPeriod || "all";
          clickPeriodBar.querySelectorAll("[data-click-period]").forEach((x) => x.classList.toggle("active", x === btn));
          renderTopClickedPosts();
        });
      });
    }

    const alStatusBar = $("autoLogStatusBar");
    if (alStatusBar) {
      alStatusBar.querySelectorAll("[data-al-status]").forEach((btn) => {
        btn.addEventListener("click", () => {
          autoLogFilterStatus = btn.dataset.alStatus || "all";
          alStatusBar.querySelectorAll("[data-al-status]").forEach((x) => x.classList.toggle("active", x === btn));
          renderAutomationLogs();
        });
      });
    }
    if ($("autoLogCatFilter")) $("autoLogCatFilter").addEventListener("change", renderAutomationLogs);
    if ($("autoLogSearch")) $("autoLogSearch").addEventListener("input", renderAutomationLogs);
    if ($("refreshAutoLogsBtn")) {
      $("refreshAutoLogsBtn").addEventListener("click", async () => {
        await refreshAll();
        showToast("已重新整理自動化詳細日誌！");
      });
    }

    $("addLessonBtn").addEventListener("click", () => openLessonEditor(null));

    $("lessonEditForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = $("editLessonId").value;
      const profs = Array.from($("editProfChecks").querySelectorAll("input:checked")).map((i) => i.value);
      const hotSel = $("editIsHot").value;
      const payload = {
        ai_tool: $("editTool").value,
        difficulty: $("editDifficulty").value,
        is_hot: hotSel === "auto" ? null : hotSel === "true",
        source_likes: Number($("editLikes").value || 0),
        source_comments: Number($("editComments").value || 0),
        source_shares: Number($("editShares").value || 0),
        cover_image: $("editCover").value.trim(),
        professions: profs.length ? profs : ["admin_hr"],
        title_zh: $("editTitleZh").value.trim(),
        title_en: $("editTitleEn").value.trim(),
        summary_zh: $("editSummaryZh").value.trim(),
        summary_en: $("editSummaryEn").value.trim(),
        steps_zh: $("editStepsZh").value.split("\n").map((s) => s.trim()).filter(Boolean),
        steps_en: $("editStepsEn").value.split("\n").map((s) => s.trim()).filter(Boolean),
        prompt_zh: $("editPromptZh").value.trim(),
        prompt_en: $("editPromptEn").value.trim(),
        tips_zh: [],
        tips_en: [],
        youtube_url_or_id: $("editYtUrl").value.trim(),
        youtube_search_query: $("editYtQuery").value.trim(),
      };
      const res = id
        ? await api(`/api/admin/lessons/${id}`, { method: "PUT", body: JSON.stringify(payload) })
        : await api("/api/admin/lessons", { method: "POST", body: JSON.stringify(payload) });
      if (res.ok) {
        $("lessonEditModal").classList.remove("open");
        showToast("教學已儲存並同步至前台！");
        await refreshAll();
      }
    });

    const addDaysStr = (days) => {
      const dt = new Date(Date.now() + days * 86400000);
      return dt.toISOString().slice(0, 10);
    };
    if ($("emExpForeverBtn")) $("emExpForeverBtn").addEventListener("click", () => { $("emExpires").value = "2099-12-31"; $("emTier").value = "subscribed"; });
    if ($("emExp1YrBtn")) $("emExp1YrBtn").addEventListener("click", () => { $("emExpires").value = addDaysStr(365); $("emTier").value = "subscribed"; });
    if ($("emExp30dBtn")) $("emExp30dBtn").addEventListener("click", () => { $("emExpires").value = addDaysStr(30); $("emTier").value = "subscribed"; });

    if ($("openCreateMemberBtn")) {
      $("openCreateMemberBtn").addEventListener("click", () => {
        if ($("memberCreateForm")) $("memberCreateForm").reset();
        $("memberCreateModal").classList.add("open");
      });
    }
    if ($("cmRole")) {
      $("cmRole").addEventListener("change", () => {
        if ($("cmRole").value === "admin") {
          $("cmTier").value = "subscribed";
          $("cmDuration").value = "2099-12-31";
        }
      });
    }
    if ($("memberCreateForm")) {
      $("memberCreateForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const dur = $("cmDuration").value;
        const expDate = dur === "2099-12-31" ? "2099-12-31" : addDaysStr(Number(dur || 365));
        const payload = {
          role: $("cmRole").value,
          display_name: $("cmName").value.trim(),
          email: $("cmEmail").value.trim(),
          password: $("cmPassword").value,
          tier: $("cmRole").value === "admin" ? "subscribed" : $("cmTier").value,
          subscription_expires_at: expDate,
          profession: $("cmProf").value,
          daily_reminder: $("cmReminder").checked,
        };
        const r = await api("/api/admin/members", { method: "POST", body: JSON.stringify(payload) });
        if (r.ok) {
          $("memberCreateModal").classList.remove("open");
          showToast(`已成功免付費建立 ${payload.role === "admin" ? "Admin（永久 Pro）" : "Pro 會員"} 帳號：${payload.email}`);
          await refreshAll();
        } else {
          showToast(r.data.error || "建立帳號失敗");
        }
      });
    }

    $("memberEditForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = $("editMemberId").value;
      const payload = {
        display_name: $("emName").value.trim(),
        email: $("emEmail").value.trim(),
        date_of_birth: $("emDob").value,
        role: $("emRole") ? $("emRole").value : "member",
        tier: $("emTier").value,
        profession: $("emProf").value,
        subscription_expires_at: $("emExpires").value,
        daily_reminder: $("emReminder").checked,
      };
      if ($("emPassword").value.trim()) payload.new_password = $("emPassword").value.trim();
      const r = await api(`/api/admin/members/${id}`, { method: "PUT", body: JSON.stringify(payload) });
      if (r.ok) {
        $("memberEditModal").classList.remove("open");
        showToast("會員資料與級別已更新！");
        await refreshAll();
      } else {
        showToast(r.data.error || "更新失敗");
      }
    });

    const testEmailBtn = $("sendTest8amEmailBtn");
    if (testEmailBtn) {
      testEmailBtn.addEventListener("click", async () => {
        const to = ($("testEmailTo").value || "").trim();
        if (!to || !to.includes("@")) {
          showToast("請先輸入有效的測試收件電郵地址");
          return;
        }
        testEmailBtn.disabled = true;
        const r = await api("/api/admin/email/test-8am", {
          method: "POST",
          body: JSON.stringify({ to_email: to }),
        });
        testEmailBtn.disabled = false;
        if (r.ok) {
          showToast(`已成功將 08:00 早報測試電郵寄至 ${to}！`);
        } else {
          showToast(r.data.error || "寄送失敗");
        }
      });
    }

    const runThHarvBtn = $("runThreadsHarvestBtn");
    if (runThHarvBtn) {
      runThHarvBtn.addEventListener("click", async () => {
        runThHarvBtn.disabled = true;
        const r = await api("/api/admin/threads-harvest/run", { method: "POST", body: JSON.stringify({ limit: 2 }) });
        runThHarvBtn.disabled = false;
        if (r.ok) {
          showToast(`已收集並直接發佈 ${r.data.published || 0} 篇 Threads 生活提問教學上網站！`);
          await refreshAll();
        } else {
          showToast(r.data.error || "收集失敗");
        }
      });
    }

    $("settingsForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        site_domain: $("set_site_domain").value.trim(),
        stripe_secret_key: $("set_stripe_secret_key").value.trim(),
        stripe_monthly_price_id: $("set_stripe_monthly_price_id") ? $("set_stripe_monthly_price_id").value.trim() : "",
        stripe_first_month_coupon_id: $("set_stripe_first_month_coupon_id") ? $("set_stripe_first_month_coupon_id").value.trim() : "",
        stripe_webhook_secret: $("set_stripe_webhook_secret").value.trim(),
        resend_api_key: $("set_resend_api_key").value.trim(),
        email_from: $("set_email_from").value.trim(),
        hot_threshold: $("set_hot_threshold").value.trim(),
        gemini_api_key: $("set_gemini_api_key").value.trim(),
        daily_draft_limit: $("set_daily_draft_limit").value.trim(),
        auto_publish_daily_lessons: $("set_auto_publish_daily_lessons") && $("set_auto_publish_daily_lessons").checked ? "1" : "0",
        threads_harvest_enabled: $("set_threads_harvest_enabled") && $("set_threads_harvest_enabled").checked ? "1" : "0",
        threads_harvest_keywords: $("set_threads_harvest_keywords") ? $("set_threads_harvest_keywords").value.trim() : "",
        threads_harvest_daily_limit: $("set_threads_harvest_daily_limit") ? $("set_threads_harvest_daily_limit").value.trim() : "2",
        qa_pro_daily_limit: $("set_qa_pro_daily_limit") ? $("set_qa_pro_daily_limit").value.trim() : "10",
        qa_enable_google_search: $("set_qa_enable_google_search") && $("set_qa_enable_google_search").checked ? "1" : "0",
        threads_user_id: $("set_threads_user_id").value.trim(),
        threads_access_token: $("set_threads_access_token").value.trim(),
        threads_auto_publish: $("set_threads_auto_publish").checked ? "1" : "0",
        threads_en_auto_publish: $("set_threads_en_auto_publish") && $("set_threads_en_auto_publish").checked ? "1" : "0",
        ig_user_id: $("set_ig_user_id").value.trim(),
        ig_access_token: $("set_ig_access_token").value.trim(),
        ig_auto_publish: $("set_ig_auto_publish").checked ? "1" : "0",
      };
      const r = await api("/api/admin/settings", { method: "PUT", body: JSON.stringify(payload) });
      if (r.ok) {
        showToast("全部金流、Email、Threads 與 Instagram API 設定已儲存！");
        await refreshAll();
      } else {
        showToast(r.data.error || "設定儲存失敗，請檢查欄位內容");
      }
    });
  }

  const backLink = $("backToSiteLink");
  if (backLink && (window.location.hostname === "127.0.0.1" || window.location.hostname === "localhost")) {
    backLink.href = "/";
  }

  if (window.hydrateStaticIcons) window.hydrateStaticIcons();
  bindEvents();
  checkAuth();
})();
