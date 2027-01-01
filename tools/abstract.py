import math, sys, os
import xml.etree.ElementTree as ET
import figs
from figs import fmt, smooth

LIGHT = dict(paper='#f4f1e8', surface='#fbf9f3', ink='#13211d', muted='#55635d', rule='#d6d3c4', teal='#0b6f60', flip='#bf3259',
             **{'flip-soft': '#f5e6ea', 'ochre': '#9a6410', 'band-ant': '#e7eedf', 'band-cen': '#f5e6ea', 'band-plateau': '#e2ebef', 'band-night': '#0f1b18'})
DARK = dict(paper='#0f1b18', surface='#16241f', ink='#e8ede6', muted='#9aaaa2', rule='#263732', teal='#5fd0bb', flip='#f58aa6',
            **{'flip-soft': '#3a1f29', 'ochre': '#e9b45c', 'band-ant': '#14231d', 'band-cen': '#231a20', 'band-plateau': '#13212a', 'band-night': '#0a1210'})
def vars_css(d): return ';'.join('--%s:%s' % kv for kv in d.items())
NIGHT = {k: v for k, v in DARK.items() if not k.startswith('band')}

W, H = 1200, 1170
PX, PW, PH = 56, 524, 350
ROW1, ROW2 = 160, 670
COL2 = 620
TOPY, BOTY, BARH = 558, 608, 14
N, PITCH, X0 = 16, 68, 56
INV = (1, 4); CX = X0 + PITCH * 3
FLIP_US = figs.R['ant']['channels'][0]['us']
def flipf(u): return smooth(.22, .42, u) - smooth(.72, .92, u)
def kt(us): return ';'.join(str(int(u)) if u in (0, 1) else ('%.4f' % u).rstrip('0') for u in us)

def spine():
    o = []; y1 = TOPY + BARH; y2 = BOTY; ym = (y1 + y2) / 2
    rib, bars, flow = [], [], []
    ninv = 0
    for i in range(N):
        a0, a1 = X0 + PITCH * i + 3, X0 + PITCH * (i + 1) - 3
        inv = INV[0] <= i <= INV[1]
        cls = 'mix' if inv else 'fteal'
        shade = (0.45 + 0.18 * ninv) if inv else 1
        def geom(f):
            k = math.cos(math.pi * f) if inv else 1
            a, z = CX + (a0 - CX) * k, CX + (a1 - CX) * k
            d = 'M%s %s C%s %s %s %s %s %s L%s %s C%s %s %s %s %s %sZ' % (a0, y1, a0, ym, fmt(a), ym, fmt(a), y2, fmt(z), y2, fmt(z), ym, a1, ym, a1, y1)
            mid = 'M%s %s C%s %s %s %s %s %s' % (fmt((a0 + a1) / 2), y1, fmt((a0 + a1) / 2), ym, fmt((a + z) / 2), ym, fmt((a + z) / 2), y2)
            lo, w = min(a, z), max(abs(z - a), 1.5)
            return d, mid, fmt(lo), fmt(w), fmt(min(4, w / 2))
        d, mid, lo, w, rx = geom(0)
        bars.append('<rect class="fteal" x="%s" y="%s" width="%s" height="%s" rx="4" opacity="%s"/>' % (a0, TOPY, a1 - a0, BARH, fmt(shade)))
        if inv:
            g = [geom(flipf(u)) for u in FLIP_US]
            an = lambda attr, j: '<animate attributeName="%s" dur="10s" repeatCount="indefinite" keyTimes="%s" values="%s"/>' % (attr, kt(FLIP_US), ';'.join(x[j] for x in g))
            rib.append('<path class="%s" d="%s">%s</path>' % (cls, d, an('d', 0)))
            flow.append('<path class="flow" d="%s">%s</path>' % (mid, an('d', 1)))
            bars.append('<rect class="%s" x="%s" y="%s" width="%s" height="%s" rx="%s" opacity="%s">%s%s%s</rect>' % (cls, lo, BOTY, w, BARH, rx, fmt(shade), an('x', 2), an('width', 3), an('rx', 4)))
            ninv += 1
        else:
            rib.append('<path class="%s" d="%s"/>' % (cls, d))
            flow.append('<path class="flow" d="%s"/>' % mid)
            bars.append('<rect class="%s" x="%s" y="%s" width="%s" height="%s" rx="4"/>' % (cls, a0, BOTY, a1 - a0, BARH))
    o.append('<g opacity=".2">%s</g>' % ''.join(rib))
    o.append('<g>%s</g>' % ''.join(flow))
    o.append(''.join(bars))
    # breakpoints
    for bx in (X0 + PITCH * INV[0], X0 + PITCH * (INV[1] + 1)):
        o.append('<path class="smuted" stroke-width="1.2" stroke-dasharray="2 3" d="M%s %sV%s"/>' % (bx, TOPY - 6, BOTY + BARH + 6))
    # centromere constriction between blocks 10 and 11
    cx = X0 + PITCH * 11
    for y in (TOPY, BOTY):
        o.append('<rect class="fflip cenpulse" x="%s" y="%s" width="16" height="8" rx="4"/>' % (cx - 8, y + 3))
    # locus 02: a structural variant on the lower copy
    vx = X0 + PITCH * 6.5
    o.append('<rect class="fflip" x="%s" y="%s" width="10" height="%s" rx="2"/><path class="sflip" stroke-width="1.6" d="M%s %s v-9"/><circle class="fflip svpulse" cx="%s" cy="%s" r="4"/>' % (vx - 5, BOTY, BARH, vx, BOTY, vx, BOTY - 12))
    # locus 04: a stretch compared across species
    px = X0 + PITCH * 14
    for k, dy in enumerate((0, 5, 10)):
        o.append('<path class="sochre" stroke-width="2" stroke-linecap="round" stroke-dasharray="%s" d="M%s %sH%s"/>' % (['14 5 22 5', '8 5 30 5 6 5', '20 5 10 5'][k], px + 6, TOPY - 7 - dy, px + PITCH - 6))
    o.append('<text class="mono" x="34" y="%s" text-anchor="middle">5\u2032</text><text class="mono" x="%s" y="%s" text-anchor="middle">3\u2032</text>' % (ym + 5, W - 34, ym + 5))
    o.append('<text class="mono" x="%s" y="%s">standard copy</text>' % (X0 + 3, TOPY - 9))
    o.append('<text class="mono hot" x="%s" y="%s">rearranged copy</text>' % (X0 + 3, BOTY + BARH + 18))
    # scanner
    o.append('<g class="scan"><rect class="fflip" x="-7" y="%s" width="14" height="%s" rx="7" opacity=".16"/><path class="sflip" stroke-width="2" stroke-linecap="round" d="M0 %sV%s"/></g>' % (TOPY - 12, BOTY + BARH - TOPY + 24, TOPY - 10, BOTY + BARH + 10))
    return ''.join(o)

LOCI = [  # n, x on spine, up?, label, title
    ('01', CX, True), ('02', X0 + PITCH * 6.5, False), ('03', X0 + PITCH * 11, True), ('04', X0 + PITCH * 14.5, False)]

def leaders():
    o = []; css = []
    for n, x, up in LOCI:
        p = (x - X0) / (N * PITCH) * 100
        if up: ya, yb = TOPY - 2, ROW1 + PH
        else: ya, yb = BOTY + BARH + 2, ROW2
        yc = (ya + yb) / 2
        o.append('<g class="hit hit%s"><path class="lead" d="M%s %sV%s"/><circle class="node" cx="%s" cy="%s" r="13"/><text class="mono num" x="%s" y="%s" text-anchor="middle">%s</text></g>' % (n, fmt(x), ya, yb, fmt(x), yc, fmt(x), yc + 4.5, n))
        a, b, c = max(p - 1.5, 0), p + 1, min(p + 16, 100)
        css.append('@keyframes hit%s{0%%,%s%%{stroke:var(--muted);fill:var(--muted)}%s%%{stroke:var(--flip);fill:var(--flip)}%s%%{stroke:var(--flip);fill:var(--flip)}%s%%,100%%{stroke:var(--muted);fill:var(--muted)}}' % (n, fmt(a), fmt(b), fmt(p + 9), fmt(c)))
        css.append('@keyframes frame%s{0%%,%s%%{stroke:var(--rule);stroke-width:1.2}%s%%{stroke:var(--flip);stroke-width:3}%s%%{stroke:var(--flip);stroke-width:3}%s%%,100%%{stroke:var(--rule);stroke-width:1.2}}' % (n, fmt(a), fmt(b), fmt(p + 9), fmt(c)))
        css.append('.hit%s .lead,.hit%s .node,.hit%s .num{animation:hit%s 16s linear infinite}.frame%s{animation:frame%s 16s linear infinite}' % (n, n, n, n, n, n))
    return ''.join(o), '\n'.join(css)

def centromere():
    o = []; css = []
    chrp = 'M44 26 H150 C160 26 164 32 170 32 H190 C196 32 200 26 210 26 H316 A16 16 0 0 1 316 58 H210 C200 58 196 52 190 52 H170 C164 52 160 58 150 58 H44 A16 16 0 0 1 44 26 Z'
    o.append('<defs><path id="cen-mono" d="M0 0 h8 l5 9 l-5 9 h-8 l5 -9 z"/><clipPath id="cen-chr"><path d="%s"/></clipPath></defs>' % chrp)
    o.append('<path class="fink" d="%s"/>' % chrp)
    o.append('<g clip-path="url(#cen-chr)" class="fpaper" opacity=".28">' + ''.join('<rect x="%s" y="22" width="%s" height="40"/>' % xw for xw in [(58, 10), (82, 5), (100, 16), (132, 6), (222, 12), (246, 5), (262, 18), (296, 7)]) + '</g>')
    o.append('<rect class="fflip cenpulse" x="168" y="32" width="24" height="20" rx="6"/>')
    o.append('<path class="smuted" stroke-width="1" stroke-dasharray="3 4" d="M170 56 L40 84 M190 56 L320 84"/>')
    rows = [('species A', 106, 7, 20), ('species B', 152, 4, 13)]
    for ri, (lab, y, base, total) in enumerate(rows):
        o.append('<text x="40" y="%s">%s</text>' % (y - 5, lab))
        for i in range(total):
            x = 40 + 14 * i
            if i < base:
                o.append('<use href="#cen-mono" class="fteal" x="%s" y="%s"/>' % (x, y))
            else:
                k = i - base; n = total - base
                p0 = 6 + (k / n) * 62 + ri * 2
                nm = 'cen%d_%d' % (ri, k)
                css.append('@keyframes %s{0%%,%s%%{opacity:0;transform:translate(-14px,0)}%s%%{opacity:1;transform:translate(0,0);fill:var(--flip)}%s%%{fill:var(--flip)}86%%{opacity:1;transform:translate(0,0)}94%%,100%%{opacity:0;transform:translate(0,0)}}' % (nm, fmt(p0), fmt(p0 + 3), fmt(p0 + 12)))
                o.append('<use href="#cen-mono" class="fteal" x="%s" y="%s" style="animation:%s 10s linear infinite"/>' % (x, y, nm))
        x1 = 40 + 14 * total - 1; r0 = (14 * base) / (14 * total)
        nm = 'cenr%d' % ri
        css.append('@keyframes %s{0%%,6%%{transform:scaleX(%s)}71%%,86%%{transform:scaleX(1)}94%%,100%%{transform:scaleX(%s)}}' % (nm, fmt(r0), fmt(r0)))
        o.append('<g style="transform-origin:40px 0;animation:%s 10s linear infinite"><path class="smuted" stroke-width="1" vector-effect="non-scaling-stroke" d="M40 %sH%s"/></g>' % (nm, y + 24, x1))
    o.append('<text x="40" y="194">satellite arrays expand and turn over between species</text>')
    return '<g class="cen-svg">%s</g>' % ''.join(o), '\n'.join(css)

# The numbers live in ../stats.json (see AGENTS.md). Nothing else needs editing to refresh them.
import json as _json
_S = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stats.json')))
STATS = [(str(_S['pull_requests']), 'PULL REQUESTS', '%s merged' % _S['pull_requests_merged']), (str(_S['commits']), 'COMMITS', 'public repos'),
         (str(_S['stars']), 'STARS', 'on own public repos'), (str(_S['issues']), 'ISSUES', 'opened')]
STATS_DATE = _S['as_of']
def stats(y):
    o = []; css = []; LH = 40; DW = 23
    o.append('<path class="tick" d="M56 %sH1144"/>' % (y - 4))
    o.append('<text class="mono locus" x="56" y="%s">SUPPLEMENTARY \u00b7 GITHUB ACTIVITY, PUBLIC, AS OF %s</text>' % (y + 18, STATS_DATE))
    cw = 1088 / len(STATS)
    for k, (num, lab, sub) in enumerate(STATS):
        x = 56 + k * cw; top = y + 30
        o.append('<clipPath id="od%d"><rect x="%s" y="%s" width="%s" height="%s"/></clipPath><g clip-path="url(#od%d)">' % (k, fmt(x), top, DW * len(num) + 4, LH, k))
        for j, ch in enumerate(num):
            d = int(ch); n = 10 + d; nm = 'od%d_%d' % (k, j)
            p0 = 3 + k * 5 + j * 2; p1 = p0 + 14
            css.append('@keyframes %s{0%%,%s%%{transform:translateY(%spx)}%s%%,100%%{transform:translateY(%spx)}}' % (nm, p0, -d * LH, p1, -n * LH))
            col = ''.join('<text class="odo" x="%s" y="%s">%d</text>' % (fmt(x + j * DW), top + 32 + i * LH, i % 10) for i in range(n + 1))
            o.append('<g style="animation:%s 16s cubic-bezier(.2,.7,.2,1) infinite">%s</g>' % (nm, col))
        o.append('</g>')
        tx = x + DW * len(num) + 12
        o.append('<text class="mono locus" x="%s" y="%s" style="fill:var(--ink)">%s</text><text class="mono locus" x="%s" y="%s">%s</text>' % (fmt(tx), top + 15, lab, fmt(tx), top + 33, sub))
    return ''.join(o), '\n'.join(css)

def panel(x, y, num, band, locus, title, inner, fw, fh, pvars=None, extra_cls=''):
    s = min(PW / fw, (PH - 58) / fh)
    ox = x + (PW - fw * s) / 2; oy = y + PH - fh * s
    st = '--paper:var(--%s);--surface:var(--%s)' % (band, band)
    if pvars: st = vars_css(pvars) + ';--paper:var(--%s);--surface:#16241f' % band
    return ('<g style="%s" class="%s"><clipPath id="clip%s"><rect x="%s" y="%s" width="%s" height="%s" rx="16"/></clipPath>'
            '<rect x="%s" y="%s" width="%s" height="%s" rx="16" style="fill:var(--%s)"/>'
            '<g clip-path="url(#clip%s)"><text class="bignum" x="%s" y="%s" text-anchor="end">%s</text>'
            '<g transform="translate(%s %s) scale(%s)">%s</g></g>'
            '<text class="mono locus" x="%s" y="%s">%s</text><text class="title" x="%s" y="%s">%s</text>'
            '<rect class="frame frame%s" x="%s" y="%s" width="%s" height="%s" rx="16"/></g>') % (
        st, extra_cls, num, x, y, PW, PH, x, y, PW, PH, band, num, x + PW - 14, y + 62, num,
        fmt(ox), fmt(oy), ('%.4f' % s), inner, x + 22, y + 28, locus, x + 22, y + 52, title, num, x, y, PW, PH)

def make(theme):
    ant, acss, (aw, ah) = figs.build('ant')
    cri, ccss, (cw, chh) = figs.build('cricket')
    pla, pcss, (pw, ph) = figs.build('plateau')
    cen, cencss = centromere()
    lead, leadcss = leaders()
    stat, statcss = stats(1048)
    S = lambda e: ET.tostring(e, encoding='unicode')
    if theme == 'light': root = 'svg{%s}' % vars_css(LIGHT)
    elif theme == 'dark': root = 'svg{%s}' % vars_css(DARK)
    else: root = 'svg{%s}@media (prefers-color-scheme:dark){svg{%s}}' % (vars_css(LIGHT), vars_css(DARK))
    css = root + '''
svg{--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;--serif:Georgia,"Iowan Old Style","Times New Roman",serif}
text{font-family:var(--mono);font-size:10px;fill:var(--muted)}
.mono{font-family:var(--mono);font-size:13px;fill:var(--muted);letter-spacing:.06em}
.locus{font-size:12px;letter-spacing:.1em}
.hot{fill:var(--flip)}
.title{font-family:var(--serif);font-size:21px;font-weight:600;fill:var(--ink);letter-spacing:-.01em}
.bignum{font-family:var(--serif);font-size:76px;font-weight:700;fill:none;stroke:var(--rule);stroke-width:1.4;letter-spacing:-.02em}
.stmt{font-family:var(--serif);font-size:37px;font-weight:500;fill:var(--ink);letter-spacing:0}
.fteal{fill:var(--teal)}.fflip{fill:var(--flip)}.fink{fill:var(--ink)}.fpaper{fill:var(--paper)}
.smuted{fill:none;stroke:var(--muted)}.sflip{fill:none;stroke:var(--flip)}.sochre{fill:none;stroke:var(--ochre)}
.mix{fill:var(--teal);animation:ant-mix 10s ease-in-out infinite}
.flow{fill:none;stroke:var(--ink);stroke-width:1.6;stroke-linecap:round;stroke-dasharray:1 11;opacity:.55;animation:flow 1.2s linear infinite}
@keyframes flow{to{stroke-dashoffset:-12}}
.frame{fill:none;stroke:var(--rule);stroke-width:1.2}
.lead{fill:none;stroke:var(--muted);stroke-width:1.6;stroke-dasharray:3 5;animation-name:leadflow}
.node{fill:var(--paper)!important;stroke:var(--muted);stroke-width:1.6}
.num{font-size:12px;letter-spacing:0;stroke:none!important}
.scan{animation:scan 16s linear infinite}
@keyframes scan{0%{transform:translateX(56px);opacity:0}2%{opacity:1}98%{opacity:1}100%{transform:translateX(1144px);opacity:0}}
.cenpulse{transform-box:fill-box;transform-origin:center;animation:cenpulse 2.4s ease-in-out infinite}
@keyframes cenpulse{0%,100%{transform:scale(1)}50%{transform:scale(1.18,1.3)}}
.svpulse{transform-box:fill-box;transform-origin:center;animation:svpulse 1.7s ease-out infinite}
@keyframes svpulse{0%{transform:scale(.6)}40%{transform:scale(1.25)}100%{transform:scale(.6)}}
.word{transform-box:fill-box;transform-origin:center;animation:word 10s ease-in-out infinite}
@keyframes word{0%,22%{transform:scaleX(1);fill:var(--ink)}32%{transform:scaleX(0);fill:var(--flip)}42%,72%{transform:scaleX(-1);fill:var(--flip)}82%{transform:scaleX(0);fill:var(--flip)}92%,100%{transform:scaleX(1);fill:var(--ink)}}
.hl{fill:var(--flip-soft)}
.odo{font-family:var(--mono);font-size:36px;font-weight:600;fill:var(--ink);letter-spacing:0}
.tick{fill:none;stroke:var(--rule);stroke-width:1.2}
.cen-svg text{font-size:8.5px}
''' + '\n'.join([acss, ccss, pcss, cencss, leadcss, statcss])
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-labelledby="ga-t ga-d">' % (W, H, W, H)]
    o.append('<title id="ga-t">Graphical abstract: Shangzhe Zhang studies how genomes rearrange and what that does to evolution</title>')
    o.append('<desc id="ga-d">One chromosome read from 5 prime to 3 prime carries four loci. Locus 01: an inversion supergene in Formica ants. Locus 02: structural variants and the loss of song in Hawaiian field crickets under a parasitoid fly. Locus 03: centromere satellite arrays across ant genomes. Locus 04: plateau genomes of yak and zokors.</desc>')
    o.append('<style>%s</style>' % css)
    o.append('<rect x=".6" y=".6" width="%s" height="%s" rx="22" style="fill:var(--paper);stroke:var(--rule);stroke-width:1.2"/>' % (W - 1.2, H - 1.2))
    # header
    o.append('<text class="mono" x="56" y="52">SHANGZHE ZHANG  \u00b7  GRAPHICAL ABSTRACT</text>')
    o.append('<text class="mono" x="1144" y="52" text-anchor="end">full text \u2192 shangshanzhizhe.github.io</text>')
    o.append('<rect class="hl" x="382" y="78" width="176" height="44" rx="6"/>')
    o.append('<text class="stmt" x="56" y="112" textLength="320" lengthAdjust="spacing">I study how genomes</text>')
    o.append('<text class="stmt word" x="390" y="112" textLength="160" lengthAdjust="spacing">rearrange</text>')
    o.append('<text class="stmt" x="561" y="112" textLength="560" lengthAdjust="spacing">, and what that does to evolution.</text>')
    ticks = ''.join('M%s 140v%s' % (56 + i * 17, 8 if i % 4 == 0 else 4) for i in range(65))
    o.append('<path class="tick" d="M56 140H1144 %s"/>' % ticks)
    # panels
    o.append(panel(PX, ROW1, '01', 'band-ant', 'LOCUS 01 \u00b7 FORMICA SUPERGENE', 'Supergenes and inversion haplotypes', S(ant), aw, ah))
    o.append(panel(COL2, ROW1, '03', 'band-cen', 'LOCUS 03 \u00b7 ANT CENTROMERES', 'Centromere and genome evolution', cen, 360, 200))
    o.append(panel(PX, ROW2, '02', 'band-night', 'LOCUS 02 \u00b7 TELEOGRYLLUS SONG', 'Structural variants and rapid adaptation', S(cri), cw, chh, pvars=NIGHT))
    o.append(panel(COL2, ROW2, '04', 'band-plateau', 'LOCUS 04 \u00b7 PLATEAU GENOMES', 'Speciation and domestication', S(pla), pw, ph))
    # spine
    o.append(spine()); o.append(lead)
    o.append(stat)
    # footer
    fy = 1146
    o.append('<rect class="fteal" x="56" y="%s" width="26" height="9" rx="4"/><text class="mono" x="90" y="%s">collinear</text>' % (fy - 9, fy))
    o.append('<rect class="fflip" x="196" y="%s" width="26" height="9" rx="4"/><text class="mono" x="230" y="%s">rearranged or variant</text>' % (fy - 9, fy))
    o.append('<text class="mono" x="1144" y="%s" text-anchor="end">one chromosome, four loci, read 5\u2032 \u2192 3\u2032</text>' % fy)
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'readme-art')
    os.makedirs(out, exist_ok=True)
    for theme, fn in [('light', 'graphical-abstract-light.svg'), ('dark', 'graphical-abstract-dark.svg'), ('auto', 'graphical-abstract.svg')]:
        s = make(theme)
        ET.fromstring(s)  # well-formed check
        open(os.path.join(out, fn), 'w').write(s)
        print(fn, len(s))
