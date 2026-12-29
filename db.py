import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from zh_convert import to_simplified, to_simplified_list

HKT = timezone(timedelta(hours=8))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("LEARNAI_DB_PATH", os.path.join(BASE_DIR, "learnai.db"))

TIER_LIMITS = {
    "guest": 1,
    "free": 2,
    "subscribed": None,  # Unlimited
}
ARCHIVE_WINDOW_DAYS = 7           # 近 7 日文章對訪客（1篇/日）與免費會員（2篇/日）開放；7 日前歷史精華庫專屬 Pro
FREE_QA_LIFETIME_LIMIT = 1        # 免費會員終身 1 次「客製化 AI 解答」免費體驗
SUBSCRIPTION_TRIAL_USD = 1.00       # 首月試用價（US$4.99 正價套用 US$3.99 一次性 Coupon 後實收 US$1.00）
SUBSCRIPTION_PRICE_USD = 4.99       # 次月起自動續訂正價 US$4.99/月
SUBSCRIPTION_PRICE_HKD = 39.00      # 參考港幣等值（約 HK$39/月）
HOT_SCORE_THRESHOLD = 3200  # Weighted: likes*1 + comments*3 + shares*5
DEEPSEEK_HOT_MAX_RATIO = 0.10  # DeepSeek 最多佔熱門版面 10%


def now_hkt() -> datetime:
    return datetime.now(HKT)


def today_hkt_str() -> str:
    return now_hkt().strftime("%Y-%m-%d")


def is_archive_lesson(published_date: str, window_days: int = ARCHIVE_WINDOW_DAYS) -> bool:
    """Return True if lesson published_date is older than the rolling recent window (Pro Archive Vault)."""
    try:
        pub = datetime.strptime((published_date or "").strip()[:10], "%Y-%m-%d").date()
        return (now_hkt().date() - pub).days >= int(window_days)
    except Exception:
        return False


def now_hkt_iso() -> str:
    return now_hkt().strftime("%Y-%m-%d %H:%M:%S+08:00")


def compute_hot_score(likes: int, comments: int, shares: int) -> int:
    return int((likes or 0) * 1 + (comments or 0) * 3 + (shares or 0) * 5)


def enforce_deepseek_hot_cap(
    conn: sqlite3.Connection,
    max_ratio: float = DEEPSEEK_HOT_MAX_RATIO,
    commit: bool = True,
) -> dict:
    """
    Guarantee DeepSeek lessons never exceed `max_ratio` (default 10%) of the Hot (`is_hot = 1`) section.
    Exact integer bound: ds_hot / (other_hot + ds_hot) <= pct / 100  <=>  ds_hot <= (other_hot * pct) // (100 - pct).
    Excess DeepSeek lessons remain 100% live in All / Life / Work / AI Tools -> DeepSeek, just without `is_hot = 1`.
    """
    pct = max(0, min(99, int(round(max_ratio * 100))))
    other_hot = conn.execute(
        "SELECT COUNT(*) AS c FROM lessons WHERE is_hot = 1 AND LOWER(ai_tool) != 'deepseek'"
    ).fetchone()["c"]
    max_ds = (other_hot * pct) // max(1, 100 - pct) if pct > 0 else 0

    cur_ds = conn.execute(
        """
        SELECT id FROM lessons
        WHERE is_hot = 1 AND LOWER(ai_tool) = 'deepseek'
        ORDER BY hot_score DESC, published_date DESC, id DESC
        """
    ).fetchall()
    cur_ids = [r["id"] for r in cur_ds]
    demoted = 0
    promoted = 0

    if len(cur_ids) > max_ds:
        drop_ids = cur_ids[max_ds:]
        placeholders = ",".join("?" for _ in drop_ids)
        conn.execute(f"UPDATE lessons SET is_hot = 0 WHERE id IN ({placeholders})", drop_ids)
        demoted = len(drop_ids)
    elif len(cur_ids) < max_ds:
        row_th = conn.execute("SELECT value FROM site_settings WHERE key = 'hot_threshold'").fetchone()
        threshold = int((row_th["value"] if row_th and row_th["value"] else HOT_SCORE_THRESHOLD))
        need = max_ds - len(cur_ids)
        elig = conn.execute(
            """
            SELECT id FROM lessons
            WHERE is_hot = 0 AND LOWER(ai_tool) = 'deepseek' AND hot_score >= ?
            ORDER BY hot_score DESC, published_date DESC, id DESC
            LIMIT ?
            """,
            (threshold, need),
        ).fetchall()
        add_ids = [r["id"] for r in elig]
        if add_ids:
            placeholders = ",".join("?" for _ in add_ids)
            conn.execute(f"UPDATE lessons SET is_hot = 1 WHERE id IN ({placeholders})", add_ids)
            promoted = len(add_ids)

    if commit and (demoted or promoted):
        conn.commit()
    final_ds = len(cur_ids) - demoted + promoted
    final_total = other_hot + final_ds
    return {
        "other_hot": other_hot,
        "deepseek_hot": final_ds,
        "total_hot": final_total,
        "max_deepseek_hot": max_ds,
        "demoted": demoted,
        "promoted": promoted,
    }


def get_conn() -> sqlite3.Connection:
    db_dir = os.path.dirname(os.path.abspath(DB_PATH))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def hash_password(password: str, salt: str = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hex = stored_hash.split("$", 1)
    except ValueError:
        return False
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return hmac.compare_digest(dk.hex(), expected_hex)


def calculate_age(dob_str: str) -> int:
    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
        today = now_hkt().date()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    except Exception:
        return 0


def age_bucket(age: int) -> str:
    if age <= 0:
        return "Unknown"
    if age < 18:
        return "<18"
    if age <= 24:
        return "18-24"
    if age <= 34:
        return "25-34"
    if age <= 44:
        return "35-44"
    if age <= 54:
        return "45-54"
    return "55+"


def _ensure_column(cur: sqlite3.Cursor, table: str, column: str, ddl: str):
    cols = {r["name"] for r in cur.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'member', -- 'member' | 'admin'
            tier TEXT NOT NULL DEFAULT 'free',   -- 'free' | 'subscribed'
            profession TEXT NOT NULL DEFAULT 'admin_hr',
            preferred_lang TEXT NOT NULL DEFAULT 'zh',
            daily_reminder INTEGER NOT NULL DEFAULT 1,
            web_push_enabled INTEGER NOT NULL DEFAULT 0,
            subscription_expires_at TEXT,
            stripe_customer_id TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            last_login_at TEXT,
            subscribed_at TEXT
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            is_admin_session INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_key TEXT UNIQUE NOT NULL,
            ai_tool TEXT NOT NULL,          -- 'chatgpt' | 'gemini' | 'antigravity' | 'claude'
            professions TEXT NOT NULL,      -- JSON array of profession slugs
            difficulty TEXT NOT NULL DEFAULT 'beginner',
            published_date TEXT NOT NULL,   -- YYYY-MM-DD (HKT)
            title_zh TEXT NOT NULL,
            title_en TEXT NOT NULL,
            summary_zh TEXT NOT NULL,
            summary_en TEXT NOT NULL,
            steps_zh TEXT NOT NULL,         -- JSON array of step strings
            steps_en TEXT NOT NULL,         -- JSON array of step strings
            prompt_zh TEXT NOT NULL,
            prompt_en TEXT NOT NULL,
            tips_zh TEXT NOT NULL,          -- JSON array of tip strings
            tips_en TEXT NOT NULL,          -- JSON array of tip strings
            cover_image TEXT DEFAULT '',
            source_likes INTEGER NOT NULL DEFAULT 0,
            source_comments INTEGER NOT NULL DEFAULT 0,
            source_shares INTEGER NOT NULL DEFAULT 0,
            hot_score INTEGER NOT NULL DEFAULT 0,
            is_hot INTEGER NOT NULL DEFAULT 0,
            read_minutes INTEGER NOT NULL DEFAULT 3,
            youtube_video_id TEXT DEFAULT '',
            youtube_title_zh TEXT DEFAULT '',
            youtube_title_en TEXT DEFAULT '',
            youtube_channel TEXT DEFAULT '',
            youtube_search_query TEXT DEFAULT '',
            merged_count INTEGER NOT NULL DEFAULT 1,
            view_count INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS daily_reads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_key TEXT NOT NULL,        -- 'user:<id>' or 'guest:<token>'
            actor_type TEXT NOT NULL,       -- 'guest' | 'free' | 'subscribed'
            lesson_id INTEGER NOT NULL,
            read_date_hkt TEXT NOT NULL,    -- YYYY-MM-DD (HKT)
            read_at TEXT NOT NULL,
            UNIQUE(actor_key, lesson_id, read_date_hkt),
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS bookmarks (
            user_id INTEGER NOT NULL,
            lesson_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (user_id, lesson_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS subscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plan_name TEXT NOT NULL DEFAULT 'Pro Monthly (首月 US$1 試用，次月起 US$4.99)',
            amount_usd REAL NOT NULL DEFAULT 1.00,
            amount_hkd REAL NOT NULL DEFAULT 8.00,
            status TEXT NOT NULL DEFAULT 'active',
            payment_method TEXT NOT NULL DEFAULT 'stripe_card',
            reference_code TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            next_billing_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS payment_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            method TEXT NOT NULL,           -- 'fps' | 'payme'
            amount_hkd REAL NOT NULL DEFAULT 8.00,
            reference_note TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending', -- 'pending' | 'approved' | 'rejected'
            admin_note TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            reviewed_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS threads_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER,
            scheduled_date_hkt TEXT NOT NULL,
            caption_zh TEXT NOT NULL,
            caption_en TEXT NOT NULL,
            cover_image TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'draft', -- 'draft' | 'published' | 'failed'
            threads_permalink TEXT DEFAULT '',
            threads_container_id TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            published_at TEXT,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS site_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sync_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_date_hkt TEXT NOT NULL,
            triggered_by TEXT NOT NULL,
            lessons_added INTEGER NOT NULL DEFAULT 0,
            lessons_merged INTEGER NOT NULL DEFAULT 0,
            reminders_queued INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'success',
            notes TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS reminder_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reminder_date_hkt TEXT NOT NULL,
            lesson_count INTEGER NOT NULL DEFAULT 0,
            channel TEXT NOT NULL DEFAULT 'in_app_email_push',
            email_status TEXT NOT NULL DEFAULT 'queued',
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, reminder_date_hkt),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS guest_visits (
            guest_token TEXT NOT NULL,
            visit_date_hkt TEXT NOT NULL,
            first_seen_at TEXT NOT NULL,
            PRIMARY KEY (guest_token, visit_date_hkt)
        );

        CREATE TABLE IF NOT EXISTS content_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            region TEXT NOT NULL,          -- 'global' | 'japan' | 'hk_tw' | 'cn'
            name TEXT NOT NULL,
            feed_type TEXT NOT NULL,       -- 'json_api' | 'rss' | 'search' | 'manual_paste'
            feed_url TEXT DEFAULT '',
            focus_note TEXT DEFAULT '',
            enabled INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS draft_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_key TEXT NOT NULL,
            ai_tool TEXT NOT NULL,
            professions TEXT NOT NULL,
            difficulty TEXT NOT NULL DEFAULT 'beginner',
            title_zh TEXT NOT NULL,
            title_en TEXT NOT NULL,
            summary_zh TEXT NOT NULL,
            summary_en TEXT NOT NULL,
            steps_zh TEXT NOT NULL,
            steps_en TEXT NOT NULL,
            prompt_zh TEXT NOT NULL,
            prompt_en TEXT NOT NULL,
            tips_zh TEXT NOT NULL,
            tips_en TEXT NOT NULL,
            cover_image TEXT DEFAULT '',
            source_likes INTEGER NOT NULL DEFAULT 0,
            source_comments INTEGER NOT NULL DEFAULT 0,
            source_shares INTEGER NOT NULL DEFAULT 0,
            hot_score INTEGER NOT NULL DEFAULT 0,
            is_hot INTEGER NOT NULL DEFAULT 0,
            youtube_video_id TEXT DEFAULT '',
            youtube_title_zh TEXT DEFAULT '',
            youtube_title_en TEXT DEFAULT '',
            youtube_channel TEXT DEFAULT '',
            youtube_search_query TEXT DEFAULT '',
            internal_origin TEXT DEFAULT '', -- Admin-only internal audit label; NEVER copied to public lessons!
            will_merge_with TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'pending', -- 'pending' | 'approved' | 'rejected'
            collected_date_hkt TEXT NOT NULL,
            created_at TEXT NOT NULL,
            reviewed_at TEXT
        );

        CREATE TABLE IF NOT EXISTS custom_qa_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ask_date_hkt TEXT NOT NULL,
            lang TEXT NOT NULL DEFAULT 'zh',
            target_tool TEXT NOT NULL DEFAULT 'auto',
            question_text TEXT NOT NULL,
            has_image INTEGER NOT NULL DEFAULT 0,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            steps_json TEXT NOT NULL,
            prompt_text TEXT NOT NULL,
            tips_json TEXT NOT NULL,
            related_lessons_json TEXT NOT NULL DEFAULT '[]',
            used_web_search INTEGER NOT NULL DEFAULT 0,
            model_used TEXT NOT NULL DEFAULT 'local_rag',
            promoted_draft_id INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS page_visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_key TEXT NOT NULL,
            visit_date_hkt TEXT NOT NULL,
            path TEXT NOT NULL DEFAULT '/',
            source_channel TEXT NOT NULL DEFAULT 'direct',
            referrer_host TEXT DEFAULT '',
            referrer_url TEXT DEFAULT '',
            utm_source TEXT DEFAULT '',
            utm_medium TEXT DEFAULT '',
            utm_campaign TEXT DEFAULT '',
            device_type TEXT DEFAULT 'desktop',
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_page_visits_date ON page_visits(visit_date_hkt);
        CREATE INDEX IF NOT EXISTS idx_page_visits_channel ON page_visits(source_channel);

        CREATE TABLE IF NOT EXISTS threads_harvested_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_channel TEXT NOT NULL,
            external_hash TEXT UNIQUE NOT NULL,
            raw_question_anonymized TEXT NOT NULL,
            detected_tool TEXT NOT NULL DEFAULT 'chatgpt',
            detected_professions TEXT NOT NULL DEFAULT '["other"]',
            engagement_score INTEGER NOT NULL DEFAULT 1100,
            status TEXT NOT NULL DEFAULT 'published',
            lesson_id INTEGER DEFAULT 0,
            draft_id INTEGER DEFAULT 0,
            harvested_date_hkt TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_thq_date ON threads_harvested_questions(harvested_date_hkt);

        CREATE TABLE IF NOT EXISTS automation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_date_hkt TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT NOT NULL,
            target_label TEXT DEFAULT '',
            summary TEXT NOT NULL,
            detail TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_autologs_date ON automation_logs(event_date_hkt);
        CREATE INDEX IF NOT EXISTS idx_autologs_status ON automation_logs(status);

        CREATE TABLE IF NOT EXISTS lesson_clicks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_id INTEGER NOT NULL,
            actor_key TEXT NOT NULL,
            click_date_hkt TEXT NOT NULL,
            source_context TEXT NOT NULL DEFAULT 'card',
            unlocked INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_lclicks_lesson_date ON lesson_clicks(lesson_id, click_date_hkt);
        CREATE INDEX IF NOT EXISTS idx_lclicks_date ON lesson_clicks(click_date_hkt);
        """
    )

    # Migrate existing tables safely if upgrading from an older learnai.db
    _ensure_column(cur, "users", "web_push_enabled", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "users", "subscription_expires_at", "TEXT")
    _ensure_column(cur, "users", "stripe_customer_id", "TEXT DEFAULT ''")
    _ensure_column(cur, "lessons", "cover_image", "TEXT DEFAULT ''")
    _ensure_column(cur, "lessons", "source_likes", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "lessons", "source_comments", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "lessons", "source_shares", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "lessons", "hot_score", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "lessons", "is_hot", "INTEGER NOT NULL DEFAULT 0")
    _ensure_column(cur, "lessons", "read_minutes", "INTEGER NOT NULL DEFAULT 3")
    _ensure_column(cur, "lessons", "content_track", "TEXT NOT NULL DEFAULT 'work'")
    _ensure_column(cur, "lessons", "click_count", "INTEGER NOT NULL DEFAULT 0")
    cur.execute("UPDATE lessons SET click_count = view_count WHERE click_count = 0 AND view_count > 0")
    _ensure_column(cur, "draft_lessons", "content_track", "TEXT NOT NULL DEFAULT 'work'")
    _ensure_column(cur, "subscriptions", "amount_hkd", "REAL NOT NULL DEFAULT 8.00")
    _ensure_column(cur, "subscriptions", "reference_code", "TEXT DEFAULT ''")
    _ensure_column(cur, "reminder_logs", "email_status", "TEXT NOT NULL DEFAULT 'queued'")
    _ensure_column(cur, "threads_posts", "threads_reply_zh", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "threads_reply_en", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "threads_topic_tag", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_caption_zh", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_caption_en", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_alt_text_zh", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_alt_text_en", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_slides_json", "TEXT DEFAULT '[]'")
    _ensure_column(cur, "threads_posts", "ig_status", "TEXT NOT NULL DEFAULT 'draft'")
    _ensure_column(cur, "threads_posts", "ig_media_id", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_permalink", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "ig_published_at", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "threads_en_status", "TEXT NOT NULL DEFAULT 'draft'")
    _ensure_column(cur, "threads_posts", "threads_en_container_id", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "threads_en_permalink", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "threads_en_published_at", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "xhs_title", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "xhs_caption", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "xhs_tags", "TEXT DEFAULT ''")
    _ensure_column(cur, "threads_posts", "xhs_slides_json", "TEXT DEFAULT '[]'")
    _ensure_column(cur, "page_visits", "country_code", "TEXT NOT NULL DEFAULT 'UNKNOWN'")
    _ensure_column(cur, "page_visits", "region_group", "TEXT NOT NULL DEFAULT 'other'")
    _ensure_column(cur, "page_visits", "landing_lang", "TEXT NOT NULL DEFAULT 'zh'")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_page_visits_country ON page_visits(country_code)")

    # Migrate legacy default admin email `admin@learnai.com` -> `admin@learnaiasia.com`
    cur.execute("SELECT id FROM users WHERE lower(email) = 'admin@learnaiasia.com' LIMIT 1")
    has_new_admin_email = cur.fetchone()
    if not has_new_admin_email:
        cur.execute("SELECT id FROM users WHERE lower(email) = 'admin@learnai.com' LIMIT 1")
        legacy_admin_row = cur.fetchone()
        if legacy_admin_row:
            cur.execute(
                "UPDATE users SET email = 'admin@learnaiasia.com', password_hash = ?, role = 'admin', tier = 'subscribed', subscription_expires_at = COALESCE(subscription_expires_at, '2099-12-31') WHERE id = ?",
                (hash_password("Zxcvbnm19283746%"), legacy_admin_row[0]),
            )

    # Default admin accounts (Super Admin `admin` + email login `admin@learnaiasia.com`)
    default_admins = [
        ("admin", "Super Admin", "1990-01-01", "Zxcvbnm19283746%"),
        ("admin@learnaiasia.com", "Learn AI Asia Admin", "1990-05-15", "Zxcvbnm19283746%"),
    ]
    for admin_id, admin_name, admin_dob, admin_pw in default_admins:
        cur.execute("SELECT id, password_hash FROM users WHERE lower(email) = lower(?) LIMIT 1", (admin_id,))
        existing_admin = cur.fetchone()
        if not existing_admin:
            cur.execute(
                """
                INSERT INTO users (
                    email, display_name, date_of_birth, password_hash,
                    role, tier, profession, preferred_lang, daily_reminder, created_at, subscription_expires_at
                ) VALUES (?, ?, ?, ?, 'admin', 'subscribed', 'it_eng', 'zh', 1, ?, '2099-12-31')
                """,
                (admin_id, admin_name, admin_dob, hash_password(admin_pw), now_hkt_iso()),
            )
        elif admin_id == "admin@learnaiasia.com" and verify_password("AdminLearnAI2026!", existing_admin[1]):
            cur.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(admin_pw), existing_admin[0]))

    # Default site settings (editable in learnaiadmin)
    default_settings = {
        "site_name": "Learn AI Asia",
        "site_domain": "https://learnaiasia.com",
        "price_hkd": "39",
        "price_usd": "4.99",
        "trial_price_usd": "1",
        "stripe_publishable_key": os.environ.get("STRIPE_PUBLISHABLE_KEY", ""),
        "stripe_secret_key": os.environ.get("STRIPE_SECRET_KEY", ""),
        # 新的月費正價（US$4.99/月）與首月一次性折扣 Coupon（減 US$3.99，令首月實收 US$1.00）
        "stripe_monthly_price_id": os.environ.get("STRIPE_MONTHLY_PRICE_ID", ""),
        "stripe_first_month_coupon_id": os.environ.get("STRIPE_FIRST_MONTH_COUPON_ID", ""),
        # 保留舊欄位作向後兼容，Checkout 優先讀取 STRIPE_MONTHLY_PRICE_ID
        "stripe_price_id": os.environ.get("STRIPE_PRICE_ID", ""),
        "stripe_webhook_secret": os.environ.get("STRIPE_WEBHOOK_SECRET", ""),
        "resend_api_key": os.environ.get("RESEND_API_KEY", ""),
        "email_from": "Learn AI Asia Daily <daily@learnaiasia.com>",
        "threads_user_id": os.environ.get("THREADS_USER_ID", ""),
        "threads_access_token": os.environ.get("THREADS_ACCESS_TOKEN", ""),
        "threads_auto_publish": "1",
        "threads_en_auto_publish": "1",
        "ig_user_id": os.environ.get("IG_USER_ID", ""),
        "ig_access_token": os.environ.get("IG_ACCESS_TOKEN", ""),
        "ig_auto_publish": "1",
        "hot_threshold": str(HOT_SCORE_THRESHOLD),
        "gemini_api_key": os.environ.get("GEMINI_API_KEY", ""),
        "daily_draft_limit": "3",
        "auto_publish_daily_lessons": "1",
        "threads_harvest_enabled": "1",
        "threads_harvest_keywords": "日本自由行 行程 求救,理財 儲錢 記帳 點做,信用卡 回贈 比較,租屋 合約 伏位,減脂 餐單 煮食,買機票 酒店 格價,生活 煩惱 AI 點幫",
        "threads_harvest_daily_limit": "2",
        "qa_pro_daily_limit": "10",
        "qa_enable_google_search": "1",
    }
    now_iso = now_hkt_iso()
    for k, v in default_settings.items():
        cur.execute(
            "INSERT OR IGNORE INTO site_settings (key, value, updated_at) VALUES (?, ?, ?)",
            (k, v, now_iso),
        )

    # Seed Golden Multi-Region Sources (Admin-only config; strictly hidden from public site)
    golden_sources = [
        ("reddit_ai", "global", "Reddit (r/ChatGPTPro, r/ClaudeAI, r/Accounting)", "json_api", "https://www.reddit.com/r/ChatGPTPro/top.json?t=day&limit=5", "實戰指令、Excel 與工程師技巧"),
        ("hacker_news", "global", "Hacker News (AI / Claude / Antigravity)", "json_api", "https://hn.algolia.com/api/v1/search_by_date?query=Claude+OR+Gemini+OR+ChatGPT&tags=story", "工程師深度工作流與工具評測"),
        ("youtube_ai", "global", "YouTube 頂尖 AI 教學頻道", "rss", "https://www.youtube.com/results?search_query=ChatGPT+Claude+Gemini+tutorial", "配對實操教學影片（Leila Gharani / Jeff Su 等）"),
        ("official_docs", "global", "官方指南 (OpenAI / Anthropic / Google Antigravity)", "rss", "https://blog.google/products/workspace/rss/", "第一手官方功能與 Prompt Library"),
        ("japan_note", "japan", "日本 note.com (#生成AI / #ChatGPT / #Claude)", "rss", "https://note.com/hashtag/%E7%94%9F%E6%88%90AI/rss", "極細緻步驟拆解與職場應用"),
        ("japan_zenn", "japan", "日本 Zenn.dev (AI / LLM 技術筆記)", "rss", "https://zenn.dev/topics/ai/feed", "工程師與學生高質量實測筆記"),
        ("hk_lihkg", "hk_tw", "香港 LIHKG 連登（科技／職場板）", "search", "", "香港打工仔實用貼地 AI 討論"),
        ("hk_threads", "hk_tw", "香港／台灣 Threads AI 職場圈", "search", "", "即時高互動短技巧與爆款 Prompt"),
        ("tw_dcard", "hk_tw", "台灣 Dcard（大學生／職場新鮮人）", "search", "", "大學生論文、溫書與簡報 AI 實戰"),
        ("tw_vocus", "hk_tw", "台灣方格子 vocus.cc / 數位時代", "rss", "https://www.bnext.com.tw/rss", "繁體中文深度職場與商業 AI 教學"),
        ("cn_xhs", "cn", "小紅書（職場／會計／行銷／學生）", "manual_paste", "", "高讚高收藏圖文指令與效率神器"),
        ("cn_zhihu", "cn", "知乎（AI 深度攻略與實測）", "search", "", "結構化長文教學與對比評測"),
        ("substack_mollick", "global", "Substack: One Useful Thing (Ethan Mollick)", "rss", "https://www.oneusefulthing.org/feed", "賓大教授職場、教育與學生 AI 實測天花板"),
        ("blog_simonw", "global", "Simon Willison's Weblog (AI / Claude / Gemini)", "rss", "https://simonwillison.net/atom/everything/", "工程師與 Agentic Workflow 一手實戰筆記"),
        ("substack_bensbites", "global", "Substack: Ben's Bites (AI 每日精選)", "rss", "https://www.bensbites.com/feed", "每日最高信噪比 AI 應用技巧與工具速報"),
        ("rss_openai_news", "global", "OpenAI News & Guides RSS", "rss", "https://openai.com/news/rss.xml", "ChatGPT 官方最新功能與實戰教學"),
        ("reddit_deepseek", "global", "Reddit (r/DeepSeek 實戰與生活應用)", "json_api", "https://www.reddit.com/r/DeepSeek/top.json?t=day&limit=5", "DeepSeek R1/V3 生活推理、省錢規劃與職場實操技巧"),
    ]
    for code, region, name, ftype, furl, fnote in golden_sources:
        cur.execute(
            """
            INSERT OR IGNORE INTO content_sources (code, region, name, feed_type, feed_url, focus_note, enabled, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (code, region, name, ftype, furl, fnote, now_iso),
        )

    # Normalize any legacy profession slugs in lessons & users so filters always match JobsDB categories
    legacy_prof_map = {
        "accounting": "accounting_fin",
        "banking_fin": "accounting_fin",
        "admin_clerk": "admin_hr",
        "business_hr": "mgmt_consult",
        "engineer": "it_eng",
        "marketing": "mkt_sales",
        "sales_mkt": "mkt_sales",
        "design": "design_media",
        "ops_logistics": "ops_property",
        "healthcare_pro": "healthcare",
    }
    for old_slug, new_slug in legacy_prof_map.items():
        cur.execute("UPDATE users SET profession = ? WHERE profession = ?", (new_slug, old_slug))
    for row in cur.execute("SELECT id, professions FROM lessons").fetchall():
        try:
            profs = json.loads(row[1] or "[]")
        except Exception:
            continue
        mapped = []
        changed = False
        for p in profs:
            np = legacy_prof_map.get(p, p)
            if np != p:
                changed = True
            if np not in mapped:
                mapped.append(np)
        if changed:
            cur.execute("UPDATE lessons SET professions = ? WHERE id = ?", (json.dumps(mapped), row[0]))

    # Auto-classify existing lessons into 'life' (日常/旅遊/理財/生活) vs 'work' (返工/職場/學習)
    for lrow in cur.execute("SELECT id, topic_key, title_zh, summary_zh, content_track FROM lessons").fetchall():
        auto_track = classify_content_track(lrow[1], lrow[2], lrow[3])
        if lrow[4] != auto_track and (not lrow[4] or lrow[1].startswith("life-")):
            cur.execute("UPDATE lessons SET content_track = ? WHERE id = ?", (auto_track, lrow[0]))

    # Ensure Free members never have Pro-only daily 08:00 reminders enabled
    cur.execute("UPDATE users SET daily_reminder = 0, web_push_enabled = 0 WHERE role = 'member' AND tier = 'free'")

    conn.commit()
    conn.close()


ENV_FALLBACK_KEYS = {
    "stripe_publishable_key": "STRIPE_PUBLISHABLE_KEY",
    "stripe_secret_key": "STRIPE_SECRET_KEY",
    "stripe_monthly_price_id": "STRIPE_MONTHLY_PRICE_ID",
    "stripe_first_month_coupon_id": "STRIPE_FIRST_MONTH_COUPON_ID",
    "stripe_price_id": "STRIPE_PRICE_ID",
    "stripe_webhook_secret": "STRIPE_WEBHOOK_SECRET",
    "resend_api_key": "RESEND_API_KEY",
    "threads_user_id": "THREADS_USER_ID",
    "threads_access_token": "THREADS_ACCESS_TOKEN",
    "ig_user_id": "IG_USER_ID",
    "ig_access_token": "IG_ACCESS_TOKEN",
    "gemini_api_key": "GEMINI_API_KEY",
}


def classify_content_track(topic_key: str = "", title_zh: str = "", summary_zh: str = "", explicit_track: str = "") -> str:
    """Auto-classify any post into 'life' (生活：真人日常/旅遊/理財/消費/煮食/租屋) or 'work' (返工：職場/效率/學習)."""
    exp = explicit_track.strip().lower() if isinstance(explicit_track, str) else ""
    if exp in ("life", "work"):
        return exp
    tk = (topic_key or "").strip().lower()
    if tk.startswith("life-"):
        return "life"
    blob = f"{tk} {title_zh or ''} {summary_zh or ''}".lower()
    life_keywords = (
        "自由行", "旅遊", "行程", "機票", "酒店", "月光族", "個人理財", "儲錢", "儲蓄", "信用卡",
        "租屋", "租約", "雪櫃", "食譜", "煮食", "減脂", "買餸", "開飯", "家電", "抽濕機",
        "吸塵機", "格價", "智商稅", "日常煩惱", "日常生活", "生活大小事", "whatsapp、ig 與日曆",
        "travel", "itinerary", "personal finance", "tenancy", "fridge", "recipe", "meal prep", "appliance",
    )
    if any(k in blob for k in life_keywords):
        return "life"
    return "work"


def get_settings(conn: sqlite3.Connection) -> dict:
    rows = conn.execute("SELECT key, value FROM site_settings").fetchall()
    out = {r["key"]: r["value"] for r in rows}
    # If a secret/ID is blank in SQLite, automatically fall back to Render / system env vars
    for setting_key, env_name in ENV_FALLBACK_KEYS.items():
        if not (out.get(setting_key) or "").strip():
            env_val = (os.environ.get(env_name) or "").strip()
            if env_val:
                out[setting_key] = env_val
    return out


def update_settings(conn: sqlite3.Connection, updates: dict):
    now_iso = now_hkt_iso()
    for k, v in updates.items():
        conn.execute(
            """
            INSERT INTO site_settings (key, value, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
            """,
            (str(k), "" if v is None else str(v), now_iso),
        )
    conn.commit()


_COVER_STEP_RULES = [
    (re.compile(r"截圖|截图|圖片|图片|拍照|相片|收據|收据|image|screenshot|photo|receipt", re.I), "匯入圖片", "LOAD IMAGE"),
    (re.compile(r"excel|csv|表格|報表|报表|數據|数据|對帳|对账|開支|开支|預算|预算|記帳|记账|sheet|data|budget|ledger", re.I), "整理數據", "CLEAN DATA"),
    (re.compile(r"行程|路線|路线|旅遊|旅游|景點|景点|交通|trip|route|travel|itinerary", re.I), "規劃路線", "MAP ROUTE"),
    (re.compile(r"合約|合约|條款|条款|風險|风险|法務|法务|違約|违约|contract|clause|risk|audit", re.I), "審查風險", "AUDIT RISK"),
    (re.compile(r"sql|查詢|查询|資料庫|数据库|索引|schema|query", re.I), "生成查詢", "BUILD SQL"),
    (re.compile(r"測試|测试|bug|除錯|除错|重構|重构|驗證|验证|驗收|验收|test|debug|refactor|verify", re.I), "自動測試", "AUTO TEST"),
    (re.compile(r"原型|ui|設計|设计|介面|界面|版面|簡報|简报|投影片|slide|deck|prototype|layout", re.I), "生成介面", "BUILD UI"),
    (re.compile(r"語音|语音|口述|逐字稿|會議|会议|錄音|录音|voice|transcript|meeting", re.I), "整理重點", "DISTILL"),
    (re.compile(r"電郵|电邮|信件|催款|回覆|回复|語氣|语气|寫作|写作|批改|email|mail|tone|write|draft", re.I), "優化文案", "REFINE COPY"),
    (re.compile(r"pdf|手冊|手册|文件|頁碼|页码|資料|资料|背景|規格|规格|doc|policy|context|spec", re.I), "輸入資料", "INPUT SPEC"),
    (re.compile(r"指令|prompt|公式|角色|範本|范本|規則|规则|skill|rule|formula", re.I), "套用指令", "RUN PROMPT"),
    (re.compile(r"自動|自动|排程|代理|串聯|串联|沙盒|api|agent|automate|sync|sandbox|workflow", re.I), "自動執行", "AUTO FLOW"),
    (re.compile(r"圖表|图表|趨勢|趋势|對比|对比|分析|比較|比较|格價|格价|chart|insight|compare|swot", re.I), "拆解分析", "ANALYZE"),
    (re.compile(r"測驗|测验|溫習|温习|複習|复习|記憶|记忆|錯題|错题|quiz|flashcard|study|recall", re.I), "生成測驗", "BUILD QUIZ"),
    (re.compile(r"匯出|导出|輸出|输出|複製|复制|檢查|检查|完成|落地|清單|清单|export|output|checklist|deliver|ship", re.I), "輸出成品", "EXPORT"),
]


def _short_cover_steps(steps_list: list, is_en: bool = False) -> list:
    """Distill crisp 3-4 char complete action labels for ArticleCover right-side 01-03 schematic."""
    fb_zh = ["輸入需求", "結構處理", "輸出成品"]
    fb_en = ["INPUT SPEC", "AI PROCESS", "OUTPUT"]
    out = []
    used = set()
    for idx in range(3):
        raw = str(steps_list[idx] if (steps_list and idx < len(steps_list)) else "").strip()
        picked = ""
        for pat, zh_lbl, en_lbl in _COVER_STEP_RULES:
            if pat.search(raw):
                cand = en_lbl if is_en else zh_lbl
                if cand not in used:
                    picked = cand
                    break
        if not picked:
            picked = fb_en[idx] if is_en else fb_zh[idx]
        used.add(picked)
        out.append(picked)
    return out


def serialize_lesson(
    row: sqlite3.Row,
    locked: bool = False,
    is_bookmarked: bool = False,
    hot_locked: bool = False,
    archive_locked: bool = False,
) -> dict:
    """Serialize a lesson for public API. Never exposes any external forum/source URLs."""
    professions = json.loads(row["professions"]) if row["professions"] else []
    raw_steps_zh = json.loads(row["steps_zh"]) if row["steps_zh"] else []
    raw_steps_en = json.loads(row["steps_en"]) if row["steps_en"] else []
    is_archive = is_archive_lesson(row["published_date"])
    has_prompt = bool((row["prompt_zh"] or row["prompt_en"] or "").strip())
    cover_steps_zh = _short_cover_steps(raw_steps_zh, is_en=False)
    cover_steps_en = _short_cover_steps(raw_steps_en, is_en=True)
    raw_cover = row["cover_image"] or f"/static/covers/zh/{row['topic_key']}.svg"
    if raw_cover.startswith("/static/covers/") and not raw_cover.startswith(("/static/covers/zh/", "/static/covers/sc/", "/static/covers/en/")):
        fname = raw_cover[len("/static/covers/"):]
        cover_zh = f"/static/covers/zh/{fname}"
        cover_sc = f"/static/covers/sc/{fname}"
        cover_en = f"/static/covers/en/{fname}"
    else:
        cover_zh = raw_cover.replace("/static/covers/en/", "/static/covers/zh/").replace("/static/covers/sc/", "/static/covers/zh/")
        cover_sc = cover_zh.replace("/static/covers/zh/", "/static/covers/sc/")
        cover_en = cover_zh.replace("/static/covers/zh/", "/static/covers/en/")

    demo_rel = f"/static/demos/lesson-{row['id']}-demo.mp4"
    has_demo = os.path.isfile(os.path.join(BASE_DIR, "static", "demos", f"lesson-{row['id']}-demo.mp4"))

    base = {
        "id": row["id"],
        "topic_key": row["topic_key"],
        "ai_tool": row["ai_tool"],
        "content_track": row["content_track"] if "content_track" in row.keys() and row["content_track"] else classify_content_track(row["topic_key"], row["title_zh"], row["summary_zh"]),
        "professions": professions,
        "difficulty": row["difficulty"],
        "published_date": row["published_date"],
        "title_zh": row["title_zh"],
        "title_sc": to_simplified(row["title_zh"]),
        "title_en": row["title_en"],
        "summary_zh": row["summary_zh"],
        "summary_sc": to_simplified(row["summary_zh"]),
        "summary_en": row["summary_en"],
        "cover_image": cover_zh,
        "cover_image_zh": cover_zh,
        "cover_image_sc": cover_sc,
        "cover_image_en": cover_en,
        "cover_steps_zh": cover_steps_zh,
        "cover_steps_sc": to_simplified_list(cover_steps_zh),
        "cover_steps_en": cover_steps_en,
        "demo_video": demo_rel if has_demo else "",
        "has_demo_video": has_demo,
        "source_likes": row["source_likes"],
        "source_comments": row["source_comments"],
        "source_shares": row["source_shares"],
        "hot_score": row["hot_score"],
        "is_hot": bool(row["is_hot"]),
        "read_minutes": row["read_minutes"] or 3,
        "merged_count": row["merged_count"],
        "view_count": row["view_count"],
        "has_youtube": bool(row["youtube_video_id"] or row["youtube_search_query"]),
        "is_bookmarked": is_bookmarked,
        "is_archive": is_archive,
        "archive_locked": archive_locked,
        "step_count": len(raw_steps_zh) or len(raw_steps_en),
        "has_prompt": has_prompt,
        "locked": locked,
        "hot_locked": hot_locked,
    }
    if not locked and not hot_locked and not archive_locked:
        steps_zh = json.loads(row["steps_zh"]) if row["steps_zh"] else []
        tips_zh = json.loads(row["tips_zh"]) if row["tips_zh"] else []
        yt_zh = row["youtube_title_zh"] or ""
        base.update(
            {
                "steps_zh": steps_zh,
                "steps_sc": to_simplified_list(steps_zh),
                "steps_en": json.loads(row["steps_en"]) if row["steps_en"] else [],
                "prompt_zh": row["prompt_zh"],
                "prompt_sc": to_simplified(row["prompt_zh"]),
                "prompt_en": row["prompt_en"],
                "tips_zh": tips_zh,
                "tips_sc": to_simplified_list(tips_zh),
                "tips_en": json.loads(row["tips_en"]) if row["tips_en"] else [],
                "youtube_video_id": row["youtube_video_id"] or "",
                "youtube_title_zh": yt_zh,
                "youtube_title_sc": to_simplified(yt_zh),
                "youtube_title_en": row["youtube_title_en"] or "",
                "youtube_channel": row["youtube_channel"] or "",
                "youtube_search_query": row["youtube_search_query"] or "",
            }
        )
    return base


def get_quota_status(conn: sqlite3.Connection, actor_key: str, tier: str) -> dict:
    today = today_hkt_str()
    rows = conn.execute(
        "SELECT lesson_id FROM daily_reads WHERE actor_key = ? AND read_date_hkt = ?",
        (actor_key, today),
    ).fetchall()
    unlocked_ids = [r["lesson_id"] for r in rows]
    limit = TIER_LIMITS.get(tier, 1)
    return {
        "tier": tier,
        "date_hkt": today,
        "limit": limit,
        "used": len(unlocked_ids),
        "remaining": None if limit is None else max(0, limit - len(unlocked_ids)),
        "unlocked_lesson_ids": unlocked_ids,
    }


def record_lesson_click(
    conn: sqlite3.Connection,
    actor_key: str,
    lesson_id: int,
    unlocked: bool = True,
    source_context: str = "card",
):
    """Record every real human click on a lesson (card open, deep-link visit, or paywall/hot-gate tap)."""
    try:
        conn.execute("UPDATE lessons SET click_count = COALESCE(click_count, 0) + 1 WHERE id = ?", (lesson_id,))
        conn.execute(
            """
            INSERT INTO lesson_clicks (lesson_id, actor_key, click_date_hkt, source_context, unlocked, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                int(lesson_id),
                (actor_key or "guest:anon")[:80],
                today_hkt_str(),
                (source_context or "card")[:30],
                1 if unlocked else 0,
                now_hkt_iso(),
            ),
        )
        conn.commit()
    except Exception:
        pass


def record_lesson_read(conn: sqlite3.Connection, actor_key: str, tier: str, lesson_id: int) -> tuple[bool, dict]:
    """Check tier quota and unlock lesson if allowed. Returns (allowed, quota_status)."""
    quota = get_quota_status(conn, actor_key, tier)
    today = today_hkt_str()

    if tier == "subscribed" or lesson_id in quota["unlocked_lesson_ids"]:
        if lesson_id not in quota["unlocked_lesson_ids"]:
            conn.execute(
                """
                INSERT OR IGNORE INTO daily_reads (actor_key, actor_type, lesson_id, read_date_hkt, read_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (actor_key, tier, lesson_id, today, now_hkt_iso()),
            )
            conn.execute("UPDATE lessons SET view_count = view_count + 1 WHERE id = ?", (lesson_id,))
            conn.commit()
        return True, get_quota_status(conn, actor_key, tier)

    limit = TIER_LIMITS[tier]
    if quota["used"] >= limit:
        return False, quota

    conn.execute(
        """
        INSERT OR IGNORE INTO daily_reads (actor_key, actor_type, lesson_id, read_date_hkt, read_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (actor_key, tier, lesson_id, today, now_hkt_iso()),
    )
    conn.execute("UPDATE lessons SET view_count = view_count + 1 WHERE id = ?", (lesson_id,))
    conn.commit()
    return True, get_quota_status(conn, actor_key, tier)


def classify_traffic_source(referer: str = "", utm_source: str = "", utm_medium: str = "") -> tuple[str, str]:
    """Classify where a visitor clicked in from using UTM tags first, then HTTP Referer host."""
    from urllib.parse import urlparse

    src = (utm_source or "").strip().lower()
    med = (utm_medium or "").strip().lower()
    ref_host = ""
    if referer:
        try:
            ref_host = (urlparse(referer).hostname or "").lower().lstrip("www.")
        except Exception:
            ref_host = ""

    # 1. Explicit UTM source attribution (most accurate for Threads / IG / Email / Campaigns)
    if src:
        if "thread" in src:
            return "threads", ref_host or "threads.net"
        if src in ("ig", "instagram", "ig_bio", "ig_reel") or "insta" in src:
            return "instagram", ref_host or "instagram.com"
        if src in ("email", "newsletter", "resend", "daily_0800") or "mail" in src or "email" in med:
            return "email", ref_host or "email"
        if src in ("fb", "facebook"):
            return "facebook", ref_host or "facebook.com"
        if src in ("yt", "youtube"):
            return "youtube", ref_host or "youtube.com"
        if src in ("wa", "whatsapp"):
            return "whatsapp", ref_host or "whatsapp"
        if "google" in src:
            return "google", ref_host or "google.com"
        if src in ("xhs", "xiaohongshu", "red"):
            return "xiaohongshu", ref_host or "xiaohongshu.com"
        if src in ("x", "twitter"):
            return "x_twitter", ref_host or "x.com"
        if src in ("linkedin", "li"):
            return "linkedin", ref_host or "linkedin.com"
        if src in ("line", "tg", "telegram"):
            return "messaging", ref_host or src
        return f"utm:{src[:24]}", ref_host or src

    # 2. HTTP Referer domain classification
    if not ref_host:
        return "direct", ""
    if ref_host in ("learnaiasia.com", "learnaiasiaadmin.learnaiasia.com", "127.0.0.1", "localhost") or ref_host.endswith(".learnaiasia.com"):
        return "direct", ""
    if "threads.net" in ref_host or "threads.com" in ref_host:
        return "threads", ref_host
    if "instagram.com" in ref_host:
        return "instagram", ref_host
    if "google." in ref_host:
        return "google", ref_host
    if "facebook.com" in ref_host or "fb.com" in ref_host or "fb.me" in ref_host:
        return "facebook", ref_host
    if "youtube.com" in ref_host or "youtu.be" in ref_host:
        return "youtube", ref_host
    if ref_host in ("t.co", "x.com", "twitter.com") or ref_host.endswith(".x.com"):
        return "x_twitter", ref_host
    if "whatsapp" in ref_host:
        return "whatsapp", ref_host
    if "xiaohongshu.com" in ref_host or "xhslink.com" in ref_host:
        return "xiaohongshu", ref_host
    if "lihkg.com" in ref_host:
        return "lihkg", ref_host
    if "dcard.tw" in ref_host:
        return "dcard", ref_host
    if "bing.com" in ref_host or "yahoo.com" in ref_host or "duckduckgo.com" in ref_host or "baidu.com" in ref_host:
        return "search_other", ref_host
    if "linkedin.com" in ref_host or "lnkd.in" in ref_host:
        return "linkedin", ref_host
    return "other_web", ref_host


ASIA_COUNTRY_NAMES = {
    "HK": "香港",
    "TW": "台灣",
    "MO": "澳門",
    "SG": "新加坡",
    "MY": "馬來西亞",
    "CN": "中國內地",
    "JP": "日本",
    "KR": "韓國",
    "PH": "菲律賓",
    "TH": "泰國",
    "VN": "越南",
    "ID": "印尼",
    "IN": "印度",
    "KH": "柬埔寨",
    "MM": "緬甸",
    "LA": "老撾",
    "BN": "汶萊",
    "BD": "孟加拉",
    "PK": "巴基斯坦",
    "LK": "斯里蘭卡",
    "NP": "尼泊爾",
    "AE": "阿聯酋",
    "SA": "沙特阿拉伯",
    "IL": "以色列",
}

GLOBAL_COUNTRY_NAMES = {
    "US": "美國",
    "GB": "英國",
    "AU": "澳洲",
    "CA": "加拿大",
    "NZ": "紐西蘭",
    "DE": "德國",
    "FR": "法國",
    "NL": "荷蘭",
    "CH": "瑞士",
    "SE": "瑞典",
    "ES": "西班牙",
    "IT": "意大利",
    "BR": "巴西",
    "LOCAL": "本地測試",
    "UNKNOWN": "未知地區",
}

_IP_GEO_CACHE: dict = {}


def country_info(code: str) -> tuple:
    """Return (iso_code, display_label_zh, region_group) where region_group is 'asia', 'global', or 'local'."""
    c = (code or "").strip().upper()
    if not c or c in ("XX", "T1", "UNKNOWN"):
        return "UNKNOWN", "未知地區", "other"
    if c == "LOCAL":
        return "LOCAL", "本地測試 (LOCAL)", "local"
    if c in ASIA_COUNTRY_NAMES:
        return c, f"{ASIA_COUNTRY_NAMES[c]} ({c})", "asia"
    if c in GLOBAL_COUNTRY_NAMES:
        return c, f"{GLOBAL_COUNTRY_NAMES[c]} ({c})", "global"
    return c, f"其他地區 ({c})", "global"


def _is_private_ip(ip: str) -> bool:
    s = (ip or "").strip()
    if not s:
        return True
    if s in ("::1", "localhost") or s.startswith(("127.", "10.", "192.168.", "fc", "fd", "fe80:")):
        return True
    if s.startswith("172."):
        try:
            second = int(s.split(".")[1])
            if 16 <= second <= 31:
                return True
        except Exception:
            pass
    return False


def detect_country_from_headers(headers, client_ip: str = "") -> tuple:
    """
    Privacy-safe visitor country detection (never stores raw IP addresses):
    1. Zero-latency CDN edge headers (Render/Cloudflare CF-IPCountry, Vercel, Fly, custom)
    2. Private/loopback IP -> LOCAL
    3. Fast cached public IP fallback via ipwho.is (1.2s timeout, cached in-memory)
    Returns (country_code, country_label, region_group).
    """
    if headers is not None:
        for hdr in ("CF-IPCountry", "X-Vercel-IP-Country", "Fly-Client-Country", "X-Country-Code"):
            val = (headers.get(hdr) or "").strip().upper()
            if val and len(val) == 2 and val.isalpha() and val not in ("XX", "T1"):
                return country_info(val)

        xff = (headers.get("X-Forwarded-For") or "").strip()
        if xff:
            client_ip = xff.split(",")[0].strip()

    if _is_private_ip(client_ip):
        return country_info("LOCAL")

    if client_ip in _IP_GEO_CACHE:
        return country_info(_IP_GEO_CACHE[client_ip])

    # Lightweight cached lookup for non-Cloudflare proxies; never slows down page render
    try:
        import urllib.request

        req = urllib.request.Request(
            f"https://ipwho.is/{client_ip}?fields=success,country_code",
            headers={"User-Agent": "LearnAIAsia/1.0"},
        )
        with urllib.request.urlopen(req, timeout=1.2) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace") or "{}")
        cc = (data.get("country_code") or "").strip().upper() if data.get("success", True) else ""
        if cc and len(cc) == 2 and cc.isalpha():
            if len(_IP_GEO_CACHE) > 2000:
                _IP_GEO_CACHE.clear()
            _IP_GEO_CACHE[client_ip] = cc
            return country_info(cc)
    except Exception:
        pass

    return country_info("UNKNOWN")


def resolve_default_lang(country_code: str, accept_language: str = "") -> str:
    """
    Layer 3 Smart Auto-Language Resolver (used only when URL ?lang= and localStorage are absent):
      - HK / TW / MO -> 'zh' (Traditional Chinese, even on English-OS phones in HK/TW)
      - CN           -> 'sc' (Simplified Chinese)
      - SG / MY      -> Inspect Accept-Language (Chinese browser -> zh/sc; English browser -> en)
      - LOCAL / UNK  -> Inspect Accept-Language (en* -> en, zh-CN/Hans -> sc, default zh)
      - Rest of Asia (JP/KR/PH/TH/VN/ID/IN...) & Global (US/GB/AU/CA...) -> 'en'
    """
    cc = (country_code or "").strip().upper()
    al = (accept_language or "").lower()
    primary_tag = al.split(",")[0].split(";")[0].strip() if al else ""

    if cc in ("HK", "TW", "MO"):
        return "zh"
    if cc == "CN":
        return "sc"
    if cc in ("SG", "MY"):
        if any(k in primary_tag for k in ("zh-hant", "zh-tw", "zh-hk")):
            return "zh"
        if primary_tag.startswith("zh"):
            return "sc"
        return "en"
    if cc in ("LOCAL", "UNKNOWN", ""):
        if primary_tag.startswith("en"):
            return "en"
        if any(k in primary_tag for k in ("zh-cn", "zh-hans", "zh-sg")):
            return "sc"
        return "zh"
    return "en"


def log_automation_event(
    conn: sqlite3.Connection,
    category: str,
    status: str,
    target_label: str,
    summary: str,
    detail: str = "",
):
    """Persist structured automation audit events (processed / rejected / skipped / failed) for /admin."""
    try:
        conn.execute(
            """
            INSERT INTO automation_logs (event_date_hkt, category, status, target_label, summary, detail, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                today_hkt_str(),
                (category or "scheduler")[:40],
                (status or "info")[:20],
                (target_label or "")[:120],
                (summary or "")[:300],
                (detail or "")[:1600],
                now_hkt_iso(),
            ),
        )
        conn.execute(
            "DELETE FROM automation_logs WHERE id NOT IN (SELECT id FROM automation_logs ORDER BY id DESC LIMIT 500)"
        )
        conn.commit()
    except Exception:
        pass


def record_page_visit(
    conn: sqlite3.Connection,
    visitor_key: str,
    path: str = "/",
    referer: str = "",
    utm_source: str = "",
    utm_medium: str = "",
    utm_campaign: str = "",
    user_agent: str = "",
    country_code: str = "UNKNOWN",
    landing_lang: str = "zh",
):
    """Record a human website pageview with click-source + privacy-safe country attribution."""
    ua = (user_agent or "").lower()
    bot_markers = (
        "bot", "crawler", "spider", "uptime", "render/", "healthcheck",
        "facebookexternalhit", "meta-externalagent", "whatsapp/", "curl/", "wget/", "python-urllib",
    )
    if any(b in ua for b in bot_markers):
        return
    device_type = "mobile" if any(m in ua for m in ("iphone", "ipad", "android", "mobile")) else "desktop"
    channel, ref_host = classify_traffic_source(referer, utm_source, utm_medium)
    cc_norm, _, region_grp = country_info(country_code)
    lang_norm = landing_lang if landing_lang in ("zh", "sc", "en") else "zh"
    conn.execute(
        """
        INSERT INTO page_visits (
            visitor_key, visit_date_hkt, path, source_channel, referrer_host, referrer_url,
            utm_source, utm_medium, utm_campaign, device_type, country_code, region_group, landing_lang, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            visitor_key[:80],
            today_hkt_str(),
            (path or "/")[:240],
            channel,
            ref_host[:140],
            (referer or "")[:360],
            (utm_source or "")[:80],
            (utm_medium or "")[:80],
            (utm_campaign or "")[:100],
            device_type,
            cc_norm,
            region_grp,
            lang_norm,
            now_hkt_iso(),
        ),
    )
    conn.commit()


def get_analytics_summary(conn: sqlite3.Connection) -> dict:
    today = today_hkt_str()
    members = conn.execute(
        "SELECT id, email, display_name, date_of_birth, tier, profession, preferred_lang, daily_reminder, web_push_enabled, created_at, last_login_at, subscribed_at, subscription_expires_at FROM users WHERE role = 'member' ORDER BY id DESC"
    ).fetchall()

    total_members = len(members)
    free_members = sum(1 for m in members if m["tier"] == "free")
    subscribed_members = sum(1 for m in members if m["tier"] == "subscribed")
    reminder_opt_in = sum(1 for m in members if m["daily_reminder"] == 1)
    mrr_hkd = round(subscribed_members * SUBSCRIPTION_PRICE_HKD, 2)
    mrr_usd = round(subscribed_members * SUBSCRIPTION_PRICE_USD, 2)

    reads_today = conn.execute(
        "SELECT COUNT(*) AS c FROM daily_reads WHERE read_date_hkt = ?", (today,)
    ).fetchone()["c"]
    total_lessons = conn.execute("SELECT COUNT(*) AS c FROM lessons").fetchone()["c"]
    hot_lessons = conn.execute("SELECT COUNT(*) AS c FROM lessons WHERE is_hot = 1").fetchone()["c"]
    total_views = conn.execute("SELECT COALESCE(SUM(view_count), 0) AS s FROM lessons").fetchone()["s"]
    pending_payments = conn.execute(
        "SELECT COUNT(*) AS c FROM payment_requests WHERE status = 'pending'"
    ).fetchone()["c"]
    threads_count = conn.execute("SELECT COUNT(*) AS c FROM threads_posts").fetchone()["c"]

    age_buckets = {"<18": 0, "18-24": 0, "25-34": 0, "35-44": 0, "45-54": 0, "55+": 0}
    profession_counts = {}
    lang_counts = {"zh": 0, "en": 0}
    ages = []
    for m in members:
        age = calculate_age(m["date_of_birth"])
        if age > 0:
            ages.append(age)
        b = age_bucket(age)
        if b in age_buckets:
            age_buckets[b] += 1
        prof = m["profession"] or "other"
        profession_counts[prof] = profession_counts.get(prof, 0) + 1
        lang = m["preferred_lang"] if m["preferred_lang"] in ("zh", "en") else "zh"
        lang_counts[lang] += 1

    avg_age = round(sum(ages) / len(ages), 1) if ages else 0

    trend = []
    now_date = now_hkt().date()
    for i in range(13, -1, -1):
        d = (now_date - timedelta(days=i)).strftime("%Y-%m-%d")
        signups = sum(1 for m in members if (m["created_at"] or "").startswith(d))
        reads = conn.execute(
            "SELECT COUNT(*) AS c FROM daily_reads WHERE read_date_hkt = ?", (d,)
        ).fetchone()["c"]
        trend.append({"date": d, "label": d[5:], "signups": signups, "reads": reads})

    tool_rows = conn.execute(
        "SELECT ai_tool, COUNT(*) AS lesson_count, COALESCE(SUM(view_count), 0) AS views FROM lessons GROUP BY ai_tool"
    ).fetchall()
    tool_stats = [
        {"ai_tool": r["ai_tool"], "lesson_count": r["lesson_count"], "views": r["views"]}
        for r in tool_rows
    ]

    top_lessons = [
        {
            "id": r["id"],
            "ai_tool": r["ai_tool"],
            "title_zh": r["title_zh"],
            "title_en": r["title_en"],
            "view_count": r["view_count"],
            "hot_score": r["hot_score"],
            "is_hot": bool(r["is_hot"]),
            "published_date": r["published_date"],
            "merged_count": r["merged_count"],
        }
        for r in conn.execute(
            "SELECT id, ai_tool, title_zh, title_en, view_count, hot_score, is_hot, published_date, merged_count FROM lessons ORDER BY hot_score DESC, view_count DESC LIMIT 8"
        ).fetchall()
    ]

    # Most-Clicked Posts Ranking (Real on-site clicks: all-time, 7d, today, unique visitors, bookmarks & paywall hits)
    d7_clicks = (now_date - timedelta(days=6)).strftime("%Y-%m-%d")
    clicked_rows = conn.execute(
        """
        SELECT l.id, l.ai_tool, l.content_track, l.title_zh, l.title_en, l.published_date,
               COALESCE(l.click_count, l.view_count, 0) AS click_count,
               l.view_count,
               (SELECT COUNT(*) FROM lesson_clicks lc WHERE lc.lesson_id = l.id AND lc.click_date_hkt = ?) AS clicks_today,
               (SELECT COUNT(*) FROM lesson_clicks lc WHERE lc.lesson_id = l.id AND lc.click_date_hkt >= ?) AS clicks_7d,
               (SELECT COUNT(DISTINCT lc.actor_key) FROM lesson_clicks lc WHERE lc.lesson_id = l.id) AS unique_clickers,
               (SELECT COUNT(*) FROM lesson_clicks lc WHERE lc.lesson_id = l.id AND lc.unlocked = 0) AS paywall_hits,
               (SELECT COUNT(*) FROM bookmarks b WHERE b.lesson_id = l.id) AS bookmarks
        FROM lessons l
        ORDER BY click_count DESC, clicks_7d DESC, view_count DESC, l.id DESC
        LIMIT 25
        """,
        (today, d7_clicks),
    ).fetchall()
    top_clicked_lessons = [
        {
            "id": r["id"],
            "ai_tool": r["ai_tool"],
            "content_track": r["content_track"] or "work",
            "title_zh": r["title_zh"],
            "title_en": r["title_en"],
            "published_date": r["published_date"],
            "click_count": r["click_count"],
            "view_count": r["view_count"],
            "clicks_today": r["clicks_today"],
            "clicks_7d": r["clicks_7d"],
            "unique_clickers": r["unique_clickers"],
            "paywall_hits": r["paywall_hits"],
            "bookmarks": r["bookmarks"],
        }
        for r in clicked_rows
    ]
    total_post_clicks = conn.execute("SELECT COALESCE(SUM(COALESCE(click_count, view_count, 0)), 0) AS s FROM lessons").fetchone()["s"]

    sync_logs = [
        dict(r)
        for r in conn.execute("SELECT * FROM sync_logs ORDER BY id DESC LIMIT 12").fetchall()
    ]
    automation_logs = [
        dict(r)
        for r in conn.execute("SELECT * FROM automation_logs ORDER BY id DESC LIMIT 150").fetchall()
    ]

    conversion_rate = round((subscribed_members / total_members) * 100, 1) if total_members > 0 else 0.0
    reminder_rate = round((reminder_opt_in / total_members) * 100, 1) if total_members > 0 else 0.0

    # Website Traffic & Click-Source Attribution Analytics
    d7 = (now_date - timedelta(days=6)).strftime("%Y-%m-%d")
    d30 = (now_date - timedelta(days=29)).strftime("%Y-%m-%d")
    pv_today = conn.execute("SELECT COUNT(*) AS c FROM page_visits WHERE visit_date_hkt = ?", (today,)).fetchone()["c"]
    uv_today = conn.execute("SELECT COUNT(DISTINCT visitor_key) AS c FROM page_visits WHERE visit_date_hkt = ?", (today,)).fetchone()["c"]
    pv_7d = conn.execute("SELECT COUNT(*) AS c FROM page_visits WHERE visit_date_hkt >= ?", (d7,)).fetchone()["c"]
    uv_7d = conn.execute("SELECT COUNT(DISTINCT visitor_key) AS c FROM page_visits WHERE visit_date_hkt >= ?", (d7,)).fetchone()["c"]
    pv_30d = conn.execute("SELECT COUNT(*) AS c FROM page_visits WHERE visit_date_hkt >= ?", (d30,)).fetchone()["c"]
    pv_total = conn.execute("SELECT COUNT(*) AS c FROM page_visits").fetchone()["c"]
    uv_total = conn.execute("SELECT COUNT(DISTINCT visitor_key) AS c FROM page_visits").fetchone()["c"]
    mobile_cnt = conn.execute("SELECT COUNT(*) AS c FROM page_visits WHERE device_type = 'mobile'").fetchone()["c"]
    mobile_pct = round((mobile_cnt / pv_total) * 100, 1) if pv_total > 0 else 0.0

    src_rows = conn.execute(
        """
        SELECT source_channel, COUNT(*) AS visits, COUNT(DISTINCT visitor_key) AS unique_visitors,
               MAX(referrer_host) AS sample_host
        FROM page_visits
        GROUP BY source_channel
        ORDER BY visits DESC
        LIMIT 12
        """
    ).fetchall()
    traffic_sources = [
        {
            "channel": r["source_channel"],
            "visits": r["visits"],
            "unique_visitors": r["unique_visitors"],
            "pct": round((r["visits"] / pv_total) * 100, 1) if pv_total > 0 else 0.0,
            "sample_host": r["sample_host"] or "",
        }
        for r in src_rows
    ]

    recent_ref_rows = conn.execute(
        """
        SELECT created_at, source_channel, referrer_host, utm_source, utm_medium, utm_campaign,
               path, device_type, country_code, region_group, landing_lang
        FROM page_visits
        ORDER BY id DESC
        LIMIT 20
        """
    ).fetchall()
    recent_referrals = []
    for r in recent_ref_rows:
        d = dict(r)
        cc_n, cc_lbl, reg_grp = country_info(d.get("country_code") or "UNKNOWN")
        d["country_code"] = cc_n
        d["country_label"] = cc_lbl
        d["region_group"] = reg_grp
        recent_referrals.append(d)

    # Asian & Global Country/Region Breakdown
    country_rows = conn.execute(
        """
        SELECT country_code, COUNT(*) AS visits, COUNT(DISTINCT visitor_key) AS unique_visitors
        FROM page_visits
        GROUP BY country_code
        ORDER BY visits DESC
        LIMIT 15
        """
    ).fetchall()
    countries_breakdown = []
    asia_pv = 0
    global_pv = 0
    for r in country_rows:
        cc_n, cc_lbl, reg_grp = country_info(r["country_code"] or "UNKNOWN")
        if reg_grp == "asia":
            asia_pv += r["visits"]
        elif reg_grp == "global":
            global_pv += r["visits"]
        countries_breakdown.append(
            {
                "country_code": cc_n,
                "country_label": cc_lbl,
                "region_group": reg_grp,
                "visits": r["visits"],
                "unique_visitors": r["unique_visitors"],
                "pct": round((r["visits"] / pv_total) * 100, 1) if pv_total > 0 else 0.0,
            }
        )
    geo_known = asia_pv + global_pv
    asia_pct = round((asia_pv / geo_known) * 100, 1) if geo_known > 0 else 0.0
    global_pct = round((global_pv / geo_known) * 100, 1) if geo_known > 0 else 0.0

    daily_traffic = []
    for i in range(13, -1, -1):
        d = (now_date - timedelta(days=i)).strftime("%Y-%m-%d")
        dpv = conn.execute("SELECT COUNT(*) AS c FROM page_visits WHERE visit_date_hkt = ?", (d,)).fetchone()["c"]
        duv = conn.execute("SELECT COUNT(DISTINCT visitor_key) AS c FROM page_visits WHERE visit_date_hkt = ?", (d,)).fetchone()["c"]
        daily_traffic.append({"date": d, "label": d[5:], "pv": dpv, "uv": duv})

    return {
        "kpis": {
            "total_members": total_members,
            "free_members": free_members,
            "subscribed_members": subscribed_members,
            "reads_today": reads_today,
            "mrr_hkd": mrr_hkd,
            "mrr_usd": mrr_usd,
            "conversion_rate": conversion_rate,
            "reminder_opt_in": reminder_opt_in,
            "reminder_rate": reminder_rate,
            "avg_age": avg_age,
            "total_lessons": total_lessons,
            "hot_lessons": hot_lessons,
            "total_views": total_views,
            "pending_payments": pending_payments,
            "threads_count": threads_count,
            "pv_today": pv_today,
            "uv_today": uv_today,
            "pv_7d": pv_7d,
            "uv_7d": uv_7d,
            "pv_total": pv_total,
            "uv_total": uv_total,
            "mobile_pct": mobile_pct,
        },
        "traffic": {
            "pv_today": pv_today,
            "uv_today": uv_today,
            "pv_7d": pv_7d,
            "uv_7d": uv_7d,
            "pv_30d": pv_30d,
            "pv_total": pv_total,
            "uv_total": uv_total,
            "mobile_pct": mobile_pct,
            "desktop_pct": round(100.0 - mobile_pct, 1) if pv_total > 0 else 0.0,
            "asia_pv": asia_pv,
            "global_pv": global_pv,
            "asia_pct": asia_pct,
            "global_pct": global_pct,
            "countries": countries_breakdown,
            "sources": traffic_sources,
            "recent_referrals": recent_referrals,
            "daily_traffic": daily_traffic,
        },
        "age_distribution": [{"bucket": k, "count": v} for k, v in age_buckets.items()],
        "profession_distribution": [
            {"profession": k, "count": v}
            for k, v in sorted(profession_counts.items(), key=lambda x: x[1], reverse=True)
        ],
        "lang_distribution": lang_counts,
        "daily_trend": trend,
        "tool_stats": tool_stats,
        "top_lessons": top_lessons,
        "top_clicked_lessons": top_clicked_lessons,
        "total_post_clicks": total_post_clicks,
        "sync_logs": sync_logs,
        "automation_logs": automation_logs,
        "hkt_now": now_hkt_iso(),
    }
