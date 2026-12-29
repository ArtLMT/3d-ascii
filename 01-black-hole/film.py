"""The 30 second cut.

 0- 4  One line of code bends around something that cannot be seen.
 4-10  More lines arrive, inner rows first, and settle into a disk seen edge-on.
10-15  Dive: the camera skims the disk while the text races underneath.
15-19  Pull back and rise: the whole of Gargantua.
19-23  A blue world comes down behind the hole and is bent into a ring.
23-27  It is torn into threads that feed the disk. The disk flares.
27-30  Everything falls in. Black.
"""
from types import SimpleNamespace

import numpy as np

import blackhole
from engine import spline

DURATION = 30.0
DIVE, REVEAL, ALIGN, FLARE, COLLAPSE = 13.4, 17.0, 21.4, 25.8, 27.5     # score.py hits the same marks

# Azimuth runs against the spin of the disk, so the text rushes past instead of keeping pace.
#        t     dist  incl  azim  roll   lift(px)
KEYS = [(0.0,  15.0,  1.8,    0,    8,    0),
        (4.0,  18.0,  1.6,  -12,    5,    0),
        (8.0,  19.0,  2.2,  -29,   -3,    0),
        (11.0, 12.0,  3.2,  -52,   -8,   20),
        (13.2,  8.8,  4.2,  -84,   -3,   70),
        (15.0,  9.2,  5.4, -120,    6,   60),
        (17.2, 15.5, 11.0, -146,    3,    0),
        (19.5, 21.5, 13.0, -160,   -5,  -60),
        (22.5, 21.5,  9.0, -172,  -11,  -40),
        (26.0, 16.5,  6.5, -190,  -16,    0),
        (30.0, 13.5,  4.5, -206,  -19,    0)]


def centre(t):
    """Drops from the top of the frame, sits exactly behind the hole at ALIGN, comes out below and falls in."""
    _, inc, az, *_ = spline(KEYS, t)
    s = t - ALIGN
    drop = -17 * s if s < 0 else -24 * np.tanh(s * 17 / 24)
    fall = np.clip((s - .5) / 3.2, 0, 1)
    r = 27 - 15 * fall * fall * (3 - 2 * fall)
    el, a = np.radians(drop - inc), np.radians(az + 180 + 2.5 * s)
    return r * np.cos(el) * np.cos(a), r * np.cos(el) * np.sin(a), r * np.sin(el)


def heat(t):
    return float(np.exp(-((t - FLARE) / (1.0 if t < FLARE else 1.6)) ** 2))


FILM = SimpleNamespace(arrive=(-1.6, 7.4), stagger=.5, collapse=COLLAPSE, flight=2.6, scatter=.38, keys=KEYS, heat=heat,
                       planet=SimpleNamespace(centre=centre, size=3.0, tear=(22.7, 24.7), enter=17.6, align=ALIGN))


def make(engine):
    return blackhole.make(engine, FILM)
