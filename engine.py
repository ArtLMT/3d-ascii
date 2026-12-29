"""Glyph engine: every character is a persistent 3D particle, never a screen filter.

An episode is a folder. Its film.py provides DURATION and make(engine) -> draw(t).
    python engine.py 01-black-hole check      contact sheet over the whole film
    python engine.py 01-black-hole motion 6   8 frames, 0.1s apart, from second 6
    python engine.py 01-black-hole still 9    one full-size frame
    python engine.py 01-black-hole            the 60 fps film
A single scene file works too: python engine.py 01-black-hole/blackhole.py
Everything is written to the episode's out/ folder. Add a path after "film" to save the film elsewhere.
"""
from pathlib import Path
import importlib
import subprocess
import sys
import time

import imageio_ffmpeg
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = 'consolab.ttf', 'DejaVuSansMono-Bold.ttf', 'LiberationMono-Bold.ttf', 'Menlo.ttc'
W, H, FPS = 1080, 1920, 60
CHARS = ''.join(chr(c) for c in range(33, 127))

FULL = """#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}"""

DOWN = """#version 330
in vec2 uv;out vec4 o;uniform sampler2D src;uniform vec2 px;
void main(){vec3 c=texture(src,uv).rgb*4.;
 for(int i=0;i<4;i++){vec2 d=vec2(i&1,i>>1)*2.-1.;c+=texture(src,uv+d*px).rgb*2.;}
 for(int i=0;i<4;i++){float a=float(i)*1.5708;c+=texture(src,uv+2.*px*vec2(cos(a),sin(a))).rgb;}
 o=vec4(c/16.,1.);}"""

POST = """#version 330
in vec2 uv;out vec4 o;uniform sampler2D src,b0,b1,b2,b3;uniform float glow;uniform float seed;
void main(){
 vec3 c=texture(src,uv).rgb;
 c+=glow*(texture(b0,uv).rgb*.30+texture(b1,uv).rgb*.26+texture(b2,uv).rgb*.22+texture(b3,uv).rgb*.20);
 vec2 q=uv-.5;c*=1.-.55*dot(q,q);
 c=1.-exp(-c*1.25);
 float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+seed)*43758.5453);
 o=vec4(c+(n-.5)/255.,1.);}"""


def text_ids(count, source, offset=0):
    """Glyph ids that read as real source code, whitespace removed."""
    text = [CHARS.index(c) for c in source if c in CHARS]
    return np.array(text, 'f')[(np.arange(count) + offset) % len(text)]


def spline(keys, t):
    """Catmull-Rom through rows of (time, values...): velocity never jumps."""
    k = np.array(keys, float)
    i = int(np.clip(np.searchsorted(k[:, 0], t) - 1, 0, len(k) - 2))
    m = np.gradient(k[:, 1:], k[:, 0], axis=0)
    m[0] = m[-1] = 0
    d = k[i + 1, 0] - k[i, 0]
    s = (t - k[i, 0]) / d
    return ((2 * s**3 - 3 * s**2 + 1) * k[i, 1:] + (s**3 - 2 * s**2 + s) * d * m[i]
            + (3 * s**2 - 2 * s**3) * k[i + 1, 1:] + (s**3 - s**2) * d * m[i + 1])


def monospace(size):
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise SystemExit(f'No monospace font found. Install one of: {", ".join(FONTS)}')


class Engine:
    def __init__(self):
        self.ctx = ctx = gl.create_standalone_context()
        self.hdr = self.target(W, H, depth=True)
        self.mips = [self.target(W >> k, H >> k) for k in (1, 2, 3, 4, 5)]
        self.final = ctx.simple_framebuffer((W, H))
        self.down = self.full(DOWN)
        self.post = self.full(POST)
        self.atlas = self.make_atlas()
        self.glow = 1.0

    def target(self, w, h, depth=False):
        tex = self.ctx.texture((w, h), 4, dtype='f2')
        tex.repeat_x = tex.repeat_y = False
        return self.ctx.framebuffer(tex, self.ctx.depth_renderbuffer((w, h)) if depth else None)

    def full(self, frag):
        p = self.ctx.program(vertex_shader=FULL, fragment_shader=frag)
        return p, self.ctx.vertex_array(p, [])

    def make_atlas(self):
        w, h = 40, 64
        font = monospace(62)
        data = b''
        for c in CHARS:
            im = Image.new('L', (w, h))
            ImageDraw.Draw(im).text((w / 2, h * .77), c, font=font, fill=255, anchor='ms')
            data += im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
        tex = self.ctx.texture_array((w, h, len(CHARS)), 1, data)
        tex.build_mipmaps()
        tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        tex.anisotropy = 8.0
        return tex

    def glyphs(self, vert, frag, columns):
        """columns: {'name': float array (n,) or (n,k)}; one quad per row."""
        p = self.ctx.program(vertex_shader=vert, fragment_shader=frag)
        cols = {k: np.asarray(v, 'f').reshape(len(v), -1) for k, v in columns.items() if k in p}
        data = np.concatenate(list(cols.values()), axis=1).astype('f')
        fmt = ' '.join(f'{v.shape[1]}f' for v in cols.values()) + '/i'
        vao = self.ctx.vertex_array(p, [(self.ctx.buffer(data.tobytes()), fmt, *cols)])
        return p, vao, len(data)

    def frame(self, draw, t):
        ctx = self.ctx
        self.hdr.use()
        self.hdr.clear()
        self.atlas.use(0)
        draw(t)
        ctx.disable(gl.DEPTH_TEST | gl.BLEND)
        src = self.hdr
        p, vao = self.down
        for m in self.mips:
            m.use()
            src.color_attachments[0].use(0)
            p['src'] = 0
            p['px'] = 1 / src.width, 1 / src.height
            vao.render(vertices=3)
            src = m
        self.final.use()
        p, vao = self.post
        for i, (name, fb) in enumerate(zip(('src', 'b0', 'b1', 'b2', 'b3'), [self.hdr] + self.mips[1:])):
            fb.color_attachments[0].use(i)
            p[name] = i
        p['glow'] = self.glow
        p['seed'] = t % 1.0
        vao.render(vertices=3)
        raw = self.final.read(components=3, alignment=1)
        return np.frombuffer(raw, 'u1').reshape(H, W, 3)[::-1]


def sheet(engine, draw, times, path, cols, size):
    rows = -(-len(times) // cols)
    board = Image.new('RGB', (size[0] * cols, size[1] * rows))
    for i, t in enumerate(times):
        im = Image.fromarray(engine.frame(draw, t)).resize(size, Image.Resampling.LANCZOS)
        ImageDraw.Draw(im).text((8, 6), f'{t:.2f}s', fill=(120, 255, 120))
        board.paste(im, (i % cols * size[0], i // cols * size[1]))
    board.save(path, quality=93)
    print(path)


def encoder(ffmpeg):
    """NVIDIA's encoder when this machine has one, otherwise x264."""
    nvenc = ['-c:v', 'h264_nvenc', '-preset', 'p4', '-rc', 'vbr', '-cq', '22', '-b:v', '0']
    probe = [ffmpeg, '-v', 'quiet', '-f', 'lavfi', '-i', 'color=s=256x256:d=0.1', *nvenc, '-f', 'null', '-']
    return nvenc if subprocess.run(probe).returncode == 0 else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18']


def film(engine, draw, duration, path, sound):
    audio = ['-i', str(sound), '-c:a', 'aac', '-b:a', '256k', '-t', str(duration)] if sound.exists() else []
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *audio, *encoder(ffmpeg),
           '-maxrate', '28M', '-bufsize', '56M', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', str(path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    start = time.time()
    n = round(duration * FPS)
    for i in range(n):
        proc.stdin.write(np.ascontiguousarray(engine.frame(draw, i / FPS)).tobytes())
        if i % 150 == 0:
            print(f'{i}/{n} {time.time() - start:.0f}s', flush=True)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('ffmpeg failed')
    print(path)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    target, mode, *rest = sys.argv[1:] + (['film'] if len(sys.argv) == 2 else [])
    target = Path(target).resolve()
    source = target if target.suffix == '.py' else target / 'film.py'
    if not source.is_file():
        raise SystemExit(f'No scene at {source}')
    sys.path.insert(0, str(source.parent))
    sys.stdout.reconfigure(encoding='utf-8')
    name = source.stem
    scene = importlib.import_module(name)
    out = source.parent / 'out'
    out.mkdir(exist_ok=True)
    engine = Engine()
    draw = scene.make(engine)
    if mode == 'check':
        times = np.linspace(0, scene.DURATION - 1 / FPS, 16 if scene.DURATION < 20 else 32)
        sheet(engine, draw, times, out / f'{name}-check.jpg', 8, (243, 432))
    elif mode == 'motion':
        t0 = float(rest[0])
        sheet(engine, draw, t0 + np.arange(8) * .1, out / f'{name}-motion.jpg', 4, (486, 864))
    elif mode == 'still':
        Image.fromarray(engine.frame(draw, float(rest[0]))).save(out / f'{name}-still.png')
    elif mode == 'film':
        film(engine, draw, scene.DURATION, Path(rest[0]) if rest else out / f'{name}.mp4', out / f'{name}.wav')
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
