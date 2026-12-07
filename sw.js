// オンラインで 1 回開けば、電波がなくても使えるようにする。つながるときは常に最新を取る
const CACHE = "fushigi", MORE = [];
const put = async (c, u) => { const r = await fetch(u, { cache: "reload" }); if (!r.ok) throw new Error(u); await c.put(u, r.clone()); return r; };
self.addEventListener("install", e => e.waitUntil((async () => {
  const c = await caches.open(CACHE), at = p => new URL(p, self.location).href;
  // ページとフォントは必ずそろえる。失敗したら、次に開いたときにやり直す
  await put(c, at("./"));
  if (true) { const css = await (await put(c, at("fonts/fonts.css"))).text(); await Promise.all([...css.matchAll(/url\(([^)]+)\)/g)].map(m => put(c, at("fonts/" + m[1])))); }
  await Promise.allSettled(["manifest.webmanifest", "icon-180.png", "icon-192.png", ...MORE].map(p => put(c, at(p))));
  await self.skipWaiting();
})()));
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  const req = e.request, key = new URL(req.url);
  if (req.method !== "GET" || key.origin !== self.location.origin) return;
  key.search = ""; key.hash = "";
  e.respondWith(fetch(req).then(res => {
    if (res.ok && !res.redirected) { const copy = res.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(key.href, copy)).catch(() => {})); }
    return res;
  }).catch(async () => {
    const c = await caches.open(CACHE);
    return (await c.match(key.href, { ignoreSearch: true })) || (req.mode === "navigate" && await c.match(new URL("./", self.location).href)) || Response.error();
  }));
});
