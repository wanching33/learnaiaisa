#!/usr/bin/env python3
"""
learnai.com & learnaiadmin Full-Stack Web Server
- Public website (learnai.com, Japan note.com-inspired editorial UI) at `/`
- Super Admin portal (learnaiadmin) at `/learnaiadmin` (and `learnaiadmin.*` subdomain)
- 3-tier membership quotas: Guest (1 regular/day), Free Member (3/day + Hot),
  Pro Member (First Month US$1.00 Trial, then US$4.99/mo auto-renew via Stripe, cancel anytime)
- Dual payment architecture: Stripe Checkout + Webhook AND Hong Kong FPS / PayMe manual approval
- Daily 08:00 HKT auto-updater + 3-in-1 member reminder + Daily Threads promotion studio & Meta Threads API
"""

import base64
import csv
import hashlib
import hmac
import io
import json
import mimetypes
import os
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from ai101_data import AI101_BY_ID, AI101_ITEMS, get_ai101_payload
from ai_tutor import answer_custom_question
from generate_covers import render_dynamic_cover_for_lesson
from generate_social_cards import (
    find_existing_reel_path,
    generate_ig_carousel_for_lesson,
    generate_reel_mp4_for_lesson,
    generate_xhs_carousel_for_lesson,
    get_social_storage_dir,
)
from threads_harvester import LIFESTYLE_THREADS_RESERVE, run_threads_question_harvest
from zh_convert import to_simplified
from daily_updater import (
    DAILY_INCOMING_QUEUE,
    approve_draft_lesson,
    enqueue_draft_lesson,
    ensure_xhs_pack_for_threads_post,
    generate_daily_threads_draft,
    publish_ig_carousel_via_api,
    publish_threads_en_post_via_api,
    publish_threads_en_reply_only,
    publish_threads_post_via_api,
    publish_threads_reply_only,
    repair_untranslated_and_duplicate_lessons,
    rewrite_raw_post_to_draft,
    run_daily_update,
    send_test_8am_email,
    upsert_or_merge_lesson,
)
from db import (
    ARCHIVE_WINDOW_DAYS,
    FREE_QA_LIFETIME_LIMIT,
    HOT_SCORE_THRESHOLD,
    SUBSCRIPTION_PRICE_HKD,
    SUBSCRIPTION_PRICE_USD,
    SUBSCRIPTION_TRIAL_USD,
    calculate_age,
    compute_hot_score,
    detect_country_from_headers,
    enforce_deepseek_hot_cap,
    get_analytics_summary,
    get_conn,
    get_quota_status,
    get_settings,
    hash_password,
    init_db,
    is_archive_lesson,
    log_automation_event,
    now_hkt,
    now_hkt_iso,
    record_lesson_click,
    record_lesson_read,
    record_page_visit,
    resolve_default_lang,
    serialize_lesson,
    today_hkt_str,
    update_settings,
    verify_password,
)
from seed_content import seed_initial_data

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
PORT = int(os.environ.get("PORT", "8000"))
HOST = os.environ.get("HOST", "127.0.0.1")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
YT_ID_RE = re.compile(r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/|shorts/))([A-Za-z0-9_-]{11})")


def extract_youtube_id(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", raw):
        return raw
    m = YT_ID_RE.search(raw)
    return m.group(1) if m else ""


def next_8am_hkt_info() -> dict:
    now = now_hkt()
    target = now.replace(hour=8, minute=0, second=0, microsecond=0)
    if now >= target:
        target += timedelta(days=1)
    seconds_left = int((target - now).total_seconds())
    return {
        "hkt_now": now.strftime("%Y-%m-%d %H:%M:%S HKT"),
        "hkt_hour": now.hour,
        "hkt_minute": now.minute,
        "next_update_hkt": target.strftime("%Y-%m-%d 08:00 HKT"),
        "seconds_until_next": seconds_left,
    }


def start_daily_hkt_scheduler():
    _reply_backfill_attempted = set()

    def _ensure_today_published():
        """Catch up immediately on boot or after 08:00 HKT so today's posts NEVER stay stuck in pending!"""
        now = now_hkt()
        today = today_hkt_str()
        conn = get_conn()
        try:
            rep = repair_untranslated_and_duplicate_lessons(conn)
            if rep.get("removed_bad") or rep.get("fixed_covers"):
                print(f"[scheduler] Auto-repaired DB -> {rep}", flush=True)
            life_cnt = conn.execute("SELECT COUNT(*) AS c FROM lessons WHERE content_track = 'life'").fetchone()["c"]
            if life_cnt == 0:
                lres = run_threads_question_harvest(conn, max_items=2, force_publish=True)
                print(f"[scheduler] Seeded initial 'life' category -> {lres.get('published')} lessons", flush=True)
            ds_cnt = conn.execute("SELECT COUNT(*) AS c FROM lessons WHERE ai_tool = 'deepseek'").fetchone()["c"]
            if ds_cnt < 7:
                # Seed initial 7 DeepSeek playbooks (5 Life + 2 Work = 71%/29%, leaving 2 Life + 1 Work in daily pool for exact 70%/30% total)
                ds_life = [dict(x, content_track="life") for x in LIFESTYLE_THREADS_RESERVE if x.get("ai_tool") == "deepseek"][:5]
                ds_work = [dict(x, content_track="work") for x in DAILY_INCOMING_QUEUE if x.get("ai_tool") == "deepseek"][:2]
                today_dt = now_hkt().date()
                seeded_ds = 0
                for idx_ds, ds_item in enumerate(ds_life + ds_work):
                    pub_d = (today_dt - timedelta(days=idx_ds % 3)).strftime("%Y-%m-%d")
                    item_copy = dict(ds_item)
                    item_copy["cover_image"] = f"/static/covers/zh/{item_copy['topic_key']}.svg"
                    st_ds = upsert_or_merge_lesson(conn, item_copy, pub_d)
                    if st_ds in ("added", "inserted"):
                        seeded_ds += 1
                        try:
                            row_ds = conn.execute("SELECT * FROM lessons WHERE topic_key = ?", (item_copy["topic_key"],)).fetchone()
                            if row_ds:
                                render_dynamic_cover_for_lesson(dict(row_ds))
                        except Exception:
                            pass
                if seeded_ds:
                    enforce_deepseek_hot_cap(conn, commit=False)
                    conn.commit()
                    print(f"[scheduler] Seeded {seeded_ds} initial DeepSeek playbooks (70% Life / 30% Work)", flush=True)
            else:
                enforce_deepseek_hot_cap(conn, commit=True)
            settings = get_settings(conn)
            auto_pub = (settings.get("auto_publish_daily_lessons") or "1") == "1"
            if auto_pub:
                pending_rows = conn.execute(
                    "SELECT id FROM draft_lessons WHERE status = 'pending' ORDER BY id ASC"
                ).fetchall()
                if pending_rows:
                    pub_cnt = 0
                    for r in pending_rows:
                        res = approve_draft_lesson(conn, r["id"], trigger_side_effects=False)
                        if res.get("ok"):
                            pub_cnt += 1
                    if pub_cnt > 0:
                        print(f"[scheduler] Auto-published {pub_cnt} pending draft(s) directly to learnaiasia.com", flush=True)
            published_today = conn.execute(
                "SELECT COUNT(*) AS c FROM lessons WHERE published_date = ?", (today,)
            ).fetchone()["c"]
            already_synced = conn.execute(
                "SELECT id FROM sync_logs WHERE run_date_hkt = ? AND triggered_by IN ('scheduler_0800_hkt', 'scheduler_0800_catchup') LIMIT 1",
                (today,),
            ).fetchone()
            already_catchup = conn.execute(
                "SELECT id FROM sync_logs WHERE run_date_hkt = ? AND triggered_by = 'scheduler_0800_catchup' LIMIT 1",
                (today,),
            ).fetchone()
            today_social = conn.execute(
                "SELECT id, status, ig_status, threads_container_id, threads_en_status, threads_en_container_id FROM threads_posts WHERE scheduled_date_hkt = ? ORDER BY id DESC LIMIT 1",
                (today,),
            ).fetchone()
        finally:
            conn.close()

        if now.hour >= 8 and (not already_synced or (auto_pub and published_today == 0 and not already_catchup)):
            trigger = "scheduler_0800_hkt" if (now.hour == 8 and now.minute < 10 and not already_synced) else "scheduler_0800_catchup"
            res = run_daily_update(triggered_by=trigger)
            print(f"[scheduler] {trigger} complete -> {res.get('notes')}", flush=True)
        elif now.hour >= 8:
            # Ensure today's daily 08:00 ZH Threads + IG post (and 1st-floor reply) AND 20:00 HKT EN Threads post fire reliably
            conn2 = get_conn()
            try:
                s2 = get_settings(conn2)
                has_th = s2.get("threads_auto_publish") == "1" and bool((s2.get("threads_user_id") or "").strip() and (s2.get("threads_access_token") or "").strip())
                has_th_en = (s2.get("threads_en_auto_publish") or "1") == "1" and bool((s2.get("threads_user_id") or "").strip() and (s2.get("threads_access_token") or "").strip())
                has_ig = s2.get("ig_auto_publish") == "1" and bool((s2.get("ig_user_id") or "").strip() and (s2.get("ig_access_token") or "").strip())
                needs_gen = not today_social
                needs_th = bool(today_social and today_social["status"] == "draft" and has_th)
                needs_ig = bool(today_social and today_social["ig_status"] == "draft" and has_ig)
                zh_cid = (today_social["threads_container_id"] or "").strip() if today_social else ""
                needs_reply = bool(
                    today_social
                    and today_social["status"] == "published"
                    and zh_cid
                    and not zh_cid.startswith("demo_")
                    and ":" not in zh_cid
                    and has_th
                    and ("zh", today_social["id"]) not in _reply_backfill_attempted
                )
                if needs_gen or needs_th or needs_ig:
                    pid = generate_daily_threads_draft(conn2, auto_publish=True)
                    print(f"[scheduler] Daily Threads/IG catch-up verified post #{pid}", flush=True)
                elif needs_reply:
                    _reply_backfill_attempted.add(("zh", today_social["id"]))
                    rrep = publish_threads_reply_only(conn2, today_social["id"])
                    print(f"[scheduler] Auto-backfilled 1st-floor ZH Threads reply for post #{today_social['id']} -> {rrep}", flush=True)

                # Slot #2/day (20:00 HKT): International English Thread + 1st-floor reply (?lang=en)
                if now.hour >= 20 and has_th_en:
                    row_en = conn2.execute(
                        "SELECT id, threads_en_status, threads_en_container_id FROM threads_posts WHERE scheduled_date_hkt = ? ORDER BY id DESC LIMIT 1",
                        (today,),
                    ).fetchone()
                    if row_en:
                        en_st = (row_en["threads_en_status"] or "draft").strip()
                        en_cid = (row_en["threads_en_container_id"] or "").strip()
                        if en_st == "draft":
                            ren = publish_threads_en_post_via_api(conn2, row_en["id"])
                            print(f"[scheduler] 20:00 HKT EN Threads publish post #{row_en['id']} -> {ren}", flush=True)
                        elif en_st == "published" and en_cid and not en_cid.startswith("demo_") and ":" not in en_cid and ("en", row_en["id"]) not in _reply_backfill_attempted:
                            _reply_backfill_attempted.add(("en", row_en["id"]))
                            rer = publish_threads_en_reply_only(conn2, row_en["id"])
                            print(f"[scheduler] Auto-backfilled 1st-floor EN Threads reply for post #{row_en['id']} -> {rer}", flush=True)
            finally:
                conn2.close()

    def _loop():
        # Run immediate catch-up 2s after startup so pending drafts & today's posts go live right away
        time.sleep(2)
        while True:
            try:
                _ensure_today_published()
                now = now_hkt()

                # One-shot scheduled social test publish (e.g. "2026-12-27 10:00")
                conn = get_conn()
                try:
                    settings = get_settings(conn)
                    sched_str = (settings.get("social_test_publish_at_hkt") or "").strip()
                    if sched_str:
                        now_hm = now.strftime("%Y-%m-%d %H:%M")
                        if now_hm >= sched_str:
                            # Clear immediately so it only fires once
                            update_settings(conn, {"social_test_publish_at_hkt": ""})
                            latest = conn.execute(
                                "SELECT id, status, ig_status FROM threads_posts ORDER BY id DESC LIMIT 1"
                            ).fetchone()
                            if not latest or (latest["status"] == "published" and latest["ig_status"] == "published"):
                                post_id = generate_daily_threads_draft(conn, auto_publish=False)
                            else:
                                post_id = latest["id"]

                            th_res = {"skipped": "missing_threads_token"}
                            ig_res = {"skipped": "missing_ig_token"}
                            if post_id:
                                if (settings.get("threads_user_id") or "").strip() and (settings.get("threads_access_token") or "").strip():
                                    th_res = publish_threads_post_via_api(conn, post_id)
                                if (settings.get("ig_user_id") or "").strip() and (settings.get("ig_access_token") or "").strip():
                                    ig_res = publish_ig_carousel_via_api(conn, post_id)

                            note = f"Scheduled social publish ({sched_str} HKT) post #{post_id} | Threads={th_res} | IG={ig_res}"
                            conn.execute(
                                """
                                INSERT INTO sync_logs (run_date_hkt, triggered_by, lessons_added, lessons_merged, reminders_queued, status, notes, created_at)
                                VALUES (?, 'scheduled_social_publish', 0, 0, 0, 'success', ?, ?)
                                """,
                                (today_hkt_str(), note[:500], now_hkt_iso()),
                            )
                            conn.commit()
                finally:
                    conn.close()
            except Exception as exc:
                import traceback
                tb = traceback.format_exc()
                print(f"[scheduler] warning: {exc}", flush=True)
                traceback.print_exc()
                try:
                    c_err = get_conn()
                    log_automation_event(c_err, "scheduler", "failed", "背景排程迴圈", f"背景排程發生例外：{exc}", tb)
                    c_err.close()
                except Exception:
                    pass
            time.sleep(30)

    t = threading.Thread(target=_loop, name="hkt-0800-scheduler", daemon=True)
    t.start()


def _resolve_stripe_config(settings: dict) -> dict:
    """
    Resolve Stripe Checkout credentials with environment variables taking precedence over SQLite settings.
    Required env vars for First-Month US$1 Trial -> US$4.99/mo flow:
      - STRIPE_SECRET_KEY              : Secret Key (sk_live_/sk_test_) or Restricted Key (rk_live_/rk_test_)
      - STRIPE_MONTHLY_PRICE_ID        : Recurring US$4.99/month Price ID (price_...)
      - STRIPE_FIRST_MONTH_COUPON_ID   : One-time US$3.99 off Coupon ID (makes 1st month US$1.00)
    Note for Restricted Keys (rk_*):
      Ensure the key has permissions: Checkout Sessions (Write), Coupons (Read),
      Prices/Products (Read), Customers (Write), Subscriptions (Read), Customer Portal (Write).
    """
    env_sk = (os.environ.get("STRIPE_SECRET_KEY") or "").strip()
    db_sk = (settings.get("stripe_secret_key") or "").strip()
    sk = env_sk or ("" if db_sk.startswith("pk_") else db_sk)

    monthly_price_id = (
        os.environ.get("STRIPE_MONTHLY_PRICE_ID")
        or settings.get("stripe_monthly_price_id")
        or ""
    ).strip()

    first_month_coupon_id = (
        os.environ.get("STRIPE_FIRST_MONTH_COUPON_ID")
        or settings.get("stripe_first_month_coupon_id")
        or ""
    ).strip()

    return {
        "secret_key": sk,
        "monthly_price_id": monthly_price_id,
        "first_month_coupon_id": first_month_coupon_id,
    }


def create_stripe_checkout_session(
    secret_key: str,
    price_id: str,
    user_email: str,
    user_id: int,
    site_url: str,
    coupon_id: str = "",
) -> dict:
    """
    Create a Stripe Checkout Subscription Session (works with both sk_* and rk_* API keys).
    Applies `discounts[0][coupon] = STRIPE_FIRST_MONTH_COUPON_ID` (one-time US$3.99 off)
    so the first billing cycle charges US$1.00 and subsequent cycles renew at US$4.99/mo.
    IMPORTANT: Never combine `discounts` with `allow_promotion_codes=true` (Stripe rejects both together).
    """
    auth_header = "Basic " + base64.b64encode(f"{secret_key}:".encode("utf-8")).decode("ascii")
    form_fields = {
        "mode": "subscription",
        "line_items[0][price]": price_id,
        "line_items[0][quantity]": "1",
        "customer_email": user_email,
        "client_reference_id": str(user_id),
        "success_url": f"{site_url.rstrip('/')}/?stripe=success",
        "cancel_url": f"{site_url.rstrip('/')}/?stripe=cancel",
    }
    if coupon_id:
        form_fields["discounts[0][coupon]"] = coupon_id

    form = urllib.parse.urlencode(form_fields).encode("utf-8")
    req = urllib.request.Request(
        "https://api.stripe.com/v1/checkout/sessions",
        data=form,
        headers={
            "Authorization": auth_header,
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        print(f"[stripe] Checkout Session HTTP {exc.code} error: {err_body}", flush=True)
        if exc.code == 403 and secret_key.startswith("rk_"):
            print(
                "[stripe] HINT: Your Restricted Key (rk_*) may be missing required permissions: "
                "Checkout Sessions (Write), Coupons (Read), Prices (Read), Customers (Write).",
                flush=True,
            )
        err_msg = f"HTTP {exc.code}"
        try:
            parsed_err = json.loads(err_body)
            stripe_msg = (parsed_err.get("error") or {}).get("message")
            if stripe_msg:
                err_msg = f"HTTP {exc.code}: {stripe_msg}"
        except Exception:
            if err_body:
                err_msg = f"HTTP {exc.code}: {err_body[:240]}"
        raise RuntimeError(err_msg) from exc


def create_stripe_portal_session(secret_key: str, customer_id: str, return_url: str) -> dict:
    auth_header = "Basic " + base64.b64encode(f"{secret_key}:".encode("utf-8")).decode("ascii")
    form = urllib.parse.urlencode(
        {
            "customer": customer_id,
            "return_url": return_url,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.stripe.com/v1/billing_portal/sessions",
        data=form,
        headers={
            "Authorization": auth_header,
            "Content-Type": "application/x-www-form-urlencoded",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


class LearnAIHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        print(f"[{now_hkt().strftime('%H:%M:%S HKT')}] {self.address_string()} - {fmt % args}", flush=True)

    def _drain_body(self) -> bytes:
        if getattr(self, "_body_drained", False):
            return self._raw_body
        self._body_drained = True
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length > 0:
            self._raw_body = self.rfile.read(min(length, 6_000_000))
        else:
            self._raw_body = b""
        return self._raw_body

    def _read_json(self) -> dict:
        body = self._drain_body()
        if not body:
            return {}
        try:
            return json.loads(body.decode("utf-8"))
        except Exception:
            return {}

    def _parse_cookies(self) -> dict:
        c = cookies.SimpleCookie()
        raw = self.headers.get("Cookie", "")
        if raw:
            try:
                c.load(raw)
            except Exception:
                pass
        return {k: v.value for k, v in c.items()}

    def _send_bytes(self, status: int, data: bytes, content_type: str, extra_headers=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        if extra_headers:
            for k, v in extra_headers:
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, payload: dict, extra_headers=None):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, data, "application/json; charset=utf-8", extra_headers)

    def _send_file(self, path: str, content_type: str = None, extra_headers=None):
        if not os.path.isfile(path):
            self._send_json(404, {"error": "Not found"})
            return
        file_size = os.path.getsize(path)
        if not content_type:
            content_type, _ = mimetypes.guess_type(path)
            content_type = content_type or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "image/svg+xml"):
            content_type = f"{content_type}; charset=utf-8"
        hdrs = list(extra_headers or [])
        if not any(k.lower() == "cache-control" for k, _ in hdrs):
            if content_type.startswith("video/"):
                hdrs.append(("Cache-Control", "public, max-age=86400"))
            else:
                hdrs.append(("Cache-Control", "no-cache"))

        # Support HTTP Range (206 Partial Content) so iOS Safari & Chrome play MP4 videos smoothly
        range_hdr = self.headers.get("Range")
        if range_hdr and range_hdr.startswith("bytes=") and file_size > 0:
            try:
                spec = range_hdr[len("bytes="):].split(",")[0].strip()
                start_s, end_s = spec.split("-", 1)
                if start_s == "":
                    length = int(end_s)
                    start = max(0, file_size - length)
                    end = file_size - 1
                else:
                    start = int(start_s)
                    end = int(end_s) if end_s else file_size - 1
                if start >= file_size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{file_size}")
                    self.end_headers()
                    return
                end = min(end, file_size - 1)
                chunk_len = end - start + 1
                with open(path, "rb") as f:
                    f.seek(start)
                    chunk = f.read(chunk_len)
                hdrs.append(("Accept-Ranges", "bytes"))
                hdrs.append(("Content-Range", f"bytes {start}-{end}/{file_size}"))
                self._send_bytes(206, chunk, content_type, hdrs)
                return
            except Exception:
                pass

        with open(path, "rb") as f:
            data = f.read()
        hdrs.append(("Accept-Ranges", "bytes"))
        self._send_bytes(200, data, content_type, hdrs)

    def _is_admin_host(self) -> bool:
        host = (self.headers.get("Host") or "").lower().split(":")[0]
        return host.startswith("learnaiasiaadmin.") or host == "learnaiasiaadmin" or host.startswith("learnaiadmin.") or host == "learnaiadmin"

    def _get_session_user(self, conn, admin_only: bool = False):
        cks = self._parse_cookies()
        cookie_name = "learnai_admin_session" if admin_only else "learnai_session"
        token = cks.get(cookie_name)
        if not token:
            return None
        row = conn.execute(
            """
            SELECT u.*, s.is_admin_session, s.expires_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (token,),
        ).fetchone()
        if not row:
            return None
        if admin_only and (row["role"] != "admin" or row["is_admin_session"] != 1):
            return None
        try:
            exp = datetime.fromisoformat(row["expires_at"])
            if now_hkt() > exp:
                conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
                conn.commit()
                return None
        except Exception:
            pass
        return row

    def _is_https(self) -> bool:
        return (self.headers.get("X-Forwarded-Proto") or "").lower() == "https"

    def _cookie_flags(self, max_age: int) -> str:
        secure = "; Secure" if self._is_https() else ""
        return f"Path=/; Max-Age={max_age}; HttpOnly; SameSite=Lax{secure}"

    def _ensure_guest_token(self, conn) -> tuple[str, list]:
        cks = self._parse_cookies()
        token = cks.get("learnai_guest")
        extra_headers = []
        if not token or len(token) < 12:
            token = secrets.token_hex(16)
            extra_headers.append(("Set-Cookie", f"learnai_guest={token}; {self._cookie_flags(2592000)}"))
        conn.execute(
            "INSERT OR IGNORE INTO guest_visits (guest_token, visit_date_hkt, first_seen_at) VALUES (?, ?, ?)",
            (token, today_hkt_str(), now_hkt_iso()),
        )
        conn.commit()
        return token, extra_headers

    def _create_session(self, conn, user_id: int, is_admin: bool = False) -> tuple[str, str]:
        token = secrets.token_urlsafe(32)
        expires = (now_hkt() + timedelta(days=14)).strftime("%Y-%m-%d %H:%M:%S+08:00")
        conn.execute(
            "INSERT INTO sessions (token, user_id, is_admin_session, created_at, expires_at) VALUES (?, ?, ?, ?, ?)",
            (token, user_id, 1 if is_admin else 0, now_hkt_iso(), expires),
        )
        conn.execute("UPDATE users SET last_login_at = ? WHERE id = ?", (now_hkt_iso(), user_id))
        conn.commit()
        cookie_name = "learnai_admin_session" if is_admin else "learnai_session"
        cookie_header = f"{cookie_name}={token}; {self._cookie_flags(1209600)}"
        return token, cookie_header

    def _public_user_dict(self, row) -> dict:
        return {
            "id": row["id"],
            "email": row["email"],
            "display_name": row["display_name"],
            "date_of_birth": row["date_of_birth"],
            "age": calculate_age(row["date_of_birth"]),
            "tier": row["tier"],
            "profession": row["profession"],
            "preferred_lang": row["preferred_lang"],
            "daily_reminder": bool(row["daily_reminder"]),
            "web_push_enabled": bool(row["web_push_enabled"]),
            "subscription_expires_at": row["subscription_expires_at"],
            "created_at": row["created_at"],
            "subscribed_at": row["subscribed_at"],
        }

    # ---- Routing ----
    def do_HEAD(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/manifest.json":
            full_path = os.path.join(STATIC_DIR, "manifest.json")
            if os.path.isfile(full_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/manifest+json; charset=utf-8")
                self.send_header("Content-Length", str(os.path.getsize(full_path)))
                self.send_header("Cache-Control", "no-cache")
                self.end_headers()
                return
        if path == "/service-worker.js":
            full_path = os.path.join(STATIC_DIR, "service-worker.js")
            if os.path.isfile(full_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                self.send_header("Content-Length", str(os.path.getsize(full_path)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.send_header("Service-Worker-Allowed", "/")
                self.end_headers()
                return
        if path.startswith("/icons/"):
            rel = os.path.normpath(path[len("/icons/"):]).lstrip("/")
            if ".." in rel:
                self.send_response(403)
                self.end_headers()
                return
            full_path = os.path.join(STATIC_DIR, "icons", rel)
            if not os.path.isfile(full_path):
                self.send_response(404)
                self.end_headers()
                return
            content_type, _ = mimetypes.guess_type(full_path)
            self.send_response(200)
            self.send_header("Content-Type", content_type or "image/png")
            self.send_header("Content-Length", str(os.path.getsize(full_path)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            return
        if path.startswith("/static/"):
            rel = os.path.normpath(path[len("/static/"):]).lstrip("/")
            if ".." in rel:
                self.send_response(403)
                self.end_headers()
                return
            full_path = self._resolve_social_static_path(rel) if rel.startswith("social/") else os.path.join(STATIC_DIR, rel)
            if not full_path or not os.path.isfile(full_path):
                self.send_response(404)
                self.end_headers()
                return
            content_type, _ = mimetypes.guess_type(full_path)
            content_type = content_type or "application/octet-stream"
            size = os.path.getsize(full_path)
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(size))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Cache-Control", "public, max-age=300")
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def _resolve_social_static_path(self, rel: str) -> str:
        """
        Resolve /static/social/... checking persistent /data/social_cache FIRST, then static/social/,
        and self-healing on-demand if a Render redeploy wiped ephemeral slide/reel files!
        """
        sub = rel[len("social/"):] if rel.startswith("social/") else rel
        cache_dir = get_social_storage_dir()
        for cand in (os.path.join(cache_dir, sub), os.path.join(STATIC_DIR, rel)):
            if os.path.isfile(cand) and os.path.getsize(cand) > 0:
                return cand

        # Self-heal IG 4:5 slides
        m_ig = re.match(r"^lesson-(\d+)-ig-slide[1-3]\.(svg|png|jpg)$", sub)
        if m_ig:
            lid = int(m_ig.group(1))
            conn = get_conn()
            try:
                lrow = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
            finally:
                conn.close()
            if lrow:
                generate_ig_carousel_for_lesson(lrow)
                for cand in (os.path.join(cache_dir, sub), os.path.join(STATIC_DIR, rel)):
                    if os.path.isfile(cand) and os.path.getsize(cand) > 0:
                        return cand

        # Self-heal Xiaohongshu 3:4 slides
        m_xhs = re.match(r"^lesson-(\d+)-xhs-slide[1-3]\.(svg|png)$", sub)
        if m_xhs:
            lid = int(m_xhs.group(1))
            conn = get_conn()
            try:
                lrow = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
                tp = conn.execute("SELECT xhs_title FROM threads_posts WHERE lesson_id = ? ORDER BY id DESC LIMIT 1", (lid,)).fetchone()
            finally:
                conn.close()
            if lrow:
                generate_xhs_carousel_for_lesson(lrow, xhs_title=(tp["xhs_title"] if tp and tp["xhs_title"] else ""))
                for cand in (os.path.join(cache_dir, sub), os.path.join(STATIC_DIR, rel)):
                    if os.path.isfile(cand) and os.path.getsize(cand) > 0:
                        return cand

        # Self-heal 9:16 Reels MP4 (via ffmpeg on Render Linux container)
        m_reel = re.match(r"^reels/lesson-(\d+)-reel\.mp4$", sub)
        if m_reel:
            lid = int(m_reel.group(1))
            conn = get_conn()
            try:
                lrow = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
            finally:
                conn.close()
            if lrow:
                generate_reel_mp4_for_lesson(lrow)
                found = find_existing_reel_path(lid)
                if found:
                    return found

        return os.path.join(STATIC_DIR, rel)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path.startswith("/static/"):
            rel = os.path.normpath(path[len("/static/"):]).lstrip("/")
            if ".." in rel:
                self._send_json(403, {"error": "Forbidden"})
                return
            full_path = self._resolve_social_static_path(rel) if rel.startswith("social/") else os.path.join(STATIC_DIR, rel)
            # Dynamically render unique topic-matched cover SVG if a newly auto-published lesson cover isn't pre-baked yet!
            if not os.path.isfile(full_path) and rel.startswith("covers/") and rel.endswith(".svg"):
                m_cov = re.match(r"^covers/(zh|sc|en)/([A-Za-z0-9_-]+)\.svg$", rel)
                if m_cov:
                    c_lang, c_tk = m_cov.group(1), m_cov.group(2)
                    conn = get_conn()
                    try:
                        lrow = conn.execute("SELECT * FROM lessons WHERE topic_key = ? LIMIT 1", (c_tk,)).fetchone()
                        if not lrow:
                            lrow = conn.execute("SELECT * FROM draft_lessons WHERE topic_key = ? LIMIT 1", (c_tk,)).fetchone()
                    finally:
                        conn.close()
                    if lrow:
                        svg_text = render_dynamic_cover_for_lesson(lrow, c_lang)
                        try:
                            os.makedirs(os.path.dirname(full_path), exist_ok=True)
                            with open(full_path, "w", encoding="utf-8") as cf:
                                cf.write(svg_text)
                        except Exception:
                            pass
                        self._send_bytes(200, svg_text.encode("utf-8"), "image/svg+xml; charset=utf-8", [("Cache-Control", "no-cache")])
                        return
            self._send_file(full_path)
            return

        if path == "/healthz":
            self._send_json(200, {"status": "ok", "site": "learnaiasia.com", "hkt": now_hkt_iso()})
            return

        if path == "/manifest.json":
            full_path = os.path.join(STATIC_DIR, "manifest.json")
            if os.path.isfile(full_path):
                with open(full_path, "rb") as mf:
                    self._send_bytes(200, mf.read(), "application/manifest+json; charset=utf-8", [("Cache-Control", "no-cache")])
                return
            self._send_json(404, {"error": "Manifest not found"})
            return

        if path == "/service-worker.js":
            full_path = os.path.join(STATIC_DIR, "service-worker.js")
            if os.path.isfile(full_path):
                with open(full_path, "rb") as swf:
                    self._send_bytes(
                        200,
                        swf.read(),
                        "application/javascript; charset=utf-8",
                        [
                            ("Cache-Control", "no-cache, no-store, must-revalidate"),
                            ("Service-Worker-Allowed", "/"),
                        ],
                    )
                return
            self._send_json(404, {"error": "Service worker not found"})
            return

        if path.startswith("/icons/"):
            rel = os.path.normpath(path[len("/icons/"):]).lstrip("/")
            if ".." in rel:
                self._send_json(403, {"error": "Forbidden"})
                return
            full_path = os.path.join(STATIC_DIR, "icons", rel)
            self._send_file(full_path)
            return

        if path == "/favicon.ico":
            self._send_file(os.path.join(STATIC_DIR, "favicon.svg"), "image/svg+xml")
            return

        if path == "/robots.txt":
            self._handle_robots_txt()
            return

        if path == "/sitemap.xml":
            self._handle_sitemap_xml()
            return

        if path in ("/learnaiasiaadmin", "/learnaiasiaadmin/", "/learnaiadmin", "/learnaiadmin/", "/admin", "/admin/") or (path == "/" and self._is_admin_host()):
            self._send_file(os.path.join(TEMPLATES_DIR, "admin.html"), "text/html; charset=utf-8")
            return

        if path in ("/", "/index.html"):
            self._handle_index_seo(query)
            return

        # Public APIs
        if path == "/api/me":
            self._handle_me()
            return
        if path == "/api/lessons":
            self._handle_list_lessons(query)
            return
        if path == "/api/ai101":
            self._handle_list_ai101(query)
            return
        if path == "/api/custom-qa":
            self._handle_get_custom_qa()
            return
        if path == "/api/payment-config":
            self._handle_payment_config()
            return

        # Admin APIs
        if path == "/api/admin/me":
            self._handle_admin_me()
            return
        if path == "/api/admin/analytics":
            self._handle_admin_analytics()
            return
        if path == "/api/admin/members":
            self._handle_admin_members(query)
            return
        if path == "/api/admin/members/export.csv":
            self._handle_admin_export_csv()
            return
        if path == "/api/admin/lessons":
            self._handle_admin_lessons()
            return
        if path == "/api/admin/payments":
            self._handle_admin_payments()
            return
        if path == "/api/admin/threads":
            self._handle_admin_threads()
            return
        if path == "/api/admin/settings":
            self._handle_admin_get_settings()
            return
        if path == "/api/admin/drafts":
            self._handle_admin_drafts()
            return
        if path == "/api/admin/members":
            self._handle_admin_create_member()
            return
        if path == "/api/admin/sources":
            self._handle_admin_sources()
            return
        if path == "/api/admin/custom-qa":
            self._handle_admin_custom_qa()
            return
        if path == "/api/admin/threads-harvest":
            self._handle_admin_threads_harvest_list()
            return

        self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        self._body_drained = False
        self._drain_body()
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/auth/register":
            self._handle_register()
            return
        if path == "/api/auth/login":
            self._handle_login()
            return
        if path == "/api/auth/logout":
            self._handle_logout(admin_only=False)
            return
        if path == "/api/profile/preferences":
            self._handle_preferences()
            return
        if path == "/api/reminders/read":
            self._handle_reminders_read()
            return
        if path == "/api/reminders/test-8am":
            self._handle_test_8am_reminder()
            return
        if path in ("/api/subscribe", "/api/stripe/create-checkout"):
            self._handle_subscribe()
            return
        if path == "/api/stripe/portal":
            self._handle_stripe_portal()
            return
        if path == "/api/stripe/webhook":
            self._handle_stripe_webhook()
            return
        if path == "/api/payments/manual":
            self._handle_manual_payment()
            return
        if path == "/api/custom-qa/ask":
            self._handle_ask_custom_qa()
            return

        m_unlock = re.fullmatch(r"/api/lessons/(\d+)/unlock", path)
        if m_unlock:
            self._handle_unlock_lesson(int(m_unlock.group(1)))
            return

        m_bm = re.fullmatch(r"/api/lessons/(\d+)/bookmark", path)
        if m_bm:
            self._handle_bookmark_lesson(int(m_bm.group(1)))
            return

        # Admin POST APIs
        if path == "/api/admin/login":
            self._handle_admin_login()
            return
        if path == "/api/admin/logout":
            self._handle_logout(admin_only=True)
            return
        if path == "/api/admin/lessons":
            self._handle_admin_create_lesson()
            return
        if path == "/api/admin/sync-now":
            self._handle_admin_sync_now()
            return
        if path == "/api/admin/threads/generate":
            self._handle_admin_generate_threads()
            return
        if path == "/api/admin/drafts/paste":
            self._handle_admin_paste_draft()
            return
        if path == "/api/admin/members":
            self._handle_admin_create_member()
            return
        if path == "/api/admin/sources":
            self._handle_admin_add_source()
            return
        if path == "/api/admin/email/test-8am":
            self._handle_admin_test_8am_email()
            return

        m_draft = re.fullmatch(r"/api/admin/drafts/(\d+)/review", path)
        if m_draft:
            self._handle_admin_review_draft(int(m_draft.group(1)))
            return

        m_src = re.fullmatch(r"/api/admin/sources/(\d+)/toggle", path)
        if m_src:
            self._handle_admin_toggle_source(int(m_src.group(1)))
            return

        m_tier = re.fullmatch(r"/api/admin/members/(\d+)/tier", path)
        if m_tier:
            self._handle_admin_update_tier(int(m_tier.group(1)))
            return

        m_pay = re.fullmatch(r"/api/admin/payments/(\d+)/review", path)
        if m_pay:
            self._handle_admin_review_payment(int(m_pay.group(1)))
            return

        m_th_pub = re.fullmatch(r"/api/admin/threads/(\d+)/publish", path)
        if m_th_pub:
            self._handle_admin_publish_threads(int(m_th_pub.group(1)))
            return

        m_th_rep = re.fullmatch(r"/api/admin/threads/(\d+)/reply", path)
        if m_th_rep:
            self._handle_admin_publish_threads_reply(int(m_th_rep.group(1)))
            return

        m_th_en = re.fullmatch(r"/api/admin/threads/(\d+)/publish-en", path)
        if m_th_en:
            self._handle_admin_publish_threads_en(int(m_th_en.group(1)))
            return

        m_th_en_rep = re.fullmatch(r"/api/admin/threads/(\d+)/reply-en", path)
        if m_th_en_rep:
            self._handle_admin_publish_threads_en_reply(int(m_th_en_rep.group(1)))
            return

        m_ig_pub = re.fullmatch(r"/api/admin/threads/(\d+)/publish-ig", path)
        if m_ig_pub:
            self._handle_admin_publish_ig(int(m_ig_pub.group(1)))
            return

        if path == "/api/admin/threads-harvest/run":
            self._handle_admin_threads_harvest_run()
            return

        m_qa_prom = re.fullmatch(r"/api/admin/custom-qa/(\d+)/to-draft", path)
        if m_qa_prom:
            self._handle_admin_promote_qa(int(m_qa_prom.group(1)))
            return

        self._send_json(404, {"error": "Endpoint not found"})

    def do_PUT(self):
        self._body_drained = False
        self._drain_body()
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/admin/settings":
            self._handle_admin_put_settings()
            return

        m_lesson = re.fullmatch(r"/api/admin/lessons/(\d+)", path)
        if m_lesson:
            self._handle_admin_update_lesson(int(m_lesson.group(1)))
            return

        m_member = re.fullmatch(r"/api/admin/members/(\d+)", path)
        if m_member:
            self._handle_admin_edit_member(int(m_member.group(1)))
            return

        m_th = re.fullmatch(r"/api/admin/threads/(\d+)", path)
        if m_th:
            self._handle_admin_edit_threads(int(m_th.group(1)))
            return

        self._send_json(404, {"error": "Endpoint not found"})

    def do_DELETE(self):
        self._body_drained = False
        self._drain_body()
        parsed = urlparse(self.path)
        path = parsed.path

        m_lesson = re.fullmatch(r"/api/admin/lessons/(\d+)", path)
        if m_lesson:
            self._handle_admin_delete_lesson(int(m_lesson.group(1)))
            return

        m_member = re.fullmatch(r"/api/admin/members/(\d+)", path)
        if m_member:
            self._handle_admin_delete_member(int(m_member.group(1)))
            return

        m_th = re.fullmatch(r"/api/admin/threads/(\d+)", path)
        if m_th:
            self._handle_admin_delete_threads(int(m_th.group(1)))
            return

        self._send_json(404, {"error": "Endpoint not found"})

    # ---- Public API Handlers ----
    def _handle_payment_config(self):
        conn = get_conn()
        try:
            s = get_settings(conn)
            scfg = _resolve_stripe_config(s)
            self._send_json(
                200,
                {
                    "trial_price_usd": SUBSCRIPTION_TRIAL_USD,
                    "price_hkd": float(s.get("price_hkd") or SUBSCRIPTION_PRICE_HKD),
                    "price_usd": float(s.get("price_usd") or SUBSCRIPTION_PRICE_USD),
                    "stripe_configured": bool(scfg["secret_key"] and scfg["monthly_price_id"]),
                    "first_month_coupon_configured": bool(scfg["first_month_coupon_id"]),
                    "fps_id": s.get("fps_id", ""),
                    "payme_link": s.get("payme_link", ""),
                    "fps_instructions": s.get("fps_instructions", ""),
                },
            )
        finally:
            conn.close()

    def _handle_me(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            extra_headers = []
            pending_payment = None
            if user:
                actor_key = f"user:{user['id']}"
                tier = user["tier"]
                quota = get_quota_status(conn, actor_key, tier)
                unread_reminders = (
                    [
                        dict(r)
                        for r in conn.execute(
                            "SELECT id, reminder_date_hkt, lesson_count, channel, created_at FROM reminder_logs WHERE user_id = ? AND is_read = 0 ORDER BY id DESC LIMIT 5",
                            (user["id"],),
                        ).fetchall()
                    ]
                    if tier == "subscribed"
                    else []
                )
                p_row = conn.execute(
                    "SELECT id, method, amount_hkd, reference_note, status, created_at FROM payment_requests WHERE user_id = ? AND status = 'pending' ORDER BY id DESC LIMIT 1",
                    (user["id"],),
                ).fetchone()
                pending_payment = dict(p_row) if p_row else None
                user_payload = self._public_user_dict(user)
            else:
                guest_token, extra_headers = self._ensure_guest_token(conn)
                actor_key = f"guest:{guest_token}"
                tier = "guest"
                quota = get_quota_status(conn, actor_key, tier)
                unread_reminders = []
                user_payload = None

            last_sync = conn.execute(
                "SELECT run_date_hkt, lessons_added, lessons_merged, created_at FROM sync_logs ORDER BY id DESC LIMIT 1"
            ).fetchone()
            top_hot = conn.execute(
                "SELECT id, title_zh, title_en, hot_score FROM lessons WHERE is_hot = 1 ORDER BY hot_score DESC LIMIT 1"
            ).fetchone()

            self._send_json(
                200,
                {
                    "authenticated": user is not None,
                    "user": user_payload,
                    "quota": quota,
                    "unread_reminders": unread_reminders,
                    "pending_payment": pending_payment,
                    "schedule": next_8am_hkt_info(),
                    "last_sync": dict(last_sync) if last_sync else None,
                    "top_hot_headline": dict(top_hot) if top_hot else None,
                    "subscription_price_hkd": SUBSCRIPTION_PRICE_HKD,
                    "subscription_price_usd": SUBSCRIPTION_PRICE_USD,
                },
                extra_headers,
            )
        finally:
            conn.close()

    def _handle_register(self):
        body = self._read_json()
        email = (body.get("email") or "").strip().lower()
        display_name = (body.get("display_name") or "").strip()
        dob = (body.get("date_of_birth") or "").strip()
        password = body.get("password") or ""
        profession = (body.get("profession") or "admin_hr").strip()
        preferred_lang = body.get("preferred_lang") if body.get("preferred_lang") in ("zh", "en") else "zh"
        daily_reminder = 1 if body.get("daily_reminder", True) else 0

        if not display_name or len(display_name) < 2:
            self._send_json(400, {"error": "請輸入姓名或稱呼 / Please enter your name.", "field": "display_name"})
            return
        if not EMAIL_RE.match(email):
            self._send_json(400, {"error": "請輸入有效的電郵地址 / Please enter a valid email address.", "field": "email"})
            return
        if len(password) < 8:
            self._send_json(400, {"error": "密碼必須為 8 位或以上 / Password must be at least 8 characters.", "field": "password"})
            return
        try:
            dob_date = datetime.strptime(dob, "%Y-%m-%d").date()
            age = calculate_age(dob)
            if dob_date >= now_hkt().date() or age < 10 or age > 115:
                raise ValueError("invalid dob range")
        except Exception:
            self._send_json(
                400,
                {"error": "請選擇有效的出生年月日 / Please provide a valid Date of Birth.", "field": "date_of_birth"},
            )
            return

        allowed_profs = {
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
            "other",
        }
        if profession not in allowed_profs:
            profession = "other"

        conn = get_conn()
        try:
            if conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
                self._send_json(
                    409,
                    {"error": "此電郵已被註冊，請直接登入 / This email is already registered.", "field": "email"},
                )
                return

            now_iso = now_hkt_iso()
            # Free members do NOT receive daily 08:00 reminders (Pro-only perk)
            cur = conn.execute(
                """
                INSERT INTO users (
                    email, display_name, date_of_birth, password_hash,
                    role, tier, profession, preferred_lang, daily_reminder,
                    created_at, last_login_at
                ) VALUES (?, ?, ?, ?, 'member', 'free', ?, ?, 0, ?, ?)
                """,
                (email, display_name, dob, hash_password(password), profession, preferred_lang, now_iso, now_iso),
            )
            uid = cur.lastrowid

            _, cookie_header = self._create_session(conn, uid, is_admin=False)
            user = conn.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
            quota = get_quota_status(conn, f"user:{uid}", user["tier"])
            self._send_json(
                201,
                {"user": self._public_user_dict(user), "quota": quota},
                [("Set-Cookie", cookie_header)],
            )
        finally:
            conn.close()

    def _handle_login(self):
        body = self._read_json()
        email = (body.get("email") or "").strip().lower()
        password = body.get("password") or ""
        conn = get_conn()
        try:
            user = conn.execute("SELECT * FROM users WHERE lower(email) = ?", (email,)).fetchone()
            if not user or not verify_password(password, user["password_hash"]):
                self._send_json(401, {"error": "電郵或密碼錯誤 / Invalid email or password."})
                return
            _, cookie_header = self._create_session(conn, user["id"], is_admin=False)
            quota = get_quota_status(conn, f"user:{user['id']}", user["tier"])
            self._send_json(
                200,
                {"user": self._public_user_dict(user), "quota": quota},
                [("Set-Cookie", cookie_header)],
            )
        finally:
            conn.close()

    def _handle_logout(self, admin_only: bool = False):
        cks = self._parse_cookies()
        cookie_name = "learnai_admin_session" if admin_only else "learnai_session"
        token = cks.get(cookie_name)
        if token:
            conn = get_conn()
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()
            conn.close()
        self._send_json(
            200,
            {"ok": True},
            [("Set-Cookie", f"{cookie_name}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")],
        )

    def _handle_preferences(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "請先登入 / Please sign in first."})
                return
            body = self._read_json()
            is_pro = user["tier"] == "subscribed"
            reminder = (1 if body.get("daily_reminder", bool(user["daily_reminder"])) else 0) if is_pro else 0
            web_push = (1 if body.get("web_push_enabled", bool(user["web_push_enabled"])) else 0) if is_pro else 0
            lang = body.get("preferred_lang", user["preferred_lang"])
            if lang not in ("zh", "sc", "en"):
                lang = user["preferred_lang"]
            prof = body.get("profession", user["profession"])
            conn.execute(
                "UPDATE users SET daily_reminder = ?, web_push_enabled = ?, preferred_lang = ?, profession = ? WHERE id = ?",
                (reminder, web_push, lang, prof, user["id"]),
            )
            conn.commit()
            updated = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
            self._send_json(200, {"user": self._public_user_dict(updated)})
        finally:
            conn.close()

    def _handle_reminders_read(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "Unauthorized"})
                return
            conn.execute("UPDATE reminder_logs SET is_read = 1 WHERE user_id = ?", (user["id"],))
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_test_8am_reminder(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user or user["tier"] != "subscribed":
                self._send_json(403, {"error": "每日 08:00 三合一提醒為訂閱會員 Pro 專享 / Pro members only."})
                return
            top_hot = conn.execute("SELECT title_zh, title_en FROM lessons ORDER BY hot_score DESC LIMIT 1").fetchone()
            self._send_json(
                200,
                {
                    "ok": True,
                    "title_zh": "☀️ 早上 8:00 Learn AI Asia 每日新知已更新！",
                    "body_zh": f"今日最熱門：{top_hot['title_zh'] if top_hot else '最新 AI 技巧與 Prompt'} — 點擊立即查看！",
                    "title_en": "☀️ 8:00 AM HKT Learn AI Asia Daily Briefing!",
                    "body_en": f"Top Hot Post: {top_hot['title_en'] if top_hot else 'Fresh AI Workflows'} — Tap to read now!",
                },
            )
        finally:
            conn.close()

    def _handle_subscribe(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "請先註冊或登入會員 / Please register or sign in before subscribing."})
                return
            body = self._read_json()
            payment_method = (body.get("payment_method") or "stripe_card").strip()
            settings = get_settings(conn)
            scfg = _resolve_stripe_config(settings)
            sk = scfg["secret_key"]
            monthly_price_id = scfg["monthly_price_id"]
            first_month_coupon_id = scfg["first_month_coupon_id"]

            # Real Stripe Checkout when STRIPE_SECRET_KEY (sk_* or rk_*) is configured
            if payment_method.startswith("stripe") and sk:
                if not monthly_price_id:
                    print(
                        "[stripe] ERROR: STRIPE_MONTHLY_PRICE_ID is not set! "
                        "Configure STRIPE_MONTHLY_PRICE_ID (US$4.99/mo Price ID) in Render env vars or Admin Settings.",
                        flush=True,
                    )
                    self._send_json(
                        503,
                        {
                            "error": "Stripe 月費商品（STRIPE_MONTHLY_PRICE_ID）尚未設定，請先於 Render 環境變數或管理後台填入正價 US$4.99/月 Price ID。",
                        },
                    )
                    return
                if not first_month_coupon_id:
                    print(
                        "[stripe] WARNING: STRIPE_FIRST_MONTH_COUPON_ID is not set — "
                        "creating Checkout Session at regular US$4.99/mo without first-month US$3.99 discount.",
                        flush=True,
                    )
                try:
                    site_url = settings.get("site_domain") or f"http://{self.headers.get('Host', '127.0.0.1:8787')}"
                    session = create_stripe_checkout_session(
                        sk,
                        monthly_price_id,
                        user["email"],
                        user["id"],
                        site_url,
                        coupon_id=first_month_coupon_id,
                    )
                    if session.get("url"):
                        self._send_json(200, {"ok": True, "mode": "stripe_live_redirect", "checkout_url": session["url"]})
                        return
                except Exception as exc:
                    self._send_json(502, {"error": f"Stripe Checkout 建立失敗：{exc}"})
                    return

            # Smooth instant activation (Demo / Test mode when Stripe keys are not yet added)
            now_iso = now_hkt_iso()
            next_bill = (now_hkt() + timedelta(days=30)).strftime("%Y-%m-%d")
            conn.execute(
                "UPDATE users SET tier = 'subscribed', subscribed_at = ?, subscription_expires_at = ?, daily_reminder = 1 WHERE id = ?",
                (now_iso, next_bill, user["id"]),
            )
            conn.execute(
                """
                INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, created_at, next_billing_date)
                VALUES (?, 'Pro Monthly (首月 US$1 試用，次月起 US$4.99)', ?, ?, 'active', ?, ?, ?)
                """,
                (user["id"], SUBSCRIPTION_TRIAL_USD, 8.0, payment_method, now_iso, next_bill),
            )
            conn.commit()
            updated = conn.execute("SELECT * FROM users WHERE id = ?", (user["id"],)).fetchone()
            quota = get_quota_status(conn, f"user:{user['id']}", "subscribed")
            self._send_json(
                200,
                {
                    "ok": True,
                    "mode": "instant_activated",
                    "user": self._public_user_dict(updated),
                    "quota": quota,
                    "next_billing_date": next_bill,
                    "trial_price_usd": SUBSCRIPTION_TRIAL_USD,
                    "amount_hkd": SUBSCRIPTION_PRICE_HKD,
                    "amount_usd": SUBSCRIPTION_PRICE_USD,
                },
            )
        finally:
            conn.close()

    def _handle_stripe_portal(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "請先登入 / Please sign in first."})
                return
            settings = get_settings(conn)
            sk = _resolve_stripe_config(settings)["secret_key"]
            cust_id = (user["stripe_customer_id"] or "").strip()
            if not sk or not cust_id:
                self._send_json(
                    400,
                    {"error": "此帳號目前為測試或手動 FPS/PayMe 訂閱，如需取消或更改請聯絡管理員（或填入正式 Stripe 金鑰後使用自助管理門戶）。"},
                )
                return
            site_url = settings.get("site_domain") or f"http://{self.headers.get('Host', '127.0.0.1:8787')}"
            portal = create_stripe_portal_session(sk, cust_id, site_url)
            self._send_json(200, {"ok": True, "portal_url": portal.get("url", "")})
        except Exception as exc:
            self._send_json(502, {"error": f"Stripe Portal 錯誤：{exc}"})
        finally:
            conn.close()

    def _handle_stripe_webhook(self):
        raw_body = self._drain_body()
        conn = get_conn()
        try:
            settings = get_settings(conn)
            wh_secret = (settings.get("stripe_webhook_secret") or "").strip()
            sig_header = self.headers.get("Stripe-Signature", "")
            if wh_secret:
                # Verify Stripe t=...,v1=... signature
                parts = dict(p.split("=", 1) for p in sig_header.split(",") if "=" in p)
                ts = parts.get("t", "")
                v1 = parts.get("v1", "")
                signed_payload = f"{ts}.".encode("utf-8") + raw_body
                expected = hmac.new(wh_secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
                if not v1 or not hmac.compare_digest(expected, v1):
                    self._send_json(400, {"error": "Invalid Stripe signature"})
                    return

            event = json.loads(raw_body.decode("utf-8") or "{}")
            etype = event.get("type", "")
            obj = (event.get("data") or {}).get("object") or {}

            if etype == "checkout.session.completed":
                uid = obj.get("client_reference_id")
                cust_id = obj.get("customer", "")
                if uid:
                    now_iso = now_hkt_iso()
                    next_bill = (now_hkt() + timedelta(days=30)).strftime("%Y-%m-%d")
                    raw_total = obj.get("amount_total")
                    paid_usd = round(raw_total / 100.0, 2) if isinstance(raw_total, (int, float)) else SUBSCRIPTION_TRIAL_USD
                    paid_hkd = round(paid_usd * 7.8, 2)
                    conn.execute(
                        "UPDATE users SET tier = 'subscribed', subscribed_at = ?, subscription_expires_at = ?, stripe_customer_id = ? WHERE id = ?",
                        (now_iso, next_bill, cust_id, int(uid)),
                    )
                    conn.execute(
                        """
                        INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, reference_code, created_at, next_billing_date)
                        VALUES (?, 'Pro Monthly (Stripe 首月 US$1 / 次月 US$4.99)', ?, ?, 'active', 'stripe_live', ?, ?, ?)
                        """,
                        (int(uid), paid_usd, paid_hkd, obj.get("id", ""), now_iso, next_bill),
                    )
                    conn.commit()
            elif etype == "invoice.payment_succeeded":
                cust_id = obj.get("customer", "")
                if cust_id:
                    u = conn.execute("SELECT id FROM users WHERE stripe_customer_id = ?", (cust_id,)).fetchone()
                    if u:
                        now_iso = now_hkt_iso()
                        next_bill = (now_hkt() + timedelta(days=30)).strftime("%Y-%m-%d")
                        raw_paid = obj.get("amount_paid")
                        paid_usd = round(raw_paid / 100.0, 2) if isinstance(raw_paid, (int, float)) else SUBSCRIPTION_PRICE_USD
                        paid_hkd = round(paid_usd * 7.8, 2)
                        conn.execute(
                            "UPDATE users SET tier = 'subscribed', subscription_expires_at = ? WHERE id = ?",
                            (next_bill, u["id"]),
                        )
                        conn.execute(
                            """
                            INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, reference_code, created_at, next_billing_date)
                            VALUES (?, 'Pro Monthly Renewal (Stripe US$4.99)', ?, ?, 'active', 'stripe_renewal', ?, ?, ?)
                            """,
                            (u["id"], paid_usd, paid_hkd, obj.get("id", ""), now_iso, next_bill),
                        )
                        conn.commit()
            elif etype == "customer.subscription.deleted":
                cust_id = obj.get("customer", "")
                if cust_id:
                    conn.execute("UPDATE users SET tier = 'free' WHERE stripe_customer_id = ?", (cust_id,))
                    conn.commit()

            self._send_json(200, {"received": True})
        finally:
            conn.close()

    def _handle_manual_payment(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "請先登入會員再提交轉帳紀錄 / Please sign in first."})
                return
            body = self._read_json()
            method = body.get("method") if body.get("method") in ("fps", "payme") else "fps"
            ref = (body.get("reference_note") or "").strip()
            if len(ref) < 3:
                self._send_json(400, {"error": "請填寫 FPS / PayMe 參考編號或轉帳備註 / Please enter your transfer reference."})
                return
            cur = conn.execute(
                """
                INSERT INTO payment_requests (user_id, method, amount_hkd, reference_note, status, created_at)
                VALUES (?, ?, ?, ?, 'pending', ?)
                """,
                (user["id"], method, SUBSCRIPTION_PRICE_HKD, ref, now_hkt_iso()),
            )
            conn.commit()
            self._send_json(
                201,
                {
                    "ok": True,
                    "request_id": cur.lastrowid,
                    "message_zh": "已收到你的轉帳紀錄！管理員於後台確認後將即時為你開通 30 日 Pro 訂閱會員。",
                    "message_en": "Transfer submitted! Your 30-day Pro access activates immediately once approved by admin.",
                },
            )
        finally:
            conn.close()

    def _serialize_qa_row(self, r) -> dict:
        return {
            "id": r["id"],
            "ask_date_hkt": r["ask_date_hkt"],
            "lang": r["lang"],
            "target_tool": r["target_tool"],
            "question_text": r["question_text"],
            "has_image": bool(r["has_image"]),
            "title": r["title"],
            "summary": r["summary"],
            "steps": json.loads(r["steps_json"] or "[]"),
            "prompt": r["prompt_text"],
            "tips": json.loads(r["tips_json"] or "[]"),
            "related": json.loads(r["related_lessons_json"] or "[]"),
            "used_web_search": bool(r["used_web_search"]),
            "model_used": r["model_used"],
            "promoted_draft_id": r["promoted_draft_id"] or 0,
            "created_at": r["created_at"],
        }

    def _handle_get_custom_qa(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            settings = get_settings(conn)
            pro_limit = max(1, int(settings.get("qa_pro_daily_limit") or 10))
            gemini_configured = bool((settings.get("gemini_api_key") or "").strip())
            today = today_hkt_str()

            if not user:
                self._send_json(
                    200,
                    {
                        "allowed": False,
                        "can_ask": False,
                        "is_free_trial": False,
                        "free_trial_limit": FREE_QA_LIFETIME_LIMIT,
                        "free_trial_used": 0,
                        "free_trial_remaining": FREE_QA_LIFETIME_LIMIT,
                        "reason": "LOGIN_FOR_FREE_TRIAL",
                        "tier": "guest",
                        "daily_limit": pro_limit,
                        "used_today": 0,
                        "remaining_today": 0,
                        "gemini_configured": gemini_configured,
                        "history": [],
                    },
                )
                return

            is_pro = user["tier"] == "subscribed" or user["role"] == "admin"
            used_today = conn.execute(
                "SELECT COUNT(*) AS c FROM custom_qa_logs WHERE user_id = ? AND ask_date_hkt = ?",
                (user["id"], today),
            ).fetchone()["c"]
            lifetime_used = conn.execute(
                "SELECT COUNT(*) AS c FROM custom_qa_logs WHERE user_id = ?",
                (user["id"],),
            ).fetchone()["c"]
            rows = conn.execute(
                "SELECT * FROM custom_qa_logs WHERE user_id = ? ORDER BY id DESC LIMIT 20",
                (user["id"],),
            ).fetchall()

            if is_pro:
                can_ask = used_today < pro_limit
                self._send_json(
                    200,
                    {
                        "allowed": True,
                        "can_ask": can_ask,
                        "is_free_trial": False,
                        "free_trial_limit": FREE_QA_LIFETIME_LIMIT,
                        "free_trial_used": lifetime_used,
                        "free_trial_remaining": 0,
                        "reason": "",
                        "tier": user["tier"],
                        "daily_limit": pro_limit,
                        "used_today": used_today,
                        "remaining_today": max(0, pro_limit - used_today),
                        "gemini_configured": gemini_configured,
                        "history": [self._serialize_qa_row(r) for r in rows],
                    },
                )
                return

            free_remaining = max(0, FREE_QA_LIFETIME_LIMIT - lifetime_used)
            self._send_json(
                200,
                {
                    "allowed": True,
                    "can_ask": free_remaining > 0,
                    "is_free_trial": True,
                    "free_trial_limit": FREE_QA_LIFETIME_LIMIT,
                    "free_trial_used": lifetime_used,
                    "free_trial_remaining": free_remaining,
                    "reason": "" if free_remaining > 0 else "FREE_TRIAL_USED",
                    "tier": user["tier"],
                    "daily_limit": FREE_QA_LIFETIME_LIMIT,
                    "used_today": lifetime_used,
                    "remaining_today": free_remaining,
                    "pro_daily_limit": pro_limit,
                    "gemini_configured": gemini_configured,
                    "history": [self._serialize_qa_row(r) for r in rows],
                },
            )
        finally:
            conn.close()

    def _handle_ask_custom_qa(self):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(
                    401,
                    {
                        "error_code": "LOGIN_FOR_FREE_TRIAL",
                        "error": "免費註冊會員即送 1 次「客製化 AI 解答」免費體驗（支援貼圖讀圖＋專屬教學）！",
                        "error_zh": "免費註冊會員即送 1 次「客製化 AI 解答」免費體驗（支援貼圖讀圖＋專屬教學）！",
                        "error_sc": "免费注册会员即送 1 次「定制化 AI 解答」免费体验（支持贴图读图＋专属教学）！",
                        "error_en": "Register free to get 1 free Custom AI Q&A trial (with screenshot analysis & tailored playbook)!",
                        "upgrade_target": "free",
                    },
                )
                return

            settings = get_settings(conn)
            pro_limit = max(1, int(settings.get("qa_pro_daily_limit") or 10))
            today = today_hkt_str()
            is_pro = user["tier"] == "subscribed" or user["role"] == "admin"
            used_today = conn.execute(
                "SELECT COUNT(*) AS c FROM custom_qa_logs WHERE user_id = ? AND ask_date_hkt = ?",
                (user["id"], today),
            ).fetchone()["c"]
            lifetime_used = conn.execute(
                "SELECT COUNT(*) AS c FROM custom_qa_logs WHERE user_id = ?",
                (user["id"],),
            ).fetchone()["c"]

            if not is_pro and lifetime_used >= FREE_QA_LIFETIME_LIMIT:
                self._send_json(
                    403,
                    {
                        "error_code": "FREE_QA_TRIAL_USED",
                        "error": "你已完成免費會員 1 次客製化解答體驗！以首月 US$1 試用 Pro（其後每月 US$4.99，隨時可取消）立即解鎖每日 10 次讀圖＋全網搜尋解答。",
                        "error_zh": "你已完成免費會員 1 次客製化解答體驗！以首月 US$1 試用 Pro（其後每月 US$4.99，隨時可取消）立即解鎖每日 10 次讀圖＋全網搜尋解答。",
                        "error_sc": "你已完成免费会员 1 次定制化解答体验！以首月 US$1 试用 Pro（其后每月 US$4.99，随时可取消）立即解锁每日 10 次读图＋全网搜索解答。",
                        "error_en": "You've used your 1 free Custom AI Q&A trial! Start Pro at US$1 for your first month (then US$4.99/mo, cancel anytime) to unlock 10/day.",
                        "upgrade_target": "subscribed",
                    },
                )
                return

            if is_pro and used_today >= pro_limit:
                self._send_json(
                    429,
                    {
                        "error_code": "QA_QUOTA_EXCEEDED",
                        "error": f"你今日的 {pro_limit} 次客製化解答額度已用完，明日香港時間 00:00 自動重置！",
                        "daily_limit": pro_limit,
                        "used_today": used_today,
                        "remaining_today": 0,
                    },
                )
                return

            body = self._read_json()
            question = (body.get("question") or "").strip()
            if len(question) < 4:
                self._send_json(400, {"error": "請輸入至少 4 個字的問題描述（愈具體解答愈精準！）"})
                return
            if len(question) > 3000:
                question = question[:3000]

            target_tool = (body.get("target_tool") or "auto").strip().lower()
            lang = (body.get("lang") or user["preferred_lang"] or "zh").strip().lower()
            if lang not in ("zh", "sc", "en"):
                lang = "zh"

            image_b64 = (body.get("image_base64") or "").strip()
            image_mime = (body.get("image_mime") or "").strip().lower()
            if image_b64:
                if image_mime not in ("image/jpeg", "image/png", "image/webp"):
                    self._send_json(400, {"error": "僅支援 PNG / JPG / WebP 圖片格式"})
                    return
                if len(image_b64) > 5_200_000:
                    self._send_json(400, {"error": "圖片檔案過大，請重新選擇或壓縮後再上傳"})
                    return

            gemini_key = (settings.get("gemini_api_key") or "").strip()
            enable_search = (settings.get("qa_enable_google_search") or "1") == "1"

            ans = answer_custom_question(
                conn=conn,
                question=question,
                target_tool=target_tool,
                lang=lang,
                image_base64=image_b64,
                image_mime=image_mime,
                gemini_key=gemini_key,
                enable_search=enable_search,
            )

            now_iso = now_hkt_iso()
            cur = conn.execute(
                """
                INSERT INTO custom_qa_logs (
                    user_id, ask_date_hkt, lang, target_tool, question_text, has_image,
                    title, summary, steps_json, prompt_text, tips_json, related_lessons_json,
                    used_web_search, model_used, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user["id"],
                    today,
                    lang,
                    ans["recommended_tool"],
                    question,
                    1 if image_b64 else 0,
                    ans["title"],
                    ans["summary"],
                    json.dumps(ans["steps"], ensure_ascii=False),
                    ans["prompt"],
                    json.dumps(ans["tips"], ensure_ascii=False),
                    json.dumps(ans["related"], ensure_ascii=False),
                    1 if ans["used_web_search"] else 0,
                    ans["model_used"],
                    now_iso,
                ),
            )
            new_id = cur.lastrowid
            conn.commit()

            saved = conn.execute("SELECT * FROM custom_qa_logs WHERE id = ?", (new_id,)).fetchone()
            if is_pro:
                new_used = used_today + 1
                self._send_json(
                    201,
                    {
                        "ok": True,
                        "answer": self._serialize_qa_row(saved),
                        "is_free_trial": False,
                        "can_ask": new_used < pro_limit,
                        "daily_limit": pro_limit,
                        "used_today": new_used,
                        "remaining_today": max(0, pro_limit - new_used),
                    },
                )
            else:
                new_lifetime = lifetime_used + 1
                free_rem = max(0, FREE_QA_LIFETIME_LIMIT - new_lifetime)
                self._send_json(
                    201,
                    {
                        "ok": True,
                        "answer": self._serialize_qa_row(saved),
                        "is_free_trial": True,
                        "can_ask": free_rem > 0,
                        "free_trial_limit": FREE_QA_LIFETIME_LIMIT,
                        "free_trial_used": new_lifetime,
                        "free_trial_remaining": free_rem,
                        "daily_limit": FREE_QA_LIFETIME_LIMIT,
                        "used_today": new_lifetime,
                        "remaining_today": free_rem,
                        "pro_daily_limit": pro_limit,
                    },
                )
        finally:
            conn.close()

    def _handle_admin_threads_harvest_list(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                """
                SELECT q.*, l.title_zh AS lesson_title_zh
                FROM threads_harvested_questions q
                LEFT JOIN lessons l ON l.id = q.lesson_id
                ORDER BY q.id DESC
                LIMIT 30
                """
            ).fetchall()
            self._send_json(200, {"items": [dict(r) for r in rows]})
        finally:
            conn.close()

    def _handle_admin_threads_harvest_run(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            max_n = int(body.get("limit") or 2)
            res = run_threads_question_harvest(conn, max_items=max_n, force_publish=True)
            self._send_json(200, res)
        finally:
            conn.close()

    def _handle_admin_custom_qa(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                """
                SELECT q.*, u.display_name, u.profession
                FROM custom_qa_logs q
                LEFT JOIN users u ON u.id = q.user_id
                ORDER BY q.id DESC
                LIMIT 30
                """
            ).fetchall()
            out = []
            for r in rows:
                d = self._serialize_qa_row(r)
                d["member_name"] = r["display_name"] or "Member"
                d["member_profession"] = r["profession"] or "admin_hr"
                out.append(d)
            self._send_json(200, {"items": out})
        finally:
            conn.close()

    def _handle_admin_promote_qa(self, qa_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            row = conn.execute(
                """
                SELECT q.*, u.profession
                FROM custom_qa_logs q
                LEFT JOIN users u ON u.id = q.user_id
                WHERE q.id = ?
                """,
                (qa_id,),
            ).fetchone()
            if not row:
                self._send_json(404, {"error": "Q&A record not found"})
                return
            settings = get_settings(conn)
            gemini_key = (settings.get("gemini_api_key") or "").strip()
            prof = row["profession"] if row["profession"] else "admin_hr"
            raw_material = (
                f"Title: {row['title']}\n"
                f"Question: {row['question_text']}\n"
                f"Summary: {row['summary']}\n"
                f"Steps: {row['steps_json']}\n"
                f"Prompt: {row['prompt_text']}"
            )
            draft_item = rewrite_raw_post_to_draft(
                raw_text=raw_material,
                ai_tool=row["target_tool"] if row["target_tool"] in ("chatgpt", "gemini", "antigravity", "claude", "muse", "deepseek") else "chatgpt",
                professions=[prof],
                likes=1250,
                comments=160,
                shares=240,
                origin_label="會員客製提問靈感庫（已匿名去圖）",
                gemini_key=gemini_key,
            )
            draft_id, st = enqueue_draft_lesson(conn, draft_item)
            conn.execute("UPDATE custom_qa_logs SET promoted_draft_id = ? WHERE id = ?", (draft_id, qa_id))
            conn.commit()
            self._send_json(201, {"ok": True, "draft_id": draft_id, "status": st})
        finally:
            conn.close()

    def _handle_list_ai101(self, query: dict):
        chapter = (query.get("chapter") or ["all"])[0]
        q = (query.get("q") or [""])[0]
        self._send_json(200, get_ai101_payload(chapter=chapter, q=q))

    def _handle_list_lessons(self, query: dict):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            extra_headers = []
            if user:
                actor_key = f"user:{user['id']}"
                tier = user["tier"]
                bm_ids = {
                    r["lesson_id"]
                    for r in conn.execute("SELECT lesson_id FROM bookmarks WHERE user_id = ?", (user["id"],)).fetchall()
                }
            else:
                guest_token, extra_headers = self._ensure_guest_token(conn)
                actor_key = f"guest:{guest_token}"
                tier = "guest"
                bm_ids = set()

            quota = get_quota_status(conn, actor_key, tier)
            unlocked_set = set(quota["unlocked_lesson_ids"])

            category = (query.get("category", [""])[0] or "").strip().lower()
            ai_tool = (query.get("ai_tool", [""])[0] or "").strip().lower()
            profession = (query.get("profession", [""])[0] or "").strip().lower()
            date_filter = (query.get("date", [""])[0] or "").strip()
            search_q = (query.get("q", [""])[0] or "").strip().lower()
            only_bm = query.get("bookmarked", ["0"])[0] == "1"

            order_sql = "ORDER BY hot_score DESC, published_date DESC" if category == "hot" else "ORDER BY published_date DESC, hot_score DESC"
            rows = conn.execute(f"SELECT * FROM lessons {order_sql}").fetchall()

            dates = sorted({r["published_date"] for r in rows}, reverse=True)
            tool_counts = {"all": len(rows), "life": 0, "work": 0, "hot": 0, "chatgpt": 0, "gemini": 0, "antigravity": 0, "claude": 0, "muse": 0, "deepseek": 0}
            prof_counts = {}
            for r in rows:
                track = (r["content_track"] or "work") if "content_track" in r.keys() else "work"
                if track == "life":
                    tool_counts["life"] += 1
                else:
                    tool_counts["work"] += 1
                if r["is_hot"] == 1:
                    tool_counts["hot"] += 1
                if r["ai_tool"] in tool_counts:
                    tool_counts[r["ai_tool"]] += 1
                for p in json.loads(r["professions"] or "[]"):
                    prof_counts[p] = prof_counts.get(p, 0) + 1

            result = []
            for r in rows:
                track = (r["content_track"] or "work") if "content_track" in r.keys() else "work"
                if only_bm:
                    if r["id"] not in bm_ids:
                        continue
                else:
                    if category == "hot" and r["is_hot"] != 1:
                        continue
                    if category == "life" and track != "life":
                        continue
                    if category == "work" and track != "work":
                        continue
                    if ai_tool and ai_tool not in ("all", "hot", "life", "work") and r["ai_tool"] != ai_tool:
                        continue
                    # In 'life' category, NO profession filter is applied!
                    if category != "life":
                        profs = json.loads(r["professions"] or "[]")
                        if profession and profession != "all":
                            if profession == "worker":
                                if not any(p != "student" for p in profs):
                                    continue
                            elif profession not in profs:
                                continue
                    if date_filter and date_filter != "all" and r["published_date"] != date_filter:
                        continue
                if search_q:
                    haystack = (
                        f"{r['title_zh']} {to_simplified(r['title_zh'])} {r['title_en']} "
                        f"{r['summary_zh']} {to_simplified(r['summary_zh'])} {r['summary_en']} {r['ai_tool']}"
                    ).lower()
                    if search_q not in haystack:
                        continue

                # Rolling 7-Day Window: recent 7 days (including Hot!) open to Guest (1/day) & Free (2/day);
                # 7+ day historical playbooks belong to the Pro Archive Vault.
                archive_locked = (tier != "subscribed") and is_archive_lesson(r["published_date"])
                is_unlocked = (not archive_locked) and ((tier == "subscribed") or (r["id"] in unlocked_set))
                result.append(
                    serialize_lesson(
                        r,
                        locked=not is_unlocked,
                        is_bookmarked=r["id"] in bm_ids,
                        hot_locked=False,
                        archive_locked=archive_locked,
                    )
                )

            self._send_json(
                200,
                {
                    "lessons": result,
                    "quota": quota,
                    "dates": dates,
                    "tool_counts": tool_counts,
                    "profession_counts": prof_counts,
                    "today_hkt": today_hkt_str(),
                },
                extra_headers,
            )
        finally:
            conn.close()

    def _handle_unlock_lesson(self, lesson_id: int):
        conn = get_conn()
        try:
            row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
            if not row:
                self._send_json(404, {"error": "找不到該教學 / Lesson not found."})
                return

            user = self._get_session_user(conn, admin_only=False)
            extra_headers = []
            if user:
                actor_key = f"user:{user['id']}"
                tier = user["tier"]
                is_bm = (
                    conn.execute(
                        "SELECT 1 FROM bookmarks WHERE user_id = ? AND lesson_id = ?", (user["id"], lesson_id)
                    ).fetchone()
                    is not None
                )
            else:
                guest_token, extra_headers = self._ensure_guest_token(conn)
                actor_key = f"guest:{guest_token}"
                tier = "guest"
                is_bm = False

            # 7+ Day Pro Archive Vault Gate (recent 7 days including Hot posts are open to Guest 1/day & Free 2/day!)
            if tier != "subscribed" and is_archive_lesson(row["published_date"]):
                record_lesson_click(conn, actor_key, lesson_id, unlocked=False, source_context="archive_gate")
                quota = get_quota_status(conn, actor_key, tier)
                pub_d = row["published_date"] or ""
                steps_raw = json.loads(row["steps_zh"]) if row["steps_zh"] else []
                self._send_json(
                    403,
                    {
                        "error_code": "ARCHIVE_PRO_ONLY",
                        "error_zh": f"此篇屬於「{ARCHIVE_WINDOW_DAYS} 日前歷史精華檔案庫」（發佈於 {pub_d}），為 Pro 訂閱會員專享。首月僅需 US$1 試用（其後每月 US$4.99，隨時可取消），即時解鎖全站歷史精華與無限閱讀。",
                        "error_sc": f"此篇属于「{ARCHIVE_WINDOW_DAYS} 日前历史精华档案库」（发布于 {pub_d}），为 Pro 订阅会员专享。首月仅需 US$1 试用（其后每月 US$4.99，随时可取消），即时解锁全站历史精华与无限阅读。",
                        "error_en": f"This playbook is in the {ARCHIVE_WINDOW_DAYS}+ Day Pro Archive Vault (published {pub_d}). Start Pro at US$1 for your first month (then US$4.99/mo, cancel anytime) to unlock the entire archive and unlimited reads.",
                        "quota": quota,
                        "upgrade_target": "subscribed",
                        "preview": {
                            "id": row["id"],
                            "ai_tool": row["ai_tool"],
                            "published_date": pub_d,
                            "read_minutes": row["read_minutes"] or 3,
                            "title_zh": row["title_zh"],
                            "title_sc": to_simplified(row["title_zh"]),
                            "title_en": row["title_en"],
                            "summary_zh": row["summary_zh"],
                            "summary_sc": to_simplified(row["summary_zh"]),
                            "summary_en": row["summary_en"],
                            "step_count": len(steps_raw),
                            "has_prompt": bool((row["prompt_zh"] or row["prompt_en"] or "").strip()),
                            "is_hot": bool(row["is_hot"]),
                        },
                    },
                    extra_headers,
                )
                return

            allowed, quota = record_lesson_read(conn, actor_key, tier, lesson_id)
            if not allowed:
                record_lesson_click(conn, actor_key, lesson_id, unlocked=False, source_context="quota_gate")
                msg_zh = (
                    "你已用完今日訪客 1 篇免費額度。免費註冊即時升級至每日 2 篇（近 7 日任睇，包熱門）＋ 個人收藏 ＋ 送 1 次客製化 AI 解答體驗！"
                    if tier == "guest"
                    else "你已用完今日免費會員 2 篇額度。升級 Pro（首月 US$1 試用，其後每月 US$4.99，隨時可取消）即時解鎖無限閱讀、全部歷史精華庫、每日 08:00 提醒與每日 10 次客製化 AI 解答！"
                )
                msg_sc = (
                    "你已用完今日访客 1 篇免费额度。免费注册即时升级至每日 2 篇（近 7 日任看，含热门）＋ 个人收藏 ＋ 送 1 次定制化 AI 解答体验！"
                    if tier == "guest"
                    else "你已用完今日免费会员 2 篇额度。升级 Pro（首月 US$1 试用，其后每月 US$4.99，随时可取消）即时解锁无限阅读、全部历史精华库、每日 08:00 提醒与每日 10 次定制化 AI 解答！"
                )
                msg_en = (
                    "You've used today's 1 free guest read. Register free for 2/day (last 7 days incl. Hot), personal bookmarks & 1 free Custom AI Q&A trial!"
                    if tier == "guest"
                    else "You've used today's 2 free member reads. Start Pro at US$1 for your first month (then US$4.99/mo, cancel anytime) for unlimited reads, full archive, 8 AM reminders & 10/day Custom Q&A!"
                )
                self._send_json(
                    403,
                    {
                        "error_code": "QUOTA_EXCEEDED",
                        "error_zh": msg_zh,
                        "error_sc": msg_sc,
                        "error_en": msg_en,
                        "quota": quota,
                        "upgrade_target": "free" if tier == "guest" else "subscribed",
                    },
                    extra_headers,
                )
                return

            record_lesson_click(conn, actor_key, lesson_id, unlocked=True, source_context="unlock")
            updated_row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
            self._send_json(
                200,
                {
                    "lesson": serialize_lesson(updated_row, locked=False, is_bookmarked=is_bm, hot_locked=False, archive_locked=False),
                    "quota": quota,
                },
                extra_headers,
            )
        finally:
            conn.close()

    def _handle_bookmark_lesson(self, lesson_id: int):
        conn = get_conn()
        try:
            user = self._get_session_user(conn, admin_only=False)
            if not user:
                self._send_json(401, {"error": "請先登入會員即可收藏教學 / Sign in to bookmark lessons."})
                return
            exists = conn.execute(
                "SELECT 1 FROM bookmarks WHERE user_id = ? AND lesson_id = ?", (user["id"], lesson_id)
            ).fetchone()
            if exists:
                conn.execute("DELETE FROM bookmarks WHERE user_id = ? AND lesson_id = ?", (user["id"], lesson_id))
                bookmarked = False
            else:
                conn.execute(
                    "INSERT OR IGNORE INTO bookmarks (user_id, lesson_id, created_at) VALUES (?, ?, ?)",
                    (user["id"], lesson_id, now_hkt_iso()),
                )
                bookmarked = True
            conn.commit()
            self._send_json(200, {"bookmarked": bookmarked})
        finally:
            conn.close()

    # ---- Admin Portal (learnaiadmin) API Handlers ----
    def _require_admin(self, conn):
        admin = self._get_session_user(conn, admin_only=True)
        if not admin:
            self._send_json(401, {"error": "需要管理員登入 / Admin authentication required."})
            return None
        return admin

    def _handle_admin_login(self):
        body = self._read_json()
        email = (body.get("email") or "").strip().lower()
        password = body.get("password") or ""
        conn = get_conn()
        try:
            user = conn.execute("SELECT * FROM users WHERE lower(email) = ? AND role = 'admin'", (email,)).fetchone()
            if not user or not verify_password(password, user["password_hash"]):
                self._send_json(401, {"error": "管理員帳號或密碼錯誤 / Invalid admin credentials."})
                return
            _, cookie_header = self._create_session(conn, user["id"], is_admin=True)
            self._send_json(
                200,
                {"admin": {"id": user["id"], "email": user["email"], "display_name": user["display_name"]}},
                [("Set-Cookie", cookie_header)],
            )
        finally:
            conn.close()

    def _handle_admin_me(self):
        conn = get_conn()
        try:
            admin = self._get_session_user(conn, admin_only=True)
            if not admin:
                self._send_json(200, {"authenticated": False, "admin": None, "schedule": next_8am_hkt_info()})
                return
            self._send_json(
                200,
                {
                    "authenticated": True,
                    "admin": {"id": admin["id"], "email": admin["email"], "display_name": admin["display_name"]},
                    "schedule": next_8am_hkt_info(),
                },
            )
        finally:
            conn.close()

    def _handle_admin_analytics(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            data = get_analytics_summary(conn)
            data["schedule"] = next_8am_hkt_info()
            self._send_json(200, data)
        finally:
            conn.close()

    def _handle_admin_members(self, query: dict):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            tier_filter = (query.get("tier", [""])[0] or "").strip().lower()
            q = (query.get("q", [""])[0] or "").strip().lower()
            today = today_hkt_str()

            rows = conn.execute(
                """
                SELECT u.*,
                    (SELECT COUNT(*) FROM daily_reads d WHERE d.actor_key = 'user:' || u.id AND d.read_date_hkt = ?) AS reads_today,
                    (SELECT COUNT(*) FROM daily_reads d WHERE d.actor_key = 'user:' || u.id) AS total_reads
                FROM users u
                ORDER BY CASE WHEN u.role = 'admin' THEN 0 ELSE 1 END, u.id DESC
                """,
                (today,),
            ).fetchall()

            members = []
            for r in rows:
                if tier_filter == "admin":
                    if r["role"] != "admin":
                        continue
                elif tier_filter and tier_filter != "all" and r["tier"] != tier_filter:
                    continue
                if q and q not in f"{r['email']} {r['display_name']} {r['profession']} {r['role']}".lower():
                    continue
                members.append(
                    {
                        "id": r["id"],
                        "email": r["email"],
                        "display_name": r["display_name"],
                        "role": r["role"],
                        "date_of_birth": r["date_of_birth"],
                        "age": calculate_age(r["date_of_birth"]),
                        "tier": r["tier"],
                        "profession": r["profession"],
                        "preferred_lang": r["preferred_lang"],
                        "daily_reminder": bool(r["daily_reminder"]),
                        "web_push_enabled": bool(r["web_push_enabled"]),
                        "subscription_expires_at": r["subscription_expires_at"] or "",
                        "reads_today": r["reads_today"],
                        "total_reads": r["total_reads"],
                        "created_at": r["created_at"],
                        "subscribed_at": r["subscribed_at"],
                    }
                )
            self._send_json(200, {"members": members})
        finally:
            conn.close()

    def _handle_admin_create_member(self):
        conn = get_conn()
        try:
            admin = self._require_admin(conn)
            if not admin:
                return
            body = self._read_json()
            email = (body.get("email") or "").strip().lower()
            display_name = (body.get("display_name") or "").strip()
            password = body.get("password") or ""
            role = (body.get("role") or "member").strip().lower()
            if role not in ("admin", "member"):
                role = "member"
            tier = (body.get("tier") or "subscribed").strip().lower()
            if role == "admin" or tier not in ("free", "subscribed"):
                tier = "subscribed" if role == "admin" else "free"

            if not email or len(email) < 3:
                self._send_json(400, {"error": "請輸入登入電郵或帳號（至少 3 個字元）。"})
                return
            if not display_name:
                display_name = email.split("@")[0]
            if len(password) < 8:
                self._send_json(400, {"error": "密碼長度必須至少 8 位。"})
                return

            exists = conn.execute("SELECT id FROM users WHERE lower(email) = ?", (email,)).fetchone()
            if exists:
                self._send_json(409, {"error": f"帳號或電郵「{email}」已經存在，請使用其他名稱或直接編輯該帳號。"})
                return

            dob = (body.get("date_of_birth") or "1990-01-01").strip() or "1990-01-01"
            profession = (body.get("profession") or "mgmt_consult").strip() or "mgmt_consult"
            daily_rem = 1 if (tier == "subscribed" and body.get("daily_reminder", True)) else 0
            now_iso = now_hkt_iso()
            sub_at = now_iso if tier == "subscribed" else None
            exp_at = (body.get("subscription_expires_at") or "").strip()
            if tier == "subscribed" and not exp_at:
                exp_at = "2099-12-31"
            elif tier != "subscribed":
                exp_at = None

            cur = conn.execute(
                """
                INSERT INTO users (
                    email, display_name, date_of_birth, password_hash,
                    role, tier, profession, preferred_lang, daily_reminder,
                    created_at, subscribed_at, subscription_expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'zh', ?, ?, ?, ?)
                """,
                (
                    email,
                    display_name,
                    dob,
                    hash_password(password),
                    role,
                    tier,
                    profession,
                    daily_rem,
                    now_iso,
                    sub_at,
                    exp_at,
                ),
            )
            new_uid = cur.lastrowid
            if tier == "subscribed":
                conn.execute(
                    """
                    INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, reference_code, created_at, next_billing_date)
                    VALUES (?, ?, 0.0, 0.0, 'active', 'admin_comp', ?, ?, ?)
                    """,
                    (
                        new_uid,
                        "Admin 免付費 Pro（永久/特權）" if role == "admin" else "Pro 免付費開通 (Admin Comped)",
                        f"admin_grant_by_{admin['id']}",
                        now_iso,
                        exp_at,
                    ),
                )
            conn.commit()
            log_automation_event(
                conn,
                "scheduler",
                "success",
                email,
                f"管理員已免付費建立帳號（身份={role.upper()} · 等級={tier.upper()} · 到期={exp_at or '—'}）",
            )
            self._send_json(201, {"ok": True, "id": new_uid, "email": email, "role": role, "tier": tier, "subscription_expires_at": exp_at or ""})
        finally:
            conn.close()

    def _handle_admin_update_tier(self, user_id: int):
        conn = get_conn()
        try:
            admin = self._require_admin(conn)
            if not admin:
                return
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            if not row:
                self._send_json(404, {"error": "Member not found"})
                return
            body = self._read_json()
            tier = (body.get("tier") or "").strip().lower()
            if tier not in ("free", "subscribed"):
                self._send_json(400, {"error": "Invalid tier"})
                return
            if row["email"] == "admin" and tier != "subscribed":
                self._send_json(400, {"error": "不可降級主 Super Admin 帳號。"})
                return

            now_iso = now_hkt_iso()
            if tier == "subscribed":
                exp_at = (body.get("subscription_expires_at") or "").strip()
                if not exp_at:
                    days = int(body.get("duration_days") or 0)
                    exp_at = (now_hkt() + timedelta(days=days)).strftime("%Y-%m-%d") if days > 0 else "2099-12-31"
                conn.execute(
                    "UPDATE users SET tier = 'subscribed', subscribed_at = COALESCE(subscribed_at, ?), subscription_expires_at = ?, daily_reminder = 1 WHERE id = ?",
                    (now_iso, exp_at, user_id),
                )
                conn.execute(
                    """
                    INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, reference_code, created_at, next_billing_date)
                    VALUES (?, 'Pro 免付費開通 (Admin Comped)', 0.0, 0.0, 'active', 'admin_comp', ?, ?, ?)
                    """,
                    (user_id, f"admin_grant_by_{admin['id']}", now_iso, exp_at),
                )
            else:
                exp_at = None
                conn.execute(
                    "UPDATE users SET tier = 'free', subscription_expires_at = NULL, daily_reminder = 0, web_push_enabled = 0 WHERE id = ?",
                    (user_id,),
                )
            conn.commit()
            log_automation_event(
                conn,
                "scheduler",
                "success",
                row["email"],
                f"管理員已調整會員級別為 {('免付費 Pro（至 ' + exp_at + '）') if tier == 'subscribed' else '免費會員 Free'}",
            )
            self._send_json(200, {"ok": True, "tier": tier, "subscription_expires_at": exp_at or ""})
        finally:
            conn.close()

    def _handle_admin_edit_member(self, user_id: int):
        conn = get_conn()
        try:
            admin = self._require_admin(conn)
            if not admin:
                return
            body = self._read_json()
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            if not row:
                self._send_json(404, {"error": "Member not found"})
                return
            role = (body.get("role") or row["role"]).strip().lower()
            if role not in ("admin", "member"):
                role = row["role"]
            if row["email"] == "admin" or row["id"] == admin["id"]:
                role = "admin"  # Protect primary admin & self from accidental lockout

            tier = (body.get("tier") or row["tier"]).strip().lower()
            if tier not in ("free", "subscribed"):
                tier = row["tier"]
            if role == "admin":
                tier = "subscribed"

            new_email = (body.get("email") or row["email"]).strip().lower()
            if new_email != row["email"].lower():
                dup = conn.execute("SELECT id FROM users WHERE lower(email) = ? AND id != ?", (new_email, user_id)).fetchone()
                if dup:
                    self._send_json(409, {"error": f"電郵／帳號「{new_email}」已被其他帳號使用。"})
                    return

            now_iso = now_hkt_iso()
            exp_at = (body.get("subscription_expires_at") or "").strip()
            if tier == "subscribed":
                if not exp_at:
                    exp_at = row["subscription_expires_at"] or "2099-12-31"
                daily_rem = 1 if body.get("daily_reminder", bool(row["daily_reminder"])) else 0
                sub_at = row["subscribed_at"] or now_iso
            else:
                exp_at = None
                daily_rem = 0
                sub_at = row["subscribed_at"]

            conn.execute(
                """
                UPDATE users
                SET display_name = ?, email = ?, date_of_birth = ?, role = ?, tier = ?,
                    profession = ?, daily_reminder = ?, web_push_enabled = CASE WHEN ? = 'free' THEN 0 ELSE web_push_enabled END,
                    subscribed_at = ?, subscription_expires_at = ?
                WHERE id = ?
                """,
                (
                    (body.get("display_name") or row["display_name"]).strip(),
                    new_email,
                    (body.get("date_of_birth") or row["date_of_birth"]).strip(),
                    role,
                    tier,
                    body.get("profession", row["profession"]),
                    daily_rem,
                    tier,
                    sub_at,
                    exp_at,
                    user_id,
                ),
            )
            if body.get("new_password") and len(body["new_password"]) >= 8:
                conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(body["new_password"]), user_id))
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_admin_delete_member(self, user_id: int):
        conn = get_conn()
        try:
            admin = self._require_admin(conn)
            if not admin:
                return
            row = conn.execute("SELECT id, email, role FROM users WHERE id = ?", (user_id,)).fetchone()
            if not row:
                self._send_json(404, {"error": "Member not found"})
                return
            if row["email"] == "admin" or row["id"] == admin["id"]:
                self._send_json(400, {"error": "不可刪除主 Super Admin 或目前正在登入的管理員帳號。"})
                return
            conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_admin_export_csv(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                "SELECT id, display_name, email, date_of_birth, tier, profession, preferred_lang, daily_reminder, subscription_expires_at, created_at FROM users WHERE role = 'member' ORDER BY id DESC"
            ).fetchall()
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(
                ["ID", "Display Name", "Email", "Date of Birth", "Age", "Tier", "Profession", "Language", "Daily 8AM Reminder", "Expires At", "Registered At"]
            )
            for r in rows:
                writer.writerow(
                    [
                        r["id"],
                        r["display_name"],
                        r["email"],
                        r["date_of_birth"],
                        calculate_age(r["date_of_birth"]),
                        r["tier"],
                        r["profession"],
                        r["preferred_lang"],
                        "Yes" if r["daily_reminder"] else "No",
                        r["subscription_expires_at"] or "",
                        r["created_at"],
                    ]
                )
            csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
            self._send_bytes(
                200,
                csv_bytes,
                "text/csv; charset=utf-8",
                [("Content-Disposition", f'attachment; filename="learnai-members-{today_hkt_str()}.csv"')],
            )
        finally:
            conn.close()

    def _handle_admin_lessons(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute("SELECT * FROM lessons ORDER BY published_date DESC, hot_score DESC").fetchall()
            self._send_json(200, {"lessons": [serialize_lesson(r, locked=False, hot_locked=False) for r in rows]})
        finally:
            conn.close()

    def _handle_admin_create_lesson(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            title_zh = (body.get("title_zh") or "").strip()
            title_en = (body.get("title_en") or "").strip()
            ai_tool = (body.get("ai_tool") or "chatgpt").strip().lower()
            if ai_tool not in ("chatgpt", "gemini", "antigravity", "claude", "muse", "deepseek"):
                ai_tool = "chatgpt"
            if not title_zh or not title_en:
                self._send_json(400, {"error": "中英文標題必填 / Both ZH & EN titles are required."})
                return

            topic_key = (body.get("topic_key") or "").strip().lower()
            if not topic_key:
                slug = re.sub(r"[^a-z0-9]+", "-", title_en.lower()).strip("-")[:48]
                topic_key = f"{ai_tool}-{slug or secrets.token_hex(4)}"

            likes = int(body.get("source_likes") or 0)
            comments = int(body.get("source_comments") or 0)
            shares = int(body.get("source_shares") or 0)

            item = {
                "topic_key": topic_key,
                "ai_tool": ai_tool,
                "professions": body.get("professions") or ["admin_hr"],
                "difficulty": body.get("difficulty") or "beginner",
                "title_zh": title_zh,
                "title_en": title_en,
                "summary_zh": (body.get("summary_zh") or "").strip(),
                "summary_en": (body.get("summary_en") or "").strip(),
                "steps_zh": [s.strip() for s in (body.get("steps_zh") or []) if s.strip()],
                "steps_en": [s.strip() for s in (body.get("steps_en") or []) if s.strip()],
                "prompt_zh": (body.get("prompt_zh") or "").strip(),
                "prompt_en": (body.get("prompt_en") or "").strip(),
                "tips_zh": [t.strip() for t in (body.get("tips_zh") or []) if t.strip()],
                "tips_en": [t.strip() for t in (body.get("tips_en") or []) if t.strip()],
                "cover_image": (body.get("cover_image") or "").strip() or f"/static/covers/chatgpt-triro-5c-universal-prompt-formula.svg",
                "source_likes": likes,
                "source_comments": comments,
                "source_shares": shares,
                "is_hot": bool(body.get("is_hot")),
                "read_minutes": int(body.get("read_minutes") or 3),
                "youtube_video_id": extract_youtube_id(body.get("youtube_url_or_id") or body.get("youtube_video_id") or ""),
                "youtube_title_zh": (body.get("youtube_title_zh") or "").strip(),
                "youtube_title_en": (body.get("youtube_title_en") or "").strip(),
                "youtube_channel": (body.get("youtube_channel") or "").strip(),
                "youtube_search_query": (body.get("youtube_search_query") or title_en).strip(),
            }
            outcome = upsert_or_merge_lesson(conn, item, body.get("published_date") or today_hkt_str())
            conn.commit()
            self._send_json(201, {"ok": True, "outcome": outcome, "topic_key": topic_key})
        finally:
            conn.close()

    def _handle_admin_update_lesson(self, lesson_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            yt_id = extract_youtube_id(body.get("youtube_url_or_id") or body.get("youtube_video_id") or "")
            likes = int(body.get("source_likes") or 0)
            comments = int(body.get("source_comments") or 0)
            shares = int(body.get("source_shares") or 0)
            hot_score = compute_hot_score(likes, comments, shares)
            settings = get_settings(conn)
            threshold = int(settings.get("hot_threshold") or HOT_SCORE_THRESHOLD)
            is_hot = 1 if (body.get("is_hot") is True or (body.get("is_hot") is None and hot_score >= threshold)) else 0
            if body.get("is_hot") is False:
                is_hot = 0

            conn.execute(
                """
                UPDATE lessons
                SET ai_tool = ?, professions = ?, difficulty = ?,
                    title_zh = ?, title_en = ?, summary_zh = ?, summary_en = ?,
                    steps_zh = ?, steps_en = ?, prompt_zh = ?, prompt_en = ?,
                    tips_zh = ?, tips_en = ?,
                    cover_image = ?, source_likes = ?, source_comments = ?, source_shares = ?,
                    hot_score = ?, is_hot = ?,
                    youtube_video_id = ?, youtube_title_zh = ?, youtube_title_en = ?,
                    youtube_channel = ?, youtube_search_query = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    body.get("ai_tool", "chatgpt"),
                    json.dumps(body.get("professions") or ["admin_hr"]),
                    body.get("difficulty", "beginner"),
                    body.get("title_zh", ""),
                    body.get("title_en", ""),
                    body.get("summary_zh", ""),
                    body.get("summary_en", ""),
                    json.dumps(body.get("steps_zh") or [], ensure_ascii=False),
                    json.dumps(body.get("steps_en") or [], ensure_ascii=False),
                    body.get("prompt_zh", ""),
                    body.get("prompt_en", ""),
                    json.dumps(body.get("tips_zh") or [], ensure_ascii=False),
                    json.dumps(body.get("tips_en") or [], ensure_ascii=False),
                    (body.get("cover_image") or "").strip(),
                    likes,
                    comments,
                    shares,
                    hot_score,
                    is_hot,
                    yt_id,
                    body.get("youtube_title_zh", ""),
                    body.get("youtube_title_en", ""),
                    body.get("youtube_channel", ""),
                    body.get("youtube_search_query", ""),
                    now_hkt_iso(),
                    lesson_id,
                ),
            )
            conn.commit()
            enforce_deepseek_hot_cap(conn, commit=True)
            row_after = conn.execute("SELECT is_hot FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
            final_hot = bool(row_after["is_hot"]) if row_after else bool(is_hot)
            self._send_json(200, {"ok": True, "hot_score": hot_score, "is_hot": final_hot})
        finally:
            conn.close()

    def _handle_admin_delete_lesson(self, lesson_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_admin_payments(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                """
                SELECT p.*, u.display_name, u.email, u.tier
                FROM payment_requests p
                JOIN users u ON u.id = p.user_id
                ORDER BY CASE WHEN p.status = 'pending' THEN 0 ELSE 1 END, p.id DESC
                LIMIT 50
                """
            ).fetchall()
            self._send_json(200, {"payments": [dict(r) for r in rows]})
        finally:
            conn.close()

    def _handle_admin_review_payment(self, pay_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            action = body.get("action")
            if action not in ("approve", "reject"):
                self._send_json(400, {"error": "Invalid action"})
                return
            req_row = conn.execute("SELECT * FROM payment_requests WHERE id = ?", (pay_id,)).fetchone()
            if not req_row:
                self._send_json(404, {"error": "Payment request not found"})
                return
            now_iso = now_hkt_iso()
            new_status = "approved" if action == "approve" else "rejected"
            conn.execute(
                "UPDATE payment_requests SET status = ?, admin_note = ?, reviewed_at = ? WHERE id = ?",
                (new_status, (body.get("admin_note") or "").strip(), now_iso, pay_id),
            )
            if action == "approve":
                next_bill = (now_hkt() + timedelta(days=30)).strftime("%Y-%m-%d")
                conn.execute(
                    "UPDATE users SET tier = 'subscribed', subscribed_at = ?, subscription_expires_at = ?, daily_reminder = 1 WHERE id = ?",
                    (now_iso, next_bill, req_row["user_id"]),
                )
                conn.execute(
                    """
                    INSERT INTO subscriptions (user_id, plan_name, amount_usd, amount_hkd, status, payment_method, reference_code, created_at, next_billing_date)
                    VALUES (?, 'Pro Monthly (FPS/PayMe)', ?, ?, 'active', ?, ?, ?, ?)
                    """,
                    (
                        req_row["user_id"],
                        SUBSCRIPTION_PRICE_USD,
                        req_row["amount_hkd"],
                        req_row["method"],
                        req_row["reference_note"],
                        now_iso,
                        next_bill,
                    ),
                )
            conn.commit()
            self._send_json(200, {"ok": True, "status": new_status})
        finally:
            conn.close()

    def _handle_robots_txt(self):
        conn = get_conn()
        try:
            site_url = (get_settings(conn).get("site_domain") or "https://learnaiasia.com").rstrip("/")
        finally:
            conn.close()
        txt = (
            "User-agent: *\n"
            "Allow: /\n"
            "Disallow: /learnaiasiaadmin\n"
            "Disallow: /learnaiadmin\n"
            "Disallow: /admin\n"
            "Disallow: /api/\n\n"
            f"Sitemap: {site_url}/sitemap.xml\n"
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(txt)))
        self.end_headers()
        self.wfile.write(txt)

    def _handle_sitemap_xml(self):
        conn = get_conn()
        try:
            site_url = (get_settings(conn).get("site_domain") or "https://learnaiasia.com").rstrip("/")
            rows = conn.execute("SELECT id, published_date FROM lessons ORDER BY id DESC").fetchall()
        finally:
            conn.close()
        today = today_hkt_str()
        urls = [
            f"  <url><loc>{site_url}/</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>"
        ]
        for r in rows:
            lastmod = r["published_date"] or today
            urls.append(
                f"  <url><loc>{site_url}/?lesson={r['id']}</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>"
            )
        for q_item in AI101_ITEMS:
            urls.append(
                f"  <url><loc>{site_url}/?ai101={q_item['id']}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.75</priority></url>"
            )
        xml_bytes = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(urls)
            + "\n</urlset>\n"
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/xml; charset=utf-8")
        self.send_header("Content-Length", str(len(xml_bytes)))
        self.end_headers()
        self.wfile.write(xml_bytes)

    def _handle_index_seo(self, query: dict):
        from html import escape as html_esc

        with open(os.path.join(TEMPLATES_DIR, "index.html"), "r", encoding="utf-8") as f:
            html = f.read()

        conn = get_conn()
        extra_headers = []
        try:
            site_url = (get_settings(conn).get("site_domain") or "https://learnaiasia.com").rstrip("/")
            lesson_row = None
            raw_lid = (query.get("lesson") or [""])[0].strip()
            if raw_lid.isdigit():
                lesson_row = conn.execute("SELECT * FROM lessons WHERE id = ?", (int(raw_lid),)).fetchone()

            # Privacy-safe Geo-IP country detection + 4-layer smart default language
            country_code, _, _ = detect_country_from_headers(self.headers, self.client_address[0] if self.client_address else "")
            auto_lang = resolve_default_lang(country_code, self.headers.get("Accept-Language", ""))
            raw_lang = (query.get("lang") or [""])[0].strip().lower()
            explicit_lang = raw_lang if raw_lang in ("zh", "sc", "en") else ""
            landing_lang = explicit_lang or auto_lang

            # Track real visitor pageview + click source + country (UTM / HTTP Referer / Device / Geo)
            try:
                user = self._get_session_user(conn, admin_only=False)
                if user:
                    vkey = f"user:{user['id']}"
                else:
                    gtok, extra_headers = self._ensure_guest_token(conn)
                    vkey = f"guest:{gtok}"
                utm_src = (query.get("utm_source") or query.get("ref") or [""])[0]
                utm_med = (query.get("utm_medium") or [""])[0]
                utm_camp = (query.get("utm_campaign") or [""])[0]
                record_page_visit(
                    conn=conn,
                    visitor_key=vkey,
                    path=self.path,
                    referer=self.headers.get("Referer", ""),
                    utm_source=utm_src,
                    utm_medium=utm_med,
                    utm_campaign=utm_camp,
                    user_agent=self.headers.get("User-Agent", ""),
                    country_code=country_code,
                    landing_lang=landing_lang,
                )
                if lesson_row:
                    ua_low = (self.headers.get("User-Agent", "") or "").lower()
                    if not any(b in ua_low for b in ("bot", "crawler", "spider", "uptime", "render/", "facebookexternalhit", "meta-externalagent", "curl/", "wget/")):
                        record_lesson_click(conn, vkey, lesson_row["id"], unlocked=True, source_context="deep_link")
            except Exception:
                pass
        finally:
            conn.close()

        ai101_item = None
        raw_qid = (query.get("ai101") or [""])[0].strip()
        if raw_qid.isdigit():
            ai101_item = AI101_BY_ID.get(int(raw_qid))

        if ai101_item:
            page_title = f"{ai101_item['code']} {ai101_item['title_zh']} | AI 101問 · Learn AI Asia"
            page_desc = ai101_item["tldr_zh"]
            canonical = f"{site_url}/?ai101={ai101_item['id']}"
            og_image = f"{site_url}/static/learnaiasia-logo.png"
            ld_json = {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": f"{ai101_item['code']} {ai101_item['title_zh']}",
                "alternativeHeadline": ai101_item["title_en"],
                "description": page_desc,
                "publisher": {"@type": "Organization", "name": "Learn AI Asia", "url": site_url},
                "mainEntityOfPage": canonical,
                "inLanguage": ["zh-Hant", "en"],
            }
        elif lesson_row:
            page_title = f"{lesson_row['title_zh']} | Learn AI Asia"
            page_desc = lesson_row["summary_zh"] or "每日 08:00 HKT 更新 ChatGPT、Gemini、Antigravity 與 Claude 實戰教學與 Prompt 指令。"
            canonical = f"{site_url}/?lesson={lesson_row['id']}"
            og_image = f"{site_url}/static/learnaiasia-logo.png"
            ld_json = {
                "@context": "https://schema.org",
                "@type": "Article",
                "headline": lesson_row["title_zh"],
                "alternativeHeadline": lesson_row["title_en"],
                "description": page_desc,
                "datePublished": lesson_row["published_date"],
                "publisher": {"@type": "Organization", "name": "Learn AI Asia", "url": site_url},
                "mainEntityOfPage": canonical,
                "inLanguage": ["zh-Hant", "en"],
            }
        else:
            page_title = "Learn AI Asia — learnaiasia.com | 每日實用 AI 技巧、Prompt 指令與熱門精選"
            page_desc = "每日香港時間 08:00 自動更新！精選 ChatGPT、Gemini、Google Antigravity、Claude、Meta Muse 及 DeepSeek 職場與生活 AI 實戰教學與即抄 Prompt。訪客每日免費試睇 1 篇（含熱門），免費註冊每日 2 篇＋送 1 次 AI 客製解答，Pro 首月 US$1 試用解鎖全歷史檔案庫與無限暢讀（其後每月 US$4.99，隨時可取消）。"
            canonical = f"{site_url}/"
            og_image = f"{site_url}/static/learnaiasia-logo.png"
            ld_json = {
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": "Learn AI Asia",
                "url": site_url,
                "description": page_desc,
                "inLanguage": ["zh-Hant", "en"],
            }

        geo_bootstrap = json.dumps({"country": country_code, "autoLang": auto_lang}, ensure_ascii=False)
        seo_block = (
            f'<title>{html_esc(page_title)}</title>\n'
            f'  <meta name="description" content="{html_esc(page_desc)}" />\n'
            f'  <meta name="keywords" content="Learn AI Asia, ChatGPT教學, Claude教學, Gemini教學, Google Antigravity, Meta Muse AI教學, DeepSeek教學, AI Prompt指令, 香港AI工具, 職場AI效率, 生活AI應用" />\n'
            f'  <link rel="canonical" href="{html_esc(canonical)}" />\n'
            f'  <meta property="og:site_name" content="Learn AI Asia" />\n'
            f'  <meta property="og:type" content="{"article" if lesson_row else "website"}" />\n'
            f'  <meta property="og:title" content="{html_esc(page_title)}" />\n'
            f'  <meta property="og:description" content="{html_esc(page_desc)}" />\n'
            f'  <meta property="og:url" content="{html_esc(canonical)}" />\n'
            f'  <meta property="og:image" content="{html_esc(og_image)}" />\n'
            f'  <meta name="twitter:card" content="summary_large_image" />\n'
            f'  <meta name="twitter:title" content="{html_esc(page_title)}" />\n'
            f'  <meta name="twitter:description" content="{html_esc(page_desc)}" />\n'
            f'  <meta name="twitter:image" content="{html_esc(og_image)}" />\n'
            f'  <script>window.__LEARNAI_GEO__={geo_bootstrap};</script>\n'
            f'  <script type="application/ld+json">{json.dumps(ld_json, ensure_ascii=False)}</script>'
        )

        if "<!-- SEO_META_SLOT -->" in html:
            html = html.replace("<!-- SEO_META_SLOT -->", seo_block, 1)

        data = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        for k, v in extra_headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _handle_admin_threads(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                """
                SELECT tp.*, l.title_zh AS lesson_title_zh, l.ai_tool, l.hot_score
                FROM threads_posts tp
                LEFT JOIN lessons l ON l.id = tp.lesson_id
                ORDER BY tp.id DESC
                LIMIT 30
                """
            ).fetchall()
            refreshed = False
            for idx_tp, r in enumerate(rows[:10]):
                lid = r["lesson_id"] or 0
                if not (r["xhs_title"] or "").strip() or (r["xhs_slides_json"] or "[]").strip() in ("", "[]"):
                    try:
                        ensure_xhs_pack_for_threads_post(conn, r["id"])
                        refreshed = True
                    except Exception:
                        pass
                if lid and (r["ig_slides_json"] or "[]").strip() in ("", "[]"):
                    try:
                        lrow_ig = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
                        if lrow_ig:
                            sl = generate_ig_carousel_for_lesson(lrow_ig)
                            conn.execute("UPDATE threads_posts SET ig_slides_json = ? WHERE id = ?", (json.dumps(sl, ensure_ascii=False), r["id"]))
                            conn.commit()
                            refreshed = True
                    except Exception:
                        pass
                if idx_tp < 3 and lid and not find_existing_reel_path(lid):
                    try:
                        lrow_r = conn.execute("SELECT * FROM lessons WHERE id = ?", (lid,)).fetchone()
                        if lrow_r:
                            generate_reel_mp4_for_lesson(lrow_r)
                    except Exception:
                        pass
            if refreshed:
                rows = conn.execute(
                    """
                    SELECT tp.*, l.title_zh AS lesson_title_zh, l.ai_tool, l.hot_score
                    FROM threads_posts tp
                    LEFT JOIN lessons l ON l.id = tp.lesson_id
                    ORDER BY tp.id DESC
                    LIMIT 30
                    """
                ).fetchall()
            out_posts = []
            for r in rows:
                d = dict(r)
                d["has_reel"] = bool(d.get("lesson_id") and find_existing_reel_path(int(d["lesson_id"])))
                out_posts.append(d)
            self._send_json(200, {"posts": out_posts})
        finally:
            conn.close()

    def _handle_admin_generate_threads(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            lesson_id = body.get("lesson_id")
            lesson_row = None
            if lesson_id:
                lesson_row = conn.execute("SELECT * FROM lessons WHERE id = ?", (int(lesson_id),)).fetchone()
            # Manual generation creates editable draft (08:00 HKT scheduler uses auto_publish=True)
            pid = generate_daily_threads_draft(conn, lesson_row, auto_publish=False)
            self._send_json(201, {"ok": True, "post_id": pid})
        finally:
            conn.close()

    def _handle_admin_edit_threads(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            conn.execute(
                """
                UPDATE threads_posts
                SET caption_zh = ?, caption_en = ?,
                    threads_reply_zh = ?, threads_reply_en = ?, threads_topic_tag = ?,
                    ig_caption_zh = ?, ig_caption_en = ?, ig_alt_text_zh = ?, ig_alt_text_en = ?,
                    xhs_title = ?, xhs_caption = ?, xhs_tags = ?,
                    cover_image = ?
                WHERE id = ?
                """,
                (
                    body.get("caption_zh", ""),
                    body.get("caption_en", ""),
                    body.get("threads_reply_zh", ""),
                    body.get("threads_reply_en", ""),
                    body.get("threads_topic_tag", ""),
                    body.get("ig_caption_zh", ""),
                    body.get("ig_caption_en", ""),
                    body.get("ig_alt_text_zh", ""),
                    body.get("ig_alt_text_en", ""),
                    body.get("xhs_title", ""),
                    body.get("xhs_caption", ""),
                    body.get("xhs_tags", ""),
                    body.get("cover_image", ""),
                    post_id,
                ),
            )
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_admin_publish_threads(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            res = publish_threads_post_via_api(conn, post_id)
            self._send_json(200 if res.get("ok") else 502, res)
        finally:
            conn.close()

    def _handle_admin_publish_threads_reply(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            res = publish_threads_reply_only(conn, post_id)
            self._send_json(200 if res.get("ok") else 502, res)
        finally:
            conn.close()

    def _handle_admin_publish_threads_en(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            res = publish_threads_en_post_via_api(conn, post_id)
            self._send_json(200 if res.get("ok") else 502, res)
        finally:
            conn.close()

    def _handle_admin_publish_threads_en_reply(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            res = publish_threads_en_reply_only(conn, post_id)
            self._send_json(200 if res.get("ok") else 502, res)
        finally:
            conn.close()

    def _handle_admin_publish_ig(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            res = publish_ig_carousel_via_api(conn, post_id)
            self._send_json(200 if res.get("ok") else 502, res)
        finally:
            conn.close()

    def _handle_admin_delete_threads(self, post_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            conn.execute("DELETE FROM threads_posts WHERE id = ?", (post_id,))
            conn.commit()
            self._send_json(200, {"ok": True})
        finally:
            conn.close()

    def _handle_admin_test_8am_email(self):
        conn = get_conn()
        try:
            admin = self._require_admin(conn)
            if not admin:
                return
            body = self._read_json()
            to_email = (body.get("to_email") or "").strip()
            if not to_email or "@" not in to_email:
                self._send_json(400, {"error": "請輸入有效的收件人電郵地址"})
                return
            res = send_test_8am_email(conn, to_email, admin["display_name"] or "Admin")
            self._send_json(200 if res.get("ok") else 400, res)
        finally:
            conn.close()

    def _handle_admin_get_settings(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            self._send_json(200, {"settings": get_settings(conn)})
        finally:
            conn.close()

    def _handle_admin_put_settings(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            allowed_keys = {
                "site_name",
                "site_domain",
                "price_hkd",
                "price_usd",
                "stripe_publishable_key",
                "stripe_secret_key",
                "stripe_monthly_price_id",
                "stripe_first_month_coupon_id",
                "stripe_price_id",
                "stripe_webhook_secret",
                "fps_id",
                "payme_link",
                "fps_instructions",
                "resend_api_key",
                "email_from",
                "threads_user_id",
                "threads_access_token",
                "threads_auto_publish",
                "threads_en_auto_publish",
                "ig_user_id",
                "ig_access_token",
                "ig_auto_publish",
                "social_test_publish_at_hkt",
                "hot_threshold",
                "gemini_api_key",
                "daily_draft_limit",
                "auto_publish_daily_lessons",
                "threads_harvest_enabled",
                "threads_harvest_keywords",
                "threads_harvest_daily_limit",
                "qa_pro_daily_limit",
                "qa_enable_google_search",
            }
            updates = {k: v for k, v in body.items() if k in allowed_keys}
            sk_val = str(updates.get("stripe_secret_key") or "").strip()
            if sk_val.startswith("pk_"):
                self._send_json(
                    400,
                    {"error": "你貼入了 Stripe Publishable Key（pk_ 開頭），此欄必須填入 Secret Key（sk_live_ / sk_test_）或 Restricted Key（rk_live_ / rk_test_）！"},
                )
                return
            update_settings(conn, updates)
            # Recompute is_hot if hot_threshold changed
            if "hot_threshold" in updates:
                try:
                    th = int(updates["hot_threshold"])
                    conn.execute("UPDATE lessons SET is_hot = CASE WHEN hot_score >= ? THEN 1 ELSE 0 END", (th,))
                    enforce_deepseek_hot_cap(conn, commit=False)
                    conn.commit()
                except Exception:
                    pass
            self._send_json(200, {"ok": True, "settings": get_settings(conn)})
        finally:
            conn.close()

    def _handle_admin_sync_now(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
        finally:
            conn.close()
        result = run_daily_update(triggered_by="admin_manual", max_new_per_run=3)
        self._send_json(200, result)

    def _handle_admin_drafts(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute(
                "SELECT * FROM draft_lessons ORDER BY CASE WHEN status='pending' THEN 0 ELSE 1 END, hot_score DESC, id DESC LIMIT 40"
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["professions"] = json.loads(r["professions"] or "[]")
                d["steps_zh"] = json.loads(r["steps_zh"] or "[]")
                d["steps_en"] = json.loads(r["steps_en"] or "[]")
                d["tips_zh"] = json.loads(r["tips_zh"] or "[]")
                d["tips_en"] = json.loads(r["tips_en"] or "[]")
                # Always serve the publish-ready Traditional Chinese cover path in Admin
                if d.get("topic_key"):
                    d["cover_image"] = f"/static/covers/zh/{d['topic_key']}.svg"
                out.append(d)
            self._send_json(200, {"drafts": out})
        finally:
            conn.close()

    def _handle_admin_paste_draft(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            raw_text = (body.get("raw_text") or "").strip()
            if len(raw_text) < 10:
                self._send_json(400, {"error": "請貼上至少 10 字的來源貼文或靈感內容"})
                return
            ai_tool = body.get("ai_tool") if body.get("ai_tool") in ("chatgpt", "gemini", "antigravity", "claude", "muse", "deepseek") else "chatgpt"
            profs = body.get("professions") or ["admin_hr"]
            likes = int(body.get("source_likes") or 900)
            comments = int(body.get("source_comments") or 150)
            shares = int(body.get("source_shares") or 220)
            origin_label = (body.get("internal_origin") or "手動貼入 (小紅書/Dcard/LIHKG/Threads)").strip()
            settings = get_settings(conn)
            gemini_key = (settings.get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
            draft_item = rewrite_raw_post_to_draft(
                raw_text, ai_tool, profs, likes, comments, shares, origin_label, gemini_key
            )
            if draft_item.get("_translation_failed"):
                self._send_json(
                    400,
                    {
                        "error": "偵測到原文為外語（英文／日文），需要於「系統設定」或 Render 環境變數填入有效的 GEMINI_API_KEY 才能自動翻譯成準備好發佈的繁體中文草稿。"
                    },
                )
                return
            did, st = enqueue_draft_lesson(conn, draft_item)
            self._send_json(201, {"ok": True, "draft_id": did, "status": st})
        finally:
            conn.close()

    def _handle_admin_review_draft(self, draft_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            action = body.get("action")
            if action == "approve":
                res = approve_draft_lesson(conn, draft_id)
                self._send_json(200 if res.get("ok") else 404, res)
            elif action == "reject":
                conn.execute(
                    "UPDATE draft_lessons SET status = 'rejected', reviewed_at = ? WHERE id = ?",
                    (now_hkt_iso(), draft_id),
                )
                conn.commit()
                self._send_json(200, {"ok": True, "status": "rejected"})
            else:
                self._send_json(400, {"error": "Invalid action"})
        finally:
            conn.close()

    def _handle_admin_sources(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            rows = conn.execute("SELECT * FROM content_sources ORDER BY region, id").fetchall()
            self._send_json(200, {"sources": [dict(r) for r in rows]})
        finally:
            conn.close()

    def _handle_admin_toggle_source(self, source_id: int):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            row = conn.execute("SELECT enabled FROM content_sources WHERE id = ?", (source_id,)).fetchone()
            if not row:
                self._send_json(404, {"error": "Source not found"})
                return
            new_val = 0 if row["enabled"] == 1 else 1
            conn.execute("UPDATE content_sources SET enabled = ? WHERE id = ?", (new_val, source_id))
            conn.commit()
            self._send_json(200, {"ok": True, "enabled": bool(new_val)})
        finally:
            conn.close()

    def _handle_admin_add_source(self):
        conn = get_conn()
        try:
            if not self._require_admin(conn):
                return
            body = self._read_json()
            name = (body.get("name") or "").strip()
            region = body.get("region") if body.get("region") in ("global", "japan", "hk_tw", "cn") else "global"
            ftype = body.get("feed_type") if body.get("feed_type") in ("rss", "json_api", "search", "manual_paste") else "rss"
            furl = (body.get("feed_url") or "").strip()
            fnote = (body.get("focus_note") or "").strip()
            if not name:
                self._send_json(400, {"error": "請輸入來源名稱"})
                return
            code = f"custom_{secrets.token_hex(4)}"
            conn.execute(
                "INSERT INTO content_sources (code, region, name, feed_type, feed_url, focus_note, enabled, created_at) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
                (code, region, name, ftype, furl, fnote, now_hkt_iso()),
            )
            conn.commit()
            self._send_json(201, {"ok": True, "code": code})
        finally:
            conn.close()


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def main():
    init_db()
    seed_initial_data()
    # Synchronously ensure initial 7 DeepSeek playbooks (5 Life + 2 Work) exist before first HTTP request
    try:
        conn_boot = get_conn()
        try:
            ds_cnt = conn_boot.execute("SELECT COUNT(*) AS c FROM lessons WHERE ai_tool = 'deepseek'").fetchone()["c"]
            if ds_cnt < 7:
                ds_life = [dict(x, content_track="life") for x in LIFESTYLE_THREADS_RESERVE if x.get("ai_tool") == "deepseek"][:5]
                ds_work = [dict(x, content_track="work") for x in DAILY_INCOMING_QUEUE if x.get("ai_tool") == "deepseek"][:2]
                today_dt = now_hkt().date()
                for idx_ds, ds_item in enumerate(ds_life + ds_work):
                    pub_d = (today_dt - timedelta(days=idx_ds % 3)).strftime("%Y-%m-%d")
                    item_copy = dict(ds_item)
                    item_copy["cover_image"] = f"/static/covers/zh/{item_copy['topic_key']}.svg"
                    upsert_or_merge_lesson(conn_boot, item_copy, pub_d)
                conn_boot.commit()
            enforce_deepseek_hot_cap(conn_boot, commit=True)
        finally:
            conn_boot.close()
    except Exception as ds_boot_exc:
        print(f"[boot] DeepSeek seed warning: {ds_boot_exc}", flush=True)
    start_daily_hkt_scheduler()
    server = ReusableThreadingHTTPServer((HOST, PORT), LearnAIHandler)
    conn = get_conn()
    try:
        scfg = _resolve_stripe_config(get_settings(conn))
    finally:
        conn.close()
    print("========================================================", flush=True)
    print(f" Learn AI Asia (learnaiasia.com) running on http://{HOST}:{PORT}", flush=True)
    print(f" Admin Portal (learnaiasiaadmin): http://{HOST}:{PORT}/learnaiasiaadmin", flush=True)
    print(" Pricing: First Month US$1.00 Trial -> US$4.99/mo | Stripe Subscriptions", flush=True)
    if scfg["secret_key"]:
        if not scfg["monthly_price_id"]:
            print(" [stripe] WARNING: STRIPE_MONTHLY_PRICE_ID is not set!", flush=True)
        if not scfg["first_month_coupon_id"]:
            print(" [stripe] WARNING: STRIPE_FIRST_MONTH_COUPON_ID is not set (checkout will charge regular US$4.99/mo).", flush=True)
    print(" Daily Auto-Update & Threads Promo: 08:00 HKT (UTC+8)", flush=True)
    print("========================================================", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down learnai.com server...")
        server.server_close()


if __name__ == "__main__":
    main()
