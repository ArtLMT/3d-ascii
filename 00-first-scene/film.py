"""Your first scene: a shape wrapped in text. TUTORIAL.md explains it step by step.

 0-4   Letters fly in and wrap themselves round the shape, bottom row first.
 4-7   The camera comes close and drifts past the text.
 7-9   The letters let go.
"""
from pathlib import Path

import moderngl as gl
import numpy as np

from engine import H, W, spline, text_ids

# ---- 1. Settings: change what is on the right of each = ---------------------------------

TEXT = ''                         # your words, between the quotes; empty means the code of this file
SHAPE = 'donut'                   # 'donut', 'ball' or 'vase'
TOP_COLOUR = (1.0, .30, .55)      # red, green, blue, from 0 to 1
BOTTOM_COLOUR = (.85, .50, .20)

DURATION = 9.0          # length of the film in seconds
LETTER = .10            # height of one letter; smaller means more letters
ARRIVE = 3.5            # seconds between the first and the last letter setting off
LEAVE = 7.0             # the second when the letters let go

#        time  distance  height  angle  roll      (height, angle and roll in degrees)
KEYS = [(0.0,  17.0,     20,     -50,   -8),
        (3.5,  13.0,     34,     -10,    4),
        (5.5,   7.5,     28,      35,    6),
        (7.0,  12.0,     38,      70,    0),
        (9.0,  15.0,     30,     100,   -5)]


# ---- 2. The shapes ----------------------------------------------------------------------
# Each one turns u and v into points in space. u goes once round a line of text and v goes
# from line to line, both from 0 to 1. A point is x (right), y (up), z (towards you).

def donut(u, v):
    a, b = 2 * np.pi * u, 2 * np.pi * v
    r = 2.0 + .9 * np.cos(b)
    return np.stack([r * np.sin(a), .9 * np.sin(b), r * np.cos(a)], axis=-1)


def ball(u, v):
    a, b = 2 * np.pi * u, np.pi * (v - .5)
    r = 2.6 * np.cos(b)
    return np.stack([r * np.sin(a), 2.6 * np.sin(b), r * np.cos(a)], axis=-1)


def vase(u, v):
    a = 2 * np.pi * u
    r = 1.3 + .6 * np.sin(5 * v)
    return np.stack([r * np.sin(a), 5 * (v - .5), r * np.cos(a)], axis=-1)


shape = {'donut': donut, 'ball': ball, 'vase': vase}[SHAPE]


def colour(p):
    """The top colour runs down over the bottom one in waves, like icing."""
    a = np.arctan2(p[:, 0], p[:, 2])
    top = p[:, 1] > .12 + .16 * np.sin(a * 7)
    return np.where(top[:, None], TOP_COLOUR, BOTTOM_COLOUR)


# ---- 3. Cover the shape with text ---------------------------------------------------------

def evenly(points, step):
    """Positions from 0 to 1 that are the same distance apart along a line of points."""
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    n = max(int(far[-1] / step), 1)
    return np.interp((np.arange(n) + .5) / n * far[-1], far, np.linspace(0, 1, len(points)))


def unit(v):
    return v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)


def wrap(source):
    """One row of numbers per letter: where it sits, which way it faces, which character, when it leaves."""
    line = np.linspace(0, 1, 500)
    pos, along, upward = [], [], []
    for v in evenly(shape(0 * line, line), LETTER)[::-1]:
        u = evenly(shape(line, 0 * line + v), LETTER * .62)
        p = shape(u, 0 * u + v)
        pos.append(p)
        along.append(shape(u + 1e-4, 0 * u + v) - p)      # the direction the text runs
        upward.append(shape(u, 0 * u + v + 1e-4) - p)     # the direction its top points
    pos = np.concatenate(pos)
    n = len(pos)
    rng = np.random.default_rng(1)
    height = (pos[:, 1] - pos[:, 1].min()) / np.ptp(pos[:, 1])
    return dict(pos=pos, along=unit(np.concatenate(along)), upward=unit(np.concatenate(upward)), rgb=colour(pos),
                glyph=text_ids(n, source), start=-1.8 + ARRIVE * height + .5 * rng.random(n), rand=rng.random(n))


# ---- 4. What the graphics card does with each letter --------------------------------------

VERT = """#version 330
uniform vec3 eye,right,up,fwd;uniform vec2 res;uniform float t,size,leave;
in vec3 pos,along,upward,rgb;in float glyph,start,rand;
out vec3 st;out vec3 tint;out float landed;
void main(){
 // e runs from 0 (far away) to 1 (in place), slowing down at the end.
 float x=clamp((t-start)/2.,0.,1.),e=1.-pow(1.-x,3.);
 float gone=max(t-leave-.6*rand,0.);
 // The flight: a spiral that closes on the letter's own place, then a drift outwards.
 float turn=2.5*(1.-e),c=cos(turn),s=sin(turn);
 mat3 spin=mat3(c,0,-s,0,1,0,s,0,c);
 vec3 P=spin*pos*(1.+2.5*(1.-e))+vec3(0,(1.-e)*(rand-.5)*8.,0);
 P+=normalize(pos)*gone*gone*(1.+3.*rand);
 vec3 X=spin*along,Y=upward;
 landed=x<1.||gone>0.?0.:1.;
 // The four corners of the letter, then the camera.
 vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 vec3 v=P+X*(q.x-.5)*size*.62+Y*(q.y-.5)*size-eye;
 float depth=dot(v,fwd);
 gl_Position=vec4(dot(v,right)*3740./res.x,dot(v,up)*3740./res.y,(1.002-.2/max(depth,.01))*depth,depth);
 // Light: brighter where the surface faces the camera, and a flash on landing.
 float face=max(dot(normalize(cross(X,Y)),normalize(eye-P)),0.);
 tint=rgb*(.25+1.1*face)+rgb*2.*exp(-max(t-start-2.,0.)*4.)*step(2.,t-start);
 tint*=smoothstep(0.,.3,x)*exp(-gone*1.2);
 st=vec3(q,glyph);
}"""

FRAG = """#version 330
uniform sampler2DArray atlas;in vec3 st;in vec3 tint;in float landed;out vec4 o;
void main(){
 float ink=texture(atlas,st).r;
 if(landed<.5&&ink<.4)discard;                 // in flight only the letter itself is drawn
 o=vec4(tint*mix(.07,1.,ink),1.);              // in place it has a dark cell, so the shape looks solid
}"""


# ---- 5. Put it together -------------------------------------------------------------------

def make(engine):
    """Runs once. Returns draw(t), which the engine calls for every frame."""
    source = TEXT or Path(__file__).read_text(encoding='utf-8')
    program, letters, count = engine.glyphs(VERT, FRAG, wrap(source))
    print(count, 'letters')

    def draw(t):
        distance, height, angle, roll = spline(KEYS, t)
        el, az, roll = np.radians([height, angle, roll])
        back = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)])
        right = np.array([np.cos(az), 0, -np.sin(az)])
        up = np.cross(back, right)
        right, up = right * np.cos(roll) + up * np.sin(roll), up * np.cos(roll) - right * np.sin(roll)
        values = dict(eye=back * distance, right=right, up=up, fwd=-back, res=(W, H))
        for name, value in values.items():
            program[name] = tuple(value)
        program['t'], program['size'], program['leave'] = t, LETTER, LEAVE
        engine.ctx.enable(gl.DEPTH_TEST)
        engine.ctx.disable(gl.BLEND)
        letters.render(gl.TRIANGLE_STRIP, vertices=4, instances=count)
    return draw
