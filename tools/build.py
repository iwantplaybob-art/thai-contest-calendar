"""Build index.html and sitemap.xml from the calendar page's HTML.
Usage: python3 tools/build.py SOURCE.html   (needs playwright with chromium)"""
import datetime, pathlib, re, sys, zoneinfo
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path(sys.argv[1]).resolve()
U = "https://iwantplaybob-art.github.io/thai-contest-calendar/"
T = "ปฏิทินแข่งขันวิชาการ ม.ต้น ม.ปลาย ภาคกลาง"
D = ("ปฏิทินแข่งขันวิชาการของนักเรียน ม.ต้น ม.ปลาย ในภาคกลาง ทั้งวิทยาศาสตร์ ชีววิทยา เคมี ฟิสิกส์ "
     "คณิตศาสตร์ ภาษาอังกฤษ คอมพิวเตอร์ พร้อมวันปิดรับ รางวัล และวิธีสมัคร")
HEAD = f'''<title>{T}</title>
<meta name="description" content="{D}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{U}">
<meta property="og:url" content="{U}">
<meta property="og:type" content="website">
<meta property="og:locale" content="th_TH">
<meta property="og:title" content="{T}">
<meta property="og:description" content="{D}">'''
OUT = '<div id="out" aria-live="polite"></div>'

s = SRC.read_text(encoding="utf-8")
assert s.count(OUT) == 1, "list container not found"
s = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", s)
s, n = re.subn(r"<title>.*?</title>", lambda m: HEAD, s, count=1, flags=re.S)
assert n == 1
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    g = b.new_page(); g.on("pageerror", lambda e: errs.append(str(e)))
    g.goto(SRC.as_uri(), wait_until="domcontentloaded")
    html = ""
    for k in ("open", "wait", "past"):
        g.click(f"[data-t={k}]"); html += g.inner_html("#out")
    b.close()
assert not errs, errs
s = s.replace(OUT, OUT[:-6] + html + "</div>")
(ROOT / "index.html").write_text(s, encoding="utf-8")
day = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Bangkok")).date()
(ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{U}</loc><lastmod>{day}</lastmod></url></urlset>\n', encoding="utf-8")
print("ok", html.count("<article"), "contests")
