"""cards.txt と template.html から 2 つの版を作る。使い方: python3 build.py

- index.html      子ども用（GitHub Pages）。外部ドメインへのリンクも読み込みもない。フォントは fonts/ に同梱
- artifact.html   親用（claude.ai アーティファクト）。「おうちの方へ」に全カードの出典リンクがつく。リポジトリには入れない
"""
import html, json, os, re, sys, urllib.parse, urllib.request
from cards import load, kana, KINDS
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
GF = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&display=swap" rel="stylesheet">'
HEAD = """<meta name="apple-mobile-web-app-title" content="ふしぎ">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="theme-color" content="#ff7a45">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" href="icon-192.png">
<link rel="stylesheet" href="fonts/fonts.css">"""
SW = 'if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});\nif("serviceWorker" in navigator)navigator.serviceWorker.register("sw.js").catch(()=>{});\ntry{if(sessionStorage.getItem("manabi")){const a=document.createElement("a");a.href="/manabi/";a.textContent="← まなびに もどる";a.style.cssText="display:flex;align-items:center;min-height:44px;padding:0 16px;background:#ffc94d;color:#3b2a06;font-weight:700;font-size:16px;text-decoration:none";document.body.prepend(a)}}catch(e){}'
cards, bad = load()
if bad: sys.exit("\n".join(bad))
data = "[\n" + ",\n".join(json.dumps(dict(i=c["i"], e=c["e"], q=c["q"], c=c["c"], s=c["s"], m=c["m"], n=c["src"][0]), ensure_ascii=False, separators=(",", ":")) for c in cards) + "\n]"
t = open("template.html", encoding="utf-8").read()
def make(head, src, sw):
    s = t
    for a, b in [("<!--HEAD-->", head), ("<!--SOURCES-->", src), ("/*CARDS*/[]", data), ("/*SW*/", sw)]:
        assert s.count(a) == 1, a; s = s.replace(a, b)
    return s
li = "".join(f'<li>{c["i"]} {html.escape(kana(c["q"]))} <a href="{html.escape(c["src"][1])}">{html.escape(c["src"][0])}</a></li>' for c in cards)
open("artifact.html", "w", encoding="utf-8").write(make(GF, f"<details><summary>出典（{len(cards)} 枚）</summary><ol>{li}</ol></details>", ""))
page = make(HEAD, "", SW)
assert "http" not in page.replace("https:\"", ""), "子ども用に外部の URL がある"
open("index.html", "w", encoding="utf-8").write(page)
print(len(cards), "枚", len(page), "字")
if "--no-fonts" in sys.argv: sys.exit()
emoji = lambda c: ord(c) >= 0x1F000 or 0x2300 <= ord(c) <= 0x2BFF or c in "‍️"
chars = "".join(sorted(set(c for c in page if ord(c) > 126 and not emoji(c)) | set(map(chr, range(32, 127)))))
os.makedirs("fonts", exist_ok=True)
out = []
# 字が多いと URL が長くなりすぎるので分けて取る
parts = [chars[i:i + 400] for i in range(0, len(chars), 400)]
for n, p in enumerate(parts):
    css = urllib.request.urlopen(urllib.request.Request("https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&display=swap&text=" + urllib.parse.quote(p), headers={"User-Agent": UA})).read().decode()
    for b in re.findall(r"@font-face\s*{(.*?)}", css, re.S):
        w = re.search(r"font-weight:\s*(\d+)", b).group(1); u = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", b).group(1)
        d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA})).read(); assert d[:4] == b"wOF2"
        f = f"ZenMaruGothic-{w}-{n}.woff2"; open("fonts/" + f, "wb").write(d)
        r = ",".join(f"U+{ord(c):X}" for c in p)
        out.append(f'@font-face{{font-family:"Zen Maru Gothic";font-style:normal;font-weight:{w};font-display:swap;src:url({f}) format("woff2");unicode-range:{r}}}')
assert len(out) == 3 * len(parts)
open("fonts/fonts.css", "w").write("\n".join(out) + "\n")
print(len(chars), "字のフォント", sum(os.path.getsize("fonts/" + f) for f in os.listdir("fonts")) // 1024, "KB")
