import json, re, math, copy, random
import xml.etree.ElementTree as ET
R = json.load(open(''+__import__('os').path.dirname(__file__)+'/bake.json'))
NS = '{http://www.w3.org/2000/svg}'

def fmt(x):
    s = ('%.2f' % x).rstrip('0').rstrip('.')
    return s if s != '-0' else '0'

def smooth(a, b, x):
    x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)

def pct(u): return fmt(u * 100) + '%'

def build(name):
    """returns (g element (no namespace), css string)"""
    d = R[name]
    root = ET.fromstring(d['svg'])
    for e in root.iter():
        e.tag = e.tag.replace(NS, '')
    byid = {}
    parent = {}
    for p in root.iter():
        for c in p:
            parent[c] = p
        if 'data-bk' in p.attrib:
            byid[int(p.attrib['data-bk'])] = p
    css = [d['css']]
    skip_cls = {'ant': ['bk-prop'], 'cricket': ['bk-arcs', 'bk-osc'], 'plateau': []}[name]
    def skipped(e):
        x = e
        while x is not None:
            c = x.attrib.get('class', '')
            if any(k in c.split() for k in skip_cls): return True
            x = parent.get(x)
        return False
    kn = 0
    textjobs = {}
    for ch in d['channels']:
        us = ch['us']; dur = ch['dur']
        kt = ';'.join(fmt(u) if u in (0, 1) else ('%.4f' % u).rstrip('0') for u in us)
        for a in ch['anims']:
            e = byid[a['el']]; attr = a['attr']; vals = a['values']
            if skipped(e): continue
            if name == 'ant' and attr == 'stroke-dashoffset': continue
            if attr in ('#text', 'class') and e.tag == 'text':
                textjobs.setdefault(a['el'], {'us': us, 'dur': dur})[attr] = vals
                continue
            if attr in ('class', 'style'): continue
            if attr == 'transform':
                kn += 1
                kname = '%s-k%d' % (name, kn)
                steps = []
                last = None
                for i, (u, v) in enumerate(zip(us, vals)):
                    # drop repeated middle frames
                    if 0 < i < len(vals) - 1 and v == vals[i - 1] and v == vals[i + 1]: continue
                    steps.append('%s{transform:%s}' % (pct(u), v))
                css.append('@keyframes %s{%s}' % (kname, ''.join(steps)))
                st = e.attrib.get('style', '')
                e.set('style', (st + ';' if st else '') + 'animation:%s %ss linear infinite' % (kname, fmt(dur)))
                continue
            dflt = '1' if attr == 'opacity' else '0'
            vv = []
            for v in vals:
                vv.append(dflt if v is None else str(v))
            # compress runs
            ks, vs = [], []
            for i, (u, v) in enumerate(zip(us, vv)):
                if 0 < i < len(vv) - 1 and v == vv[i - 1] and v == vv[i + 1]: continue
                ks.append(('%.4f' % u).rstrip('0').rstrip('.') if u not in (0, 1) else str(int(u))); vs.append(v)
            an = ET.SubElement(e, 'animate', {'attributeName': attr, 'dur': fmt(dur) + 's', 'repeatCount': 'indefinite',
                                              'keyTimes': ';'.join(ks), 'values': ';'.join(vs)})
    # text variants
    for el, job in textjobs.items():
        e = byid[el]; us = job['us']; n = len(us)
        texts = job.get('#text', [e.text] * n); classes = job.get('class', [e.attrib.get('class')] * n)
        combos = list(zip(texts, classes))
        uniq = []
        for c in combos:
            if c not in uniq: uniq.append(c)
        p = parent[e]; idx = list(p).index(e)
        p.remove(e)
        for j, c in enumerate(uniq):
            ne = copy.deepcopy(e); ne.text = c[0]
            for sub in list(ne): ne.remove(sub)
            if c[1]: ne.set('class', c[1])
            elif 'class' in ne.attrib: del ne.attrib['class']
            ks, vs = [], []
            for i, u in enumerate(us):
                v = '1' if combos[i] == c else '0'
                if vs and vs[-1] == v and i < n - 1: continue
                ks.append(('%.4f' % u).rstrip('0').rstrip('.') if u not in (0, 1) else str(int(u))); vs.append(v)
            ne.set('opacity', vs[0])
            ET.SubElement(ne, 'animate', {'attributeName': 'opacity', 'dur': fmt(job['dur']) + 's', 'repeatCount': 'indefinite',
                                          'calcMode': 'discrete', 'keyTimes': ';'.join(ks), 'values': ';'.join(vs)})
            p.insert(idx + j, ne)
    def find_cls(c):
        return [e for e in root.iter() if c in e.attrib.get('class', '').split()]
    rnd = random.Random(7)

    if name == 'ant':
        gait = 0.9; stride = 58
        T = 440 / stride * gait
        css.append('@keyframes ant-prop{0%{transform:translate(400px,186px);opacity:0}9.5%{opacity:0}12.7%{opacity:1}87.3%{opacity:1}90.5%{opacity:0}100%{transform:translate(-40px,186px);opacity:0}}')
        for e in find_cls('bk-prop'):
            m = re.match(r'translate\(([-\d.]+)', e.attrib['transform'])
            # original x at phase 0 is its home position; find from list by order
        homes = [30, 118, 176, 262, 330, 395]
        for e, x in zip(find_cls('bk-prop'), homes):
            frac = (400 - x) / 440
            e.set('style', 'animation:ant-prop %ss linear %ss infinite' % (fmt(T), fmt(-frac * T)))
            e.attrib.pop('opacity', None)
        css.append('@keyframes ant-ground{to{stroke-dashoffset:40}}')
        for e in root.iter('path'):
            if e.attrib.get('stroke-dasharray') == '16 9 3 12':
                e.set('style', 'animation:ant-ground %ss linear infinite' % fmt(40 / stride * gait))
        css.append('@keyframes ant-mix{0%,22%{fill:var(--teal)}42%,72%{fill:var(--flip)}92%,100%{fill:var(--teal)}}')
        css.append('.ant-svg .ant-mix{fill:var(--teal);animation:ant-mix 10s ease-in-out infinite}')
        css.append('@keyframes ant-link{to{stroke-dashoffset:-5}}')
    if name == 'cricket':
        ex = d['extra']; CY = ex['CYCLE']
        (acx, acy), R0, R1, V, A0, A1 = ex['ARC']
        g = find_cls('bk-arcs')[0]
        for c in list(g): g.remove(c)
        life = (R1 - R0) / V; K = life / CY * 100
        css.append('.cr-arc{fill:none;stroke:var(--flip);stroke-linecap:round;vector-effect:non-scaling-stroke;opacity:0;animation:cr-arc %ss linear infinite}' % fmt(CY))
        css.append('@keyframes cr-arc{0%%{transform:translate(%spx,%spx) scale(%s);opacity:0}%s%%{opacity:var(--a)}%s%%{opacity:calc(var(--a)*.55)}%s%%{transform:translate(%spx,%spx) scale(%s);opacity:0}100%%{transform:translate(%spx,%spx) scale(%s);opacity:0}}'
                   % (acx, acy, R0, fmt(K * 0.07), fmt(K * 0.55), fmt(K), acx, acy, R1, acx, acy, R1))
        dpath = 'M%s %sA1 1 0 0 1 %s %s' % (fmt3(math.cos(A0)), fmt3(math.sin(A0)), fmt3(math.cos(A1)), fmt3(math.sin(A1)))
        for p in ex['PULSES']:
            ET.SubElement(g, 'path', {'class': 'cr-arc', 'd': dpath, 'stroke-width': '1.7' if p['long'] else '1.2',
                                      'style': '--a:%s;animation-delay:%ss' % (fmt(p['a']), fmt(p['t'] - CY))})
        css.append('@keyframes cr-loud{0%,28%{opacity:1}50%,80%{opacity:0}97%,100%{opacity:1}}')
        css.append('@keyframes cr-loudy{0%,28%{transform:scaleY(1)}50%,80%{transform:scaleY(0)}97%,100%{transform:scaleY(1)}}')
        g.set('style', 'animation:cr-loud 14s ease-in-out infinite')
        # oscillogram
        O = ex['OSC']; osc = find_cls('bk-osc')[0]; p = parent[osc]; idx = list(p).index(osc); p.remove(osc)
        dx = (O['x1'] - O['x0']) / (O['n'] - 1); per = int(round(CY / O['dt'])); env = ex['env']; edt = ex['envDt']
        def envat(t):
            return env[int((t % CY) / edt) % len(env)]
        bars = ''; base = ''
        for i in range(O['n'] + per + 1):
            a = envat((i - (O['n'] - 1)) * O['dt'] + O['dt'] * 0.5) * O['h'] * (0.82 + 0.18 * math.sin(i * 12.9898))
            x = O['x0'] + i * dx
            if a >= 0.5: bars += 'M%s %sV%s' % (fmt(x), fmt(O['y'] - a), fmt(O['y'] + a))
            if i < O['n']: base += 'M%s %sV%s' % (fmt(x), fmt(O['y'] - 0.5), fmt(O['y'] + 0.5))
        clip = ET.SubElement(root.find('defs'), 'clipPath', {'id': 'cr-osc-clip'})
        ET.SubElement(clip, 'rect', {'x': fmt(O['x0'] - 1), 'y': fmt(O['y'] - 16), 'width': fmt(O['x1'] - O['x0'] + 2), 'height': '32'})
        og = ET.Element('g', {'clip-path': 'url(#cr-osc-clip)'})
        ET.SubElement(og, 'path', {'class': 'cricket-ln cricket-sf', 'stroke-width': '1.25', 'stroke-linecap': 'butt', 'd': base})
        og2 = ET.SubElement(og, 'g', {'style': 'transform-origin:0 %spx;animation:cr-loudy 14s ease-in-out infinite' % O['y']})
        ET.SubElement(og2, 'path', {'class': 'cricket-ln cricket-sf', 'stroke-width': '1.25', 'stroke-linecap': 'butt', 'd': bars,
                                    'style': 'animation:cr-osc %ss linear infinite' % fmt(CY)})
        css.append('@keyframes cr-osc{to{transform:translateX(%spx)}}' % fmt(-per * dx))
        p.insert(idx, og)
        # fly hover
        fly = find_cls('bk-fly')[0]; p = parent[fly]; idx = list(p).index(fly); p.remove(fly)
        w = ET.Element('g', {'style': 'animation:cr-hover 1.9s ease-in-out infinite'}); w.append(fly); p.insert(idx, w)
        css.append('@keyframes cr-hover{0%,100%{transform:translate(-3px,1px)}30%{transform:translate(2px,-2.4px)}55%{transform:translate(3.4px,1.6px)}80%{transform:translate(-1px,2.2px)}}')
    if name == 'plateau':
        sn = find_cls('bk-snow')[0]
        css.append('@keyframes pl-snow{0%{transform:translate(0,0);opacity:0}6%{opacity:1}92%{opacity:1}100%{transform:translate(-34px,129px);opacity:0}}')
        for c in list(sn):
            v = 9 + rnd.random() * 10; T = 129 / v
            c.set('cy', '-3'); c.set('cx', fmt(rnd.random() * 400))
            c.set('style', 'animation:pl-snow %ss linear %ss infinite' % (fmt(T), fmt(-rnd.random() * T)))
        css.append('@keyframes pl-fade{0%{opacity:0}2.5%{opacity:1}96%{opacity:1}100%{opacity:0}}')
        w = ET.Element('g', {'style': 'animation:pl-fade 12.8s linear infinite'})
        for c in list(root):
            if c.tag != 'defs':
                root.remove(c); w.append(c)
        root.append(w)
    vb = root.attrib['viewBox'].split()
    g = ET.Element('g', {'class': root.attrib.get('class', '')})
    for c in list(root): g.append(c)
    for e in g.iter():
        for k in ('data-bk', 'data-k', 'role', 'aria-label'):
            e.attrib.pop(k, None)
        c = e.attrib.get('class')
        if c is not None:
            c = ' '.join(dict.fromkeys(x for x in c.split() if not x.startswith('bk-')))
            if c: e.set('class', c)
            else: del e.attrib['class']
    return g, '\n'.join(css), (float(vb[2]), float(vb[3]))

def fmt3(x): return ('%.4f' % x).rstrip('0').rstrip('.')

if __name__ == '__main__':
    import sys
    VARS = ':root,svg{--paper:#f4f1e8;--surface:#fbf9f3;--ink:#13211d;--muted:#55635d;--rule:#d6d3c4;--teal:#0b6f60;--flip:#bf3259;--flip-soft:#f5e6ea;--ochre:#9a6410;--mono:ui-monospace,Menlo,Consolas,monospace}'
    for n in ['ant', 'cricket', 'plateau']:
        g, css, (w, h) = build(n)
        s = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %g %g" width="%d" height="%d"><style>%s\n%s</style><rect width="100%%" height="100%%" fill="#f4f1e8"/>%s</svg>' % (w, h, w * 2, h * 2, VARS, css, ET.tostring(g, encoding='unicode'))
        open('test-%s.svg' % n, 'w').write(s)
        print(n, len(s), w, h)
