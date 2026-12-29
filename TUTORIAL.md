# Tutorial: make your own 3D ASCII film

This guide is for people who have **never written code**. You will copy a few commands, change some words and numbers in a file, and get a video made of your own text.

![The donut you are about to make](00-first-scene/preview.jpg)

Part 1 gets your first video out. Part 2 makes it yours. Part 3 is extra, for when you want to go deeper.

---

# Part 1: your first video

The steps are written for Windows, where this was tested. On a Mac or Linux the idea is the same, but it is untested there.

## Step 1. Install Python

Python is the free program that runs this project. You install it once.

1. Go to [python.org/downloads](https://www.python.org/downloads/) and press the download button.
2. Open the file you downloaded.
3. If you see a box called **Add python.exe to PATH**, tick it. It lets your computer find Python later.
4. Follow the installer to the end.

## Step 2. Download this project

1. Open the [project page](https://github.com/ArtLMT/3d-ascii).
2. Press the green **Code** button, then **Download ZIP**.
3. Find the ZIP in your Downloads folder, right-click it and choose **Extract All**.
4. Open the extracted folder. If there is only one folder inside, open that one too. Stop when you see a file called `engine` or `engine.py`.

Keep this window open. This is the **project folder**, and you will need it again.

## Step 3. Open the command window

A command window is a place where you type an instruction and press Enter, instead of clicking a button.

1. In the project folder window, click the address bar at the top, where the folder's name is.
2. Type `powershell` and press Enter.

A window with text opens. It is already looking at the right folder. To use a command from this guide, copy it, right-click inside that window to paste, and press Enter.

## Step 4. Install the extra pieces

Paste this and press Enter:

```
python -m pip install -r requirements.txt
```

It downloads four free add-ons that draw the letters and save the video. Lots of text scrolls past, which is normal. Wait until you can type again. You only do this once.

**It says python was not found?** Type `py` instead of `python`, here and in every other command.

## Step 5. Make a picture

```
python engine.py 00-first-scene still 5.2
```

This means: take the scene `00-first-scene` and make one still picture of second 5.2.

In the project folder, open `00-first-scene`, then `out`, then `film-still.png`. You should see a donut made of letters. If you do, everything works.

## Step 6. Make the video

```
python engine.py 00-first-scene
```

Numbers count up while it works, for example `150/540`. That is 150 pictures done out of 540. When it finishes, open `film.mp4` in the same `out` folder.

That is your first film.

---

# Part 2: make it yours

## Step 7. Make your own copy

In the project folder, copy the folder `00-first-scene`, paste it in the same place, and rename the copy to `my-scene`. If you break something, delete `my-scene` and copy it again. You cannot damage the original.

## Step 8. Open the settings

1. Open the `my-scene` folder.
2. Right-click `film.py`, choose **Open with**, then **Notepad**. Do not double-click it, because that tries to run the file instead of opening it.

Near the top you will find the settings:

```python
TEXT = ''
SHAPE = 'donut'
TOP_COLOUR = (1.0, .30, .55)
BOTTOM_COLOUR = (.85, .50, .20)

DURATION = 9.0
LETTER = .10
ARRIVE = 3.5
LEAVE = 7.0
```

The name on the left stays as it is. You change what is on the right of the `=`. Anything after a `#` is a note for you, and the computer ignores it.

You can ignore everything below the settings.

## Step 9. Write your own words

Put your words between the two quote marks:

```python
TEXT = 'HAPPY*BIRTHDAY*ANNA*'
```

Save the file with Ctrl+S. Go back to the command window and paste:

```
python engine.py my-scene still 5.2
```

Open `my-scene`, then `out`, then `film-still.png`. The donut is now written with your words, repeated until it is covered.

- Spaces are left out, so put a `*` or a `-` between words.
- Use plain English letters, numbers and symbols. Accents and emoji are skipped.
- Do not use a `'` inside your words. The computer would think the text ends there.

This is how you will always work: **change one thing, save, make a picture, look.**

## Step 10. Change the shape

Choose one of these three, and keep the quote marks:

```python
SHAPE = 'donut'
SHAPE = 'ball'
SHAPE = 'vase'
```

The file must have only one `SHAPE` line, so change the word instead of adding a line.

## Step 11. Change the colours

A colour is three numbers: how much **red**, **green** and **blue** light to mix. 0 is none and 1 is full.

| Colour | Write |
|---|---|
| Red | `(1.0, .15, .10)` |
| Orange | `(1.0, .50, .10)` |
| Yellow | `(1.0, .85, .20)` |
| Green | `(.25, 1.0, .35)` |
| Blue | `(.30, .60, 1.0)` |
| Purple | `(.65, .35, 1.0)` |
| White | `(1.0, 1.0, 1.0)` |

`.30` is the same as 0.30. Use a dot, not a comma, for the decimal: the commas separate the three numbers. For a single colour, give `TOP_COLOUR` and `BOTTOM_COLOUR` the same numbers.

## Step 12. Change the timing

All times are in seconds.

| Setting | What it does | Try |
|---|---|---|
| `DURATION` | Length of the video | `6.0` for a shorter one |
| `LETTER` | Size of the letters | `.20` for bigger letters |
| `ARRIVE` | How long the letters take to set off, from first to last | `1.0` to build the shape quickly |
| `LEAVE` | The second when the letters fly away | `99` so that they never leave |

A single picture cannot show timing. This command puts 16 moments of the film on one sheet, saved as `film-check.jpg` in `out`:

```
python engine.py my-scene check
```

## Step 13. Move the camera

Below the timing is a table called `KEYS`. Imagine walking around the shape with a camera. Each row says where you stand at one moment, and the computer walks smoothly from one row to the next.

```python
#        time  distance  height  angle  roll
KEYS = [(0.0,  17.0,     20,     -50,   -8),
        (3.5,  13.0,     34,     -10,    4),
```

- **time**: the second when the camera is there. Each row must be later than the one above it.
- **distance**: how far away you stand. Smaller is closer. Stay above 5 so that you do not walk into the shape.
- **height**: 0 looks from the side, 80 looks almost straight down.
- **angle**: where you stand around the shape. Going from 0 to 360 is one full circle.
- **roll**: how much you tilt the camera. 0 is level.

Change the numbers only. Keep every bracket and comma.

## Step 14. Add music

1. You need a sound file in the **WAV** format. Renaming an MP3 does not turn it into a WAV. The free program [Audacity](https://www.audacityteam.org/) can open an MP3 and export it as WAV.
2. Name it `film.wav` and put it in `my-scene`, inside `out`.

If Windows hides file endings, you will only see `film`. That is fine. Use music that you made or have permission to use.

## Step 15. Make the final video

```
python engine.py my-scene
```

Your film is `my-scene/out/film.mp4`. It is upright and ready for a phone: 1080 by 1920, 60 frames per second. The next run replaces it, so copy the ones you want to keep to another place.

---

# When something goes wrong

Errors look scary, but usually only the **last line** matters.

| What you see | What it means | What to do |
|---|---|---|
| `python` is not recognized, or was not found | The computer cannot find Python | Use `py` instead of `python`. If that fails too, install Python again and tick **Add python.exe to PATH** |
| `can't open file` ... `engine.py` | The command window is in the wrong folder | Close it and repeat step 3 from the folder that has `engine.py` |
| `No module named` ... | The extra pieces are missing | Repeat step 4 |
| `No scene at` ... | There is no scene folder with that name | Check the spelling. The folder must be next to `engine.py` |
| `SyntaxError` | A quote mark, comma or bracket is missing | The message shows the line. Compare it with the original in `00-first-scene` |
| `KeyError` with the name of a shape | That shape does not exist | Use `'donut'`, `'ball'` or `'vase'`, in small letters |
| `IndexError: index 0 is out of bounds` | `TEXT` has no letters the engine can draw | Add some plain English letters |
| The picture is black | The letters have not arrived, or have already left | Use a second between `ARRIVE` and `LEAVE`, such as 5.2 |
| `ffmpeg failed`, `Broken pipe` or `Invalid argument` while making the video | The old video may still be open | Close your video player and try again |
| An error about OpenGL or a context | The graphics driver is too old | Update it from the website of your computer or graphics card maker |

Still stuck? Copy the command and the whole error message, and open an issue on the [Issues page](https://github.com/ArtLMT/3d-ascii/issues). You need a free GitHub account.

To start over, delete `my-scene` and go back to step 7.

---

# Part 3: going deeper

You can stop here and keep making films with Part 2. This part changes the code itself, still in small steps.

## Make a new shape

Find `def vase(u, v):` in your `film.py`. `def` starts a recipe, and this recipe builds a vase:

```python
def vase(u, v):
    a = 2 * np.pi * u
    r = 1.3 + .6 * np.sin(5 * v)
    return np.stack([r * np.sin(a), 5 * (v - .5), r * np.cos(a)], axis=-1)
```

Think of a potter's wheel. `v` is how high up you are, from 0 at the bottom to 1 at the top. `r` is how wide the clay is at that height. The other lines spin it round.

So you only need to change the `r` line. Set `SHAPE = 'vase'`, then try one of these. Keep the four spaces at the start of the line, because Python needs them.

| Shape | The `r` line |
|---|---|
| A cone, like a party hat | `r = 2.0 * (1 - v) + .02` |
| A tube | `r = 1.3 + 0 * v` |
| An hourglass | `r = .4 + 6 * (v - .5) ** 2` |
| A stack of rings | `r = 1.4 + .3 * np.sin(30 * v)` |

`*` means multiply and `**` means "to the power of". `np.sin` makes a smooth wave: a bigger number inside gives more waves, and the number in front makes them deeper.

## How the file is organised

| Section in `film.py` | What it does |
|---|---|
| 1. Settings | What you changed in Part 2 |
| 2. The shapes | Where the surface is, and its colours |
| 3. Cover the shape with text | Works out where each letter sits |
| 4. What the graphics card does | Moves and lights each letter. It is written in GLSL, a language for graphics cards |
| 5. Put it together | Places the camera and draws each frame |

## For programmers

A scene is a folder with a `film.py` that has a `DURATION` and a function `make(engine)`. `make` runs once and returns `draw(t)`, which runs for every frame.

- `engine.glyphs(VERT, FRAG, columns)` uploads one row per letter. The names in `columns` become the `in` variables of the vertex shader.
- `text_ids(count, source)` turns text into character numbers.
- `spline(KEYS, t)` reads a table such as `KEYS` smoothly at second `t`.
- `engine.glow` sets the strength of the glow. 1.0 is normal.

`python engine.py my-scene motion 1` saves eight frames, 0.1 s apart, which helps when you change how letters fly. After the donut, read `01-black-hole`, then `02-nokia`.
