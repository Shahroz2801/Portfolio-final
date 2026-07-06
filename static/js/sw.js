/* ============================================================
   sw.js  -  Service worker (required for the installable app).
   It simply passes every request through to the network, so the
   app always shows LIVE data from the database.
   ============================================================ */
self.addEventListener("install", function (event) {
    self.skipWaiting();
});

self.addEventListener("activate", function (event) {
    event.waitUntil(self.clients.claim());
});

self.addEventListener("fetch", function (event) {
    event.respondWith(fetch(event.request));
});
