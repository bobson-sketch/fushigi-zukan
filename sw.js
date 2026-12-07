// オンラインで 1 回開けば、電波がなくても使えるようにする。つながるときは常に最新を取る
const CACHE = "fushigi", MORE = [];
const at = p => new URL(p, self.location).href;
// 要るファイルをそろえる。all が真なら全部取り直し、偽なら足りない分だけ取る。ページとフォントがそろわなければ失敗にする
async function save(all) {
  const c = await caches.open(CACHE);
  const need = async p => { const u = at(p), old = !all && await c.match(u); if (old) return old; const r = await fetch(u, { cache: "reload" }); if (!r.ok) throw new Error(u); await c.put(u, r.clone()); return r; };
  await need("./");
  if (true) { const css = await (await need("fonts/fonts.css")).text(); await Promise.all([...css.matchAll(/url\(([^)]+)\)/g)].map(m => need("fonts/" + m[1]))); }
  await Promise.allSettled(["manifest.webmanifest", "icon-180.png", "icon-192.png", ...MORE].map(need));
}
self.addEventListener("install", e => e.waitUntil(save(true).then(() => self.skipWaiting())));
// 「まなび」の入り口から、そろっているかを聞かれたとき
self.addEventListener("message", e => { if (e.data === "save" && e.ports[0]) e.waitUntil(save(false).then(() => e.ports[0].postMessage("ok"), () => e.ports[0].postMessage("ng"))); });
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
    return (await c.match(key.href, { ignoreSearch: true })) || (req.mode === "navigate" && await c.match(at("./"))) || Response.error();
  }));
});
