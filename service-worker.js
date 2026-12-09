const CACHE_NAME = "positief-nieuws-v17";

const CORE_ASSETS = [
  "/",
  "/index.html",
  "/manifest.json?v=6",
  "/edition-analytics.js?v=1",
  "/sun-icon-192.png?v=6",
  "/sun-icon-512.png?v=6",
  "/sun-apple-touch-icon.png?v=6",
  "/favicon.ico?v=6",
  "/favicon.png?v=6",
  "/sun-orange.svg?v=6",
  "/sun-maskable-192.png",
  "/sun-maskable-512.png",
  "/edities/index.json"
];

self.addEventListener(
  "install",
  event => {
    event.waitUntil(
      caches.open(CACHE_NAME)
        .then(cache => cache.addAll(CORE_ASSETS))
    );

    self.skipWaiting();
  }
);

self.addEventListener(
  "activate",
  event => {
    event.waitUntil(
      caches.keys()
        .then(
          keys => Promise.all(
            keys
              .filter(key => key !== CACHE_NAME)
              .map(key => caches.delete(key))
          )
        )
    );

    event.waitUntil(self.clients.claim());
  }
);

self.addEventListener(
  "fetch",
  event => {
    const request = event.request;

    if (request.method !== "GET") {
      return;
    }

    const url = new URL(request.url);

    if (url.origin !== self.location.origin) {
      return;
    }

    const isNavigation =
      request.mode === "navigate";

    const isFreshData =
      url.pathname.endsWith("/nieuws.json")
      || url.pathname === "/zoeken/index.json"
      || url.pathname === "/zoeken/search.js"
      || url.pathname.endsWith("/edities/index.json")
      || url.pathname.endsWith("/data/pixabay-images.json")
      || /\/edities\/\d{4}-\d{2}-\d{2}\.json$/.test(url.pathname);

    // Editorial images may be replaced without changing their URL.
    const isArticleImage = url.pathname.startsWith("/images/artikelen/");
    const isSharedStylesheet = url.pathname === "/site-theme.css"
      || url.pathname === "/newsletter-conversion.css"
      || url.pathname === "/winter-season.css"
      || url.pathname === "/analytics-loader.js"
      || url.pathname === "/edition-analytics.js"
      || url.pathname === "/feedback.js"
      || url.pathname === "/feedback.css";

    if (isNavigation || isFreshData || isArticleImage || isSharedStylesheet) {
      event.respondWith(
        fetch(
          request,
          { cache: isFreshData ? "no-store" : "no-cache" }
        )
          .then(response => {
            if (response.ok) {
              const copy = response.clone();

              event.waitUntil(
                caches.open(CACHE_NAME)
                  .then(cache => cache.put(request, copy))
              );
            }

            return response;
          })
          .catch(() =>
            caches.match(request)
              .then(cached =>
                cached
                || (isNavigation ? caches.match("/") : undefined)
              )
          )
      );

      return;
    }

    event.respondWith(
      caches.match(request)
        .then(cached => {
          if (cached) {
            return cached;
          }

          return fetch(request)
            .then(response => {
              if (response.ok) {
                const copy = response.clone();

                caches.open(CACHE_NAME)
                  .then(cache => cache.put(request, copy));
              }

              return response;
            });
        })
    );
  }
);
