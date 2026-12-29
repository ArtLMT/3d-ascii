"""An old brick of a phone: rows of text wrapped around a rounded slab, raised keys, and a dot-matrix screen."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine import CHARS, text_ids

HEIGHT, WIDE, DEEP = 5.2, 2.3, 1.02
LCD = 84, 48
SCREEN = -.74, .74, .70, 1.66          # x0, x1, y0, y1 on the front face
KEYPAD = [('1', '', -.66, -.52), ('2', 'abc', 0, -.60), ('3', 'def', .66, -.52),
          ('4', 'ghi', -.66, -.98), ('5', 'jkl', 0, -1.06), ('6', 'mno', .66, -.98),
          ('7', 'pqrs', -.66, -1.44), ('8', 'tuv', 0, -1.52), ('9', 'wxyz', .66, -1.44),
          ('*', '+', -.66, -1.90), ('0', '', 0, -1.98), ('#', '', .66, -1.90)]
BODY, PLATE, KEY, DARK = (.20, .30, .50), (.50, .56, .66), (.95, .97, 1.0), (.035, .045, .07)


def outline(v):
    """Half width and half depth at height fraction v in -1..1."""
    k = (1 - np.abs(v) ** 9) ** (1 / 5)
    return WIDE / 2 * k * (1 - .035 * np.cos(v * 3.0)), DEEP / 2 * (1 - np.abs(v) ** 7) ** (1 / 3) * (1 + .05 * v)


def ring(v, n=720):
    a = np.linspace(-np.pi, np.pi, n, endpoint=False)
    w, d = outline(v)
    c, s = np.sin(a), np.cos(a)
    return np.column_stack([np.sign(c) * np.abs(c) ** (2 / 4.2) * w, np.full(n, v * HEIGHT / 2), np.sign(s) * np.abs(s) ** (2 / 4.2) * d])


def front(x, y):
    """Depth of the front face, before keys."""
    v = np.clip(y / (HEIGHT / 2), -.999, .999)
    w, d = outline(v)
    return d * (1 - np.minimum(np.abs(x) / w, .999) ** 4.2) ** (1 / 4.2)


def buttons():
    """name, sub, x, y, half width, half height, how far it stands out"""
    out = [(a, b, x, y, .27, .165, .075) for a, b, x, y in KEYPAD]
    return out + [('-', '', 0, .24, .46, .125, .09), ('c', '', -.76, .10, .20, .115, .07), ('^', '', .76, .10, .20, .115, .07)]


def build(source, gh=.082):
    gw = gh * .62
    # Even spacing along the side profile, over the rounded ends too.
    v = np.sin(np.linspace(-np.pi / 2, np.pi / 2, 6000))
    w, d = outline(v)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(v * HEIGHT / 2), np.diff(d)))])
    rows = np.interp(np.arange(gh / 2, s[-1], gh * .94), s, v)
    keys = buttons()
    P, X, Y, C, G, Z, E = [], [], [], [], [], [], []
    seen = 0

    def add(p, x, y, c, g, size, e):
        P.append(p), X.append(x), Y.append(y), C.append(c), G.append(g), Z.append(np.broadcast_to(size, (len(p), 2))), E.append(e)

    for v0 in rows:
        loop = ring(v0)
        closed = np.vstack([loop, loop[:1]])
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
        n = max(int(arc[-1] / gw), 4)
        at = (np.arange(n) + .5) / n * arc[-1]
        p = np.column_stack([np.interp(at, arc, closed[:, k]) for k in range(3)])
        q = np.column_stack([np.interp((at + .02) % arc[-1], arc, closed[:, k]) for k in range(3)])
        x = q - p
        x /= np.linalg.norm(x, axis=1)[:, None] + 1e-9
        up, dn = ring(min(v0 + .002, .9999)), ring(max(v0 - .002, -.9999))
        dv = np.vstack([up - dn, (up - dn)[:1]])
        y = np.column_stack([np.interp(at, arc, dv[:, k]) for k in range(3)])
        y /= np.linalg.norm(y, axis=1)[:, None] + 1e-9
        face = (p[:, 2] > 0) & (np.abs(p[:, 0]) < WIDE / 2 - .06)
        col = np.tile(BODY, (n, 1)).astype(float)
        # The lighter plate: a shield that narrows below the screen and opens again around the keys.
        yy, xx = p[:, 1], np.abs(p[:, 0])
        half = .98 - .10 * np.exp(-((yy - .45) / .35) ** 2)
        plate = face & (xx < half) & (yy < 1.98) & (yy > -2.26 + .25 * (xx / .98) ** 2)
        rim = face & ~plate & (xx < half + .05) & (yy < 2.03) & (yy > -2.32 + .25 * (xx / .98) ** 2)
        col[plate] = PLATE
        col[rim] = DARK
        x0, x1, y0, y1 = SCREEN
        bezel = face & (xx < x1 + .13) & (yy > y0 - .12) & (yy < y1 + .13)
        col[bezel] = DARK
        keep = ~(face & (xx < x1 + .01) & (yy > y0) & (yy < y1))
        for _, _, kx, ky, kw, kh, _ in keys:
            r = ((p[:, 0] - kx) / kw) ** 2 + ((yy - ky) / kh) ** 2
            col[face & (r < 1.75)] = DARK
            keep &= ~(face & (r < .72))
        # Earpiece: three short slots.
        slot = face & (np.abs(yy - 2.22) < .042) & (xx < .27)
        col[slot] = DARK
        add(p[keep], x[keep], y[keep], col[keep], text_ids(n, source, seen)[keep], (gw / 2, gh / 2), np.zeros(keep.sum()))
        seen += n
    # Keys: little domes of finer text.
    kg = .050
    for name, sub, kx, ky, kw, kh, high in keys:
        gy, gx = np.meshgrid(np.arange(-kh, kh + kg / 2, kg * .94), np.arange(-kw, kw, kg * .62), indexing='ij')
        r = np.abs(gx / kw) ** 2.4 + np.abs(gy / kh) ** 2.4
        ok = (r < 1) & (np.abs(gy) < .93 * kh)
        gx, gy, r = gx[ok], gy[ok], r[ok]
        z = front(gx + kx, gy + ky) - .02 + high * (1 - r) ** .45
        slope = high * 1.1 * (1 - r + .06) ** -.3
        sx, sy = -slope * gx / kw ** 2, -slope * gy / kh ** 2
        x = np.column_stack([np.ones_like(gx), np.zeros_like(gx), sx])
        y = np.column_stack([np.zeros_like(gx), np.ones_like(gx), sy])
        x /= np.linalg.norm(x, axis=1)[:, None]
        y /= np.linalg.norm(y, axis=1)[:, None]
        tint = (.30, .52, .95) if name == '-' else KEY
        add(np.column_stack([gx + kx, gy + ky, z]), x, y, np.tile(tint, (len(gx), 1)) * (.62 if name != '-' else .8),
            text_ids(len(gx), source, seen), (kg * .31, kg / 2), np.zeros(len(gx)))
        seen += len(gx)
        marks = [(name, kx - (.07 if sub else 0), ky + .005, .115)] if name not in '-' else []
        marks += [(c, kx + .055 + .05 * i, ky - .025, .040) for i, c in enumerate(sub)]
        for c, x0, y0, size in marks:
            z = float(front(np.array(x0), np.array(y0))) + high + .03
            add(np.array([[x0, y0, z]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), np.array([[.02, .05, .16]]),
                np.array([CHARS.index(c)], 'f'), (size * .62, size), np.array([-1.]))
    return dict(pos=np.concatenate(P), ex=np.concatenate(X), ey=np.concatenate(Y), col=np.concatenate(C),
                glyph=np.concatenate(G), half=np.concatenate(Z), mark=np.concatenate(E))


def pixels():
    """The screen: one glyph for each of the 84 x 48 dots."""
    x0, x1, y0, y1 = SCREEN
    i, j = np.meshgrid(np.arange(LCD[0]), np.arange(LCD[1]))
    i, j = i.ravel(), j.ravel()
    x, y = x0 + (i + .5) / LCD[0] * (x1 - x0), y1 - (j + .5) / LCD[1] * (y1 - y0)
    return dict(pos=np.column_stack([x, y, np.full(len(x), DEEP / 2 + .012)]), cell=np.column_stack([i, j]),
                glyph=np.array([CHARS.index(c) for c in '#%8@&'], 'f')[(i * 7 + j * 3) % 5])


PEN = ImageFont.load_default_imagefont()
# Bold 7 x 9 letters, one binary row per line.
BOLD = {'0': '3E63636363636363' + '3E', '2': '3E63030306' + '0C18307F', '4': '060E1E36667F060606', '3': '3E63030' + '31E0303633E', '8': '3E6363633E6363633E', '-': '00000000' + '3E00000000',
        ':': '000C0C0000000C0C00', '1': '0C1C3C0C0C0C0C0C3F', 'M': '63777F6B6363636363', 'I': '3F0C0C0C0C0C0C0C3F', 'S': '3E6360603E0303633E',
        'E': '7F6060607C6060607F', 'D': '7C66636363636366' + '7C', 'C': '3E636060606060633E', 'A': '1C3663637F63636363',
        'L': '6060606060606060' + '7F', 'R': '7E6363637E6C666363', 'T': '3F0C0C0C0C0C0C0C0C', 'H': '636363637F63636363'}
CORNERS = [(8, 38), (8, 14), (30, 14), (30, 30), (54, 30), (54, 12), (74, 12), (74, 38)]


def trail():
    """Every cell the snake visits, two dots apart."""
    path = []
    for (ax, ay), (bx, by) in zip(CORNERS, CORNERS[1:] + CORNERS[:1]):
        n = (abs(bx - ax) + abs(by - ay)) // 2
        path += [(ax + (bx - ax) * i // n, ay + (by - ay) * i // n) for i in range(n)]
    return path


TRAIL = trail()


def screen(t, slam, boom, call):
    """What the phone thinks is happening. True means a dark dot."""
    im = Image.new('1', LCD)
    d = ImageDraw.Draw(im)

    def bold(x, y, s, ink=1):
        for i, c in enumerate(s):
            for j in range(9 if c != ' ' else 0):
                bits = int(BOLD[c][2 * j:2 * j + 2], 16)
                for k in range(7):
                    if bits >> (6 - k) & 1:
                        d.point((x + i * 8 + k, y + j), fill=ink)

    def bars():
        for i in range(5):
            d.rectangle((1, 40 - i * 7, 2 + i, 44 - i * 7), fill=1)
            d.rectangle((81 - i, 40 - i * 7, 82, 44 - i * 7), fill=1)

    if t < slam + 1.6:
        bars()
        bold(22, 18, '12:00')
    elif t < boom + .6:
        d.rectangle((0, 9, 83, 47), outline=1)
        steps = (t - slam) * 11
        length = 30 + 2 * int(steps / 9)
        head = int(steps)
        d.text((1, -2), f'{int(steps / 9) * 7:04d}', font=PEN, fill=1)
        for i in range(length):
            x, y = TRAIL[(head - i) % len(TRAIL)]
            d.rectangle((x, y, x + 1, y + 1), fill=1)
            nx, ny = TRAIL[(head - i - 1) % len(TRAIL)]
            if i < length - 1:
                d.rectangle((min(x, nx), min(y, ny), max(x, nx) + 1, max(y, ny) + 1), fill=1)
        x, y = TRAIL[(int(steps / 9) * 9 + 12) % len(TRAIL)]
        if int(t * 5) % 2:
            d.rectangle((x, y, x + 1, y + 1), fill=1)
    elif t < call:
        bars()
        bold(22, 18, '12:01')
    else:
        bold(10, 2, '1 MISSED')
        bold(10, 14, 'CALL')
        if t > call + 1.3:              # who rang
            d.rectangle((0, 29, 83, 44), fill=1)
            bold(2, 32, 'EARTH-1438', 0)
    return np.asarray(im)
