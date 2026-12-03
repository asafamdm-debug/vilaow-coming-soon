"""Vilaow profile builder: profile JSON -> responsive web page.

usage:
  python3 build.py profile.json [more.json ...] --out OUT_DIR
Writes OUT_DIR/<slug>/index.html and copies the photos next to it
(portrait.jpg, work-1.jpg ...), resized for the web.

Profile JSON fields (all text already in final English):
  slug, profession, title, name, first, specialty, office, years, languages[],
  verified (bool), badges[], glance[[label, value]], best_for, client_types[],
  first_call[], work_title, cases[{title, text, chips[]}], references (str|null),
  fees[{label, value}], contact[], replies_within (str|null),
  photos_title, photos[{file, src}], photo, photo_src, example (bool)
Empty or missing fields are left out of the page, never filled in.
"""
import html
from urllib.parse import quote
import json
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

E = html.escape
SITE = 'https://www.vilaow.com'

FONTS = r"""
@font-face{font-family:"Space Grotesk";font-weight:500;font-display:swap;src:url(ASSETS/fonts/space-grotesk-500.woff2) format("woff2")}
@font-face{font-family:"Space Grotesk";font-weight:600;font-display:swap;src:url(ASSETS/fonts/space-grotesk-600.woff2) format("woff2")}
@font-face{font-family:"Space Grotesk";font-weight:700;font-display:swap;src:url(ASSETS/fonts/space-grotesk-700.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:400;font-display:swap;src:url(ASSETS/fonts/manrope-400.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:500;font-display:swap;src:url(ASSETS/fonts/manrope-500.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:600;font-display:swap;src:url(ASSETS/fonts/manrope-600.woff2) format("woff2")}
@font-face{font-family:Manrope;font-weight:700;font-display:swap;src:url(ASSETS/fonts/manrope-700.woff2) format("woff2")}
"""

CSS = r"""
:root{--navy:#0f2556;--blue:#2a56a4;--bright:#3d74d6;--ink:#101f44;--muted:#5d6c8a;--gold:#d2a54b;--gold-ink:#8a6420;
--line:#e6ebf3;--soft:#f5f7fb;--tint:#edf2fa;--wash:#f5f7fc;--ok:#276b49;--ok-soft:#e7f3ec}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{font-family:Manrope,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--wash);font-size:16px;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit}
:focus-visible{outline:3px solid var(--bright);outline-offset:3px;border-radius:8px}
:root{color-scheme:light}
.sg{font-family:"Space Grotesk",system-ui,sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
.top{display:flex;align-items:center;justify-content:space-between;padding:22px 0 18px}
.top img{height:30px;display:block}
.card{background:#fff;border:1px solid #dde3ef;border-radius:22px;overflow:hidden;box-shadow:0 1px 2px rgba(15,37,86,.04),0 12px 32px -18px rgba(15,37,86,.18)}
.ribbon{display:flex;align-items:center;justify-content:center;gap:8px;font:700 12px "Space Grotesk",sans-serif;letter-spacing:1.4px;text-transform:uppercase;color:var(--gold-ink);background:#fbf4e4;border-bottom:1px solid #efdfb8;padding:6px 0}
.ribbon::before,.ribbon::after{content:"";width:4px;height:4px;border-radius:50%;background:#c9a24c}
.head{display:flex;gap:26px;padding:28px 32px;background:linear-gradient(180deg,#fff 0%,#f8fafd 100%);border-bottom:1px solid var(--line)}
.photo{flex:none;width:136px;height:170px;border-radius:16px;overflow:hidden;background:#eef1f6}
.photo img{width:100%;height:100%;object-fit:cover;object-position:center top;display:block}
.who{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center}
.who h1{font:700 38px/1.05 "Space Grotesk",sans-serif;letter-spacing:-.6px;color:var(--navy)}
.who h1.long{font-size:31px}
.spec{font-weight:600;font-size:18px;color:var(--blue);margin-top:8px;line-height:1.3}
.office{color:var(--muted);margin-top:4px;font-size:16px}
.office b{color:var(--navy);font-weight:700}
.badges{display:flex;flex-wrap:wrap;gap:7px;margin-top:14px}
.pill{font-weight:600;font-size:13px;padding:4px 12px;border-radius:99px;border:1px solid var(--line);line-height:1.4}
.pill.ok{background:var(--ok-soft);border-color:transparent;color:var(--ok)}
.pill::before{content:"✓\00a0";color:var(--ok)}
.facts{flex:none;align-self:center;display:flex;flex-direction:column;gap:8px}
.fact{background:var(--soft);border-radius:14px;padding:10px 16px;min-width:150px}
.fact b{display:block;font:700 24px/1.1 "Space Grotesk",sans-serif;color:var(--navy)}
.fact span{font-size:13px;color:var(--muted)}
.cols{display:grid;grid-template-columns:1fr 1fr}
.col{padding:24px 32px 28px}
.col+.col{border-left:1px solid var(--line);background:#fcfdfe}
.blk+.blk{margin-top:20px;padding-top:18px;border-top:1px solid var(--line)}
.blk h2{font:600 18px "Space Grotesk",sans-serif;color:var(--navy);margin-bottom:10px;letter-spacing:-.2px}
.chips{display:flex;flex-wrap:wrap;gap:7px}
.chip{font-weight:600;font-size:13px;padding:4px 12px;border-radius:99px;background:var(--tint);color:var(--blue);line-height:1.4}
.chip.main{background:var(--navy);color:#fff}
.lead{color:var(--ink)}
.lead+.chips{margin-top:12px}
dl{display:grid;grid-template-columns:auto 1fr;gap:6px 18px}
dt{color:var(--muted)}
dd{font-weight:600}
ol{list-style:none;counter-reset:q}
ol li{counter-increment:q;position:relative;padding-left:28px;margin:6px 0}
ol li::before{content:counter(q);position:absolute;left:0;top:2px;width:19px;height:19px;border-radius:50%;background:var(--tint);color:var(--blue);font:700 12px Manrope,sans-serif;display:grid;place-items:center}
.case{border:1px solid var(--line);border-radius:14px;padding:13px 16px;background:#fff}
.case+.case{margin-top:10px}
.case b{display:block;font-weight:600;font-size:16px;line-height:1.35}
.case p{color:var(--muted);font-size:14.5px;margin-top:3px}
.case .k{display:flex;gap:7px;margin-top:9px;flex-wrap:wrap}
.case .k span{font-weight:600;font-size:13px;background:var(--soft);border-radius:9px;padding:3px 10px;color:var(--navy)}
.refs{margin-top:10px;font-size:14.5px;color:var(--ok);font-weight:600}
.refs::before{content:"✓\00a0"}
.photos{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.photos a{display:block;aspect-ratio:4/3;border-radius:12px;overflow:hidden;background:#eef1f6}
.photos img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}
.photos a:hover img{transform:scale(1.03)}
.photos.n3 a:first-child,.photos.n1 a{grid-column:span 2;aspect-ratio:16/9}
.fees{width:100%;border-collapse:collapse;font-size:16px}
.fees td{padding:8px 0;border-bottom:1px solid var(--line);vertical-align:baseline}
.fees td:first-child{color:var(--muted);width:42%;padding-right:14px;font-size:14.5px}
.fees td:last-child{font-weight:600}
.fees tr:first-child td{padding-top:0}
.fees tr:last-child td{border-bottom:0}
.free{color:var(--ok)}
.cta{margin-top:16px;display:flex;align-items:center;justify-content:center;background:var(--navy);color:#fff;font-weight:600;font-size:16px;border-radius:99px;padding:14px 18px;text-decoration:none;transition:background .2s}
.cta:hover{background:var(--blue)}
.cta-head{margin-top:4px;padding:12px 18px;font-size:15px}
.note{margin-top:8px;text-align:center;font-size:13px;color:var(--muted)}
.channels{color:var(--ink);font-weight:600}
.channels span{color:var(--muted);font-weight:400;margin:0 6px}
@media (min-width:821px){.reach{position:sticky;top:20px}}
footer{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:26px 0 40px;font-size:13px;color:var(--muted)}
footer a{color:var(--navy);font-weight:600;text-decoration:none}
.bar{display:none}
dialog.lb{border:0;padding:0;background:transparent;max-width:min(1100px,94vw);max-height:90vh;margin:auto}
dialog.lb::backdrop{background:rgba(10,20,45,.82)}
dialog.lb img{display:block;max-width:100%;max-height:86vh;border-radius:12px}
dialog.lb button{position:fixed;top:14px;right:16px;width:44px;height:44px;border-radius:50%;border:0;background:#fff;color:var(--navy);font-size:22px;cursor:pointer}
@media (max-width:820px){
  .head{display:grid;grid-template-columns:96px 1fr;column-gap:16px;row-gap:0;padding:22px 20px}
  .photo{grid-row:1/span 3;width:96px;height:120px;border-radius:14px}
  .who{display:contents}
  .who h1{grid-column:2;align-self:end;font-size:28px}
  .who h1.long{font-size:22px}
  .spec{grid-column:2;font-size:16px;margin-top:6px}
  .office{grid-column:2;align-self:start;font-size:14.5px}
  .badges{grid-column:1/-1;margin-top:16px}
  .facts{grid-column:1/-1;flex-direction:row;width:100%;margin-top:14px}
  .fact{flex:1;min-width:0;padding:9px 13px}
  .fact b{font-size:20px}
  .cols{display:flex;flex-direction:column;padding:0 20px 6px}
  .col{display:contents}
  .blk,.blk+.blk{order:9;margin:0;padding:20px 0;border-top:1px solid var(--line)}
  .cols .b-best{order:1;border-top:0}.cols .b-work{order:2}.cols .b-fees{order:3}.cols .b-glance{order:4}.cols .b-ask{order:5}.cols .b-photos{order:6}.cols .b-reach{order:7}
  .fees,.fees tbody{display:block}
  .fees tr{display:block;padding:10px 0;border-bottom:1px solid var(--line)}
  .fees tr:first-child{padding-top:0}.fees tr:last-child{border-bottom:0;padding-bottom:0}
  .fees td,.fees td:first-child{display:block;width:auto;padding:0;border:0}
  .fees td:first-child{font-size:13px}
  .reach .cta,.cta-head{display:none}
  .reach .note{text-align:left}
  .bar{display:block;position:sticky;bottom:0;padding:12px 20px calc(12px + env(safe-area-inset-bottom));background:rgba(245,247,252,.94);backdrop-filter:blur(8px);border-top:1px solid var(--line)}
  .bar .cta{margin:0}
}
"""


def resize(src, dst, max_w):
    if Image is None:
        shutil.copy(src, dst)
        return
    im = Image.open(src).convert('RGB')
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(dst, quality=84, optimize=True, progressive=True)


def page(p, assets):
    logo_url = assets + '/vilaow-logo.png'
    first = p.get('first') or p['name'].split()[0]
    title = p.get('title', '')
    office = p.get('office', '')
    parts = []

    body = (f"Hello Vilaow,\n\nI'd like to be introduced to {p['name']} ({title.lower()}).\n\n"
            "My name:\nPhone or WhatsApp:\nWhat I need help with:\n")
    mail = 'mailto:hello@vilaow.com?subject=' + quote('Introduction to ' + p['name']) + '&body=' + quote(body)
    cta = f'<a class="cta" href="{E(mail)}">Get introduced to {E(first)}</a>'

    # header
    facts = []
    if p.get('years'):
        facts.append(f'<div class="fact"><b>{E(str(p["years"]))} years</b><span>experience</span></div>')
    langs = p.get('languages') or []
    if langs:
        n = len(langs)
        facts.append(f'<div class="fact"><b>{n} language{"s" if n > 1 else ""}</b><span>{E(", ".join(langs))}</span></div>')
    badges = ''
    if p.get('verified'):
        badges += '<span class="pill ok">Verified by Vilaow</span>'
    badges += ''.join(f'<span class="pill">{E(b)}</span>' for b in p.get('badges') or [])
    office_line = f'<b>{E(title)}</b>' + (f' · Office in {E(office)}' if office else '')
    photo = f'<div class="photo"><img src="{E(p["photo"])}" alt="{E(p["name"])}"></div>' if p.get('photo') else ''
    head = f"""<div class="head">{photo}
  <div class="who"><h1{' class="long"' if len(p['name']) > 24 else ''}>{E(p['name'])}</h1>
    {f'<div class="spec">{E(p["specialty"])}</div>' if p.get('specialty') else ''}
    <div class="office">{office_line}</div>
    {f'<div class="badges">{badges}</div>' if badges else ''}
  </div>
  <div class="facts">{"".join(facts)}{cta.replace('class="cta"', 'class="cta cta-head"')}</div>
</div>"""

    # left column
    left = []
    glance = [(a, b) for a, b in p.get('glance') or [] if b]
    if glance:
        left.append('<div class="blk b-glance"><h2>At a glance</h2><dl>' + ''.join(f'<dt>{E(a)}</dt><dd>{E(b)}</dd>' for a, b in glance) + '</dl></div>')
    if p.get('best_for') or p.get('client_types'):
        chips = ''.join(f'<span class="chip">{E(c)}</span>' for c in p.get('client_types') or [])
        left.append('<div class="blk b-best"><h2>Who I’m best for</h2>'
                    + (f'<p class="lead">{E(p["best_for"])}</p>' if p.get('best_for') else '')
                    + (f'<div class="chips">{chips}</div>' if chips else '') + '</div>')
    if p.get('first_call'):
        left.append('<div class="blk b-ask"><h2>What I’ll ask on our first call</h2><ol>'
                    + ''.join(f'<li>{E(q)}</li>' for q in p['first_call']) + '</ol></div>')
    if p.get('photos'):
        tiles = ''.join(f'<a href="{E(ph["file"])}" target="_blank" rel="noopener"><img src="{E(ph["file"])}" alt="" loading="lazy"></a>' for ph in p['photos'])
        left.append(f'<div class="blk b-photos"><h2>{E(p.get("photos_title") or "Photos of my work")}</h2><div class="photos n{len(p['photos'])}">{tiles}</div></div>')

    # right column
    right = []
    if p.get('cases'):
        cases = ''
        for c in p['cases']:
            ks = ''.join(f'<span>{E(k)}</span>' for k in c.get('chips') or [])
            cases += (f'<div class="case"><b>{E(c["title"])}</b>' + (f'<p>{E(c["text"])}</p>' if c.get('text') else '')
                      + (f'<div class="k">{ks}</div>' if ks else '') + '</div>')
        refs = f'<div class="refs">{E(p["references"])}</div>' if p.get('references') else ''
        right.append(f'<div class="blk b-work"><h2>{E(p.get("work_title") or "Recent work")}</h2>{cases}{refs}</div>')
    fees = '<tr><td>Introduction via Vilaow</td><td class="free">Free, no obligation</td></tr>'
    fees += ''.join(f'<tr><td>{E(f["label"])}</td><td>{E(f["value"])}</td></tr>' for f in p.get('fees') or [])
    right.append(f'<div class="blk b-fees"><h2>What it costs, up front</h2><table class="fees">{fees}</table></div>')
    note = f'<div class="note">{E(first)} replies within {E(p["replies_within"])}</div>' if p.get('replies_within') else ''
    contact = '<span>·</span>'.join(E(c) for c in p.get('contact') or [])
    right.append('<div class="blk b-reach reach"><h2>How to reach me</h2>'
                 + (f'<div class="channels">{contact}</div>' if contact else '') + cta + note + '</div>')

    desc = f"{p['name']}, {title.lower()}{' in ' + office if office else ''}. {p.get('specialty', '')}. Vetted by Vilaow."
    ribbon = ('<div class="ribbon">Example profile</div>' if p.get('example')
              else '<div class="ribbon">Draft for review · not published</div>' if p.get('draft') else '')
    ld = {'@context': 'https://schema.org', '@type': 'Person', 'name': p['name'], 'jobTitle': title,
          'description': p.get('specialty', ''), 'knowsLanguage': langs}
    if office:
        ld['workLocation'] = {'@type': 'Place', 'name': office}
    if p.get('photo'):
        ld['image'] = p['photo']
    ld = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    robots = '<meta name="robots" content="noindex">' if p.get('example') or p.get('draft') else ''
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(p['name'])} – {E(title)}{' in ' + E(office) if office else ''} | Vilaow</title>
<meta name="description" content="{E(desc)}">{robots}
<meta property="og:title" content="{E(p['name'])} – {E(title)} | Vilaow"><meta property="og:description" content="{E(desc)}">
{f'<meta property="og:image" content="{E(p["photo"])}">' if p.get('photo') else ''}
<link rel="preload" href="{E(assets)}/fonts/space-grotesk-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="{E(assets)}/favicon.png">
<script type="application/ld+json">{ld}</script>
<style>{FONTS.replace('ASSETS', assets)}{CSS}</style></head><body>
<div class="wrap">
<header class="top"><a href="{SITE}/"><img src="{E(logo_url)}" alt="Vilaow"></a></header>
<main class="card">{ribbon}
{head}
<div class="cols"><div class="col">{''.join(left)}</div><div class="col">{''.join(right)}</div></div>
</main>
<footer><span>© Vilaow</span><span>Questions? <a href="mailto:hello@vilaow.com">hello@vilaow.com</a></span></footer>
</div>
<div class="bar">{cta}</div>
<dialog class="lb" id="lb"><button type="button" aria-label="Close">×</button><img alt=""></dialog>
<script>{{const d=document.getElementById('lb'),im=d.querySelector('img');
document.querySelectorAll('.photos a').forEach(a=>a.addEventListener('click',e=>{{if(!d.showModal)return;e.preventDefault();im.src=a.href;d.showModal();}}));
d.addEventListener('click',()=>d.close());}}</script>
</body></html>"""


def build(path, out, assets):
    p = json.loads(Path(path).read_text())
    d = Path(out) / p['slug']
    d.mkdir(parents=True, exist_ok=True)
    # photos are either web addresses (used as they are) or local files copied next to the page
    if p.get('photo_src') and not str(p.get('photo', '')).startswith('http'):
        resize(p['photo_src'], d / p['photo'], 480)
    for ph in p.get('photos') or []:
        if ph.get('src') and not str(ph.get('file', '')).startswith('http'):
            resize(ph['src'], d / ph['file'], 1200)
    (d / 'index.html').write_text(page(p, assets))
    return d


if __name__ == '__main__':
    args = sys.argv[1:]
    out = args[args.index('--out') + 1] if '--out' in args else 'out'
    assets = args[args.index('--assets') + 1] if '--assets' in args else '/p/assets'
    files = [a for a in args if a.endswith('.json')]
    for f in files:
        print('built', build(f, out, assets))
