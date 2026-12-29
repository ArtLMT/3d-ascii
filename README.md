# 3D ASCII films

Vertical short films where every character is a real particle in 3D space. There is no ASCII filter over a video: each letter has its own position, its own flight path and its own landing time. The text on screen is the source code of the scene itself.

| Episode | | Length |
|---|---|---|
| [01-black-hole](01-black-hole) | A black hole assembled from its own code, then a planet falls in | 30 s |
| [02-nokia](02-nokia) | Two Earths collide with a phone in between | 30 s, no soundtrack yet |

**New here? Start with the [tutorial](TUTORIAL.md).** It is written for people who have never coded: install Python, copy a few commands, then change the words, shape and colours to make your own film.

![A black hole made of lines of code](01-black-hole/preview.jpg)

![Two Earths made of text stopped by a phone](02-nokia/preview.jpg)

## Run it

You need Python 3.10 or newer and a graphics card with OpenGL 3.3. Integrated graphics are enough for the tutorial scene. `02-nokia` draws about 900,000 characters and is much heavier.

```
pip install -r requirements.txt
python 01-black-hole/score.py
python engine.py 01-black-hole
```

The first script writes the soundtrack, the second renders the film to `01-black-hole/out/film.mp4`. It is 1080x1920 at 60 fps and takes a few minutes.

To look before you render:

```
python engine.py 01-black-hole still 21.4     one full-size frame
python engine.py 01-black-hole motion 13      eight frames, 0.1 s apart
python engine.py 01-black-hole check          the whole film on one sheet
```

Tested on Windows 11. On Linux and macOS the engine looks for DejaVu, Liberation or Menlo as the font, but those are untested.

## How it works

- `00-first-scene/film.py` is the smallest complete scene, a donut in one file with its settings at the top. Copy it to start your own.
- `engine.py` draws the characters, adds the glow, moves the camera along a smooth path and writes the MP4. All episodes share it.
- `01-black-hole/blackhole.py` holds the scene. For every frame it traces about a thousand light rays around the hole, then uses them to place each character where the eye would see it. The arch above the hole and the blue ring come out of that calculation. Nothing is drawn by hand.
- `02-nokia/earth.py` and `phone.py` build the two worlds and the phone, `film.py` tells the story.
- `01-black-hole/film.py` is the storyboard: camera keys, the planet and the timing. Start here if you want to change something.
- `01-black-hole/score.py` synthesises the music from scratch and follows the same timing.

Try changing `KEYS` in `01-black-hole/film.py`. Each row is time, distance, height, angle, roll and lift.

## License

[MIT](LICENSE). Use it, change it, share what you make.
