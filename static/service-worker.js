/* ============================================================================
   Learn AI Asia (learnaiasia.com) — Service Worker
   - Static assets (CSS/JS/Fonts/Logos/Icons): Cache-first / Stale-While-Revalidate
   - HTML pages & public dynamic GET APIs: Strict Network-First (instant 08:00 sync)
   - Admin, Auth, Stripe, Meta, POST/mutating & Video Range requests: NEVER cached
   ============================================================================ */
"use strict";

const CACHE_VERSION = "v20261230a";
const STATIC_CACHE = "learnai-static-" + CACHE_VERSION;
const DYNAMIC_CACHE = "learnai-dynamic-" + CACHE_VERSION;
const ALLOWED_CACHES = [STATIC_CACHE, DYNAMIC_CACHE];

const PRECACHE_STATIC = [
  "/icons/icon-192.png",
  "/icons/icon-512.png",
  "/static/logo-dark.svg?v=20261228j",
  "/static/favicon.svg?v=20261228",
];

// Paths that must NEVER be intercepted or cached by the Service Worker
const BYPASS_PREFIXES = [
  "/admin",
  "/learnaiasiaadmin",
  "/learnaiadmin",
  "/api/admin",
  "/api/stripe",
  "/api/auth",
  "/api/payments",
  "/api/custom-qa",
  "/api/profile",
  "/api/reminders",
  "/api/track",
  "/api/cron",
  "/healthz",
  "/service-worker.js",
];

// Public read-only dynamic endpoints that MUST use Network-First
const NETWORK_FIRST_API_PREFIXES = [
  "/api/lessons",
  "/api/ai101",
  "/api/me",
  "/api/payment-config",
];

const FONT_ORIGINS = [
  "https://fonts.googleapis.com",
  "https://fonts.gstatic.com",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(STATIC_CACHE)
      .then((cache) =>
        Promise.allSettled(
          PRECACHE_STATIC.map((url) =>
            fetch(url, { cache: "no-cache" }).then((res) => {
              if (res && res.ok) return cache.put(url, res);
            })
          )
        )
      )
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => !ALLOWED_CACHES.includes(k))
            .map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

function isBypassPath(pathname) {
  for (let i = 0; i < BYPASS_PREFIXES.length; i++) {
    if (pathname === BYPASS_PREFIXES[i] || pathname.startsWith(BYPASS_PREFIXES[i] + "/")) {
      return true;
    }
  }
  return false;
}

function isNetworkFirstApi(pathname) {
  for (let i = 0; i < NETWORK_FIRST_API_PREFIXES.length; i++) {
    if (
      pathname === NETWORK_FIRST_API_PREFIXES[i] ||
      pathname.startsWith(NETWORK_FIRST_API_PREFIXES[i] + "/")
    ) {
      return true;
    }
  }
  return false;
}

function isStaticAssetPath(pathname) {
  return (
    pathname.startsWith("/static/") ||
    pathname.startsWith("/icons/") ||
    pathname === "/favicon.ico"
  );
}

async function networkFirst(request, isHtmlNavigation) {
  try {
    const fresh = await fetch(request, { cache: "no-store" });
    if (fresh && fresh.ok && fresh.type !== "opaque") {
      const cache = await caches.open(DYNAMIC_CACHE);
      cache.put(request, fresh.clone()).catch(() => {});
    }
    return fresh;
  } catch (_err) {
    const cached = await caches.match(request);
    if (cached) return cached;
    if (isHtmlNavigation) {
      const rootCached = await caches.match("/");
      if (rootCached) return rootCached;
      return new Response(
        '<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Learn AI Asia — Offline</title><style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0D0D0F;color:#F5F5F7;font-family:monospace;padding:24px;box-sizing:border-box}.box{max-width:420px;border:1px solid #27272A;border-left:2px solid #FF4F00;background:#141417;padding:20px}.tag{color:#FF4F00;font-size:11px;letter-spacing:.08em;margin-bottom:8px}p{color:#8E8E93;font-size:13px;line-height:1.6}button{margin-top:12px;background:#FF4F00;color:#0D0D0F;border:none;padding:9px 14px;font-family:monospace;font-weight:700;cursor:pointer}</style></head><body><div class="box"><div class="tag">[OFFLINE // NO NETWORK]</div><strong>Learn AI Asia</strong><p>目前沒有網絡連線。恢復連線後將自動同步最新每日 08:00 AI 教學。</p><button onclick="location.reload()">RETRY</button></div></body></html>',
        { status: 503, headers: { "Content-Type": "text/html; charset=utf-8" } }
      );
    }
    return new Response(JSON.stringify({ error: "Offline — cached data unavailable" }), {
      status: 503,
      headers: { "Content-Type": "application/json; charset=utf-8" },
    });
  }
}

async function staleWhileRevalidate(request) {
  const cache = await caches.open(STATIC_CACHE);
  const cached = await cache.match(request);
  const fetchPromise = fetch(request)
    .then((res) => {
      if (res && (res.ok || res.type === "opaque")) {
        cache.put(request, res.clone()).catch(() => {});
      }
      return res;
    })
    .catch(() => null);

  if (cached) return cached;
  const live = await fetchPromise;
  if (live) return live;
  return new Response("", { status: 504 });
}

self.addEventListener("fetch", (event) => {
  const req = event.request;

  // 1. Strictly never intercept non-GET requests (POST/PUT/DELETE/Stripe/Auth/Admin mutations)
  if (req.method !== "GET") return;

  // 2. Strictly never intercept Range requests (prevents breaking iOS Safari MP4 206 streaming)
  if (req.headers.has("range")) return;

  const url = new URL(req.url);

  // 3. Cross-origin handling: ONLY cache Google Fonts; NEVER touch Stripe, Meta, YouTube, or other 3rd parties
  if (url.origin !== self.location.origin) {
    if (FONT_ORIGINS.includes(url.origin)) {
      event.respondWith(staleWhileRevalidate(req));
    }
    return;
  }

  // 4. Never intercept video binaries
  if (/\.(mp4|webm|mov)$/i.test(url.pathname)) return;

  // 5. Never intercept Admin, Auth, Stripe, Custom Q&A, or SW script itself
  if (isBypassPath(url.pathname)) return;

  // 6. HTML navigations & manifest.json -> Network-First (always fresh on daily updates)
  const accept = req.headers.get("accept") || "";
  const isHtmlNav = req.mode === "navigate" || accept.includes("text/html");
  if (isHtmlNav || url.pathname === "/manifest.json") {
    event.respondWith(networkFirst(req, isHtmlNav));
    return;
  }

  // 7. Public dynamic APIs (/api/lessons, /api/ai101, /api/me) -> Network-First
  if (isNetworkFirstApi(url.pathname)) {
    event.respondWith(networkFirst(req, false));
    return;
  }

  // 8. Static assets (/static/*, /icons/*, /favicon.ico) -> Stale-While-Revalidate
  if (isStaticAssetPath(url.pathname)) {
    event.respondWith(staleWhileRevalidate(req));
    return;
  }
});
