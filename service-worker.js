const CACHE_NAME = "pwa-cache-v2";

const ASSETS = [
  "/",
  "/index.html",
  "/style.css",
  "/app.js",
  "/manifest.json",
  "/pages/about.html"
];

// Install
self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS))
  );
});

// fetch online fonts support
const FONT_CACHE = "google-fonts-v1";

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);

  if (
    event.request.method === "GET" &&
    (url.origin === "https://fonts.googleapis.com" ||
     url.origin === "https://fonts.gstatic.com")
  ) {
    event.respondWith((async () => {
      const cache = await caches.open(FONT_CACHE);

      try {
        const response = await fetch(event.request);

        // Cache successful responses; return the network response either way.
        if (response.ok) {
          await cache.put(event.request, response.clone());
        }
        return response;
      } catch (error) {
        const cached = await cache.match(event.request);
        if (cached) return cached;
        throw error;
      }
    })());
  }
});


// Fetch (offline support)
self.addEventListener("fetch", event => {
  if (event.request.method !== "GET") return;

  event.respondWith(
    fetch(event.request).catch(async () => {
      const cached = await caches.match(event.request);
      return cached || new Response("Offline and no cached copy available", {
        status: 503,
        headers: { "Content-Type": "text/plain" }
      });
    })
  );
});

// self.addEventListener("fetch", event => {
//   event.respondWith(
//     caches.match(event.request).then(response => {
//       return response || fetch(event.request);
//     })
//   );
// });