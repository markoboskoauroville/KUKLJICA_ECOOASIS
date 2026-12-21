#!/usr/bin/env python3
"""dalmatian-works/ (section page) and dalmatian-works/earthship/ (the Dalmatian Earthship) from the private project folder.
Usage: tools/build_dalmatian.py ~/Developer/KUKLJICA_ECOOASIS_PRIVATE/dalmatian_earthship
Inputs there: 01_EARTHSHIP_IN_A_NUTSHELL.md, 02_DESIGN.md, 03_BUILDING_PLAN.md, drawings/A-0*.svg + PDF, sheet/PROP_SHEET.jpg;
the renders and the GLB come from ~/Developer/BLENDER_PROJECTS/DALMATIAN_EARTHSHIP. Same look as community/ (tools/build_community.py)."""
import sys, re, os, shutil, markdown
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.expanduser(sys.argv[1]); BL = os.path.expanduser("~/Developer/BLENDER_PROJECTS/DALMATIAN_EARTHSHIP")
OUT = os.path.join(H, "dalmatian-works"); E = os.path.join(OUT, "earthship"); IMG = os.path.join(E, "img")
if os.path.isdir(OUT): shutil.rmtree(OUT)
os.makedirs(IMG)

def jpg(src, name, w):
    im = Image.open(src).convert("RGB"); im.thumbnail((w, w * 4)); im.save(os.path.join(IMG, name), quality=84, optimize=True, progressive=True)
    return name
STILLS = [("still_01_high_over_headland", "High on the land, over the house to the headland and the islands"),
          ("still_04_front_afternoon", "The glass front in the afternoon sun: six stone cones and the oak"),
          ("still_02_from_the_yoga_meadow", "From the yoga deck: the house lies below, the sea beyond its roofs"),
          ("still_05_drone_from_the_bay", "From above the bay: the berm, the cones, the solar awning"),
          ("still_03_from_celinjak_summit", "From the summit of Čelinjak: the house on the hill above the bay")]
for n, _ in STILLS: jpg(os.path.join(BL, "renders", n + ".jpg"), n + ".jpg", 1800)
jpg(os.path.join(SRC, "sheet", "PROP_SHEET.jpg"), "prop_sheet.jpg", 2400)
jpg(os.path.join(BL, "renders", "sheet", "three_quarter.jpg"), "poster.jpg", 1400)
for f in sorted(os.listdir(os.path.join(SRC, "drawings"))):
    if f.endswith(".svg") or f.endswith(".pdf"): shutil.copy(os.path.join(SRC, "drawings", f), os.path.join(IMG, f))
shutil.copy(os.path.join(BL, "web", "dalmatian_earthship.glb"), os.path.join(E, "dalmatian_earthship.glb"))
import hashlib; GV = hashlib.md5(open(os.path.join(E, "dalmatian_earthship.glb"), "rb").read()).hexdigest()[:8]   # cache stamp

def md(p):
    t = open(os.path.join(SRC, p), encoding="utf-8").read()
    t = re.sub(r"^# .*\n", "", t, count=1)
    # private references stay out of the public page
    t = re.sub(r".*Marin's small houses.*\n(  .*\n)*", "", t)
    t = t.replace(" (see TAKEOVER: parcels)", "").replace(" (see TAKEOVER: parcels and coastal law)", "")
    t = re.sub(r"\nDrawings: drawings/.*\n", "\n", t)
    t = re.sub(r"Dalmatian Earthship, Kukljica Eco Oasis\. 21\.12\.2026\. Vision.*?\n\(one source.*?\)\n", "", t, flags=re.S)
    t = re.sub(r"Kukljica Eco Oasis, Dalmatian Works: the Dalmatian Earthship\. Written 21\.12\.2026\. A vision: nothing is built yet\.\n", "", t)
    t = re.sub(r"Sheet A-05 shows the same as a timeline\. ", "", t)
    return markdown.markdown(t, extensions=["tables", "sane_lists"])
def fig(src, cap, cls=""):
    return f'<figure class="{cls}"><a href="img/{src}"><img src="img/{src}" alt="{cap}" loading="lazy"></a><figcaption>{cap}</figcaption></figure>'

ch1 = md("01_EARTHSHIP_IN_A_NUTSHELL.md")
ch1_main, ch1_src = ch1.split("<h2>Sources</h2>") if "<h2>Sources</h2>" in ch1 else (ch1, "")
ch2 = md("02_DESIGN.md"); ch3 = md("03_BUILDING_PLAN.md")
# chapter 1 keeps its own h2 as h3 under one numbered h2
ch1_main = re.sub(r"<h2>(.*?)</h2>", r"<h3>\1</h3>", ch1_main); ch1_main = re.sub(r"<h3>(1\.\d .*?)</h3>", r"<h3>\1</h3>", ch1_main)
ch2 = re.sub(r"<h2>(.*?)</h2>", r"<h3>\1</h3>", ch2); ch3 = re.sub(r"<h2>(.*?)</h2>", r"<h3>\1</h3>", ch3)
ch1_main = re.sub(r"<h3>1\.1 What an Earthship is</h3>", "<h3>1.1 What an Earthship is</h3>", ch1_main)

S = []
S.append(("nutshell", "The Earthship in a nutshell", ch1_main))
S.append(("design", "Design: the site and the floor plan",
          fig("A-01_site_plan.svg", "A-01 Site plan, 1:1000 on A3: a little below the yoga meadow, the glass facing azimuth 200", "wide")
          + fig("A-02_floor_plan.svg", "A-02 Floor plan, 1:125 on A3: six stone U's, the oak court, the greenhouse, the power bunja", "wide") + ch2))
S.append(("blueprint", "Blueprint and building plan",
          '<p>The drawing set, A3, blueprint style, dimensioned in metres. All five sheets in one file: '
          '<a href="img/DALMATIAN_EARTHSHIP_DRAWINGS.pdf">DALMATIAN_EARTHSHIP_DRAWINGS.pdf</a>. Every sheet is drawn by a script from one geometry, the same one the 3D model is built from.</p>'
          + fig("A-03_sections.svg", "A-03 Sections: the long section through the rooms; across the living room, the oak court and the audio studio, with the noon sun of June and December", "wide")
          + fig("A-04_elevations.svg", "A-04 Elevations: south (the glass), north (the berm), east and west", "wide")
          + fig("A-05_building_plan.svg", "A-05 Building plan: eleven phases, about two years", "wide") + ch3))
S.append(("sheet", "The prop sheet",
          "<p>The building from every side, as a character sheet shows a figure: front, back, both sides, from above, and five details: the stone wall, the glass front, the roof cone, the oak, the greenhouse cells.</p>"
          + fig("prop_sheet.jpg", "Prop sheet: renders of the Blender model on the true terrain of the land", "wide")))
gal = "".join(fig(n + ".jpg", c) for n, c in STILLS[1:])
S.append(("model", "The 3D model",
          '<p>Turn the house with a finger or the mouse. The model is the house alone; the pictures below show it on the land, '
          'rendered in Blender on the DGU elevation model and the DGU orthophoto 2021/22 (credit DGU), the islands from EU-DEM.</p>'
          '<div id="es3d" class="m3d"><img class="poster" src="img/poster.jpg" alt="The Dalmatian Earthship, three-quarter view"><button id="es3dopen">Open 3D model</button>'
          '<span class="vis">Vision: planned, not built</span></div>'
          + f'<div class="gal">{gal}</div>'))
S.append(("sources", "Sources", ch1_src))
toc = "".join(f'<a href="#{i}">{t}</a>' for i, t, _ in S)
body = "".join(f'<section id="{i}"><h2><span class="num">{k + 1:02d}</span>{t}</h2>{c}</section>' for k, (i, t, c) in enumerate(S))
hero_n, hero_c = STILLS[0]

HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t)s · Kukljica EcoOasis</title>
<meta name="description" content="%(d)s">
<meta property="og:title" content="%(t)s · Kukljica EcoOasis"><meta property="og:description" content="%(d)s"><meta property="og:image" content="%(og)s">
<link rel="icon" href="%(r)simg/favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="%(r)simg/favicon.ico" sizes="16x16 32x32 48x48"><link rel="apple-touch-icon" href="%(r)simg/apple-touch-icon.png"><meta name="theme-color" content="#0D1117">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap&subset=latin,latin-ext" rel="stylesheet">
<style>
:root{--bg:#0d1117;--surface:#151b23;--line:#232c37;--text:#e6edf3;--muted:#8b949e;--olive:#7d8f4f;--adriatic:#2aa198;--ochre:#c8892f;--display:'Fraunces',Georgia,serif;--body:'IBM Plex Sans',system-ui,sans-serif;--mono:'IBM Plex Mono',ui-monospace,monospace}
@media(prefers-color-scheme:light){:root{--bg:#f4f2ed;--surface:#e9e5db;--line:#d2ccbe;--text:#1a1f26;--muted:#5d6570}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}body{margin:0;background:var(--bg);color:var(--text);font:300 18px/1.65 var(--body)}
nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 90%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.navin{max-width:1180px;margin:0 auto;padding:0 22px;height:54px;display:flex;align-items:center;gap:18px}
.mark{display:flex;align-items:center;gap:9px;color:var(--text);text-decoration:none;font:500 13px var(--mono);letter-spacing:.08em;white-space:nowrap}.mark b{color:var(--olive)}
.crumb{color:var(--muted);font:400 13px var(--mono)}.crumb a{color:var(--muted);text-decoration:none}.crumb a:hover,.back:hover{color:var(--ochre)}
.back{margin-left:auto;color:var(--muted);text-decoration:none;font:500 13px var(--mono)}
.hero{position:relative;height:min(78vh,720px);overflow:hidden;border-bottom:1px solid var(--line)}
.hero img{width:100%;height:100%;object-fit:cover;display:block}.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(13,17,23,.88))}
.heroin{position:absolute;left:0;right:0;bottom:0;z-index:1;max-width:1180px;margin:0 auto;padding:0 22px 42px;color:#e6edf3}
.eyebrow{font:500 12.5px var(--mono);letter-spacing:.18em;color:var(--ochre);text-transform:uppercase}
.heroin h1{font:300 clamp(44px,8vw,86px)/1.0 var(--display);margin:10px 0 14px;letter-spacing:-.015em}
.heroin p{max-width:720px;font-size:19px;margin:0;color:#d9dee4}.heroin .vis{display:inline-block;margin-top:14px;font:500 12px var(--mono);letter-spacing:.1em;border:1px solid rgba(255,255,255,.35);padding:4px 10px;border-radius:3px}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px;display:grid;grid-template-columns:220px minmax(0,1fr);gap:56px}
aside{position:sticky;top:78px;align-self:start;padding:44px 0;display:flex;flex-direction:column;gap:9px}
aside a{color:var(--muted);text-decoration:none;font:400 13px/1.35 var(--mono)}aside a:hover{color:var(--ochre)}
main{padding:20px 0 90px;max-width:880px}
h2{font:400 clamp(27px,4vw,40px)/1.12 var(--display);margin:70px 0 18px;padding-top:26px;border-top:1px solid var(--line)}
.num{display:block;font:500 12.5px var(--mono);letter-spacing:.16em;color:var(--ochre);margin-bottom:10px}
h3{font:600 21px/1.25 var(--display);margin:36px 0 10px}p,li{color:color-mix(in srgb,var(--text) 86%,var(--muted))}strong{font-weight:500;color:var(--text)}
a{color:var(--adriatic)}ul,ol{padding-left:22px}li{margin:7px 0}ol li::marker{font:500 14px var(--mono);color:var(--olive)}ul li::marker{color:var(--olive)}
table{width:100%;border-collapse:collapse;font-size:15px;margin:18px 0;display:block;overflow-x:auto}th,td{text-align:left;vertical-align:top;padding:9px 10px;border-bottom:1px solid var(--line)}
th{font:500 12.5px var(--mono);letter-spacing:.06em;color:var(--ochre);text-transform:uppercase}
figure{margin:28px 0}figure img{width:100%;display:block;border:1px solid var(--line);border-radius:4px;background:#0e3557}
figcaption{font:400 13px/1.5 var(--mono);color:var(--muted);margin-top:8px}
.gal{display:grid;grid-template-columns:1fr 1fr;gap:18px}.gal figure{margin:0}
.m3d{position:relative;aspect-ratio:16/10;border:1px solid var(--line);border-radius:4px;overflow:hidden;background:#cfd6dc;margin:24px 0}
.m3d .poster,.m3d canvas{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.m3d button{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font:500 14px var(--mono);letter-spacing:.06em;padding:12px 20px;border:0;border-radius:3px;background:var(--ochre);color:#111;cursor:pointer}
.m3d .vis{position:absolute;left:12px;top:10px;font:500 12px var(--mono);color:#1a1f26;background:rgba(255,255,255,.7);padding:3px 8px;border-radius:3px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px;margin:30px 0}
.card{display:block;border:1px solid var(--line);border-radius:6px;overflow:hidden;text-decoration:none;color:var(--text);background:var(--surface)}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}.card div{padding:16px 18px}.card h3{margin:4px 0 6px}.card p{margin:0;font-size:15px}
.card:hover{border-color:var(--ochre)}
footer{border-top:1px solid var(--line);padding:30px 22px 50px;text-align:center;color:var(--muted);font:400 13px var(--mono)}
@media(max-width:860px){.wrap{grid-template-columns:1fr;gap:0}aside{position:static;padding:26px 0 0;flex-direction:row;flex-wrap:wrap;gap:8px 16px}main{padding-top:6px}body{font-size:17px}.gal{grid-template-columns:1fr}.crumb{display:none}}
</style></head><body>
'''
def head(**k):
    s = HEAD
    for a, v in k.items(): s = s.replace('%(' + a + ')s', v)
    return s
FOOT = '<footer>© 2026 Mantra Productions · Dalmatian Works · A vision. Nothing is built yet.</footer>\n'

desc = "A Dalmatian Earthship for Kukljica Eco Oasis: Earthship systems in Dalmatian stone, lime, oak and glass, with a holm oak in the middle. A vision, planned, not built."
page = head(t="Dalmatian Earthship", d=desc, r="../../", og="img/" + hero_n + ".jpg") + f'''
<nav><div class="navin"><a href="../../" class="mark"><img src="../../img/mark.svg" alt="" width="26" height="26">KUKLJICA <b>ECOOASIS</b></a>
<span class="crumb"><a href="../">Dalmatian Works</a> › Dalmatian Earthship</span><a class="back" href="../../">← the whole site</a></div></nav>
<header class="hero"><img src="img/{hero_n}.jpg" alt="{hero_c}"><div class="heroin"><div class="eyebrow">Dalmatian Works · 01</div>
<h1>Dalmatian Earthship</h1><p>An Earthship by every system it has: thermal mass, earth shelter, a sun front, rain from the roof, its own water cells, power and food. A Dalmatian house by everything it is made of: stone from the land, lime, oak and glass. Zero tyres, zero clay. A huge oak in the middle.</p>
<span class="vis">VISION · PLANNED, NOT BUILT</span></div></header>
<div class="wrap"><aside>{toc}<a href="img/DALMATIAN_EARTHSHIP_DRAWINGS.pdf">Drawings (PDF)</a></aside><main>{body}</main></div>
{FOOT}<script type="importmap">{{"imports":{{"three":"../../model3d/three/three.module.js","three/addons/":"../../model3d/three/addons/"}}}}</script>
<script type="module">
const box = document.getElementById('es3d'), btn = document.getElementById('es3dopen');
async function open3d() {{
  btn.textContent = 'Loading…'; btn.disabled = true;
  const THREE = await import('three');
  const {{ GLTFLoader }} = await import('three/addons/loaders/GLTFLoader.js');
  const {{ DRACOLoader }} = await import('three/addons/loaders/DRACOLoader.js');
  const {{ OrbitControls }} = await import('three/addons/controls/OrbitControls.js');
  const r = new THREE.WebGLRenderer({{ antialias: true }}); r.setPixelRatio(Math.min(devicePixelRatio, matchMedia('(pointer:coarse)').matches ? 1.5 : 2));
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true;
  const sc = new THREE.Scene(); sc.background = new THREE.Color(0xcfd8e0);
  const cam = new THREE.PerspectiveCamera(35, 1, 0.5, 2000);
  sc.add(new THREE.HemisphereLight(0xdfe9f5, 0x6b5a46, 1.4));
  const sun = new THREE.DirectionalLight(0xfff0dc, 2.6); sun.position.set(-60, 40, -45); sc.add(sun);
  const gl = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath('../../model3d/three/addons/libs/draco/'));
  const g = await gl.loadAsync('dalmatian_earthship.glb?v={GV}'); sc.add(g.scene);
  const bb = new THREE.Box3().setFromObject(g.scene), c = bb.getCenter(new THREE.Vector3()), s = bb.getSize(new THREE.Vector3()).length();
  const ctl = new OrbitControls(cam, r.domElement); ctl.target.copy(c); ctl.enableDamping = true; ctl.maxPolarAngle = 1.45;
  ctl.minDistance = s * 0.25; ctl.maxDistance = s * 2.5;
  cam.position.set(c.x - s * 0.45, c.y + s * 0.3, c.z + s * 0.55);
  box.querySelector('.poster').remove(); btn.remove(); box.prepend(r.domElement);
  const fit = () => {{ const w = box.clientWidth, h = box.clientHeight; r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }};
  new ResizeObserver(fit).observe(box); fit();
  r.setAnimationLoop(() => {{ ctl.update(); r.render(sc, cam); }});
  window.__es3d = {{ scene: sc, bytes: g.parser ? 1 : 0 }};
}}
btn.addEventListener('click', () => open3d().catch(e => {{ btn.textContent = '3D could not load'; console.error(e); }}));
</script>
</body></html>
'''
open(os.path.join(E, "index.html"), "w", encoding="utf-8").write(page)

sdesc = "Dalmatian Works: buildings and crafts of Kukljica Eco Oasis in Dalmatian stone, lime and wood. A vision, planned, not built."
sec = head(t="Dalmatian Works", d=sdesc, r="../", og="earthship/img/" + hero_n + ".jpg") + f'''
<nav><div class="navin"><a href="../" class="mark"><img src="../img/mark.svg" alt="" width="26" height="26">KUKLJICA <b>ECOOASIS</b></a>
<span class="crumb">Dalmatian Works</span><a class="back" href="../">← the whole site</a></div></nav>
<div class="wrap" style="grid-template-columns:1fr"><main style="max-width:1000px;padding-top:50px">
<div class="eyebrow">Kukljica Eco Oasis</div><h1 style="font:300 clamp(44px,8vw,80px)/1.02 var(--display);margin:10px 0 18px">Dalmatian Works</h1>
<p style="font-size:20px;max-width:760px">What we design for the land, made the way the island has always built: dry stone and lime, oak and slab, the bunja and the gromača, joined with what works today. Each work is drawn, modelled and planned before a stone is moved. A vision: nothing is built yet.</p>
<div class="cards"><a class="card" href="earthship/"><img src="earthship/img/{STILLS[1][0]}.jpg" alt=""><div><div class="eyebrow">01</div><h3>Dalmatian Earthship</h3>
<p>The Earthship of Michael Reynolds, rebuilt in Dalmatian stone, lime, oak and glass, a little below the yoga meadow, a huge oak in the middle. Home, studios, meeting room, greenhouse.</p></div></a></div>
</main></div>
{FOOT}</body></html>
'''
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(sec)
print("built", OUT, sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs) // 1024, "KB")
