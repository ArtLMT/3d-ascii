# Tutorial: make your own 3D ASCII film

You will install the engine, render a donut made of letters, then turn it into something of your own. You write everything by hand and no AI tool is needed. Knowing what a Python variable and a function are is enough for steps 1 to 6. Step 7 adds a little maths, step 8 is optional.

![The donut you are about to make](00-first-scene/preview.jpg)

## 1. What you need

- A computer with a graphics card that supports OpenGL 3.3. Integrated graphics are enough for the donut.
- [Python](https://www.python.org/downloads/) 3.10 or newer. On Windows, tick **Add python.exe to PATH** in the installer.
- A text editor. [VS Code](https://code.visualstudio.com/) is a good free one, Notepad works too.

You do not need Blender, a video editor or a separate copy of ffmpeg. This has been tested on Windows 11 only.

## 2. Get the files

On the [GitHub page](https://github.com/ArtLMT/3d-ascii), press **Code**, then **Download ZIP**, and unzip it. If you use Git:

```
git clone https://github.com/ArtLMT/3d-ascii.git
```

Open a terminal **in the folder that contains `engine.py`**. On Windows, open that folder in File Explorer, click the address bar, type `powershell` and press Enter.

## 3. Install

```
python -m pip install -r requirements.txt
```

This installs four libraries: `numpy` for the maths, `moderngl` to talk to the graphics card, `Pillow` for fonts and images, and `imageio-ffmpeg` to write the video.

If Windows says `python` is not found, use `py` instead of `python` in every command here. On macOS and Linux it is usually `python3`.

## 4. Render the first scene

```
python engine.py 00-first-scene still 5.2
```

Open `00-first-scene/out/film-still.png`. That is the frame at 5.2 seconds. There are four commands, from fastest to slowest:

| Command | What you get, in the `out` folder |
|---|---|
| `python engine.py 00-first-scene still 5.2` | One full-size frame: `film-still.png` |
| `python engine.py 00-first-scene motion 1` | Eight frames, 0.1 s apart, from second 1: `film-motion.jpg` |
| `python engine.py 00-first-scene check` | The whole film on one sheet: `film-check.jpg` |
| `python engine.py 00-first-scene` | The video: `film.mp4` |

Work with `still` and `check`. Render the video when you are happy with them. Every run replaces the previous file of the same name.

## 5. Make a copy and change numbers

Copy the folder `00-first-scene` and call the copy `my-scene`. Open `my-scene/film.py`. Change one thing, save, then run:

```
python engine.py my-scene check
```

Section 1 of the file holds the easy ones:

| Change | Try | What happens |
|---|---|---|
| `LETTER = .10` | `.20` | Fewer, bigger letters |
| `ARRIVE = 3.5` | `1.0` | The donut builds much faster |
| `LEAVE = 7.0` | `99` | The letters never let go |
| `DURATION = 9.0` | `6.0` | A shorter film |

**Colour.** In `colour(p)`, the two groups of three numbers are red, green and blue. `(1.0, .30, .55)` is the pink icing. Change it to `(.30, .80, 1.0)` for blue. Numbers above 1 glow more.

**Text.** The letters come from the source code of the scene. To use your own words, find this line in `make`:

```python
source = Path(__file__).read_text(encoding='utf-8')
```

and replace it with:

```python
source = 'HELLO*WORLD*'
```

The text repeats until the shape is covered. Spaces are removed, and only plain keyboard characters are drawn: no accents and no emoji.

## 6. Move the camera

The camera follows the table `KEYS`. Each row is one moment, and the engine moves smoothly from row to row.

```python
#        time  distance  height  angle  roll
KEYS = [(0.0,  17.0,     20,     -50,   -8),
        (3.5,  13.0,     34,     -10,    4),
```

- **time**: seconds. Rows must be in order, and the last one should match `DURATION`.
- **distance**: how far away the camera is. Smaller is closer. The donut is about 6 units wide.
- **height**: degrees above the horizon. 0 looks from the side, 80 almost straight down.
- **angle**: degrees around the shape. 360 is a full circle.
- **roll**: tilts the picture.

Keep every distance above 4 here, or the camera ends up inside the donut.

## 7. Make your own shape

A shape is one function. It gets two numbers from 0 to 1 and returns a point in space:

- `u` goes once around a line of text.
- `v` goes from the lowest line to the highest.
- The point is `[x, y, z]`: x is right, y is up, z is towards you.

Everything else is worked out for you: how many letters fit, which way each one faces and when it flies in.

A ball. Replace the whole `shape` function with this:

```python
def shape(u, v):
    a, b = 2 * np.pi * u, np.pi * (v - .5)
    r = 2.6 * np.cos(b)
    return np.stack([r * np.sin(a), 2.6 * np.sin(b), r * np.cos(a)], axis=-1)
```

A vase:

```python
def shape(u, v):
    a = 2 * np.pi * u
    r = 1.3 + .6 * np.sin(5 * v)
    return np.stack([r * np.sin(a), 5 * (v - .5), r * np.cos(a)], axis=-1)
```

In the vase, `r` is the radius at each height. Change that one line and you get a bottle, a bell or a rocket. Any shape you could turn on a potter's wheel works this way.

Two rules:

- Use `np.sin` and `np.cos`, not `math.sin`. The function receives thousands of numbers at once.
- If the letters come out mirrored, or the shape is dark, it is inside out. Replace `u` with `1 - u`.

The colours still follow the wavy icing line. For a single colour, make `colour` return `np.tile((.30, .80, 1.0), (len(p), 1))`.

## 8. Change how the letters fly

`VERT` in section 4 is a shader: a small program that the graphics card runs once for each corner of each letter, on every frame. It is written in GLSL, which looks like C. You can go a long way by editing these lines:

| Line | Meaning | Try |
|---|---|---|
| `(t-start)/2.` | The flight takes 2 seconds | `/4.` for a slower flight. Also change `start-2.` to `start-4.` and `step(2.,` to `step(4.,` in the light |
| `turn=2.5*(1.-e)` | How far a letter circles on its way in | `0.*(1.-e)` for a straight line |
| `1.+2.5*(1.-e)` | How far out it starts | `1.+8.*(1.-e)` |
| `gone*gone*(1.+3.*rand)` | How fast letters leave | `gone*gone*12.` |

In GLSL, write `2.` and not `2` when you mean a decimal number. When there is a mistake, the error message names the line, counted from the start of `VERT`.

## 9. Add music

Save your sound as a WAV file at `my-scene/out/film.wav`. The next time you render the video, the engine adds it. The sound is cut at `DURATION`. Use music that you made or are allowed to use.

`01-black-hole/score.py` shows how to build a soundtrack with nothing but Python.

## 10. How a scene fits together

The engine looks for a `film.py` in the folder you name. That file needs two things:

```python
DURATION = 9.0            # seconds

def make(engine):         # runs once: prepare the letters
    ...
    def draw(t):          # runs for every frame: draw the scene at second t
        ...
    return draw
```

The parts of `engine.py` you will use:

| Name | What it does |
|---|---|
| `engine.glyphs(VERT, FRAG, columns)` | Sends the letters to the graphics card, one row per letter. The names in `columns` become the `in` variables of the shader. Returns the program, the letters and their count |
| `text_ids(count, source)` | Turns text into character numbers |
| `spline(KEYS, t)` | Reads a table like `KEYS` at second `t`, smoothly |
| `engine.glow` | Strength of the glow. Set it in `make`, 1.0 is normal |
| `W`, `H` | Frame size, 1080 and 1920 |

When the donut makes sense, read `01-black-hole/film.py`, then `02-nokia/film.py`. The second one tells a whole story with about 900,000 characters.

## When something goes wrong

| Message or problem | What to do |
|---|---|
| `python is not recognized` | Use `py`, or reinstall Python with **Add python.exe to PATH** ticked |
| `can't open file ... engine.py` | The terminal is in the wrong folder. Go to the one that contains `engine.py` |
| `No module named moderngl` | Run step 3 again, with the same `python` or `py` you use to render |
| `No scene at ...` | Check the spelling of the folder, and that it has a `film.py` |
| `No monospace font found` | Install one of the fonts named in the message, such as DejaVu Sans Mono |
| An error about creating a context, or the OpenGL version | Update the graphics driver. Remote desktops and virtual machines often have no OpenGL 3.3 |
| A `KeyError` with the name of a shader variable | The shader does not use that variable, so it was removed. Use it, or delete the line that sets it |
| The picture is black | Look at `check` first. The letters may not have arrived yet, or the camera may be inside the shape |
| `ffmpeg failed`, or the video cannot be written | Close the video player that has the old file open, then render again |
| Rendering is slow | Raise `LETTER`, and use `still` while you work |

Stuck? Open an issue on GitHub with the command you ran and the full error message.
