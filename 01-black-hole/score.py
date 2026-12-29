"""Original score for film.py, synthesised from scratch and cut to the film's own marks.

    python 01-black-hole/score.py      writes out/film.wav, which engine.py adds to the film
"""
from pathlib import Path
import sys
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))     # engine.py, which film.py imports
from film import ALIGN, COLLAPSE, DIVE, DURATION, FLARE, REVEAL

SR = 48000
BEAT = (ALIGN - REVEAL) / 6          # the reveal, the ring and the flare all fall on the same grid
N = int(DURATION * SR)
T = np.arange(N) / SR
rng = np.random.default_rng(3)


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def curve(*points):
    t, v = zip(*points)
    return np.interp(T, t, v)


def add(bus, start, sound, gain, pan=0.0):
    i = int(start * SR)
    if i < 0:
        sound, i = sound[-i:], 0
    n = min(len(sound), N - i)
    if n > 0:
        bus[i:i + n, 0] += sound[:n] * gain * np.cos((pan + 1) * np.pi / 4)
        bus[i:i + n, 1] += sound[:n] * gain * np.sin((pan + 1) * np.pi / 4)


def organ(note, length, attack=.05, release=.5, bright=.5):
    """Pipe organ: a few detuned ranks of near-sine pipes, with a breath of air at the front."""
    t = np.arange(int((length + release) * SR)) / SR
    out = np.zeros_like(t)
    for ratio, level in ((.5, .35), (1, 1), (2, .55), (3, .22 * bright), (4, .30 * bright), (6, .12 * bright), (8, .10 * bright)):
        f = hz(note) * ratio
        if f < 9000:
            for cents in (-3, 3):
                out += level * .5 * np.sin(2 * np.pi * f * 2 ** (cents / 1200) * t + rng.uniform(0, 6.28))
    env = np.clip(t / attack, 0, 1) * np.clip((length + release - t) / release, 0, 1) ** 2
    return out * env


def bell(note, length=3.0):
    t = np.arange(int(length * SR)) / SR
    return sum(a * np.sin(2 * np.pi * hz(note) * r * t) * np.exp(-t * d)
               for r, a, d in ((1, 1, 1.6), (2.0, .4, 2.6), (3.01, .18, 4.5), (5.4, .06, 8)))


def noise(low, high, length):
    n = int(length * SR)
    f = np.fft.rfftfreq(n, 1 / SR)
    spec = np.fft.rfft(rng.normal(size=n)) * np.exp(-np.maximum(low - f, 0) / low * 6) * np.exp(-np.maximum(f - high, 0) / high * 3)
    x = np.fft.irfft(spec, n)
    return x / np.abs(x).max()


def impact(length=4.0):
    t = np.arange(int(length * SR)) / SR
    phase = 2 * np.pi * (34 * t + 46 * (1 - np.exp(-t * 7)) / 7)
    return np.sin(phase) * np.exp(-t * 1.1) + .35 * noise(60, 900, length) * np.exp(-t * 7)


CHORDS = [(50, 57, 62, 65), (46, 58, 62, 65), (53, 57, 60, 65), (48, 55, 60, 64)]     # Dm  Bb  F  C
FIGURE = [0, 2, 3, 2, 1, 2]                                                          # six eighths to a bar


def compose():
    wet, dry = np.zeros((N, 2)), np.zeros((N, 2))
    bar = 3 * BEAT
    first = REVEAL - 6 * bar                         # six bars before the reveal
    for k, start in enumerate(np.arange(.2, first + bar, BEAT * 1.5)):
        add(wet, start, bell([81, 77, 76, 74, 77][k % 5]), .10 + .012 * k, [-.4, .4][k % 2])
    for k in range(12):
        start, chord = first + k * bar, CHORDS[k % 4]
        if start >= COLLAPSE:
            break
        length = min(bar, COLLAPSE - start)
        ring = ALIGN - .05 <= start < ALIGN + bar - .05
        full = start >= REVEAL - .05 and not ring
        level = np.interp(start, [first, DIVE, REVEAL], [.045, .12, .21]) if start < REVEAL else .21
        if start >= FLARE - .05:
            level = .27
        if ring:
            # The ring: the floor drops away and only high, still voices are left.
            for note in chord[1:]:
                add(wet, start, organ(note + 24, length + .4, .5, 1.2, .1), .055, (note % 5 - 2) / 3)
        else:
            for i, note in enumerate(chord):
                add(wet, start, organ(note, length, .12, .7, .35 + .6 * full), level * (.8 if i else 1), (i - 1.5) / 4)
            add(dry, start, organ(chord[0] - 12, length, .08, .5, .15), level * 1.1)
            if full:
                add(wet, start, organ(chord[3] + 12, length, .1, .9, .8), level * .55, .2)
        for j in range(6):
            at = start + j * BEAT / 2
            if at < COLLAPSE:
                note = chord[FIGURE[j]] + (24 if ring else 12)
                add(wet, at, organ(note, BEAT * .36, .012, .28, .5), (.05 if ring else level * .52), .5 * np.sin(j * 2.1 + k))
    # Low bed of the hole itself, silent at the ring, wide open at the end.
    bed = curve((0, .05), (4, .07), (DIVE, .20), (REVEAL, .15), (ALIGN - .3, .13), (ALIGN, .02), (ALIGN + 1.6, .05),
                (FLARE, .22), (COLLAPSE, .24), (29.2, .0), (DURATION, 0))
    for f, pan in ((36.7, -.3), (36.95, .3), (73.4, 0)):
        add(dry, 0, np.sin(2 * np.pi * f * T) * bed, .6, pan)
    # The dive: wind that grows, crosses from left to right and lets go at the reveal.
    wind = noise(180, 2600, DURATION) * curve((0, 0), (10, 0), (DIVE, .20), (15, .15), (REVEAL, .0), (DURATION, 0))
    side = curve((0, -.8), (11, -.8), (15.5, .8), (DURATION, .8))
    dry += np.column_stack([wind * np.cos((side + 1) * np.pi / 4), wind * np.sin((side + 1) * np.pi / 4)])
    add(wet, REVEAL, impact(), .55)
    add(wet, ALIGN, bell(86, 4), .16)
    add(wet, ALIGN + .04, bell(93, 4), .08, .4)
    add(wet, FLARE, impact(), .65)
    # Tearing: sparks that thicken towards the flare.
    for at in ALIGN + 1.3 + (FLARE - ALIGN - 1.3) * rng.random(90) ** .6:
        add(wet, at, bell(rng.choice([86, 89, 93, 98]), .5), .018, rng.uniform(-.9, .9))
    # The fall: pitch sinks and speeds away, then nothing.
    n = int((29.25 - COLLAPSE) * SR)
    x = np.arange(n) / n
    sweep = sum(np.sin(2 * np.pi * np.cumsum(f * 2 ** (-2.6 * x ** 2)) / SR) for f in (146.8, 220, 293.7))
    add(wet, COLLAPSE, sweep * (1 - x ** 6) * (.35 + .65 * x), .13)
    add(dry, COLLAPSE, noise(120, 1800, n / SR) * x ** 3 * (1 - x ** 24), .32)
    return wet, dry


def reverb(x, seconds=3.6):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    out = np.empty_like(x)
    for c in range(2):
        tail = noise(150, 3800, seconds) * np.exp(-t * 1.9) * np.clip(t / .02, 0, 1)
        tail /= np.sqrt((tail ** 2).sum())
        out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], size) * np.fft.rfft(tail, size), size)[:len(x)]
    return out


def main():
    wet, dry = compose()
    mix = dry + wet * .62 + reverb(wet) * .60
    mix *= curve((0, 0), (.05, 1), (29.3, 1), (29.95, 0), (DURATION, 0))[:, None]
    mix = np.tanh(mix / np.percentile(np.abs(mix), 99.7) * .85)
    mix *= .89 / np.abs(mix).max()
    path = HERE / 'out' / 'film.wav'
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype('<i2').tobytes())
    print(path)


if __name__ == '__main__':
    main()
