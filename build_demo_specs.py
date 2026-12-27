#!/usr/bin/env python3
"""
Build tailored 13-second Engineer-Terminal-to-Result video specs for ALL lessons in learnai.db.
Outputs /tmp/demo_specs.json consumed by generate_demo_videos.swift.
"""

import json
import os
import re
import db

TOOL_META = {
    "chatgpt": {"name": "ChatGPT", "cli": "chatgpt", "accent": 0x10B981, "bg1": 0x06201B},
    "claude": {"name": "Claude", "cli": "claude", "accent": 0xF59E0B, "bg1": 0x261508},
    "gemini": {"name": "Gemini", "cli": "gemini", "accent": 0x38BDF8, "bg1": 0x091A33},
    "antigravity": {"name": "Antigravity", "cli": "antigravity", "accent": 0xA78BFA, "bg1": 0x180F33},
    "muse": {"name": "Meta Muse", "cli": "meta-muse", "accent": 0x0EA5E9, "bg1": 0x09142B},
}

# Hand-crafted rich visual payoff data for specific flagship skills so every video feels bespoke
CUSTOM_PAYOFFS = {
    1: {
        "mode": "table",
        "file_title": "learnaiasia.com — excel_reconcile.prompt",
        "cli_args": "--skill excel-reconcile --mode pro",
        "result_header_bad": "⚠️ 套用指令前：混亂銀行明細，人工核對出現 #N/A 錯誤...",
        "result_header_ok": "✅ AI 已生成防呆公式，4 筆帳目自動配對＋標出差額！",
        "window_title": "📊  Monthly_Bank_Reconciliation.xlsx  —  Microsoft 365",
        "formula_bad": "=VLOOKUP(B2, Sheet2!A:C, 3, FALSE)   // #N/A 報錯!",
        "formula_ok": "=IFERROR(XLOOKUP(TRIM(B2), Invoices!A:A, Invoices!C:C), \"⚠️ 未配對\")",
        "cols": ["日期", "銀行摘要 / 發票號", "銀行入帳", "發票應收", "AI 自動對帳狀態"],
        "rows": [
            ["2026/12/1", "2026-12-01", "FPS INV-2041", "INV-2041 · 宏遠貿易", "HK$12,800", "HK$12,800", "✓ 已精準對帳", False],
            ["12-03-26", "2026-12-03", "TRF# INV-2042", "INV-2042 · 星河設計", "HK$8,450", "HK$8,450", "✓ 已精準對帳", False],
            ["2026.12.5", "2026-12-05", "CHQ INV-2043", "INV-2043 · 啟航物流", "HK$4,900", "HK$5,200", "⚠️ 差額 -HK$300", True],
            ["Dec 8", "2026-12-08", "FPS INV-2044", "INV-2044 · 創新科技", "HK$19,600", "HK$19,600", "✓ 已精準對帳", False],
        ],
        "impact": "⏱️ 實測成效：每日省 2 小時對帳 · 零遺漏標出 HK$300 差額！",
        "outro_headline": "2 小時人工對帳 → 30 秒一鍵零失誤",
    },
    6: {
        "mode": "table",
        "file_title": "learnaiasia.com — contract_audit.prompt",
        "cli_args": "--skill contract-risk-scan --pages 50",
        "result_header_bad": "⚠️ 人工翻閱 50 頁英文合約，容易漏睇隱藏自動續約與罰款條款...",
        "result_header_ok": "✅ Claude 10 秒掃描完畢：標出 2 條高危陷阱＋可直接貼上的修改條文！",
        "window_title": "📑  Vendor_Service_Agreement_50p.pdf  —  Claude Risk Scanner",
        "formula_bad": "Scanning 50 pages / 18,400 words...",
        "formula_ok": "RISK_AUDIT(doc, focus=[\"Auto-Renewal\", \"Liability Cap\", \"IP Ownership\"])",
        "cols": ["條款頁數", "風險項目", "原條文隱患", "風險評級", "AI 建議對策"],
        "rows": [
            ["P.12 §4.2", "P.12 §4.2", "90日前無通知自動續約2年", "自動鎖死續約 2 年", "極高危", "高風險", "⚠️ 改為30日書面確認", True],
            ["P.24 §8.1", "P.24 §8.1", "賠償上限無封頂", "無限連帶賠償責任", "極高危", "高風險", "⚠️ 限額為12個月合約費", True],
            ["P.31 §11", "P.31 §11", "付款期 30 日", "標準 Net-30 付款期", "待審核", "安全", "✓ 條款公平可直接簽", False],
            ["P.44 §15", "P.44 §15", "保密協議雙向生效", "雙方對等 NDA 保護", "待審核", "安全", "✓ 符合商業常規", False],
        ],
        "impact": "🛡️ 實測成效：10 分鐘讀透 50 頁合約 · 即刻避開隱藏違約陷阱！",
        "outro_headline": "50 頁合約 10 分鐘抓出所有風險條款",
    },
    10: {
        "mode": "cards3",
        "file_title": "learnaiasia.com — multi_platform_copy.prompt",
        "cli_args": "--skill fab-copywriter --channels ig,fb,xhs",
        "result_header_ok": "🚀 一稿多吃：1 份產品簡介 10 秒自動變身 3 大平台爆款貼文！",
        "cards": [
            {"icon": "📸", "role": "Instagram 輪播貼文", "accent": 0xEC4899, "pt1": "● 痛點首行鉤子＋5 頁分鏡大綱", "pt2": "● 附 8 組精準長尾 Hashtags", "badge": "高收藏率 4:5 格式"},
            {"icon": "📘", "role": "Facebook 互動貼文", "accent": 0x3B82F6, "pt1": "● 真實職場故事自然開場", "pt2": "● 結尾提問引發留言討論演算法", "badge": "零硬銷高互動語氣"},
            {"icon": "📕", "role": "小紅書種草筆記", "accent": 0xEF4444, "pt1": "● 5 組高點擊痛點標題任揀", "pt2": "● Emoji 分點結構＋清單體", "badge": "即複製即出 Post"},
        ],
        "synth_badge": "✨ FAB 賣點自動拆解完成",
        "synth_meta": "1 分鐘產出 3 平台 · 省 90% 改寫時間",
        "synth_title": "Feature（功能）→ Advantage（優勢）→ Benefit（用戶即刻慳到咩時間）",
        "synth_sub": "① 自動適配各平台字數與語氣   ② 徹底去除機械硬銷 AI 味   ③ 同時輸出圖片封面建議文案",
        "synth_tip": "💡 進階用法：貼上你舊嘅高讚貼文範例，AI 會 100% 模仿你專屬品牌口吻寫稿",
        "outro_headline": "1 份簡介 1 分鐘變 4 大平台爆款文",
    },
    13: {
        "mode": "table",
        "file_title": "learnaiasia.com — merge_30_csv.prompt",
        "cli_args": "--skill csv-auto-merger --files 30",
        "result_header_bad": "⚠️ 30 間分店 CSV 欄位名稱不一、編碼亂碼，手動複製貼上做到半夜...",
        "result_header_ok": "✅ ChatGPT Code Interpreter 5 秒自動清洗合併 30 份報表並輸出總表！",
        "window_title": "📈  All_30_Branches_Consolidated_Report.xlsx  —  Auto Merged",
        "formula_bad": "Manual Copy & Paste x 30 files... (Est. 2.5 hrs)",
        "formula_ok": "pd.concat(all_30_csvs).drop_duplicates().to_excel('Master_Report.xlsx')",
        "cols": ["分店編號", "資料狀態", "筆數", "總營業額", "合併結果"],
        "rows": [
            ["BR-01 銅鑼灣", "BR-01 銅鑼灣", "UTF-8 正常", "1,240 筆", "HK$482,100", "HK$482,100", "✓ 已清洗併入", False],
            ["BR-08 尖沙咀", "BR-08 尖沙咀", "Big5 亂碼!", "1,510 筆", "HK$615,400", "HK$615,400", "✓ 自動轉碼修復", False],
            ["BR-19 旺角", "BR-19 旺角", "欄位錯位!", "980 筆", "HK$358,900", "HK$358,900", "✓ 欄位對齊完成", False],
            ["ALL 30間總計", "ALL 30間總計", "重複 14 筆", "34,820 筆", "HK$12.4M", "HK$12.4M", "✓ 去重＋一鍵下載", False],
        ],
        "impact": "🚀 實測成效：免寫一句 Python · 30 份分店報表 5 秒自動合併！",
        "outro_headline": "30 份分店 CSV 報表 5 秒零加班合併",
    },
    22: {
        "mode": "cards3",
        "file_title": "learnaiasia.com — deck_storyboard.prompt",
        "cli_args": "--skill pitch-deck --slides 10 --max-words 35",
        "result_header_ok": "🎯 每頁不超 35 字！ChatGPT 一鍵輸出 10 頁簡報分鏡＋圖表＋逐字講稿",
        "cards": [
            {"icon": "📌", "role": "P.01 痛點結論頁", "accent": 0x10B981, "pt1": "● 標題即結論：每季省 32% 成本", "pt2": "● 建議圖表：對比柱狀圖", "badge": "畫面字數：28 字 ✓"},
            {"icon": "📊", "role": "P.05 方案落地頁", "accent": 0x38BDF8, "pt1": "● 3 步執行時間軸極簡卡片", "pt2": "● 建議圖表：橫向里程碑流程圖", "badge": "畫面字數：31 字 ✓"},
            {"icon": "🎤", "role": "60 秒逐字演講稿", "accent": 0xF59E0B, "pt1": "● 自然口語化過渡句，免照讀", "pt2": "● 標註停頓位與主管 Q&A 預判", "badge": "直接上台講得順 ✓"},
        ],
        "synth_badge": "✨ 10 頁簡報分鏡表一鍵完成",
        "synth_meta": "10 分鐘做出主管點頭提案",
        "synth_title": "告別字海投影片：每頁 1 結論 ＋ 3 短點 ＋ 視覺圖表建議 ＋ 60 秒講稿",
        "synth_sub": "① 大學 FYP 匯報與商業提案皆適用   ② 直接複製貼進 Gamma / Canva / PowerPoint 一鍵排版",
        "synth_tip": "💡 關鍵指令：加上「每頁畫面嚴格不超過 35 字」，立即令簡報質感飆升兩個檔次！",
        "outro_headline": "10 分鐘做出主管點頭的專業簡報分鏡",
    },
    27: {
        "mode": "cards3",
        "file_title": "learnaiasia.com — muse_contemplating.prompt",
        "cli_args": "--mode contemplating --agents 3",
        "result_header_ok": "🧠 Contemplating 模式：3 個獨立 AI 代理平行推演並交叉驗證",
        "cards": [
            {"icon": "📈", "role": "Agent 1 · 增長行銷總監", "accent": 0x10B981, "pt1": "● SEO 指南長尾流量累積高", "pt2": "● 搭配 IG 3 頁輪播驗證痛點", "badge": "建議：65% SEO + 35% IG"},
            {"icon": "💰", "role": "Agent 2 · 財務控制官", "accent": 0xF59E0B, "pt1": "● 全投廣告停課即歸零", "pt2": "● 月費 US$1 需壓低獲客成本", "badge": "警示：單靠廣告難回本"},
            {"icon": "🧐", "role": "Agent 3 · 挑剔目標客", "accent": 0xEC4899, "pt1": "● 唔信硬銷，想先睇免費實戰", "pt2": "● 有即抄 Prompt 先會註冊", "badge": "關鍵：免費 101 問＋試睇"},
        ],
        "synth_badge": "✨ 交叉驗證最終執行方案",
        "synth_meta": "信心指數 94% · 30 天立即可落地",
        "synth_title": "最終配比：HK$5,500 做高搜尋 SEO 教學頁 ＋ HK$2,500 測 3 組 IG 輪播找爆款",
        "synth_sub": "① 第 1 週：上線 10 篇免費長尾教學   ② 第 2-3 週：高收藏題目投小額測試   ③ 第 4 週：只放大回本 > 2x 組合",
        "synth_tip": "💡 關鍵風險緩衝：若第 14 天 IG 單次註冊成本 > HK$12，立即暫停廣告並全數轉投自然 SEO",
        "outro_headline": "3 位 AI 專家平行交叉評審 · 避開決策盲點",
    },
}


def clean_one_line(text: str, max_len: int = 34, strip_prefix: bool = False) -> str:
    s = " ".join((text or "").replace("\r", " ").split())
    if strip_prefix:
        s = re.sub(r"^(?:第\s*\d+\s*[步點項][：:\.\s]*|\d+\s*[\.、\)）]\s*)", "", s).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip("，、：； ") + "…"
    return s


def build_prompt_lines(lesson: dict, cli: str, cli_args: str, accent: int) -> list:
    prompt_raw = (lesson["prompt_zh"] or lesson["summary_zh"] or "").strip()
    raw_lines = [ln.strip() for ln in prompt_raw.splitlines() if ln.strip()]
    steps = json.loads(lesson["steps_zh"] or "[]")

    p1 = clean_one_line(raw_lines[0] if len(raw_lines) > 0 else lesson["summary_zh"], 30)
    p2 = clean_one_line(raw_lines[1] if len(raw_lines) > 1 else (steps[0] if steps else lesson["summary_zh"]), 30)
    p3 = clean_one_line(raw_lines[2] if len(raw_lines) > 2 else (steps[1] if len(steps) > 1 else "自動結構化輸出專業結果"), 30)
    p4 = clean_one_line(raw_lines[3] if len(raw_lines) > 3 else (steps[2] if len(steps) > 2 else "附避坑檢查表與可直接套用格式"), 30)

    return [
        {"prefix": "$", "text": f"{cli} {cli_args}", "prefixHex": accent, "textHex": 0xF8FAFC},
        {"prefix": "role:", "text": f"\"{p1}\"", "prefixHex": 0x38BDF8, "textHex": 0xFDE68A},
        {"prefix": "task:", "text": f"\"{p2}\"", "prefixHex": 0x38BDF8, "textHex": 0xE2E8F0},
        {"prefix": "rule1:", "text": f"\"{p3}\"", "prefixHex": 0xA78BFA, "textHex": 0xCBD5E1},
        {"prefix": "rule2:", "text": f"\"{p4}\"", "prefixHex": 0xA78BFA, "textHex": 0xCBD5E1},
        {"prefix": "run>", "text": "execute_prompt_and_render_result()", "prefixHex": accent, "textHex": 0x6EE7B7},
    ]


def build_generic_cards_spec(lesson: dict, tm: dict) -> dict:
    steps = json.loads(lesson["steps_zh"] or "[]")
    tips = json.loads(lesson["tips_zh"] or "[]")
    s1 = clean_one_line(steps[0] if len(steps) > 0 else "輸入結構化角色與目標", 22, strip_prefix=True)
    s2 = clean_one_line(steps[1] if len(steps) > 1 else "套用核心約束規則防走樣", 22, strip_prefix=True)
    s3 = clean_one_line(steps[2] if len(steps) > 2 else "一鍵生成可直接交付成品", 22, strip_prefix=True)
    s4 = clean_one_line(steps[3] if len(steps) > 3 else (tips[0] if tips else "附避坑細節與二次微調指令"), 22, strip_prefix=True)

    t1 = clean_one_line(tips[0] if len(tips) > 0 else "直接複製站內完整 Prompt 即可見效", 42)
    sum_short = clean_one_line(lesson["summary_zh"], 44)
    title_clean = clean_one_line(lesson["title_zh"], 28)

    return {
        "mode": "cards3",
        "file_title": f"learnaiasia.com — skill_{lesson['id']:02d}_{lesson['ai_tool']}.prompt",
        "cli_args": f"--skill {lesson['topic_key'][:24]} --pro",
        "result_header_ok": f"✨ {tm['name']} 即時完成！3 步直接產出職場／學習成品",
        "cards": [
            {"icon": "①", "role": "步驟 1 · 精準輸入", "accent": tm["accent"], "pt1": f"● {s1}", "pt2": "● 告別空白亂問，一次講清條件", "badge": "結構化輸入 ✓"},
            {"icon": "②", "role": "步驟 2 · AI 深度處理", "accent": 0x38BDF8, "pt1": f"● {s2}", "pt2": f"● {s4}", "badge": "自動防錯避坑 ✓"},
            {"icon": "③", "role": "步驟 3 · 直接交付成品", "accent": 0x10B981, "pt1": f"● {s3}", "pt2": "● 打開文章一鍵複製完整指令", "badge": "即抄即用成品 ✓"},
        ],
        "synth_badge": f"✨ {tm['name']} 實戰成果預覽",
        "synth_meta": f"預計閱讀 {lesson['read_minutes'] or 3} 分鐘 · 立即上手",
        "synth_title": sum_short,
        "synth_sub": f"① 完整結構化步驟拆解   ② 一鍵複製專屬 Prompt 範本   ③ 附避坑提示與相關 YouTube 教學",
        "synth_tip": f"💡 專家提示：{t1}",
        "outro_headline": title_clean,
    }


def main():
    conn = db.get_conn()
    rows = conn.execute("SELECT * FROM lessons ORDER BY id ASC").fetchall()
    conn.close()

    specs = []
    for r in rows:
        lesson = dict(r)
        lid = lesson["id"]
        tool = (lesson["ai_tool"] or "chatgpt").lower()
        tm = TOOL_META.get(tool, TOOL_META["chatgpt"])

        payoff = CUSTOM_PAYOFFS.get(lid) or build_generic_cards_spec(lesson, tm)
        lines = build_prompt_lines(lesson, tm["cli"], payoff["cli_args"], tm["accent"])

        spec = {
            "id": lid,
            "ai_tool": tool,
            "tool_name": tm["name"],
            "accent": tm["accent"],
            "bg1": tm["bg1"],
            "skill_title": clean_one_line(lesson["title_zh"], 34),
            "file_title": payoff["file_title"],
            "lines": lines,
            "mode": payoff["mode"],
            "outro_headline": payoff["outro_headline"],
            "outro_subline": f"Learn AI Asia · {tm['name']} 實戰攻略",
        }
        if payoff["mode"] == "table":
            spec["table"] = {
                "header_bad": payoff["result_header_bad"],
                "header_ok": payoff["result_header_ok"],
                "window_title": payoff["window_title"],
                "formula_bad": payoff["formula_bad"],
                "formula_ok": payoff["formula_ok"],
                "cols": payoff["cols"],
                "rows": payoff["rows"],
                "impact": payoff["impact"],
            }
        else:
            spec["cards3"] = {
                "header_ok": payoff["result_header_ok"],
                "cards": payoff["cards"],
                "synth_badge": payoff["synth_badge"],
                "synth_meta": payoff["synth_meta"],
                "synth_title": payoff["synth_title"],
                "synth_sub": payoff["synth_sub"],
                "synth_tip": payoff["synth_tip"],
            }
        specs.append(spec)

    out_path = "/tmp/demo_specs.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(specs, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(specs)} tailored demo specs -> {out_path}")


if __name__ == "__main__":
    main()
