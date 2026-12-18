#!/usr/bin/env python3
"""Build Ask Yi Hexagram Icons (brush + line SVG) and the Ask Yi Brush font.

    pip install fonttools brotli skia-pathops svgpathtools shapely
    python build/build.py            # run from the repository root

Every glyph is drawn from one source: the dry-brush yang stroke used on
askyi.app (build/source/askyi-yang-stroke.svg). Lines are listed bottom-up
(line 1 first); "1" = yang (solid), "0" = yin (broken).
"""
import math, os, re, sys, json
import pathops
from svgpathtools import parse_path
from shapely.geometry import LineString

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
INK = '#271C0C'

# ------------------------------------------------------------------ data
TRIGRAMS = [  # code point, slug, bottom-up lines
    (0x2630, 'heaven', '111'), (0x2631, 'lake', '110'), (0x2632, 'fire', '101'),
    (0x2633, 'thunder', '100'), (0x2634, 'wind', '011'), (0x2635, 'water', '010'),
    (0x2636, 'mountain', '001'), (0x2637, 'earth', '000')]
TRI_BITS = {slug: bits for _, slug, bits in TRIGRAMS}
# King Wen order, (lower, upper)
KING_WEN = ("heaven heaven|earth earth|thunder water|water mountain|heaven water|water heaven|"
    "water earth|earth water|heaven wind|lake heaven|heaven earth|earth heaven|fire heaven|"
    "heaven fire|mountain earth|earth thunder|thunder lake|wind mountain|lake earth|earth wind|"
    "thunder fire|fire mountain|earth mountain|thunder earth|thunder heaven|heaven mountain|"
    "thunder mountain|wind lake|water water|fire fire|mountain lake|wind thunder|mountain heaven|"
    "heaven thunder|earth fire|fire earth|fire wind|lake fire|mountain water|water thunder|"
    "lake mountain|thunder wind|heaven lake|wind heaven|earth lake|wind earth|water lake|"
    "wind water|fire lake|wind fire|thunder thunder|mountain mountain|mountain wind|lake thunder|"
    "fire thunder|mountain fire|wind wind|lake lake|water wind|lake water|lake wind|"
    "mountain thunder|fire water|water fire").split('|')
MONO_DIGRAMS = [
    (0x268A, 'monogram-yang', '1'), (0x268B, 'monogram-yin', '0'),
    (0x268C, 'digram-greater-yang', '11'), (0x268D, 'digram-lesser-yin', '10'),
    (0x268E, 'digram-lesser-yang', '01'), (0x268F, 'digram-greater-yin', '00')]

GLYPHS = []  # (cp, file slug, bits)
for cp, slug, bits in TRIGRAMS:
    GLYPHS.append((cp, f'trigram-{slug}', bits))
for i, pair in enumerate(KING_WEN):
    lo, up = pair.split()
    GLYPHS.append((0x4DC0 + i, f'hexagram-{i + 1:02d}', TRI_BITS[lo] + TRI_BITS[up]))
GLYPHS += MONO_DIGRAMS
assert len(GLYPHS) == 78

# ------------------------------------------------------------------ source stroke
def _load_stroke():
    s = open(os.path.join(ROOT, 'build/source/askyi-yang-stroke.svg')).read()
    d = re.search(r' d="([^"]*)"', s).group(1)
    p = pathops.Path(); pen = p.getPen()
    for sub in parse_path(d).continuous_subpaths():
        pen.moveTo((sub[0].start.real, sub[0].start.imag))
        for seg in sub:
            if type(seg).__name__ == 'CubicBezier':
                pen.curveTo((seg.control1.real, seg.control1.imag),
                            (seg.control2.real, seg.control2.imag), (seg.end.real, seg.end.imag))
            else:
                pen.lineTo((seg.end.real, seg.end.imag))
        pen.closePath()
    p.fillType = pathops.FillType.WINDING
    p.simplify()                       # merge overlaps, keep the white dry-brush streaks as holes
    return [r for r in path_rings(p) if abs(area(r)) > 0.012]

def path_rings(p, n=8):
    rings = []
    for c in p.contours:
        pts = []; cur = None
        for verb, args in c.segments:
            if verb == 'moveTo':
                cur = args[0]; pts.append(cur)
            elif verb == 'lineTo':
                cur = args[0]; pts.append(cur)
            elif verb == 'curveTo':
                (c1, c2, p3), p0 = args, cur
                for i in range(1, n + 1):
                    t = i / n; m = 1 - t
                    pts.append((m**3*p0[0] + 3*m*m*t*c1[0] + 3*m*t*t*c2[0] + t**3*p3[0],
                                m**3*p0[1] + 3*m*m*t*c1[1] + 3*m*t*t*c2[1] + t**3*p3[1]))
                cur = p3
            elif verb == 'qCurveTo':
                c1, p2 = args[-2], args[-1]; p0 = cur
                for i in range(1, n + 1):
                    t = i / n; m = 1 - t
                    pts.append((m*m*p0[0] + 2*m*t*c1[0] + t*t*p2[0], m*m*p0[1] + 2*m*t*c1[1] + t*t*p2[1]))
                cur = p2
        if len(pts) >= 3:
            rings.append(pts)
    return rings

def area(r):
    return sum(r[i][0]*r[(i+1) % len(r)][1] - r[(i+1) % len(r)][0]*r[i][1] for i in range(len(r))) / 2

BASE = _load_stroke()
SX0, SX1, SY0, SY1 = 0.0, 96.0, 4.0, 13.24      # ink box of the source stroke
SYC = (SY0 + SY1) / 2

# four variants of one stroke: flip, gentle bend, tilt, different dry-brush flecks
VARIANTS = [
    dict(flip=False, bend=0.00, tilt=0.000, drop=set()),
    dict(flip=True, bend=0.06, tilt=-0.010, drop=set()),
    dict(flip=False, bend=-0.07, tilt=0.012, drop={3, 5, 8}),
    dict(flip=True, bend=-0.04, tilt=0.008, drop={2, 4, 7, 9}),
]
def _unit(var):
    out = []
    for i, r in enumerate(BASE):
        if i in var['drop']:
            continue
        pts = []
        for x, y in r:
            u = (x - SX0) / (SX1 - SX0); v = (y - SYC) / (SY1 - SY0)
            if var['flip']:
                v = -v
            pts.append((u, v - var['bend']*math.sin(math.pi*u) + var['tilt']*(u - 0.5)*10))
        out.append(pts)
    return out
UNIT = [_unit(v) for v in VARIANTS]

def jit(seed, k):
    x = math.sin(seed*12.9898 + k*78.233)*43758.5453
    return x - math.floor(x) - 0.5

def stroke(var, x0, x1, yc, h):
    """one full stroke from x0 to x1 (y-down space)"""
    w = x1 - x0
    return [[(x0 + u*w, yc + v*h) for u, v in r] for r in UNIT[var]]

def to_path(rings):
    p = pathops.Path(); pen = p.getPen()
    for r in rings:
        pen.moveTo(r[0])
        for q in r[1:]:
            pen.lineTo(q)
        pen.closePath()
    p.fillType = pathops.FillType.WINDING
    return p

def clip(rings, poly):
    # the stroke rings never overlap (they come out of a winding simplify), so even-odd == nonzero
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    geom = None
    for r in rings:
        g = Polygon(r).buffer(0)
        geom = g if geom is None else geom.symmetric_difference(g)
    res = geom.intersection(Polygon(poly).buffer(0))
    out = []
    for pg in getattr(res, 'geoms', [res]):
        if pg.geom_type != 'Polygon' or pg.is_empty:
            continue
        ext = list(pg.exterior.coords)[:-1]
        if area(ext) < 0: ext = ext[::-1]            # outer: positive (y-down), holes: negative
        out.append(ext)
        for hole in pg.interiors:
            h = list(hole.coords)[:-1]
            if area(h) > 0: h = h[::-1]
            out.append(h)
    return out

def cut_edge(xc, yc, h, side, seed, slant):
    """rounded, slightly slanted end where the brush lifts (side=-1 keeps the left part)."""
    r = h*0.5; pts = []; n = 24
    for k in range(n + 1):
        t = -1.7 + k*(3.4/n)
        a = min(1.0, abs(t))
        bulge = r*(1 - math.sqrt(max(0.0, 1 - a*a)))
        wob = 0.05*h*math.sin(t*5.3 + seed) + 0.03*h*math.sin(t*11.7 + seed*1.7)
        pts.append((xc + slant*t*h*0.62 + side*bulge + wob, yc + t*h*0.62))
    return pts

def broken_stroke(var_l, var_r, x0, x1, yc, h, gap, seed):
    """a yin line: one whole stroke broken in the middle. The left half keeps the
    entry of stroke A, the right half keeps the dry tail of stroke B."""
    mid = (x0 + x1)/2 + jit(seed, 11)*gap*0.25
    cl, cr = mid - gap/2, mid + gap/2
    top, bot = yc - 3*h, yc + 3*h
    slant = 0.30 + jit(seed, 12)*0.16
    left_edge = cut_edge(cl, yc, h, -1, seed, slant)
    right_edge = cut_edge(cr, yc, h, +1, seed + 1, slant)
    left_poly = [(x0 - 10, top)] + [(left_edge[0][0], top)] + left_edge + [(left_edge[-1][0], bot), (x0 - 10, bot)]
    right_poly = [(right_edge[0][0], top), (x1 + 10, top), (x1 + 10, bot), (right_edge[-1][0], bot)] + right_edge[::-1]
    a = stroke(var_l, x0, x1, yc, h)
    b = stroke(var_r, x0 + jit(seed, 13)*1.0, x1, yc + jit(seed, 14)*h*0.06, h*(1 + jit(seed, 15)*0.06))
    return clip(a, left_poly) + clip(b, right_poly)

def brush_lines(cp, bits, x0, x1, rows, th, gap_yin, amp=1.0):
    """rows: y centres bottom-up (y-down space)"""
    out = []; W = x1 - x0
    for i, b in enumerate(bits):
        s = cp*7 + i*3
        yc = rows[i] + jit(s, 1)*th*0.07*amp
        h = th*(1 + jit(s, 2)*0.10)
        if b == '1':
            ln = W*(1 + jit(s, 3)*0.03); xs = x0 + jit(s, 4)*W*0.015 + (W - ln)/2
            out += stroke((i + cp) % 4, xs, xs + ln, yc, h)
        else:
            out += broken_stroke((i + cp) % 4, (i + cp + 2) % 4, x0 + jit(s, 7)*W*0.01,
                                 x1 + jit(s, 8)*W*0.01, yc, h, gap_yin, s)
    return out

def rows_for(n, th, gap, centre):
    span = n*th + (n - 1)*gap
    top = centre - span/2
    return [top + th/2 + (n - 1 - i)*(th + gap) for i in range(n)]

# ------------------------------------------------------------------ brush SVG (viewBox 0 0 960 960)
BRUSH_LAYOUT = {6: (6.2, 8.0), 3: (14.0, 17.0), 2: (14.0, 18.0), 1: (14.0, 0)}  # (stroke, gap) in a 96 box
BRUSH_YIN_GAP = {6: 7.0, 3: 8.0, 2: 8.0, 1: 8.0}

def brush_rings(cp, bits):
    th, gap = BRUSH_LAYOUT[len(bits)]
    return brush_lines(cp, bits, 8.0, 88.0, rows_for(len(bits), th, gap, 48.0), th, BRUSH_YIN_GAP[len(bits)])

def simplify(r, tol):
    ls = LineString(list(r) + [r[0]]).simplify(tol, preserve_topology=False)
    pts = list(ls.coords)[:-1]
    return pts if len(pts) >= 3 else None

def encode(rings, k):
    out = []
    for r in rings:
        q = [(round(x*k), round(y*k)) for x, y in r]
        qq = [q[0]]
        for p in q[1:]:
            if p != qq[-1]:
                qq.append(p)
        if len(qq) > 1 and qq[-1] == qq[0]:
            qq.pop()
        if len(qq) < 3:
            continue
        body = ''; px, py = qq[0]
        for X, Y in qq[1:]:
            for v in (X - px, Y - py):
                sv = str(v)
                if body and not sv.startswith('-'):
                    body += ' '
                body += sv
            px, py = X, Y
        out.append(f'M{qq[0][0]} {qq[0][1]}l{body}z')
    return ''.join(out)

def brush_svg(cp, bits, budget=7600):
    raw = brush_rings(cp, bits)
    for tol in (0.08, 0.1, 0.12, 0.14, 0.16, 0.18, 0.2, 0.24, 0.28):
        rings = [s for s in (simplify(r, tol) for r in raw) if s]
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 960">'
               f'<path fill="{INK}" d="{encode(rings, 10)}"/></svg>\n')
        if len(svg.encode()) <= budget:
            break
    return svg, tol

# ------------------------------------------------------------------ line SVG (24 grid, pixel aligned)
def line_rects(bits):
    n = len(bits)
    if n == 6:   ys, th, x0, x1, g = [1, 5, 9, 13, 17, 21][::-1], 2, 1, 23, 3
    elif n == 3: ys, th, x0, x1, g = [3, 10, 17][::-1], 3, 1, 23, 3
    elif n == 2: ys, th, x0, x1, g = [7, 14][::-1], 3, 1, 23, 3
    else:        ys, th, x0, x1, g = [10], 3, 1, 23, 3
    rects = []
    for i, b in enumerate(bits):       # i = 0 is the bottom line
        y = ys[i]
        if b == '1':
            rects.append((x0, y, x1 - x0, th))
        else:
            hw = (x1 - x0 - g)/2
            rects += [(x0, y, hw, th), (x1 - hw, y, hw, th)]
    return rects

def num(v):
    return ('%g' % v)

def line_svg(bits):
    d = ''.join(f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h-{num(w)}z' for x, y, w, h in line_rects(bits))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="currentColor" d="{d}"/></svg>\n'

# ------------------------------------------------------------------ font
UPM = 1000
S = 9.0; BASE_Y = 86.9; ADV = 864          # trigrams / monograms / digrams: icon geometry scaled
HEX_ADV = 1000                               # hexagrams: text glyphs spanning the full body
HEX_X0, HEX_X1 = 80, 920
HEX_TH, HEX_GAP = 70.0, 106.0               # 6 x 70 + 5 x 106 = 950  (y -170 .. 780)
HEX_CENTRE_UP = 305.0
HEX_YIN_GAP = 70.0

def font_rings(cp, bits):
    if len(bits) == 6:
        # build in y-down space where y_down = -y_up, then flip
        rows = rows_for(6, HEX_TH, HEX_GAP, -HEX_CENTRE_UP)
        rings = brush_lines(cp, bits, HEX_X0, HEX_X1, rows, HEX_TH, HEX_YIN_GAP, amp=0.6)
        rings = [[(x, -y) for x, y in r] for r in rings]
        tol = 2.6
    else:
        rings = [[(x*S, (BASE_Y - y)*S) for x, y in r] for r in brush_rings(cp, bits)]
        tol = 2.2
    return [s for s in (simplify(r, tol) for r in rings) if s]

def build_font(out_dir, family='Ask Yi Brush'):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.areaPen import AreaPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.misc.timeTools import timestampNow
    from fontTools.ttLib import TTFont

    names = ['.notdef'] + [f'uni{cp:04X}' for cp, _, _ in GLYPHS]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({cp: f'uni{cp:04X}' for cp, _, _ in GLYPHS})
    nd = TTGlyphPen(None)
    nd.moveTo((50, 0)); nd.lineTo((50, 700)); nd.lineTo((450, 700)); nd.lineTo((450, 0)); nd.closePath()
    nd.moveTo((100, 50)); nd.lineTo((400, 50)); nd.lineTo((400, 650)); nd.lineTo((100, 650)); nd.closePath()
    glyphs = {'.notdef': nd.glyph()}; adv = {'.notdef': 500}
    for cp, _, bits in GLYPHS:
        p = to_path([[(round(x), round(y)) for x, y in r] for r in font_rings(cp, bits)])
        p.simplify()
        rec = RecordingPen(); p.draw(rec)
        ap = AreaPen(); rec.replay(ap)
        tt = TTGlyphPen(None)
        rec.replay(ReverseContourPen(tt) if ap.value > 0 else tt)   # TrueType outer contours run clockwise
        glyphs[f'uni{cp:04X}'] = tt.glyph()
        adv[f'uni{cp:04X}'] = HEX_ADV if len(bits) == 6 else ADV
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (adv[n], 0) for n in names})
    fb.setupHorizontalHeader(ascent=900, descent=-250)
    lic = ('This Font Software is licensed under the SIL Open Font License, Version 1.1. '
           'This license is available with a FAQ at: https://openfontlicense.org')
    fb.setupNameTable(dict(
        copyright='Copyright 2026 manpo (askyi.app)', familyName=family, styleName='Regular',
        uniqueFontIdentifier='1.000;MANP;AskYiBrush-Regular', fullName=f'{family} Regular',
        version='Version 1.000', psName='AskYiBrush-Regular', manufacturer='manpo', designer='manpo',
        vendorURL='https://askyi.app/', designerURL='https://askyi.app/',
        description='I Ching hexagrams, trigrams, monograms and digrams in the Ask Yi dry-brush style.',
        licenseDescription=lic, licenseInfoURL='https://openfontlicense.org'))
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-250, sTypoLineGap=0, usWinAscent=950, usWinDescent=270,
                sxHeight=500, sCapHeight=700, achVendID='MANP', fsType=0,
                ulUnicodeRange1=0, ulUnicodeRange2=1 << 14,   # bit 46: Miscellaneous Symbols (U+2600-26FF)
                ulUnicodeRange3=0, ulUnicodeRange4=1 << 3)    # bit 99: Yijing Hexagram Symbols
    fb.setupPost()
    fb.setupHead(unitsPerEm=UPM, fontRevision=1.0, created=timestampNow(), modified=timestampNow())
    f = fb.font
    for n in names:
        g = f['glyf'][n]; g.recalcBounds(f['glyf'])
        f['hmtx'][n] = (f['hmtx'][n][0], g.xMin if g.numberOfContours else 0)
    os.makedirs(out_dir, exist_ok=True)
    ttf = os.path.join(out_dir, 'AskYiBrush-Regular.ttf')
    f.save(ttf)
    w = TTFont(ttf); w.flavor = 'woff2'; w.save(ttf[:-4] + '.woff2')
    return ttf

# ------------------------------------------------------------------ main
def main():
    os.makedirs(os.path.join(ROOT, 'svg/brush'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'svg/line'), exist_ok=True)
    report = []
    for cp, slug, bits in GLYPHS:
        svg, tol = brush_svg(cp, bits)
        open(os.path.join(ROOT, f'svg/brush/{slug}.svg'), 'w').write(svg)
        open(os.path.join(ROOT, f'svg/line/{slug}.svg'), 'w').write(line_svg(bits))
        report.append(dict(codepoint=f'U+{cp:04X}', char=chr(cp), file=slug, lines_bottom_up=bits,
                           brush_bytes=len(svg.encode()), brush_tolerance=tol))
    json.dump([{k: r[k] for k in ('codepoint', 'char', 'file', 'lines_bottom_up')} for r in report],
              open(os.path.join(ROOT, 'glyphs.json'), 'w'), ensure_ascii=False, indent=1)
    build_font(os.path.join(ROOT, 'font'))
    sizes = [r['brush_bytes'] for r in report]
    print(f'78 glyphs, brush svg {min(sizes)}-{max(sizes)} bytes, worst tol {max(r["brush_tolerance"] for r in report)}')

if __name__ == '__main__':
    main()
