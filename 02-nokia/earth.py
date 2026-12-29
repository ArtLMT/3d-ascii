"""A globe made of rows of text. The coastlines are drawn by hand as (longitude, latitude) outlines."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine import text_ids

LAND = [
    # Africa
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-6, 35), (0, 36), (10, 37), (11, 33), (20, 31), (25, 32), (32, 31),
     (35, 27), (37, 21), (39, 16), (43, 12), (51, 12), (47, 5), (41, -2), (39, -7), (41, -15), (35, -20), (35, -25),
     (32, -29), (27, -34), (19, -35), (15, -27), (12, -18), (13, -9), (9, -1), (9, 4), (4, 6), (-4, 5), (-8, 4), (-13, 9)],
    [(49, -12), (50, -16), (47, -25), (44, -23), (44, -17)],
    # Europe and Asia
    [(-9, 37), (-9, 43), (-2, 43), (-1, 46), (-5, 48), (2, 51), (8, 54), (8, 57), (11, 56), (12, 54), (20, 55), (24, 59),
     (30, 60), (22, 60), (22, 63), (25, 65), (21, 65), (17, 61), (18, 59), (15, 56), (12, 57), (10, 59), (6, 58), (5, 61),
     (12, 66), (18, 70), (26, 71), (40, 67), (34, 66), (40, 64), (45, 68), (60, 69), (69, 73), (80, 73), (88, 75),
     (104, 78), (113, 74), (130, 71), (140, 73), (160, 70), (178, 69), (180, 65), (177, 62), (163, 60), (162, 56),
     (156, 51), (156, 57), (163, 62), (150, 59), (137, 54), (141, 52), (139, 47), (131, 43), (127, 39), (129, 36),
     (126, 34), (125, 39), (121, 40), (118, 38), (122, 37), (119, 34), (122, 30), (119, 25), (113, 22), (108, 21),
     (106, 18), (109, 13), (107, 10), (105, 9), (102, 13), (100, 13), (100, 8), (103, 2), (101, 3), (98, 9), (97, 16),
     (94, 17), (91, 22), (87, 21), (80, 15), (80, 12), (77, 8), (73, 17), (72, 21), (67, 25), (57, 26), (56, 24),
     (59, 22), (55, 17), (44, 13), (39, 21), (35, 28), (34, 31), (36, 36), (30, 36), (27, 38), (29, 41), (41, 41),
     (37, 45), (39, 47), (33, 46), (30, 45), (28, 42), (23, 40), (23, 37), (21, 38), (19, 42), (13, 45), (18, 40),
     (16, 38), (15, 40), (10, 43), (4, 43), (0, 40), (-2, 37), (-6, 36)],
    [(-5, 50), (1, 51), (0, 53), (-2, 56), (-3, 58), (-6, 58), (-5, 55), (-3, 54), (-5, 52)],
    [(-10, 52), (-6, 52), (-6, 55), (-10, 54)],
    [(-24, 65), (-14, 65), (-18, 63), (-23, 64)],
    [(130, 32), (135, 34), (140, 35), (142, 40), (145, 43), (142, 45), (140, 42), (137, 37), (131, 34)],
    [(95, 5), (104, -2), (106, -6), (102, -4)], [(106, -6), (114, -7), (114, -9), (106, -8)],
    [(109, 2), (117, 7), (119, 5), (116, -4), (110, -3)], [(119, 1), (125, 1), (121, -1), (123, -5), (120, -5)],
    [(120, 18), (122, 18), (124, 12), (126, 7), (122, 7), (120, 13)],
    [(131, -1), (141, -3), (150, -10), (143, -9), (138, -8), (133, -4)], [(80, 9), (82, 7), (80, 6)],
    [(121, 25), (122, 24), (121, 22), (120, 23)], [(109, 20), (111, 20), (110, 18)],
    # Australia and New Zealand
    [(114, -22), (122, -18), (126, -14), (130, -12), (136, -12), (136, -16), (140, -18), (142, -11), (146, -19),
     (153, -26), (151, -34), (147, -38), (141, -38), (136, -34), (131, -31), (124, -33), (115, -34)],
    [(145, -41), (148, -41), (147, -44)], [(173, -35), (178, -38), (175, -41), (174, -38)],
    [(173, -41), (171, -46), (167, -46), (171, -42)],
    # The Americas
    [(-168, 66), (-156, 71), (-135, 69), (-115, 69), (-95, 72), (-94, 68), (-85, 69), (-82, 67), (-94, 61), (-92, 57),
     (-82, 55), (-80, 51), (-78, 58), (-73, 62), (-65, 59), (-56, 53), (-60, 50), (-66, 50), (-61, 46), (-70, 43),
     (-74, 40), (-76, 35), (-81, 31), (-80, 25), (-83, 29), (-90, 30), (-97, 27), (-97, 21), (-94, 18), (-91, 19),
     (-87, 21), (-89, 16), (-83, 15), (-83, 10), (-78, 9), (-80, 7), (-85, 10), (-94, 16), (-105, 20), (-112, 29),
     (-114, 31), (-110, 23), (-117, 33), (-124, 40), (-124, 48), (-134, 57), (-150, 60), (-162, 55), (-158, 59), (-166, 61)],
    [(-78, 9), (-72, 12), (-62, 10), (-51, 4), (-50, 0), (-35, -6), (-39, -16), (-41, -22), (-48, -27), (-54, -34),
     (-58, -38), (-65, -42), (-68, -50), (-66, -55), (-73, -52), (-74, -43), (-71, -30), (-70, -18), (-77, -12), (-81, -5), (-78, 2)],
    [(-85, 22), (-77, 21), (-75, 20), (-78, 21)], [(-73, 20), (-68, 19), (-72, 18)],
    [(-73, 78), (-60, 82), (-30, 83), (-20, 77), (-22, 70), (-42, 60), (-52, 65), (-55, 70)],
    [(-120, 71), (-105, 73), (-105, 69), (-117, 69)], [(-90, 73), (-72, 71), (-62, 66), (-72, 63), (-74, 68)],
    [(-90, 80), (-65, 82), (-80, 76)], [(-125, 75), (-95, 76), (-100, 73), (-120, 73)],
]
MAP = 2048, 1024


def land_map():
    im = Image.new('L', MAP)
    pen = ImageDraw.Draw(im)
    for shape in LAND:
        pen.polygon([((x + 180) / 360 * MAP[0], (90 - y) / 180 * MAP[1]) for x, y in shape], fill=255)
    m = np.asarray(im) > 0
    lon = np.linspace(0, 2 * np.pi, MAP[0])
    ice = -69 - 4 * np.sin(lon * 2 + 1) - 2 * np.sin(lon * 5) - np.sin(lon * 11)
    lat = np.linspace(90, -90, MAP[1])[:, None]
    return m | (lat < ice)


# Mountain chains: height, half width in degrees, then (longitude, latitude) along the crest.
RIDGES = [
    (1.0, 3.2, [(70, 37), (76, 35), (82, 30), (88, 28), (95, 29), (99, 27)]), (.75, 4.5, [(80, 35), (90, 34), (98, 34)]),
    (.8, 1.8, [(70, 40), (78, 42), (86, 43)]), (.6, 2.2, [(87, 49), (95, 51), (105, 52), (118, 56), (130, 59), (143, 64)]),
    (.8, 1.7, [(6, 44), (7.5, 46), (11, 47), (15, 47)]), (.5, 1.2, [(-1, 42.7), (2, 42.5)]), (.4, 1.2, [(19, 49), (24, 48), (26, 45.5)]),
    (.4, 1.2, [(9, 44), (13, 42.5), (16, 40)]), (.45, 1.3, [(15, 44.5), (19, 42.5), (22, 39)]), (.6, 1.6, [(-7, 31.5), (-3, 33), (3, 35), (8, 35.5)]),
    (.7, 1.3, [(39, 43.5), (44, 42.5), (48, 41)]), (.6, 2.0, [(30, 37), (37, 38), (43, 38), (48, 34), (54, 29), (58, 27)]),
    (.55, 1.8, [(6, 60), (9, 62), (14, 66), (19, 69)]), (.4, 1.5, [(59, 52), (59, 58), (62, 66)]), (.45, 2.2, [(38, 20), (43, 15), (45, 13)]),
    (.75, 2.8, [(38, 14), (39, 10), (37, 7)]), (.65, 1.8, [(37, 0), (37, -3), (34, -9), (35, -15)]), (.6, 1.6, [(30, 1), (29, -3), (30, -7)]),
    (.6, 1.8, [(31, -24), (30, -28), (28, -31), (24, -32.5), (20, -33)]), (.4, 2.0, [(16, -23), (15, -18), (14, -13)]), (.35, 1.5, [(47, -15), (46.5, -22)]),
    (.45, 2.0, [(5, 23), (9, 25)]), (.4, 1.6, [(17, 21), (19, 20)]), (.35, 1.3, [(74, 19), (76, 12)]), (.5, 2.4, [(98, 24), (103, 23), (106, 17)]),
    (.7, 3.2, [(-150, 63), (-138, 61), (-128, 55), (-119, 51), (-113, 46), (-107, 40), (-106, 35)]), (.45, 1.5, [(-122, 47), (-121, 41), (-118, 36)]),
    (.55, 2.4, [(-108, 28), (-104, 22), (-98, 18), (-91, 15)]), (.3, 1.6, [(-84, 35), (-78, 40), (-71, 44)]),
    (1.0, 2.0, [(-73, 9), (-76, 3), (-78, -3), (-76, -10), (-70, -16), (-68, -22), (-70, -30), (-71, -38), (-73, -47)]),
    (.35, 2.4, [(-44, -18), (-45, -23)]), (.35, 1.8, [(147, -18), (151, -28), (148, -36)]), (.6, 1.2, [(168, -45), (172, -42)]), (.6, 1.4, [(134, -3), (140, -4.5), (146, -7)]),
    (.45, 1.0, [(137, 36), (140, 39)])]
# Soft patches of climate: longitude, latitude, half width, half height.
DRY = [(-6, 23, 13, 8), (12, 24, 14, 8), (27, 24, 10, 8), (47, 23, 10, 8), (57, 32, 9, 5), (71, 27, 4, 4), (84, 40, 9, 3.5), (104, 43, 11, 4),
       (62, 43, 11, 5), (131, -25, 13, 7), (19, -24, 6, 7), (22, -31, 4, 2), (-112, 34, 7, 7), (-70, -23, 3, 7), (-69, -44, 3, 7), (46, 7, 5, 4)]
WET = [(-62, -5, 15, 8), (20, 0, 11, 6), (110, 2, 24, 10), (-4, 6, 9, 3), (95, 20, 5, 8), (-86, 13, 6, 5), (142, -5, 9, 4)]


def direction(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], -1)


def noise(p, seed=0):
    """Smooth random values in 0..1 at points in space."""
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    table = np.random.default_rng(seed).random((64, 64, 64), 'f')
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                out = out + w * table[(i[:, 0] + a) % 64, (i[:, 1] + b) % 64, (i[:, 2] + c) % 64]
    return out


def crest():
    pts = []
    for high, wide, line in RIDGES:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            n = max(int(np.hypot(bx - ax, by - ay) / 1.2), 1)
            for k in np.arange(n + 1) / n:
                pts.append([ax + (bx - ax) * k, ay + (by - ay) * k, high, np.radians(wide)])
    pts = np.array(pts)
    return direction(pts[:, 0], pts[:, 1]), pts[:, 2], pts[:, 3]


def height(G, chain):
    """0 at sea level, about 1 on the highest peaks."""
    at, high, wide = chain
    range_ = np.concatenate([(high * np.exp(-(2 - 2 * np.clip(g @ at.T, -1, 1)) / wide ** 2)).max(1) for g in np.array_split(G, 12)])
    ridged = 1 - np.abs(2 * noise(G * 26, 1) - 1)
    fine = 1 - np.abs(2 * noise(G * 58, 2) - 1)
    return range_ * (.30 + .50 * ridged ** 1.5 + .35 * fine) + .10 * noise(G * 11, 3) + .06 * fine


def patches(lon, lat, spots):
    d = [((lon - x + 180) % 360 - 180) ** 2 / w ** 2 + (lat - y) ** 2 / h ** 2 for x, y, w, h in spots]
    return np.clip(1.6 * np.exp(-.8 * np.min(d, axis=0)), 0, 1)


def surface(G, east, north, land, soft):
    """What the ground looks like: is it land, how close is the shore, colour, height and slope."""
    lat = np.degrees(np.arcsin(np.clip(G[:, 1], -1, 1)))
    lon = np.degrees(np.arctan2(G[:, 0], G[:, 2]))
    # The outlines are coarse, so a little noise makes the shore ragged.
    lo = lon + 1.7 * (noise(G * 38, 4) - .5) + .8 * (noise(G * 90, 5) - .5)
    la = lat + 1.7 * (noise(G * 38, 6) - .5) + .8 * (noise(G * 90, 7) - .5)
    px = ((lo + 180) / 360 * MAP[0]).astype(int) % MAP[0]
    py = np.clip((90 - la) / 180 * MAP[1], 0, MAP[1] - 1).astype(int)
    on, shore = land[py, px].astype(float), soft[py, px]
    chain = crest()
    h = height(G, chain)
    step = .012
    slope = [(height((G + v * step) / np.linalg.norm(G + v * step, axis=1)[:, None], chain) - h) / step for v in (east, north)]
    grain = noise(G * 16, 8)
    dry, wet = patches(lon + 6 * (grain - .5), lat + 6 * (grain - .5), DRY), patches(lon, lat, WET)
    cold = np.abs(lat) + 7 * (grain - .5)

    def mix(a, b, k):
        return a + (np.asarray(b) - a) * np.clip(k, 0, 1)[:, None]

    c = np.tile([.24, .44, .13], (len(G), 1)) * (.75 + .5 * grain)[:, None]
    c = mix(c, [.55, .50, .22], (noise(G * 8, 9) - .45) * 2.2 * (1 - wet))
    c = mix(c, [.06, .30, .09], wet)
    c = mix(c, [.10, .27, .15], (cold - 46) / 8)
    c = mix(c, [.88, .62, .33], dry)
    c = mix(c, [.80, .43, .21], dry * (noise(G * 13, 10) - .45) * 2.5)
    c = mix(c, [.40, .37, .30], (cold - 62) / 7)
    c = mix(c, [.42, .32, .24], (h - .30) * 3.2)
    snow = np.maximum((h - .66 + .006 * np.maximum(cold - 25, 0)) * 4.5 * (h > .25), (cold - 72) / 5)
    snow = np.maximum(snow, patches(lon, lat, [(-42, 73, 15, 9)]) * 2 - .6)
    snow = np.maximum(snow, (-lat - 62) / 3)
    c = mix(c, [1.05, 1.12, 1.22], snow)
    # Sea ice near the poles.
    ice = np.clip((np.abs(lat) - 76 + 10 * (noise(G * 20, 11) - .5)) / 3, 0, 1) * (1 - on)
    c = np.where(on[:, None] > 0, c, [.80, .90, 1.0])
    return np.maximum(on, ice), shore, c, h * on, slope[0] * on, slope[1] * on


def globe(rng, source, R, contact, facing, side, plates=46):
    """One row per glyph. `contact` (longitude, latitude) is the place that touches the phone, `facing` the compass bearing
    that starts out towards the lens, `side` is 1 for the upper world. Letters are finest around the contact.
    Plates are Voronoi cells with a wobbly border; `edge` is the distance to that border."""
    land = land_map()
    soft = np.asarray(Image.fromarray((land * 255).astype('u1')).filter(ImageFilter.GaussianBlur(9)), float) / 255
    c = direction(*contact)
    e0 = np.cross([0, 1, 0], c)
    e0 /= np.linalg.norm(e0)
    f0 = np.cross(c, e0) * np.cos(np.radians(facing)) + e0 * np.sin(np.radians(facing))
    axes = np.stack([np.cross(-side * c, f0), -side * c, f0])
    seeds = rng.normal(size=(plates, 3))
    seeds /= np.linalg.norm(seeds, axis=1)[:, None]
    parts, seen, row, away = [], 0, 0, .012
    while away < np.pi - .01:
        x = np.clip((away - .45) / .9, 0, 1)
        gh = .056 + .054 * x * x * (3 - 2 * x)
        lat = -side * (np.pi / 2 - away)
        n = max(int(2 * np.pi * np.cos(lat) * R / (gh * .62)), 3)
        lon = np.arange(n) / n * 2 * np.pi - np.pi
        N = np.column_stack([np.cos(lat) * np.sin(lon), np.full(n, np.sin(lat)), np.cos(lat) * np.cos(lon)])
        east = np.column_stack([np.cos(lon), np.zeros(n), -np.sin(lon)])
        parts.append(np.column_stack([N, east, np.full(n, gh), np.full(n, rng.random()), rng.random(n),
                                      text_ids(n, source, seen), np.arange(n), np.full(n, row)]))
        seen, row, away = seen + n, row + 1, away + gh * .94 / R
    m = np.concatenate(parts)
    N = m[:, :3]
    on, shore, colour, high, sx, sy = surface(N @ axes, m[:, 3:6] @ axes, np.cross(N, m[:, 3:6]) @ axes, land, soft)
    warp = N + .07 * np.sin(N[:, [1, 2, 0]] * 9 + 1) + .035 * np.sin(N[:, [2, 0, 1]] * 23) + .02 * np.sin(N[:, [1, 2, 0]] * 47)
    d = np.linalg.norm(warp[:, None] - seeds[None], axis=2) if len(m) < 60000 else np.concatenate(
        [np.linalg.norm(w[:, None] - seeds[None], axis=2) for w in np.array_split(warp, 8)])
    near = np.argsort(d, axis=1)[:, :2]
    i = np.arange(len(m))
    edge = d[i, near[:, 1]] - d[i, near[:, 0]]
    # A second, finer break. Seeds come in clumps, so the pieces differ a lot in size.
    clump = rng.normal(size=(60, 3))
    bits = np.concatenate([clump, clump[rng.integers(0, 60, 170)] + rng.normal(0, .22, (170, 3))])
    bits /= np.linalg.norm(bits, axis=1)[:, None]
    dot = N @ bits.T
    two = np.argpartition(-dot, 2, axis=1)[:, :2]
    pair = np.linalg.norm(N[:, None] - bits[two], axis=2)
    first = two[i, pair.argmin(1)]
    ratio = pair.min(1) / pair.max(1)
    size = np.sqrt(np.bincount(first, minlength=len(bits)) / len(N) * 4)
    # Cities: tight clusters on land.
    town = np.exp(3.2 * (np.sin(N[:, 0] * 31 + 2 * np.sin(N[:, 1] * 17)) * np.sin(N[:, 1] * 37 + 1) * np.sin(N[:, 2] * 29 + 2)))
    town = np.minimum(town / 8, 1.5) * (colour[:, 2] < .5) * (high < .45)
    return dict(n=N, east=m[:, 3:6], ground=np.column_stack([on, shore, edge, town]), colour=colour,
                relief=np.column_stack([high, sx, sy]), seed=m[:, 7:9], text=m[:, 9:12], size=m[:, 6], plate=seeds[near[:, 0]],
                pseed=rng.random((plates, 3))[near[:, 0]], chunk=bits[first], cseed=rng.random((len(bits), 3))[first],
                crack=np.column_stack([ratio, size[first]]))
