#!/usr/bin/env python3
"""제출용 포트폴리오 PDF(가로, 780x540pt)를 data/*.json 과 docs/photos 로 만듭니다.

    python3 tools/make_portfolio_pdf.py <목업이미지폴더>  [출력.pdf]

- 목업 이미지(기기 화면 사진)는 기존 제출 PDF에서 꺼낸 6장(m-000.jpg ~ m-005.jpg)을 씁니다.
- HTML을 만든 뒤 headless Chromium(Playwright, node)으로 PDF로 저장합니다.
"""
import html, json, pathlib, re, subprocess, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
MOCK = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/mock')
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'submission' / 'Dabin_Jeong_Portfolio.pdf'
WORK = pathlib.Path('/tmp/pf'); WORK.mkdir(exist_ok=True)
SLUGS = ['communicate', 'attract', 'connect', 'art-music', 'hwamyeong', 'rewriting']
SITE = 'dabisdab7919.github.io/-/'
STUDENT = 'C035372  정다빈'
W, H = 1040, 720


def natural(n):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', n)]


def plain(t):
    return html.unescape(re.sub(r'<[^>]+>', ' ', t or '')).replace('\xa0', ' ').strip()


def esc(t):
    return html.escape(plain(t))


def photos(slug, key):
    d = ROOT / 'docs' / 'photos' / slug / key
    if not d.is_dir():
        return []
    return sorted((p for p in d.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')), key=lambda p: natural(p.name))


def sized(path, maxd, q=84):
    """사진을 PDF용으로 줄여 /tmp/pf 에 저장하고 file:// 주소를 돌려줌"""
    path = pathlib.Path(path)
    out = WORK / f'{abs(hash((str(path), maxd)))}.jpg'
    if not out.exists():
        im = Image.open(path).convert('RGB')
        if max(im.size) > maxd:
            r = maxd / max(im.size); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        im.save(out, quality=q, optimize=True)
    return out.as_uri()


def load(slug):
    return json.loads((ROOT / 'data' / f'{slug}.json').read_text(encoding='utf-8'))


def underline(p, kws):
    for k in list(kws):
        if k in p:
            p = p.replace(k, f'<u>{k}</u>', 1); kws.remove(k)
    return p


FONT_DIR = (ROOT / 'docs' / 'assets' / 'fonts').as_uri()
CSS = f'''
@font-face{{font-family:"Chel";font-weight:700;src:url("{FONT_DIR}/Cheltenham-Bold.woff") format("woff")}}
@font-face{{font-family:"Chel";font-weight:400;src:url("{FONT_DIR}/Cheltenham.woff") format("woff")}}
@font-face{{font-family:"Geo";font-weight:400;src:url("{FONT_DIR}/georgia.woff") format("woff")}}
@page{{size:{W}px {H}px;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#fff}}
body{{font-family:"Geo","Noto Serif KR","Noto Serif CJK KR",serif;color:#121212;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{W}px;height:{H}px;position:relative;overflow:hidden;page-break-after:always;break-after:page;background:#fff}}
.black{{background:#000;color:#fff}}
.sans{{font-family:"Helvetica Neue",Arial,"Noto Sans KR","Noto Sans CJK KR",sans-serif}}
.chel{{font-family:"Chel","Geo","Noto Serif KR",serif}}
.kick{{font:700 9.5px/1 "Helvetica Neue",Arial,"Noto Sans KR",sans-serif;letter-spacing:.14em;text-transform:uppercase}}
.pf{{position:absolute;left:48px;right:48px;bottom:20px;display:flex;justify-content:space-between;font:9px/1 "Helvetica Neue",Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#777;border-top:1px solid #cfcfcf;padding-top:8px}}
u{{text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:2.5px}}
img{{display:block}}
.cover-img{{width:100%;height:100%;object-fit:cover}}
/* cover */
.cover h1{{position:absolute;left:64px;top:70px;font:400 96px/1 "Chel",serif;letter-spacing:-.01em}}
.cover .sub{{position:absolute;left:68px;top:188px;font-size:15px;color:#bbb;letter-spacing:.02em}}
.cover .strip{{position:absolute;left:0;right:0;top:250px;width:100%;height:300px;object-fit:cover}}
.cover .name{{position:absolute;right:64px;bottom:52px;font-size:22px;letter-spacing:.04em}}
.cover .vtc{{position:absolute;left:68px;bottom:56px;font:400 15px/1 "Chel",serif;color:#bbb}}
/* contents */
.toc{{position:absolute;left:64px;top:64px;width:470px}}
.toc h2{{font:700 46px/1 "Chel",serif;margin-bottom:34px}}
.toc .row{{display:grid;grid-template-columns:44px 1fr 34px;align-items:baseline;padding:16px 0 15px;border-top:1px solid #121212}}
.toc .row:last-child{{border-bottom:1px solid #121212}}
.toc .n{{font:400 24px/1 "Chel",serif;color:#777}}
.toc .t{{font:700 23px/1.1 "Chel",serif}}
.toc .m{{display:block;margin-top:6px;font-size:12.5px;color:#666}}
.toc .m i{{color:#444}}
.toc .p{{font:400 14px/1 "Helvetica Neue",Arial,sans-serif;text-align:right;font-variant-numeric:tabular-nums}}
.toc-grid{{position:absolute;right:48px;top:64px;width:420px;display:grid;grid-template-columns:1fr 1fr;gap:10px}}
.toc-grid .c{{position:relative;height:194px;overflow:hidden;background:#eee}}
.toc-grid .c img{{width:100%;height:100%;object-fit:cover}}
.toc-grid .c span{{position:absolute;left:8px;bottom:6px;color:#fff;font:700 15px/1 "Chel",serif;text-shadow:0 0 8px rgba(0,0,0,.7)}}
/* statement */
.st h1{{position:absolute;left:64px;top:60px;font:400 58px/1 "Chel",serif}}
.st h1 small{{font-size:.7em}}
.st .quote{{position:absolute;left:64px;top:150px;width:470px;font:400 21px/1.45 "Geo",serif}}
.st .quote u{{text-underline-offset:4px}}
.st .by{{position:absolute;left:64px;top:300px;font:11px/1.4 "Helvetica Neue",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#888}}
.st .chart{{position:absolute;left:48px;right:48px;top:350px;height:316px;object-fit:contain;object-position:left top}}
.st .head{{position:absolute;right:64px;top:70px;width:300px;text-align:left}}
.st .head .kick{{margin-bottom:10px}}
.st .head h2{{font:700 30px/1.1 "Chel",serif}}
/* mockups */
.mock-full{{width:100%;height:100%;object-fit:cover}}
.mock-two{{display:grid;grid-template-columns:1fr 1fr;height:100%}}
.mock-two img{{width:100%;height:100%;object-fit:cover}}
.mock-cap{{position:absolute;left:44px;bottom:34px;font:12px/1.4 "Helvetica Neue",Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#333}}
/* project opener */
.op-l{{position:absolute;left:0;top:0;bottom:0;width:380px;padding:56px 44px 44px 52px;display:flex;flex-direction:column}}
.op-l .num{{font:400 74px/1 "Chel",serif;color:#8a8a8a}}
.op-l h2{{font:700 42px/1.04 "Chel",serif;margin:14px 0 18px;letter-spacing:-.01em}}
.op-l .deck{{font-size:14px;line-height:1.6;color:#d6d6d6;word-break:keep-all}}
.op-l .facts{{margin-top:auto;display:grid;grid-template-columns:62px 1fr;gap:7px 12px;font-size:12px;line-height:1.4;border-top:1px solid #555;padding-top:16px}}
.op-l .facts dt{{font:700 9px/1.7 "Helvetica Neue",Arial,"Noto Sans KR",sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#999}}
.op-l .facts dd{{color:#f0f0f0}}
.op-l .vid{{margin-top:14px;font:10px/1.4 "Helvetica Neue",Arial,sans-serif;color:#aaa;letter-spacing:.06em}}
.op-l .vid a{{color:#fff}}
.op-r{{position:absolute;left:380px;top:0;right:0;bottom:0}}
.op-r img{{width:100%;height:100%;object-fit:cover}}
/* concept */
.cp-text{{position:absolute;left:56px;top:70px;width:410px}}
.cp-text .kick{{margin-bottom:22px;color:#666}}
.cp-text .lab{{font:700 10px/1 "Helvetica Neue",Arial,"Noto Sans KR",sans-serif;letter-spacing:.14em;text-transform:uppercase;margin:0 0 9px}}
.cp-text .sec{{margin-bottom:24px}}
.cp-text .sec+.sec{{border-top:1px solid #d9d9d9;padding-top:18px}}
.cp-text p{{font-size:12.4px;line-height:1.78;word-break:keep-all;margin-bottom:9px;text-align:justify}}
.cp-grid{{position:absolute;left:498px;right:48px;top:48px;bottom:56px;display:grid;gap:8px}}
.cp-grid img{{width:100%;height:100%;object-fit:cover}}
.cp-grid .cell{{overflow:hidden;background:#eee;min-height:0}}
/* stories */
.sg-head{{position:absolute;left:48px;right:48px;top:36px;display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #121212;padding-bottom:10px}}
.sg-head .t{{font:700 22px/1 "Chel",serif}}
.sg-cols{{position:absolute;left:48px;right:48px;top:84px;bottom:50px;display:grid;gap:24px}}
.sg-col .kick{{color:#777;margin-bottom:8px}}
.sg-col h3{{font:700 20px/1.12 "Chel",serif;min-height:46px;margin-bottom:12px}}
.sg-col .main{{height:300px;overflow:hidden;background:#f3f3f1}}
.sg-col .main img{{width:100%;height:100%;object-fit:contain}}
.sg-col .main.cov img{{object-fit:cover}}
.sg-col .cap{{font:italic 10.5px/1.3 "Geo",serif;color:#777;margin:5px 0 7px;min-height:14px}}
.sg-col .th{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;height:90px}}
.sg-col .th div{{overflow:hidden;background:#f3f3f1}}
.sg-col .th img{{width:100%;height:100%;object-fit:cover}}
.sg-col .sum{{margin-top:12px;font-size:11.8px;line-height:1.65;word-break:keep-all;text-align:justify}}
/* notes */
.nt-l{{position:absolute;left:56px;top:70px;width:610px}}
.nt-l .kick{{color:#666;margin-bottom:14px}}
.nt-l h2{{font:700 36px/1.1 "Chel",serif;margin-bottom:26px;max-width:540px}}
.nt-cols{{column-count:2;column-gap:30px;width:610px}}
.nt-cols .lab{{font:700 9.5px/1 "Helvetica Neue",Arial,"Noto Sans KR",sans-serif;letter-spacing:.14em;text-transform:uppercase;margin:0 0 7px}}
.nt-cols .it{{break-inside:avoid;margin-bottom:16px}}
.nt-cols p{{font-size:11.6px;line-height:1.72;word-break:keep-all;text-align:justify}}
.nt-r{{position:absolute;right:0;top:0;bottom:0;width:300px}}
.nt-r img{{width:100%;height:100%;object-fit:cover}}
/* closing */
.cl h1{{position:absolute;left:64px;top:64px;font:400 84px/1 "Chel",serif}}
.cl .col{{position:absolute;top:230px;width:290px}}
.cl .col h3{{font:700 10px/1 "Helvetica Neue",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#999;margin-bottom:14px;border-top:1px solid #555;padding-top:12px}}
.cl .col p{{font-size:15px;line-height:1.75;color:#eee}}
.cl .site{{position:absolute;left:64px;bottom:56px;font:400 20px/1 "Chel",serif}}
.cl .site small{{display:block;margin-bottom:10px;font:10px/1 "Helvetica Neue",Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#999}}
.cl .std{{position:absolute;right:64px;bottom:56px;font-size:18px;letter-spacing:.04em}}
'''


class Doc:
    def __init__(self):
        self.pages = []

    def add(self, body, cls=''):
        self.pages.append(f'<section class="page {cls}">{body}</section>')


def footer(n, left='Dabin Jeong · Portfolio'):
    return f'<div class="pf"><span>{left}</span><span>{n:02d}</span></div>'


def build():
    data = {s: load(s) for s in SLUGS}
    info = json.loads((ROOT / 'data' / 'info.json').read_text(encoding='utf-8'))
    # ---------- 페이지 번호 먼저 계산 ----------
    order = ['cover', 'toc', 'statement', 'm1', 'm2', 'm3']
    start = {}
    for s in SLUGS:
        start[s] = len(order) + 1
        order += [f'{s}:a', f'{s}:b', f'{s}:c'] + ([f'{s}:d'] if data[s].get('notes') else [])
    order.append('closing')
    D = Doc()

    # ---------- 표지 ----------
    D.add(f'''<h1>Portfolio</h1><div class="sub sans">Dabin Jeong · Department of Architecture, Hongik University</div>
<img class="strip" src="{(MOCK / 'm-000.jpg').as_uri()}"><div class="vtc">Value through Connection</div><div class="name">{STUDENT}</div>''', 'black cover')

    # ---------- 목차 ----------
    rows, cells = '', ''
    TYPES = {'communicate': ('Trend', 'Residence'), 'attract': ('Attraction', 'Community Service Center'), 'connect': ('Synergy', 'Office'),
             'art-music': ('Cluster', 'Cultural Center'), 'hwamyeong': ('Commons', 'School Renovation'), 'rewriting': ('Sustainability', 'Senior-Residence')}
    for i, s in enumerate(SLUGS):
        d = data[s]; v, t = TYPES[s]
        rows += f'<div class="row"><span class="n">{i + 1:02d}</span><div><span class="t">{esc(d["title"])}</span><span class="m"><i>{v}</i> · {t}</span></div><span class="p">{start[s]:02d}</span></div>'
        lead = photos(s, 'lead')
        cells += f'<div class="c"><img src="{sized(lead[0], 700)}"><span>{i + 1:02d}</span></div>' if lead else ''
    D.add(f'<div class="toc"><div class="kick" style="margin-bottom:14px;color:#777">Index</div><h2>Contents</h2>{rows}</div><div class="toc-grid">{cells}</div>{footer(2)}')

    # ---------- 주제 + 그래프 ----------
    D.add(f'''<h1 class="chel">Value <small>through</small> Connection</h1>
<div class="quote">I design spaces that <u>connect</u> people, programs and places, and <u>create value</u> that can be felt and measured.</div>
<div class="by">By Dabin Jeong · Hongik University, Department of Architecture</div>
<div class="head"><div class="kick sans">Value Creation</div><h2>My Project Timeline</h2></div>
<img class="chart" src="{(WORK / 'chart.png').as_uri()}">{footer(3)}''', 'st')

    # ---------- 기기 목업 ----------
    D.add(f'<img class="mock-full" src="{(MOCK / "m-001.jpg").as_uri()}"><div class="mock-cap">Web archive · {SITE}</div>', 'mock')
    D.add(f'<div class="mock-two"><img src="{(MOCK / "m-002.jpg").as_uri()}"><img src="{(MOCK / "m-003.jpg").as_uri()}"></div>', 'mock')
    D.add(f'<div class="mock-two"><img src="{(MOCK / "m-004.jpg").as_uri()}"><img src="{(MOCK / "m-005.jpg").as_uri()}"></div>', 'mock')

    # ---------- 프로젝트 ----------
    for i, s in enumerate(SLUGS):
        d = data[s]; num = f'{i + 1:02d}'; title = esc(d['title'])
        pn = start[s]
        lead = photos(s, 'lead')
        deck = esc(' '.join(re.split(r'\s*\|\s*', d.get('deck', ''))))
        facts = ''.join(f'<dt>{esc(f["label"])}</dt><dd>{esc(f["value"])}</dd>' for f in d.get('facts', []) if f.get('value', '').strip())
        vid = ''
        if d.get('fig', {}).get('youtube'):
            y = d['fig']['youtube']
            vid = f'<div class="vid">▶ Video &nbsp;<a href="https://youtu.be/{y}">youtu.be/{y}</a></div>'
        # A: 오프너
        D.add(f'''<div class="op-l black"><div class="num">{num}</div><h2>{title}</h2><div class="deck">{deck}</div><dl class="facts">{facts}</dl>{vid}</div>
<div class="op-r"><img src="{sized(lead[0], 1700, 86) if lead else ''}"></div>''', 'black')
        # B: 개념 + 렌더
        kws = list(d.get('keywords', [])); secs = ''
        for sec in d['sections']:
            ps = ''.join(f'<p>{underline(p, kws)}</p>' for p in sec['paragraphs'])
            secs += f'<div class="sec"><div class="lab">{esc(sec["label"])}</div>{ps}</div>'
        imgs = lead[1:5] or lead[:4]
        cols = 2 if len(imgs) > 1 else 1; rowsn = (len(imgs) + cols - 1) // cols
        cells = ''.join(f'<div class="cell"><img src="{sized(p, 1000)}"></div>' for p in imgs)
        D.add(f'''<div class="cp-text"><div class="kick sans">{num} — {title}</div>{secs}</div>
<div class="cp-grid" style="grid-template-columns:repeat({cols},1fr);grid-template-rows:repeat({rowsn},1fr)">{cells}</div>{footer(pn + 1)}''')
        # C: 과정 · 도면 · 모형
        stories = d['stories']; k = len(stories); cols_html = ''
        for st in stories:
            key = re.sub(r'[^a-z0-9]+', '-', plain(st['kicker']).lower()).strip('-')
            ph = photos(s, key)
            main = f'<div class="main {"cov" if key == "model" else ""}"><img src="{sized(ph[0], 1100) if ph else ""}"></div>' if ph else '<div class="main"></div>'
            caps = st.get('lb_caps') or []
            cap = f'<div class="cap">{esc(caps[0])}</div>' if caps else '<div class="cap"></div>'
            th = ''.join(f'<div><img src="{sized(p, 500)}"></div>' for p in ph[1:4])
            cols_html += (f'<div class="sg-col"><div class="kick sans">{esc(st["kicker"])}</div><h3>{esc(st["title"])}</h3>{main}{cap}'
                          f'<div class="th">{th}</div><p class="sum">{esc(st.get("summary", ""))}</p></div>')
        D.add(f'<div class="sg-head"><span class="t">{title}</span><span class="kick sans" style="color:#777">{num} — Process · Drawings · Model</span></div>'
              f'<div class="sg-cols" style="grid-template-columns:repeat({k},1fr)">{cols_html}</div>{footer(pn + 2)}')
        # D: 노트
        if d.get('notes'):
            n = d['notes']
            items = ''.join(f'<div class="it">' + (f'<div class="lab">{esc(p["label"])}</div>' if p.get('label') else '') + f'<p>{html.escape(plain(p["text"]))}</p></div>' for p in n['paragraphs'])
            side = sized(lead[min(5, len(lead) - 1)], 900) if lead else ''
            D.add(f'<div class="nt-l"><div class="kick sans">{num} — {title}</div><h2>{esc(n["kicker"])}</h2><div class="nt-cols">{items}</div></div>'
                  f'<div class="nt-r"><img src="{side}"></div>{footer(pn + 3)}')

    # ---------- 마무리 ----------
    edu = ''.join(f'{esc(x)}<br>' for x in info['groups'][0]['items'])
    skl = ''.join(f'{esc(x)}<br>' for x in info['groups'][1]['items'])
    ctc = ''.join(f'{esc(c["value"])}<br>' for c in info['contact'])
    D.add(f'''<h1>Dabin Jeong</h1>
<div class="col" style="left:64px"><h3>Education</h3><p>{edu}</p></div>
<div class="col" style="left:390px"><h3>Skills</h3><p>{skl}</p></div>
<div class="col" style="left:716px"><h3>Contact</h3><p>{ctc}</p></div>
<div class="site"><small>Web archive</small>{SITE}</div><div class="std">{STUDENT}</div>''', 'black cl')
    assert len(D.pages) == len(order), (len(D.pages), len(order))
    doc = f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>Dabin Jeong — Portfolio</title><style>{CSS}</style></head><body>{"".join(D.pages)}</body></html>'
    (WORK / 'portfolio.html').write_text(doc, encoding='utf-8')
    print('pages:', len(D.pages))


if __name__ == '__main__':
    build()
