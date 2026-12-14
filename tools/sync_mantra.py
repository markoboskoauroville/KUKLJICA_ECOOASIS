#!/usr/bin/env python3
"""Rebuild mantra/ (the unlisted sheets page at /mantra) from the reels repo's sheets/.
One command:  tools/sync_mantra.sh [REELS_REPO]   then commit and push; the workflow deploys.
Reads sheets/OVERVIEW.html, removes what must not be public (cadastral note, credit figures, local
paths, 'for Marko' decisions), makes web-sized pictures (preview p/, larger i/), adds noindex."""
import os, re, sys
from PIL import Image
REELS = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/Developer/MANTRA_ISHVARA_VIDEO_REELS")
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH, OUT = f"{REELS}/sheets", f"{SITE}/mantra"
html = open(f"{SH}/OVERVIEW.html", encoding="utf-8").read()

# ---- 1. text that must not be published
html = re.sub(r'<section id="more">.*?</section>', '', html, flags=re.S)           # open decisions, cadastral note
html = html.replace('<a href="#more">Open</a>', '')
html = re.sub(r'<p><b>Sheets?\.</b>.*?</p>', '', html, flags=re.S)                   # local file paths
m = re.search(r'<p class="note">SPEND AND RECORD.*?(NOT MADE.*?)</p>', html, flags=re.S)  # credit figures
if m:
    html = html.replace(m.group(0), '<p class="note">' + m.group(1) + '</p>')
html = re.sub(r'\s*\([^()]*\bcredits?\)', '', html)
html = re.sub(r', about \d+ credits each', '', html)
html = html.replace('Texts as written in sheets/*/INDEX.txt, SPACES.txt, MAP.txt and CONTINUITY.txt. Click any picture for the full PNG.',
                    'The look of the places, the people and the things of the Kukljica EcoOasis films, with the verdict and the known flaws of every sheet. All pictures are AI-made; click one for a larger view.')
html = re.sub(r'\b(sheets/)(?=[\w*])', '', html)
FORBIDDEN = [r'Marko', r'\bcredits?\b', r'[Bb]alance \d', r'cadastral', r'0\.52', r'/Users/', r'~/', r'higgsfield account', r'\bDrive\b']
for pat in FORBIDDEN:
    mm = re.search(pat, html)
    if mm:
        sys.exit(f"FATAL: '{mm.group(0)}' still in the page: ..{re.sub('<[^>]+>', '', html[max(0, mm.start()-80):mm.end()+80])}..")

# ---- 2. pictures: href "dir/name.png" -> i/dir__name.jpg (large), preview -> p/dir__name.jpg
os.makedirs(f"{OUT}/p", exist_ok=True); os.makedirs(f"{OUT}/i", exist_ok=True)
def need(src, dst):
    return not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)
def make(src, dst, maxside, q):
    if not need(src, dst): return
    im = Image.open(src).convert("RGB"); im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(dst, quality=q, optimize=True, progressive=True)
# the public master map has no cadastral parcels (red dashed) and no legend line for them: sheets/map/tools/build_map.py with PUBLIC_MAP=1
PUB = f"{SH}/map/MASTER_MAP_public.png"
if not os.path.exists(PUB) or os.path.getmtime(PUB) < os.path.getmtime(f"{SH}/map/MASTER_MAP.png") or os.path.getmtime(PUB) < os.path.getmtime(f"{SH}/map/tools/build_map.py"):
    import subprocess
    subprocess.run([sys.executable, "-I", f"{SH}/map/tools/build_map.py"], env={**os.environ, "PUBLIC_MAP": "1"}, check=True, stdout=subprocess.DEVNULL)
used = set()
def img_for(href):
    key = href.replace("/", "__").rsplit(".", 1)[0]
    src = PUB if href == "map/MASTER_MAP.png" else f"{SH}/{href}"
    if not os.path.exists(src): print("missing", href); return None
    make(src, f"{OUT}/p/{key}.jpg", 1100, 78); make(src, f"{OUT}/i/{key}.jpg", 2400, 85)
    used.add(key); return key
def fig(mo):
    href = mo.group(1); key = img_for(href)
    if not key: return mo.group(0)
    return mo.group(0).replace(f'href="{href}"', f'href="i/{key}.jpg"').replace(re.search(r'src="[^"]*"', mo.group(0)).group(0), f'src="p/{key}.jpg"')
# WRONG BUNJA (Marko, 14.12.2026: "Don't show me the wrong model of the house"): these sheets show trullo
# cones / square houses, not the real Brač bunja (KUKLJICA_ECOOASIS_PRIVATE/bunja_reference). Never published again;
# their whole card goes. Remove a name only when its sheet has been remade with the true bunja.
WRONG_BUNJA = ["S00_ESTABLISHING_BAY_VIEW", "S01_P01_GATE", "S10_L1_FOOD_TERRACES_AND_LONG_TABLE",
    "S22_L2_BUNJA_VILLAGE_AT_DUSK", "S30_L3_CRAFTS_YARD", "S40_L4_FIVE_ELEMENTS_GARDEN_CENTRE",
    "S41_L4_CIRCLE_OF_TWELVE_STONES_AND_FIG_REST", "S50_L5_DRUM_TERRACE", "S60_L6_AMPHITHEATRE_BLUE_HOUR",
    "S70_L7_SOUND_TEMPLE_LAST_LIGHT", "S80_BUNJA_EXTERIOR", "S80a_BUNJA_EXTERIOR_first_take_square",
    "S81_BUNJA_INTERIOR", "ALL_SPACES_contact"]
def drop_wrong_card(mo):
    return "" if any(w in mo.group(0) for w in WRONG_BUNJA) else mo.group(0)
html = re.sub(r'<article class="card[^"]*"><h3>.*?</article>', drop_wrong_card, html, flags=re.S)
html = re.sub(r'<figure[^>]*>(?:(?!</figure>).)*?(?:%s)(?:(?!</figure>).)*?</figure>' % "|".join(WRONG_BUNJA), "", html, flags=re.S)
def drop_missing(mo):   # a picture that was renamed or removed in the reels repo (for example *_v1): its figure goes
    if os.path.exists(f"{SH}/{mo.group(1)}"): return mo.group(0)
    print("dropped missing", mo.group(1)); return ""
html = re.sub(r'<figure[^>]*><a href="([^"#]+\.(?:png|jpg))".*?</figure>', drop_missing, html, flags=re.S)
html = re.sub(r'<a href="([^"#]+\.(?:png|jpg))" target="_blank"><img [^>]*></a>', fig, html)
# drop pictures of earlier runs that the page no longer uses
for d in ("p", "i"):
    for f in os.listdir(f"{OUT}/{d}"):
        if f.rsplit(".", 1)[0] not in used: os.remove(f"{OUT}/{d}/{f}")

# ---- 3. unlisted: noindex in the page itself
head = ('<meta name="robots" content="noindex,nofollow,noarchive"><meta name="referrer" content="no-referrer">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">')
html = re.sub(r'<meta name="viewport"[^>]*>', '', html, count=1)
html = html.replace('<head>', '<head>' + head, 1)
html = re.sub(r'<title>.*?</title>', '<title>Sheets</title>', html, count=1)
html = html.replace('target="_blank"', 'target="_blank" rel="noopener noreferrer"')
open(f"{OUT}/index.html", "w", encoding="utf-8").write(html)
size = sum(os.path.getsize(f"{r}/{f}") for r, _, fs in os.walk(OUT) for f in fs)
print(f"mantra/ rebuilt: {len(used)} pictures, {size/1e6:.1f} MB")
