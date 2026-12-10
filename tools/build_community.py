#!/usr/bin/env python3
"""community/index.html from the text of the school (a Markdown file kept outside this repository). Usage: tools/build_community.py <file.md>"""
import sys, re, os, markdown
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md = open(sys.argv[1], encoding='utf-8').read()
title = re.search(r'^# (.+)$', md, re.M).group(1)
body = markdown.markdown(md, extensions=['sane_lists'])
n = [0]
def h2(m):
    n[0] += 1; t = m.group(1); i = re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:40]
    return '<h2 id="%s"><span class="num">%02d</span>%s</h2>' % (i, n[0], t)
body = re.sub(r'<h2>(.*?)</h2>', h2, body)
toc = ''.join('<a href="#%s">%s</a>' % (i, re.sub(r'<[^>]+>', '', t)) for i, t in re.findall(r'<h2 id="([^"]+)"><span class="num">\d+</span>(.*?)</h2>', body))
page = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t)s · Kukljica EcoOasis</title>
<meta name="description" content="A school in four phases: the legal frame first, then water, food, energy and people. Written for Kukljica Eco Oasis on the island of Ugljan. Nothing is built yet.">
<meta property="og:title" content="%(t)s · Kukljica EcoOasis"><meta property="og:description" content="A school in four phases: the legal frame first, then water, food, energy and people.">
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="../img/favicon.ico" sizes="16x16 32x32 48x48"><link rel="apple-touch-icon" href="../img/apple-touch-icon.png"><meta name="theme-color" content="#0D1117">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500&display=swap&subset=latin,latin-ext" rel="stylesheet">
<style>
:root{--bg:#0d1117;--surface:#151b23;--line:#232c37;--text:#e6edf3;--muted:#8b949e;--olive:#7d8f4f;--adriatic:#2aa198;--ochre:#c8892f;--display:'Fraunces',Georgia,serif;--body:'IBM Plex Sans',system-ui,sans-serif;--mono:'IBM Plex Mono',ui-monospace,monospace}
@media(prefers-color-scheme:light){:root{--bg:#f4f2ed;--surface:#e9e5db;--line:#d2ccbe;--text:#1a1f26;--muted:#5d6570}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:70px}body{margin:0;background:var(--bg);color:var(--text);font:300 18px/1.65 var(--body)}
nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 90%%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.navin{max-width:1100px;margin:0 auto;padding:0 22px;height:54px;display:flex;align-items:center;gap:18px}
.mark{display:flex;align-items:center;gap:9px;color:var(--text);text-decoration:none;font:500 13px var(--mono);letter-spacing:.08em;white-space:nowrap}.mark b{color:var(--olive)}
.back{margin-left:auto;color:var(--muted);text-decoration:none;font:500 13px var(--mono)}.back:hover{color:var(--ochre)}
.wrap{max-width:1100px;margin:0 auto;padding:0 22px;display:grid;grid-template-columns:230px minmax(0,720px);gap:56px}
aside{position:sticky;top:78px;align-self:start;padding:44px 0;display:flex;flex-direction:column;gap:9px;max-height:calc(100vh - 90px);overflow:auto}
aside a{color:var(--muted);text-decoration:none;font:400 13px/1.35 var(--mono)}aside a:hover{color:var(--ochre)}
main{padding:44px 0 90px}h1{font:300 clamp(40px,7vw,68px)/1.04 var(--display);margin:0 0 22px;letter-spacing:-.01em}
h1+p{font-size:21px;color:var(--text)}h1+p+p{color:var(--muted);border-left:2px solid var(--ochre);padding-left:16px;font-size:16px}
h2{font:400 clamp(27px,4vw,38px)/1.12 var(--display);margin:74px 0 18px;padding-top:26px;border-top:1px solid var(--line)}
.num{display:block;font:500 12.5px var(--mono);letter-spacing:.16em;color:var(--ochre);margin-bottom:10px}
h3{font:600 20px/1.25 var(--display);margin:36px 0 10px;color:var(--text)}p,li{color:color-mix(in srgb,var(--text) 86%%,var(--muted))}strong{font-weight:500;color:var(--text)}
ul,ol{padding-left:22px}li{margin:7px 0}ol li::marker{font:500 14px var(--mono);color:var(--olive)}ul li::marker{color:var(--olive)}
footer{border-top:1px solid var(--line);padding:30px 22px 50px;text-align:center;color:var(--muted);font:400 13px var(--mono)}
@media(max-width:860px){.wrap{grid-template-columns:1fr;gap:0}aside{position:static;max-height:none;padding:26px 0 0;flex-direction:row;flex-wrap:wrap;gap:8px 16px}main{padding-top:26px}body{font-size:17px}}
</style></head><body>
<nav><div class="navin"><a href="../" class="mark"><img src="../img/mark.svg" alt="" width="26" height="26">KUKLJICA <b>ECOOASIS</b></a><a class="back" href="../">← the whole site</a></div></nav>
<div class="wrap"><aside>%(toc)s</aside><main>%(body)s</main></div>
<footer>© 2026 Mantra Productions · A vision. Nothing is built yet.</footer>
</body></html>
''' % dict(t=title, toc=toc, body=body)
os.makedirs(H + '/community', exist_ok=True); open(H + '/community/index.html', 'w', encoding='utf-8').write(page); print('built community/index.html', len(page))
