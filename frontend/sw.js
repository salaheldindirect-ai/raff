/* Raff Offline Service Worker (Zero external dependencies) */
const CACHE_NAME = "raff-pwa-v1";
const PRECACHE_URLS = [
  "./",
  "./index.html",
  "./styles.css",
  "./theme-init.js",
  "./storage-adapter.js",
  "./app.js",
  "./manifest.webmanifest",
  "./icons/icon.svg",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./fonts/NotoKufiArabic.ttf",
  "./fonts/NotoSansArabic.ttf",
  "./demo_export.json",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(PRECACHE_URLS))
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
            .filter((k) => k.startsWith("raff-pwa-") && k !== CACHE_NAME)
            .map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Never cache local FastAPI API or media endpoints
  const p = url.pathname;
  if (p.includes("/api/") || p.includes("/media/")) return;

  const isStaticImmutable = p.endsWith(".ttf") || p.includes("/icons/");
  if (isStaticImmutable) {
    // Cache-first for bundled fonts & icons
    event.respondWith(
      caches.match(req).then((cached) => {
        if (cached) return cached;
        return fetch(req).then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_NAME).then((c) => c.put(req, copy));
          }
          return res;
        });
      })
    );
    return;
  }

  // Network-first with cache fallback for HTML/CSS/JS/JSON so deploys propagate cleanly
  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE_NAME).then((c) => c.put(req, copy));
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req);
        if (cached) return cached;
        if (req.mode === "navigate") {
          const indexFallback = await caches.match("./index.html");
          if (indexFallback) return indexFallback;
        }
        return new Response("Offline", { status: 503, statusText: "Offline" });
      })
  );
});
