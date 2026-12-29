"""Draws an invented township as a land surveyor would have around 1800, in ink and thin colour. Needs Pillow.

    python3 source/draw_map.py            every map, at every size
    python3 source/draw_map.py 1 4096     map 1 only, 4096 pixels wide

Every place here is made up. The ink goes in one picture and the colour washes in another, so the material can age them separately.
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
from pen import Pen, smooth
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.join(os.path.dirname(HERE), 'maps'))
SHEET = (559., 457.)         # mm. 22 x 18 inches, a size called medium
MILE = 50.8                  # mm on the map. Two inches to a mile, which is 40 chains to an inch
MAPS = {1: dict(township=4, rng=3, year=1801, numbers='1796', river='Stony River', creeks=('Fox Run', 'Mill Creek')),
        2: dict(township=7, rng=2, year=1802, numbers='1796', river='Alder River', creeks=('Otter Creek', 'Clear Run')),
        3: dict(township=5, rng=4, year=1799, numbers='1785', river='Long Fork', creeks=('Bear Run', 'Sand Creek'))}   # numbers: which act's way of counting the 36 sections
SIZES = {'16K': 16384, '8K': 8192, '4K': 4096, '1K': 1024}   # the ink is drawn at the largest


def section(col, row, how):   # col 0 is west, and row 0 is south
    if how == '1785': return (5 - col) * 6 + row + 1            # up each column from the south, starting in the south-east
    r = 5 - row; return r * 6 + ((6 - col) if r % 2 == 0 else (col + 1))   # back and forth from the north-east


def draw(n, wide):
    m = MAPS[n]; R = random.Random(n * 101); s = wide / SHEET[0]; size = (wide, round(SHEET[1] * s)); ink = Image.new('L', size, 0); p = Pen(ImageDraw.Draw(ink), s, SHEET[1], n); ws = min(wide, 4096) / SHEET[0]; wash = Image.new('RGB', (min(wide, 4096), round(SHEET[1] * ws)), 'white'); wd = ImageDraw.Draw(wash); at = lambda q: [(x * ws, (SHEET[1] - y) * ws) for x, y in q]
    X, Y = 46., 70.; side = MILE * 6; node = [[(X + c * MILE + R.uniform(-.45, .45), Y + r * MILE + R.uniform(-.45, .45)) for r in range(7)] for c in range(7)]   # real corners were never quite square
    clip = lambda q: X + .6 < q[0] < X + side - .6 and Y + .6 < q[1] < Y + side - .6
    def wander(pts, rough, step=.4):   # adds bends to a line, big ones and small ones
        base = smooth(pts, 40); L = [0.]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(base, base[1:])]; u = [R.uniform(0, 9) for _ in range(4)]; out = []
        i = 0; d = 0.
        while d < L[-1]:
            while L[i + 1] < d: i += 1
            t = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); a, b = base[i], base[i + 1]; h = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2; o = rough * (math.sin(d * .115 + u[0]) * .55 + math.sin(d * .27 + u[1]) * .28 + math.sin(d * .61 + u[2]) * .11 + math.sin(d * 1.4 + u[3]) * .045); out.append((a[0] + (b[0] - a[0]) * t + math.cos(h) * o, a[1] + (b[1] - a[1]) * t + math.sin(h) * o)); d += step
        return out
    def banks(line, w0, w1):   # the two edges of a river
        out = ([], [])
        for i, (x, y) in enumerate(line):
            a, b = line[max(0, i - 7)], line[min(len(line) - 1, i + 7)]; h = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2; w = (w0 + (w1 - w0) * i / len(line)) * (1 + .20 * math.sin(i * .07) + .12 * math.sin(i * .19)); [out[k].append((x + math.cos(h) * w * g, y + math.sin(h) * w * g)) for k, g in enumerate((1, -1))]
        return out
    flip = n == 2; fx = lambda v: X + side - (v - X) if flip else v
    main = wander([(fx(X + side * v), Y + side * t) for v, t in ((R.uniform(.18, .32), 1.02), (R.uniform(.30, .40), .80), (R.uniform(.38, .52), .60), (R.uniform(.34, .48), .38), (R.uniform(.52, .64), .20), (R.uniform(.60, .74), -.02))], 5.2); k1, k2 = int(len(main) * R.uniform(.30, .38)), int(len(main) * R.uniform(.62, .70))
    c1 = wander([(fx(X + side * 1.02), Y + side * R.uniform(.80, .90)), (fx(X + side * .80), Y + side * .74), (fx(X + side * .62), Y + side * .70), main[k1]], 3.2); c2 = wander([(fx(X - side * .02), Y + side * R.uniform(.14, .26)), (fx(X + side * .20), Y + side * .30), main[k2]], 2.8); c3 = wander([(fx(X + side * .90), Y + side * .30), (fx(X + side * .78), Y + side * .46), (fx(X + side * .70), Y + side * .60), c1[int(len(c1) * .62)]], 2.0)
    # colour first: a blue edge to the water, and grey-brown on the hills
    left, right = banks(main, 1.5, 2.5); inside = [i for i, q in enumerate(main) if clip(q)]; i0, i1 = inside[0], inside[-1]; left, right, main = left[i0:i1 + 1], right[i0:i1 + 1], main[i0:i1 + 1]; wd.polygon(at(left + right[::-1]), fill=(206, 221, 219)); creeks = [[q for q in c if clip(q)] for c in (c1, c2, c3)]
    for e in (left, right): wd.line(at(e), fill=(128, 171, 181), width=max(1, int(1.5 * ws)), joint='curve')
    for c in creeks: wd.line(at(c), fill=(172, 202, 205), width=max(1, int(1.5 * ws)), joint='curve')
    water = main[::8] + [q for c in creeks for q in c[::8]]; far = lambda q, w=water: min(math.dist(q, v) for v in w)
    hills = []
    for _ in range(4000):
        q = (R.uniform(X + 14, X + side - 14), R.uniform(Y + 14, Y + side - 14))
        if far(q) > 17 and all(math.dist(q, h) > 34 for h in hills): hills.append(q)
        if len(hills) == 5: break
    shapes = []   # each hill is a crooked ridge: a place, a direction, two radii, and bumps
    for h in hills: a, r1, r2, u = R.uniform(0, 3.1), R.uniform(8, 13), R.uniform(3., 4.6), [R.uniform(0, 6.3) for _ in range(3)]; shapes.append(lambda t, g, h=h, a=a, r1=r1, r2=r2, u=u: (lambda k, x, y: (h[0] + x * k * math.cos(a) - y * k * math.sin(a), h[1] + x * k * math.sin(a) + y * k * math.cos(a)))(1 + .16 * math.sin(t * 2 + u[0]) + .10 * math.sin(t * 3 + u[1]) + .05 * math.sin(t * 7 + u[2]), math.cos(t) * (r1 + g), math.sin(t) * (r2 + g)))
    for f in shapes: [wd.polygon(at([f(i / 60 * math.tau, g) for i in range(60)]), fill=c) for g, c in ((4.6, (240, 233, 219)), (3.2, (231, 220, 200)), (0., (241, 235, 222)))]
    # ink
    for c in range(7): [p.line(node[c][r], node[c][r + 1], .34 if c in (0, 6) else .17) for r in range(6)]
    for r in range(7): [p.line(node[c][r], node[c + 1][r], .34 if r in (0, 6) else .17) for c in range(6)]
    o = 2.6; [p.line(a, b, .15) for a, b in (((X - o, Y - o), (X + side + o, Y - o)), ((X + side + o, Y - o), (X + side + o, Y + side + o)), ((X + side + o, Y + side + o), (X - o, Y + side + o)), ((X - o, Y + side + o), (X - o, Y - o)))]
    vary = lambda line, w: [w * (1 + .28 * math.sin(i * .11) + .14 * math.sin(i * .29)) for i in range(len(line))]
    for e in (left, right): p.stroke(e, vary(e, .25), 225)
    for j in range(3): f = [(l[0] + (r[0] - l[0]) * (.25 + .25 * j), l[1] + (r[1] - l[1]) * (.25 + .25 * j)) for l, r in zip(left, right)]; [p.stroke(f[a:a + R.randint(22, 54)], .09, 150) for a in range(R.randint(0, 25), len(f) - 54, R.randint(70, 98))]   # lines of current
    for c in creeks: p.stroke(c, [w * (.55 + .75 * i / len(c)) for i, w in enumerate(vary(c, .30))], 220)
    for f in shapes:   # short strokes that run downhill, in uneven rows
        for low, long in ((0., 2.3), (2.0, 2.2)):
            t = 0.
            while t < math.tau: a, b = f(t, low + R.uniform(-.3, .3)), f(t + R.uniform(-.04, .04), low + long * R.uniform(.7, 1.15)); m1 = ((a[0] + b[0]) / 2 + R.uniform(-.08, .08), (a[1] + b[1]) / 2 + R.uniform(-.08, .08)); p.stroke([a, m1, b], [.26, .17, .06], R.randint(165, 225)); t += R.uniform(.045, .085)
    trail = [q for q in wander([(fx(X + side * 1.02), Y + side * .46), (fx(X + side * .74), Y + side * .52), (fx(X + side * .46), Y + side * .50), (fx(X + side * .20), Y + side * .60), (fx(X - side * .02), Y + side * .56)], 3.4, .5) if clip(q)]; [p.stroke(trail[i:i + 6], .20, 205) for i in range(0, len(trail) - 6, 10)]
    water += trail[::8] + hills; notes = ['Level, rich', 'Good bottom', 'Beech & Sugar', 'Broken land', 'Oak & Hickory', 'Second rate', 'Fine spring', 'Walnut bottom', 'Hilly, stony', 'Limestone', 'Level, wet', 'Good Mill seat']; R.shuffle(notes); acres = {}
    for c in range(6):
        for r in range(6):
            x, y = X + (c + .5) * MILE, Y + (r + .5) * MILE; num = section(c, r, m['numbers']); wet = sum(1 for q in main if x - MILE / 2 < q[0] < x + MILE / 2 and y - MILE / 2 < q[1] < y + MILE / 2); acres[num] = 640. - wet * .22 - (R.uniform(.2, 7) if wet or R.random() < .3 else 0)
            spots = [(x + a, y + b) for a in (-13, -6, 0, 6, 13) for b in (-11, -4, 3, 10)]; bx, by = max(spots, key=lambda q: min(12, far((q[0], q[1] + 2)), far((q[0] - 6, q[1])), far((q[0] + 6, q[1]))) - .06 * math.dist(q, (x, y))); p.write(str(num), bx, by, 3.1, .52, .30, align='middle'); a = acres[num]; p.write('640 A.' if a == 640 else f'{a:.2f} A.', bx, by - 5.2, 1.25, .22, align='middle')
            if num == 16: p.write('School land', bx, by - 9.2, 1.35, .24, align='middle')
            elif notes and R.random() < .42: p.write(notes.pop(), bx, by - 9.0, 1.2, .20, align='middle')
    for i in range(6): t = X + (i + .5) * MILE; [p.write(R.choice(('80', '80.00', '79.94', '80.06')), t, y, 1.1, .19, align='middle') for y in (Y - o - 4, Y + side + o + 2)]; t = Y + (i + .5) * MILE; [p.write(R.choice(('80', '80.00', '79.96', '80.04')), x, t, 1.1, .19, angle=math.pi / 2, align='middle') for x in (X - o - 2, X + side + o + 4)]
    def along(text, line, where, size, nib, off):   # writes beside a river or trail
        k = min(len(line) - 34, max(32, int(len(line) * where))); a, b = line[k - 30], line[k + 30]; a, b = (a, b) if a[0] <= b[0] else (b, a); h = math.atan2(b[1] - a[1], b[0] - a[0]); p.write(text, line[k][0] - math.sin(h) * off, line[k][1] + math.cos(h) * off, size, nib, .55, h, 'middle', .12)
    along(m['river'], main, .50, 2.5, .42, 6.); along(m['creeks'][0], creeks[0], .30, 1.7, .28, 2.6); along(m['creeks'][1], creeks[1], .42, 1.7, .28, 2.6); along('Old Trail', trail, .16, 1.5, .24, 2.2)
    # the title, and everything on the right
    mid = X + side / 2; p.write(f"Township N° {m['township']},  Range N° {m['rng']}", mid, Y + side + 20, 5.6, .95, .34, align='middle', gap=.10); w = p.width('Township N°', 5.6); p.line((mid - 78, Y + side + 14.5), (mid + 78, Y + side + 14.7), .14, .12); p.line((mid - 60, Y + side + 13.3), (mid + 62, Y + side + 13.5), .30, .12)
    x0 = X + side + 34; x1 = SHEET[0] - 30; cx = (x0 + x1) / 2; top = Y + side + 14; p.write('Contents', cx, top, 4.0, .66, .36, align='middle', gap=.08); y = top - 12
    for k, x in ((0, x0 + 2), (1, cx + 8)): p.write('Sec.', x, y, 1.7, .28); p.write('Acres', x + 31, y, 1.7, .28)
    for i in range(18):
        yy = y - 7.4 - i * 6.6
        for k, x in ((0, x0 + 2), (1, cx + 8)): j = i + 1 + 18 * k; p.write(str(j), x + 7, yy, 1.75, .30, align='right'); p.write(f'{acres[j]:.2f}', x + 46, yy, 1.75, .30, align='right')
    yy = y - 7.4 - 18 * 6.6; p.line((cx + 30, yy + 4), (cx + 56, yy + 4.1), .16); p.write('Total', cx + 8, yy - 3, 1.9, .32); p.write(f'{sum(acres.values()):.2f}', cx + 54, yy - 3, 1.9, .32, align='right')
    y = yy - 20; text = ['A true Plat of the above Township,', f"surveyed in the Months of May and June, {m['year']}.", 'The Land is in general level and well', 'timbered with Beech, Sugar, Oak & Walnut.', 'Marked Trees stand at every Corner.']; [p.write(t, x0, y - i * 7.6, 1.85, .30) for i, t in enumerate(text)]
    y -= 7.6 * 5 + 12; sig = smooth([(x0 + 60 + a, y + b) for a, b in ((0, 0), (7, 11), (11, 13), (8, 2), (5, -4), (14, 4), (18, 5), (19, 0), (24, 4), (27, 1), (33, 5), (35, 0), (41, 9), (44, 12), (42, 1), (49, 3), (58, 5), (64, -2), (40, -7), (12, -6), (-6, -3))], 9); p.stroke(sig, [.10 + .34 * max(0., (a[1] - b[1]) / (math.dist(a, b) or 1)) for a, b in zip(sig, sig[1:] + sig[-1:])], 240); p.write('Surveyor', x0 + 78, y - 15, 1.8, .30)
    # scale and north
    y = 34.; x = X + 60; a = MILE; p.line((x, y), (x + a * 3, y), .2, .03); p.line((x, y + 1.7), (x + a * 3, y + 1.7), .2, .03)
    for i in range(13): p.line((x + a * i / 4, y), (x + a * i / 4, y + (3.2 if i % 4 == 0 else 1.7)), .17, 0)
    for i in range(0, 12, 2): p.d.polygon([(v * s, (SHEET[1] - u) * s) for v, u in ((x + a * i / 4, y), (x + a * (i + 1) / 4, y), (x + a * (i + 1) / 4, y + 1.7), (x + a * i / 4, y + 1.7))], fill=205)
    [p.write(str(i * 80), x + a * i, y + 5, 1.4, .23, align='middle') for i in range(4)]; p.write('Scale of 40 Chains to an Inch', x + a * 1.5, y - 8, 1.9, .32, align='middle')
    nx, ny = cx, 46.; p.line((nx, ny - 20), (nx, ny + 24), .24, .02); p.line((nx - 15, ny), (nx + 15, ny), .17, .02); [p.stroke([(nx, ny + 27), (nx + g * 2.6, ny + 17), (nx, ny + 19.5)], [.12, .3, .12], 235) for g in (1, -1)]; p.write('N', nx, ny + 30, 2.6, .5, .1, align='middle')
    for r in (9., 9.9): p.stroke([(nx + math.cos(t / 60 * math.tau) * r, ny + math.sin(t / 60 * math.tau) * r) for t in range(61)], .15, 220)
    for i in range(16): t = i / 16 * math.tau; r = 8.2 if i % 4 == 0 else 6. if i % 2 == 0 else 3.6; p.stroke([(nx, ny), (nx + math.cos(t) * r, ny + math.sin(t) * r)], [.34, .08], 215)
    wash = wash.filter(ImageFilter.GaussianBlur(ws * .20)); return ink.filter(ImageFilter.GaussianBlur(max(.5, s * .034))), wash


def save(n, sizes):
    big = max(sizes.values()); ink, wash = draw(n, big)
    for name, w in sizes.items():
        d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); i = ink if w == big else ink.resize((w, round(w * ink.height / ink.width)), Image.LANCZOS); i.save(os.path.join(d, f'plat_{n}_Ink.png'), optimize=w < 9000); k = min(w, wash.width); wash.resize((k, round(k * wash.height / wash.width)), Image.LANCZOS).save(os.path.join(d, f'plat_{n}_Wash.png'), optimize=True)
    print('DREW', n, ink.size)


if __name__ == '__main__':
    Image.MAX_IMAGE_PIXELS = None; a = sys.argv[1:]; which = [int(a[0])] if a else list(MAPS); sizes = {'test': int(a[1])} if len(a) > 1 else SIZES
    for n in which: save(n, sizes)
