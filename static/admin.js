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
    lang: localStorage.getItem("learnai_lang") || "zh",
    analytics: null,
    members: [],
    lessons: [],
    payments: [],
    threads: [],
    drafts: [],
    sources: [],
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

  function renderBars(containerId, items, labelFn, valueKey, color = "linear-gradient(90deg,#2cb696,#0f766e)") {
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
        return `<rect x="${x.toFixed(1)}" y="${(padT + innerH - bh).toFixed(1)}" width="12" height="${bh.toFixed(1)}" rx="3" fill="#99f6e4" />`;
      })
      .join("");

    const labels = trend
      .map((d, i) => (i % 2 === 0 || i === trend.length - 1 ? `<text x="${(padL + i * stepX).toFixed(1)}" y="${h - 7}" text-anchor="middle" font-size="10" fill="#71717a">${escapeHtml(d.label)}</text>` : ""))
      .join("");

    $("trendChart").innerHTML = `
      <svg viewBox="0 0 ${w} ${h}" style="width:100%; height:auto; display:block;">
        <line x1="${padL}" y1="${padT + innerH}" x2="${w - padR}" y2="${padT + innerH}" stroke="#e6ebeb" />
        ${bars}
        <polyline fill="none" stroke="#0f766e" stroke-width="2.5" points="${readPts}" />
        ${trend.map((d, i) => `<circle cx="${(padL + i * stepX).toFixed(1)}" cy="${(padT + innerH - (d.reads / maxReads) * innerH).toFixed(1)}" r="3.2" fill="#0f766e" />`).join("")}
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
      { label: isZh ? "月費收入 (US$1/月)" : "Monthly MRR (US$1/mo)", val: `US$${k.mrr_usd}`, sub: isZh ? `付費轉化率 ${k.conversion_rate}%` : `Conversion ${k.conversion_rate}%` },
      { label: isZh ? "今日 / 累計閱讀" : "Today / Total Reads", val: `${k.reads_today} / ${k.total_views}`, sub: isZh ? "全站教學互動量" : "Lesson engagement" },
      { label: isZh ? "🔥 熱門精選 / 總篇數" : "🔥 Hot / Total Notes", val: `${k.hot_lessons} / ${k.total_lessons}`, sub: isZh ? "每日 08:00 持續累積" : "Daily archive" },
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

    renderBars("ageChart", a.age_distribution, (x) => x.bucket, "count", "linear-gradient(90deg,#6366f1,#2563eb)");
    renderBars("profChart", a.profession_distribution, (x) => PROF_LABELS[state.lang][x.profession] || x.profession, "count", "linear-gradient(90deg,#2cb696,#0f766e)");
    renderTrendSvg(a.daily_trend);
    renderBars("toolChart", a.tool_stats, (x) => `${x.ai_tool.toUpperCase()} (${x.lesson_count})`, "views", "linear-gradient(90deg,#f59e0b,#ef4444)");

    $("topLessonsBody").innerHTML = a.top_lessons
      .map(
        (l) => `
        <tr>
          <td><span class="tool-badge tool-${escapeHtml(l.ai_tool)}">${escapeHtml(l.ai_tool.toUpperCase())}</span></td>
          <td><strong>${escapeHtml(isZh ? l.title_zh : l.title_en)}</strong></td>
          <td><strong style="color:#dc2626;">🔥 ${l.hot_score.toLocaleString()}</strong></td>
          <td>${escapeHtml(l.published_date)}</td>
          <td>${l.view_count}</td>
        </tr>`
      )
      .join("");

    $("schedulerSummary").innerHTML = `
      <div>• <strong>目前香港時間：</strong>${escapeHtml(a.schedule.hkt_now)}</div>
      <div>• <strong>下次自動檢查：</strong>${escapeHtml(a.schedule.next_update_hkt)}（自動更新 AI 教學、計算熱門度、發送註冊會員 08:00 提醒、並自動生成 Threads 推廣草稿）</div>
      <div>• <strong>目前 Threads 推廣貼文數：</strong>${k.threads_count} 篇</div>
    `;

    $("syncLogsBody").innerHTML = (a.sync_logs || [])
      .map(
        (s) => `
        <tr>
          <td><strong>${escapeHtml(s.run_date_hkt)}</strong></td>
          <td><code>${escapeHtml(s.triggered_by)}</code></td>
          <td>+${s.lessons_added}</td>
          <td>${s.lessons_merged}</td>
          <td>${s.reminders_queued}</td>
          <td style="font-size:12px; color:var(--text-secondary);">${escapeHtml(s.notes)}</td>
        </tr>`
      )
      .join("");
  }

  function renderMembersTable() {
    $("memberCountLabel").textContent = `共 ${state.members.length} 位註冊會員`;
    $("membersTableBody").innerHTML = state.members
      .map((m) => {
        const isPro = m.tier === "subscribed";
        return `
          <tr>
            <td>#${m.id}</td>
            <td>
              <strong>${escapeHtml(m.display_name)}</strong>
              <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(m.email)}</div>
            </td>
            <td><strong>${escapeHtml(m.date_of_birth)}</strong> <span style="color:var(--text-muted);">(${m.age}歲)</span></td>
            <td>${escapeHtml(PROF_LABELS[state.lang][m.profession] || m.profession)}</td>
            <td><span class="quota-pill ${isPro ? "subscribed" : "free"}">${isPro ? "Pro US$1/月" : "免費會員"}</span></td>
            <td style="font-size:12px;">${escapeHtml(m.subscription_expires_at || "—")}</td>
            <td><strong>${m.reads_today}</strong> / ${m.total_reads}</td>
            <td>${m.daily_reminder ? "🔔 ON" : "OFF"}</td>
            <td style="white-space:nowrap;">
              <button type="button" class="btn btn-secondary btn-sm edit-member-btn" data-id="${m.id}">編輯</button>
              <button type="button" class="btn btn-danger btn-sm del-member-btn" data-id="${m.id}">刪除</button>
            </td>
          </tr>`;
      })
      .join("");

    document.querySelectorAll(".edit-member-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const m = state.members.find((x) => x.id === Number(b.dataset.id));
        if (!m) return;
        $("editMemberId").value = m.id;
        $("emName").value = m.display_name;
        $("emEmail").value = m.email;
        $("emDob").value = m.date_of_birth;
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
        if (!confirm("確定刪除此會員？此操作不可復原。")) return;
        const r = await api(`/api/admin/members/${b.dataset.id}`, { method: "DELETE" });
        if (r.ok) {
          showToast("已刪除會員");
          await refreshAll();
        }
      });
    });
  }

  function renderLessonsTable() {
    $("lessonsTableBody").innerHTML = state.lessons
      .map(
        (l) => `
        <tr>
          <td><img src="${escapeHtml(l.cover_image)}" alt="" style="width:76px; height:43px; object-fit:cover; border-radius:6px; border:1px solid var(--border); display:block;" /></td>
          <td><span class="tool-badge tool-${escapeHtml(l.ai_tool)}">${escapeHtml(l.ai_tool.toUpperCase())}</span></td>
          <td>
            <strong>${escapeHtml(l.title_zh)}</strong>
            <div style="font-size:11.5px; color:var(--text-muted);">${escapeHtml(l.title_en)}</div>
          </td>
          <td style="font-size:12px; white-space:nowrap;">
            <strong>${l.hot_score.toLocaleString()}</strong>
            <div style="color:var(--text-muted);">👍${l.source_likes} 💬${l.source_comments} 🔁${l.source_shares}</div>
          </td>
          <td>${l.is_hot ? '<span class="hot-float-pill">🔥 熱門</span>' : "一般"}</td>
          <td style="font-size:12px;">${escapeHtml(l.published_date)}</td>
          <td style="white-space:nowrap;">
            <button type="button" class="btn btn-secondary btn-sm edit-lesson-btn" data-id="${l.id}">編輯</button>
            <button type="button" class="btn btn-danger btn-sm del-lesson-btn" data-id="${l.id}">刪除</button>
          </td>
        </tr>`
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
          <td><strong>US$1</strong></td>
          <td><code>${escapeHtml(p.reference_note)}</code></td>
          <td><span class="quota-pill ${p.status === "approved" ? "subscribed" : p.status === "pending" ? "free" : "guest"}">${escapeHtml(p.status)}</span></td>
          <td style="font-size:12px;">${escapeHtml((p.created_at || "").slice(0, 16))}</td>
          <td style="white-space:nowrap;">
            ${
              p.status === "pending"
                ? `<button type="button" class="btn btn-primary btn-sm pay-rev-btn" data-id="${p.id}" data-act="approve">✓ 批核開通 30日</button>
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
          showToast(btn.dataset.act === "approve" ? "✅ 已批核並開通 30 日 Pro 會員！" : "已拒絕該付款請求");
          await refreshAll();
        }
      });
    });
  }

  function renderThreadsStudio() {
    if (!state.threads.length) {
      $("threadsGrid").innerHTML = `<div class="panel-card">尚未有 Threads 推廣草稿，請點擊上方「立即生成新 Threads 貼文」。</div>`;
      return;
    }
    $("threadsGrid").innerHTML = state.threads
      .map(
        (tp) => `
        <div class="threads-card" data-tid="${tp.id}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
            <span class="quota-pill ${tp.status === "published" ? "subscribed" : "free"}">
              ${tp.status === "published" ? "✅ 已發佈 Published" : "📝 待發佈 Draft"} · ${escapeHtml(tp.scheduled_date_hkt)}
            </span>
            <button type="button" class="btn btn-ghost btn-sm del-thread-btn" data-id="${tp.id}">刪除</button>
          </div>
          ${tp.cover_image ? `<img src="${escapeHtml(tp.cover_image)}" alt="Cover" style="width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:10px; border:1px solid var(--border);" />` : ""}
          <div class="form-group" style="margin:0;">
            <label class="form-label">Threads 港台口吻推廣貼文（可直接修改）</label>
            <textarea class="textarea thread-caption-zh" rows="7">${escapeHtml(tp.caption_zh)}</textarea>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button type="button" class="btn btn-secondary btn-sm copy-thread-btn" data-id="${tp.id}">📋 複製文案</button>
            ${tp.cover_image ? `<a href="${escapeHtml(tp.cover_image)}" download class="btn btn-secondary btn-sm">⬇ 下載配圖</a>` : ""}
            <button type="button" class="btn btn-secondary btn-sm save-thread-btn" data-id="${tp.id}">💾 儲存編輯</button>
            <button type="button" class="btn btn-pro btn-sm pub-thread-btn" data-id="${tp.id}">🚀 經 Threads API 發佈</button>
          </div>
          ${tp.threads_permalink ? `<div style="font-size:12px; color:var(--text-muted);">連結：<a href="${escapeHtml(tp.threads_permalink)}" target="_blank" rel="noopener">${escapeHtml(tp.threads_permalink)}</a></div>` : ""}
        </div>`
      )
      .join("");

    document.querySelectorAll(".copy-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const card = b.closest(".threads-card");
        const txt = card.querySelector(".thread-caption-zh").value;
        await navigator.clipboard.writeText(txt).catch(() => {});
        showToast("📋 已複製 Threads 文案，可直接貼到 Threads！");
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
            caption_en: tp ? tp.caption_en : "",
            cover_image: tp ? tp.cover_image : "",
          }),
        });
        if (r.ok) showToast("✅ 已儲存 Threads 草稿修改");
      });
    });

    document.querySelectorAll(".pub-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const r = await api(`/api/admin/threads/${b.dataset.id}/publish`, { method: "POST", body: "{}" });
        if (r.ok) {
          showToast(r.data.message || "🚀 已成功發佈至 Threads！");
          await refreshAll();
        } else {
          showToast(r.data.error || "發佈失敗");
        }
      });
    });

    document.querySelectorAll(".del-thread-btn").forEach((b) => {
      b.addEventListener("click", async () => {
        const r = await api(`/api/admin/threads/${b.dataset.id}`, { method: "DELETE" });
        if (r.ok) {
          showToast("已刪除草稿");
          await refreshAll();
        }
      });
    });
  }

  function renderDraftsQueue() {
    const pendingCount = state.drafts.filter((d) => d.status === "pending").length;
    const qBtn = $("queueTabBtn");
    if (qBtn) qBtn.textContent = pendingCount > 0 ? `📥 待審批 (${pendingCount}) 與來源管理` : "📥 待審批與來源管理";

    if (!state.drafts.length) {
      $("draftsGrid").innerHTML = `<div class="panel-card" style="grid-column:1/-1; color:var(--text-secondary);">目前沒有待審批草稿。點擊右上角「⚡ 立即收集 2–3 篇爆款草稿」或於下方貼入原文即可生成！</div>`;
      return;
    }

    $("draftsGrid").innerHTML = state.drafts
      .map((d) => {
        const isPending = d.status === "pending";
        const mergeBadge = d.will_merge_with
          ? `<div style="font-size:12px; background:#fffbeb; border:1px solid #fde68a; color:#92400e; padding:6px 10px; border-radius:8px;">🔁 偵測到相似主題，批核後將<strong>自動綜合至現有教學</strong>：《${escapeHtml(d.will_merge_with)}》</div>`
          : "";
        return `
          <div class="threads-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <div style="display:flex; gap:6px; align-items:center;">
                <span class="tool-badge tool-${escapeHtml(d.ai_tool)}">${escapeHtml(d.ai_tool.toUpperCase())}</span>
                ${d.is_hot ? `<span class="hot-float-pill">🔥 熱門 ${d.hot_score.toLocaleString()}</span>` : `<span class="prof-tag">熱度 ${d.hot_score.toLocaleString()}</span>`}
              </div>
              <span class="quota-pill ${isPending ? "free" : d.status === "approved" ? "subscribed" : "guest"}">
                ${isPending ? "⏳ 待審批" : d.status === "approved" ? "✅ 已上架" : "已略過"}
              </span>
            </div>
            <img src="${escapeHtml(d.cover_image)}" alt="" style="width:100%; aspect-ratio:16/9; object-fit:cover; border-radius:10px; border:1px solid var(--border);" />
            <div>
              <strong style="font-size:15.5px; display:block; margin-bottom:4px;">${escapeHtml(d.title_zh)}</strong>
              <div style="font-size:12.5px; color:var(--text-muted); margin-bottom:6px;">${escapeHtml(d.title_en)}</div>
              <p style="margin:0; font-size:13px; color:var(--text-secondary);">${escapeHtml(d.summary_zh)}</p>
            </div>
            <div style="font-size:12px; color:var(--text-muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px;">
              <span>🔒 內部來源（上架隱藏）：<strong>${escapeHtml(d.internal_origin || "Curated")}</strong></span>
              <span>👍 ${d.source_likes} · 💬 ${d.source_comments} · 🔁 ${d.source_shares}</span>
            </div>
            ${mergeBadge}
            ${
              isPending
                ? `<div style="display:flex; gap:8px; margin-top:auto;">
                     <button type="button" class="btn btn-primary btn-sm draft-rev-btn" data-id="${d.id}" data-act="approve" style="flex:1;">✓ 批核上架（隱藏來源＋發提醒）</button>
                     <button type="button" class="btn btn-danger btn-sm draft-rev-btn" data-id="${d.id}" data-act="reject">略過</button>
                   </div>`
                : `<div style="font-size:12px; color:var(--text-muted);">已審核於 ${escapeHtml((d.reviewed_at || "").slice(0, 16))}</div>`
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
              ? `✅ 已批核上架（${r.data.outcome === "merged" ? "已自動綜合進現有教學" : "全新筆記發佈"}，已隱藏來源並生成 Threads 草稿）！`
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
    const regionMap = { global: "🌍 海外", japan: "🇯🇵 日本", hk_tw: "🇭🇰🇹🇼 港台", cn: "🇨🇳 內地" };
    $("sourcesTableBody").innerHTML = state.sources
      .map(
        (s) => `
        <tr>
          <td style="white-space:nowrap;"><strong>${regionMap[s.region] || s.region}</strong></td>
          <td><strong>${escapeHtml(s.name)}</strong></td>
          <td><code>${escapeHtml(s.feed_type)}</code></td>
          <td style="font-size:12.5px; color:var(--text-secondary);">${escapeHtml(s.focus_note || s.feed_url || "—")}</td>
          <td><span class="quota-pill ${s.enabled ? "free" : "guest"}">${s.enabled ? "啟用中 ON" : "已停用 OFF"}</span></td>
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
          showToast(r.data.enabled ? "✅ 已啟用收集來源" : "已停用該收集來源");
          await refreshAll();
        }
      });
    });
  }

  function renderSettingsForm() {
    const s = state.settings || {};
    const keys = [
      "site_domain",
      "stripe_secret_key",
      "stripe_price_id",
      "stripe_webhook_secret",
      "resend_api_key",
      "email_from",
      "hot_threshold",
      "gemini_api_key",
      "daily_draft_limit",
      "threads_user_id",
      "threads_access_token",
    ];
    keys.forEach((k) => {
      const el = $("set_" + k);
      if (el) el.value = s[k] || "";
    });
    $("set_threads_auto_publish").checked = s.threads_auto_publish === "1";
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
    const [aRes, lRes, tRes, sRes, dRes, srcRes] = await Promise.all([
      api("/api/admin/analytics"),
      api("/api/admin/lessons"),
      api("/api/admin/threads"),
      api("/api/admin/settings"),
      api("/api/admin/drafts"),
      api("/api/admin/sources"),
    ]);
    if (aRes.ok) { state.analytics = aRes.data; renderAnalytics(); }
    if (lRes.ok) { state.lessons = lRes.data.lessons || []; renderLessonsTable(); }
    if (tRes.ok) { state.threads = tRes.data.posts || []; renderThreadsStudio(); }
    if (sRes.ok) { state.settings = sRes.data.settings || {}; renderSettingsForm(); }
    if (dRes.ok) { state.drafts = dRes.data.drafts || []; renderDraftsQueue(); }
    if (srcRes.ok) { state.sources = srcRes.data.sources || []; renderSourcesTable(); }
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
    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.addEventListener("click", () => {
        state.lang = b.dataset.lang;
        localStorage.setItem("learnai_lang", state.lang);
        document.querySelectorAll(".lang-btn").forEach((x) => x.classList.toggle("active", x.dataset.lang === state.lang));
        if (state.analytics) renderAnalytics();
        if (state.members.length) renderMembersTable();
      });
    });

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
      showToast("✅ 已登入 learnaiasiaadmin Super Admin！");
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
        showToast(`✅ 08:00 收集完成：已將 ${d.drafts_queued ?? d.lessons_added} 篇爆款草稿送入「📥 待審批區」，並生成 Threads 推廣文！`);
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
        showToast("✨ 已去除來源並轉化為雙語草稿，送入上方待審批區！");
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
        showToast("✅ 已新增收集來源網站！");
        await refreshAll();
      }
    });

    $("genThreadsBtn").addEventListener("click", async () => {
      const r = await api("/api/admin/threads/generate", { method: "POST", body: "{}" });
      if (r.ok) {
        showToast("🧵 已生成最新熱門 Threads 推廣貼文！");
        await refreshAll();
      }
    });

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
        professions: profs.length ? profs : ["admin_clerk"],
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
        showToast("✅ 教學已儲存並同步至前台！");
        await refreshAll();
      }
    });

    $("memberEditForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = $("editMemberId").value;
      const payload = {
        display_name: $("emName").value.trim(),
        email: $("emEmail").value.trim(),
        date_of_birth: $("emDob").value,
        tier: $("emTier").value,
        profession: $("emProf").value,
        subscription_expires_at: $("emExpires").value,
        daily_reminder: $("emReminder").checked,
      };
      if ($("emPassword").value.trim()) payload.new_password = $("emPassword").value.trim();
      const r = await api(`/api/admin/members/${id}`, { method: "PUT", body: JSON.stringify(payload) });
      if (r.ok) {
        $("memberEditModal").classList.remove("open");
        showToast("✅ 會員資料已更新！");
        await refreshAll();
      }
    });

    $("settingsForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const payload = {
        site_domain: $("set_site_domain").value.trim(),
        stripe_secret_key: $("set_stripe_secret_key").value.trim(),
        stripe_price_id: $("set_stripe_price_id").value.trim(),
        stripe_webhook_secret: $("set_stripe_webhook_secret").value.trim(),
        resend_api_key: $("set_resend_api_key").value.trim(),
        email_from: $("set_email_from").value.trim(),
        hot_threshold: $("set_hot_threshold").value.trim(),
        gemini_api_key: $("set_gemini_api_key").value.trim(),
        daily_draft_limit: $("set_daily_draft_limit").value.trim(),
        threads_user_id: $("set_threads_user_id").value.trim(),
        threads_access_token: $("set_threads_access_token").value.trim(),
        threads_auto_publish: $("set_threads_auto_publish").checked ? "1" : "0",
      };
      const r = await api("/api/admin/settings", { method: "PUT", body: JSON.stringify(payload) });
      if (r.ok) {
        showToast("✅ 全部金流、Email、熱門門檻與 Threads API 設定已儲存！");
        await refreshAll();
      }
    });
  }

  bindEvents();
  checkAuth();
})();
