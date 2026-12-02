"""
Signature artwork: permanent maxillary arch (FDI 17–11 | 21–27), occlusal view,
linked through the palate to a small neural network.

Every crown is drawn by hand from anatomical landmarks (not from a template):
outline points are listed per tooth in millimetres in a local frame and joined
with a smooth closed Catmull-Rom curve. Interior landmarks (cusp ridges, grooves,
marginal ridges, oblique ridge, cingulum) are drawn as separate fine lines.

Local frame for every tooth (right maxillary quadrant, FDI 1x):
    x = mesiodistal, negative = mesial (towards the midline), positive = distal
    y = buccolingual, negative = buccal/labial (outside the arch), positive = palatal
Quadrant 2 (FDI 2x) is the mirror image of quadrant 1.

View: occlusal view of the maxilla as seen by an observer looking up at the
biting surfaces, with the incisors at the top of the picture. In this view the
patient's right side (FDI 1x) appears on the viewer's LEFT.

Output: assets/artwork/maxillary-arch.svg (editable, classes styled by CSS) and
prints the inline <svg> used by index.html.

This is an illustration for a portfolio, informed by standard tooth-morphology
descriptions. It is not a clinically validated anatomical reference.
"""
import math, pathlib, sys

# ---------------------------------------------------------------- helpers
def catmull(points, closed=True, t=1.0):
    """Closed Catmull-Rom spline through points -> SVG path string."""
    n = len(points)
    P = points
    d = f"M{P[0][0]:.2f},{P[0][1]:.2f}"
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = P[(i - 1) % n] if closed or i > 0 else P[i]
        p1 = P[i]
        p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if closed or i + 2 < n else P[(i + 1) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6 * t, p1[1] + (p2[1] - p0[1]) / 6 * t)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6 * t, p2[1] - (p3[1] - p1[1]) / 6 * t)
        d += f" C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    return d + (" Z" if closed else "")

def open_curve(points):
    return catmull(points, closed=False)

# ---------------------------------------------------------------- tooth library
# Each entry: md (mm), outline points, ridges (fine ivory), grooves (pale blue), accents
TEETH = {}

# 11 / 21 maxillary central incisor, incisal view: broad labial arc, sides converging
# to a cingulum placed slightly distal; MD 8.5 > LL 7.0
TEETH['ci'] = dict(md=8.6, outline=[(-4.30,-2.30),(-3.00,-3.30),(0.00,-3.60),(3.00,-3.35),(4.30,-2.25),
    (4.05,-0.90),(3.10,0.90),(1.95,2.45),(0.80,3.30),(-0.30,3.35),(-1.55,2.55),(-2.90,0.95),(-3.95,-0.95)],
    ridges=[[(-3.55,-2.35),(0.0,-2.75),(3.55,-2.30)],                       # incisal edge
            [(-3.25,-1.55),(-2.0,0.6),(-0.75,2.35)],                       # mesial marginal ridge
            [(3.20,-1.45),(2.0,0.65),(0.95,2.45)],                         # distal marginal ridge
            [(-1.25,2.05),(0.20,2.75),(1.55,2.10)]],                       # cingulum
    grooves=[[(-0.6,-1.4),(0.1,0.6),(0.2,1.9)]])                           # lingual fossa hint

# 12 / 22 lateral incisor: smaller, more rounded, MD 6.5 > LL 6.0
TEETH['li'] = dict(md=6.6, outline=[(-3.30,-1.55),(-2.25,-2.75),(0.00,-3.10),(2.20,-2.70),(3.30,-1.40),
    (2.95,0.25),(1.85,1.95),(0.60,2.95),(-0.30,3.00),(-1.65,2.10),(-2.95,0.30)],
    ridges=[[(-2.65,-1.85),(0.0,-2.25),(2.60,-1.75)],
            [(-2.45,-1.05),(-1.40,0.75),(-0.45,2.05)],
            [(2.40,-0.95),(1.45,0.80),(0.55,2.10)],
            [(-0.55,2.15),(0.10,2.45),(0.65,2.15)]],
    grooves=[[(0.05,-1.0),(0.05,1.4)], [(-0.15,1.95),(0.25,1.95)]])          # fossa + lingual pit

# 13 / 23 canine: asymmetric diamond, LL 8.0 > MD 7.5, cusp tip labial of centre,
# mesial cusp ridge shorter than distal, strong labial and lingual ridges
TEETH['c'] = dict(md=7.6, outline=[(-3.80,-0.85),(-3.05,-2.60),(-1.40,-3.75),(-0.20,-4.05),(1.30,-3.70),
    (2.95,-2.85),(3.80,-0.60),(3.15,1.30),(2.20,2.55),(0.70,3.70),(-0.25,3.95),(-1.20,3.55),
    (-2.55,1.95),(-3.45,0.45)],
    ridges=[[(-3.45,-0.75),(-1.80,-1.75),(-0.35,-1.85)],                   # mesial cusp ridge (short)
            [(-0.35,-1.85),(1.60,-1.60),(3.45,-0.55)],                     # distal cusp ridge (long)
            [(-0.35,-1.85),(-0.25,0.60),(-0.25,2.95)],                     # lingual ridge
            [(-0.35,-1.85),(-0.25,-3.05)],                                 # labial ridge
            [(-2.55,1.35),(-0.25,3.05),(2.20,1.85)]],                      # cingulum
    grooves=[[(-1.60,-0.55),(-1.25,1.45)], [(1.35,-0.30),(1.05,1.40)]])      # mesial + distal lingual fossae

# 14 / 24 first premolar: hexagonal, BL 9.0 > MD 7.0, buccal cusp larger,
# lingual cusp tip shifted mesially, mesial concavity, long central groove
# crossing the mesial marginal ridge (mesial marginal developmental groove)
TEETH['pm1'] = dict(md=7.0, outline=[(-3.50,-2.60),(-1.70,-4.35),(0.30,-4.60),(2.25,-4.20),(3.50,-2.45),
    (3.45,0.65),(2.55,3.05),(0.65,4.40),(-0.90,4.30),(-2.70,3.00),(-3.30,1.05),(-3.05,-0.40)],
    ridges=[[(-2.75,-2.15),(-1.10,-2.55),(0.30,-2.75),(1.75,-2.50),(2.80,-2.05)],   # buccal cusp ridges
            [(-2.55,2.45),(-0.90,2.95),(0.50,2.90),(2.05,2.45)],                   # lingual cusp ridges
            [(-2.80,-1.70),(-2.95,0.35),(-2.35,2.05)],                             # mesial marginal ridge
            [(2.85,-1.55),(2.95,0.45),(2.35,2.05)]],                               # distal marginal ridge
    grooves=[[(-3.15,-0.30),(-2.30,0.05),(0.00,0.00),(2.30,0.10)],                 # central + mesial marginal groove
             [(-2.30,0.05),(-2.55,-0.95)], [(-2.30,0.05),(-2.50,0.95)],            # mesial triangular fossa
             [(2.30,0.10),(2.60,-0.85)], [(2.30,0.10),(2.55,0.95)]],               # distal triangular fossa
    tips=[(0.30,-2.75),(-0.90,2.95)])

# 15 / 25 second premolar: more oval and symmetrical, cusps nearly equal,
# short central groove with supplemental grooves
TEETH['pm2'] = dict(md=6.6, outline=[(-3.20,-2.20),(-1.80,-4.15),(0.00,-4.50),(1.80,-4.15),(3.20,-2.20),
    (3.35,0.40),(2.65,2.85),(1.05,4.25),(-1.05,4.25),(-2.65,2.85),(-3.35,0.40)],
    ridges=[[(-2.55,-1.95),(0.0,-2.55),(2.55,-1.95)],
            [(-2.35,2.35),(0.0,2.75),(2.35,2.35)],
            [(-2.65,-1.30),(-2.75,0.40),(-2.25,1.85)],
            [(2.65,-1.30),(2.75,0.40),(2.25,1.85)]],
    grooves=[[(-1.35,0.05),(0.0,-0.05),(1.35,0.05)],
             [(-1.35,0.05),(-1.85,-0.70)], [(-1.35,0.05),(-1.80,0.75)],
             [(1.35,0.05),(1.85,-0.70)], [(1.35,0.05),(1.80,0.75)],
             [(-0.45,-0.05),(-0.75,-0.85)], [(0.55,-0.05),(0.80,0.85)]],          # supplemental grooves
    tips=[(0.0,-2.55),(0.0,2.75)])

# 16 / 26 first molar: rhomboid ("twisted square"), acute MB and DL angles,
# ML cusp largest, DL smallest, oblique ridge from ML to DB, cusp of Carabelli
TEETH['m1'] = dict(md=10.2, outline=[(-4.90,-3.90),(-3.90,-5.00),(-2.20,-5.45),(-0.60,-5.20),(0.20,-4.95),
    (1.20,-5.25),(2.90,-5.25),(4.45,-4.40),(5.05,-2.80),(4.85,-0.50),(4.15,1.80),(3.25,3.60),
    (2.00,4.60),(0.60,4.85),(-1.00,5.55),(-2.90,5.75),(-4.15,4.85),(-4.95,3.00),(-5.25,0.60),(-5.25,-2.20)],
    ridges=[[(-4.30,-3.30),(-2.80,-3.35),(-0.35,-2.70)],                    # MB cusp ridges
            [(0.40,-3.05),(2.20,-3.30),(4.30,-2.85)],                       # DB cusp ridges
            [(-4.30,-1.20),(-4.45,1.20),(-3.80,3.20)],                      # mesial marginal ridge
            [(4.25,-1.70),(4.00,0.60),(3.30,2.40)],                         # distal marginal ridge
            [(-3.80,3.20),(-1.60,3.65),(0.80,3.30)],                        # ML cusp
            [(1.85,3.25),(2.75,2.35)],                                      # DL cusp (small)
            [(-3.05,4.70),(-2.30,5.25),(-1.40,4.95)]],                      # cusp of Carabelli (on ML palatal surface)
    oblique=[(-1.60,2.55),(0.25,-0.20),(2.20,-3.00)],                       # oblique ridge ML -> DB
    grooves=[[(-0.55,-0.95),(0.15,-2.85),(0.20,-4.80)],                      # buccal groove
             [(-0.55,-0.95),(-2.40,-0.75),(-3.80,-0.60)],                    # mesial groove to mesial fossa
             [(2.55,0.85),(1.70,2.45),(0.35,4.80)],                          # distal oblique (disto-palatal) groove
             [(0.70,0.50),(1.60,0.65),(2.55,0.85)]],                         # transverse groove of oblique ridge
    tips=[(-2.80,-3.35),(2.20,-3.30),(-1.60,2.55),(2.40,2.80)])

# 17 / 27 second molar: more compressed rhomboid, DL cusp reduced,
# buccal groove further distal, oblique ridge less prominent, no Carabelli
TEETH['m2'] = dict(md=9.0, outline=[(-4.40,-3.70),(-3.30,-4.90),(-1.60,-5.30),(0.60,-5.00),(1.10,-4.80),
    (2.10,-5.00),(3.60,-4.30),(4.30,-2.60),(4.10,-0.20),(3.20,2.20),(2.00,3.70),(0.40,4.75),
    (-1.60,5.25),(-3.30,4.60),(-4.30,2.80),(-4.65,0.20),(-4.70,-2.20)],
    ridges=[[(-3.80,-3.20),(-2.30,-3.20),(0.30,-2.65)],
            [(1.10,-2.95),(2.45,-3.10),(3.60,-2.40)],
            [(-3.95,-1.10),(-4.00,1.20),(-3.40,3.10)],
            [(3.60,-1.40),(3.25,0.60),(2.45,2.30)],
            [(-3.40,3.10),(-1.40,3.50),(0.60,3.05)],
            [(1.25,2.55),(1.95,1.85)]],
    oblique=[(-1.20,2.40),(0.40,-0.10),(1.90,-2.80)],
    grooves=[[(0.10,-0.95),(0.85,-2.85),(1.00,-4.75)],
             [(0.10,-0.95),(-1.90,-0.70),(-3.30,-0.55)],
             [(2.10,0.75),(1.30,2.30),(0.20,4.55)]],
    tips=[(-2.30,-3.20),(2.30,-3.05),(-1.20,2.40),(1.70,2.05)])

ORDER = [('11','ci'),('12','li'),('13','c'),('14','pm1'),('15','pm2'),('16','m1'),('17','m2')]

# ---------------------------------------------------------------- arch form
S = 5.0           # px per mm
CX, TOP = 260.0, 54.0
HALF_W, DEPTH, P = 29.0, 45.0, 2.7    # mm: half-width at distal M2, arch depth, curve exponent (broad anterior curve)

def arch_y(xmm):  # depth (mm, downwards) of the arch line at lateral offset xmm
    return DEPTH * (abs(xmm) / HALF_W) ** P

def arch_len(x1, n=600):
    s, px, py = 0.0, 0.0, 0.0
    for i in range(1, n + 1):
        x = x1 * i / n; y = arch_y(x); s += math.hypot(x - px, y - py); px, py = x, y
    return s

def x_at(s):
    lo, hi = 0.0, HALF_W * 1.6
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if arch_len(mid, 300) < s else (lo, mid)
    return (lo + hi) / 2

def place():
    """Return tooth placements for quadrant 1 (positive x = patient's right = viewer's left after flip)."""
    out, s = [], 0.0
    gap = 0.05  # mm
    # Anterior crowns are widest near the labial surface (outside the arch line), so they are packed
    # slightly to make the contacts meet; posterior crowns contact near the arch line.
    PACK = {'ci': 0.94, 'li': 0.93, 'c': 0.955, 'pm1': 0.975, 'pm2': 0.975, 'm1': 0.99, 'm2': 0.99}
    for fdi, key in ORDER:
        md = TEETH[key]['md']
        pack = PACK[key]
        sc = s + md * pack / 2
        x = x_at(sc); y = arch_y(x)
        dy = (arch_y(x + 0.01) - arch_y(x - 0.01)) / 0.02
        ang = math.degrees(math.atan2(dy, 1.0))   # tangent angle
        out.append((fdi, key, x, y, ang))
        s += md * pack + gap
    return out

def tooth_svg(key, X, Y, ang, mirror):
    t = TEETH[key]
    # local -> world: x along tangent (distal = away from midline), y along inward normal (palatal)
    sx = -1 if mirror else 1
    tr = f'translate({X:.2f} {Y:.2f}) rotate({ang:.2f}) scale({sx * S:.3f} {S:.3f})'
    g = [f'<g class="tooth t-{key}" transform="{tr}">']
    g.append(f'<path class="crown" d="{catmull(t["outline"])}"/>')
    g.append(f'<path class="crown-sheen" d="{catmull(t["outline"])}"/>')
    if key in ('pm1', 'pm2', 'm1', 'm2'):
        cx = sum(p[0] for p in t['outline']) / len(t['outline']); cy = sum(p[1] for p in t['outline']) / len(t['outline'])
        inner = [(cx + (px - cx) * 0.70, cy + (py - cy) * 0.66) for px, py in t['outline']]
        g.append(f'<path class="table" d="{catmull(inner)}"/>')
    for r in t.get('ridges', []):
        g.append(f'<path class="ridge" d="{open_curve(r)}"/>')
    if 'oblique' in t:
        g.append(f'<path class="oblique" d="{open_curve(t["oblique"])}"/>')
    for gr in t.get('grooves', []):
        g.append(f'<path class="groove" d="{open_curve(gr)}"/>')
    g.append('</g>')
    return ''.join(g)

def build():
    placements = place()
    teeth, anchors = [], []
    for side in (+1, -1):                   # +1: viewer's left (patient's right, FDI 1x); -1: viewer's right (FDI 2x)
        for fdi, key, x, y, ang in placements:
            X = CX - side * x * S
            Y = TOP + y * S
            # angle: for viewer's left the arch tangent points down-left; rotate so local +x points distally
            a = 180 - ang if side == +1 else ang
            mirror = (side == +1)
            if side == +1:
                tr_ang = -ang
                teeth.append(tooth_svg(key, X, Y, tr_ang, True).replace('class="tooth', f'data-fdi="{fdi}" class="tooth'))
            else:
                fd = '2' + fdi[1]
                teeth.append(tooth_svg(key, X, Y, ang, False).replace('class="tooth', f'data-fdi="{fd}" class="tooth'))
            # palatal anchor: inward normal of the arch line, offset by half the crown's palatal extent
            n = math.hypot(1, (arch_y(x + 0.01) - arch_y(x - 0.01)) / 0.02)
            dydx = (arch_y(x + 0.01) - arch_y(x - 0.01)) / 0.02
            nx, ny = (side * dydx) / n, 1 / n        # world inward normal (towards palate)
            depth = max(p[1] for p in TEETH[key]['outline']) * S + 2.5
            anchors.append((fdi if side == 1 else '2' + fdi[1], key, X + nx * depth, Y + ny * depth))
    return teeth, anchors

def network(anchors):
    # four sensing nodes in the palate, two hidden nodes, one output node
    L1 = [(CX - 62, 156), (CX - 24, 128), (CX + 24, 128), (CX + 62, 156)]
    L2 = [(CX - 30, 206), (CX + 30, 206)]
    OUT = (CX, 252)
    wanted = {'13': 0, '15': 0, '16': 0, '11': 1, '12': 1, '21': 2, '22': 2, '23': 3, '25': 3, '26': 3}
    paths, sig = [], []
    for fdi, key, ax, ay in anchors:
        if fdi in wanted:
            n = L1[wanted[fdi]]
            d = f'M{ax:.1f},{ay:.1f} Q{(ax + n[0]) / 2:.1f},{max(ay, n[1]) + 6:.1f} {n[0]},{n[1]}'
            paths.append(f'<path class="in" d="{d}"/>')
    for a in L1:
        for b in L2:
            paths.append(f'<path class="hid" d="M{a[0]},{a[1]} L{b[0]},{b[1]}"/>')
    for b in L2:
        paths.append(f'<path class="outl" d="M{b[0]},{b[1]} L{OUT[0]},{OUT[1]}"/>')
    # signal routes (each = one continuous path that a short light travels along)
    routes = [
        [anchors_by(anchors, '16'), L1[0], L2[0], OUT],
        [anchors_by(anchors, '21'), L1[2], L2[1], OUT],
        [anchors_by(anchors, '13'), L1[0], L2[1], OUT],
        [anchors_by(anchors, '26'), L1[3], L2[1], OUT],
    ]
    for i, r in enumerate(routes):
        d = 'M' + ' L'.join(f'{p[0]:.1f},{p[1]:.1f}' for p in r)
        sig.append(f'<path class="signal s{i + 1}" pathLength="100" d="{d}"/>')
    nodes = ''.join(f'<circle class="n1 n1-{i + 1}" cx="{x}" cy="{y}" r="2.6"/>' for i, (x, y) in enumerate(L1))
    nodes += ''.join(f'<circle class="n2 n2-{i + 1}" cx="{x}" cy="{y}" r="3.2"/>' for i, (x, y) in enumerate(L2))
    nodes += (f'<circle class="halo" cx="{OUT[0]}" cy="{OUT[1]}" r="10"/>'
              f'<circle class="core" cx="{OUT[0]}" cy="{OUT[1]}" r="4.5"/>')
    return ''.join(paths), ''.join(sig), nodes

def anchors_by(anchors, fdi):
    for f, k, x, y in anchors:
        if f == fdi:
            return (x, y)

def svg(inline=True):
    teeth, anchors = build()
    paths, sig, nodes = network(anchors)
    defs = ('<defs><radialGradient id="enamel" cx="45%" cy="35%" r="75%">'
            '<stop offset="0" stop-color="#F8F7F3" stop-opacity=".34"/>'
            '<stop offset=".7" stop-color="#F8F7F3" stop-opacity=".12"/>'
            '<stop offset="1" stop-color="#C9D6E3" stop-opacity=".06"/></radialGradient></defs>')
    title = ('<title id="arch-t">Illustration of the permanent upper dental arch, occlusal view, '
             'from second molar to second molar, linked through the palate to a small neural network. '
             'An illustration only, not a clinical reference or a real model.</title>')
    head = ('<svg class="arch" viewBox="78 24 364 266" role="img" aria-labelledby="arch-t"'
            + ('' if inline else ' xmlns="http://www.w3.org/2000/svg"') + '>')
    style = ''
    if not inline:   # standalone file carries its own default styling so it opens correctly anywhere
        style = ('<style>svg{background:#102438}.crown{fill:url(#enamel);stroke:#EDE8DC;stroke-width:.16}'
                 '.crown-sheen{fill:none}.ridge{fill:none;stroke:#EDE8DC;stroke-width:.12;opacity:.75;stroke-linecap:round}'
                 '.oblique{fill:none;stroke:#D9C39B;stroke-width:.16;opacity:.7;stroke-linecap:round}.table{fill:none;stroke:#EDE8DC;stroke-width:.09;opacity:.35}'
                 '.groove{fill:none;stroke:#9DB7CC;stroke-width:.13;stroke-linecap:round}.tip{fill:#EDE8DC;opacity:.7}'
                 '.in,.hid,.outl{fill:none;stroke:#8FB1C9;stroke-width:.6;opacity:.34}.outl{stroke:#D9C39B;stroke-width:.75;opacity:.7}'
                 '.signal{fill:none;stroke:none}.n1,.n2{fill:#D3E2EC}.core{fill:#D9C39B}.halo{fill:none;stroke:#D9C39B;opacity:.5}'
                 '.midline{stroke:#F8F7F3;opacity:.07;stroke-dasharray:2 4}</style>')
    mid = f'<path class="midline" d="M{CX},26 L{CX},306"/>'
    return (head + title + style + defs + mid + f'<g class="net">{paths}</g><g class="signals" aria-hidden="true">{sig}</g>'
            + f'<g class="teeth">{"".join(teeth)}</g><g class="nodes">{nodes}</g></svg>')

if __name__ == '__main__':
    root = pathlib.Path(__file__).resolve().parent.parent
    (root / 'assets' / 'artwork').mkdir(parents=True, exist_ok=True)
    (root / 'assets' / 'artwork' / 'maxillary-arch.svg').write_text(svg(inline=False))
    sys.stdout.write(svg(inline=True))
