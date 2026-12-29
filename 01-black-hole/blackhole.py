"""Gargantua: orbiting lines of code, each glyph placed by the light path that reaches the camera.

Units: Schwarzschild radius = 1. A film is a SimpleNamespace: camera KEYS, ARRIVE and COLLAPSE
timing. SHORT is the 15 s study; film.py, next to it, passes the 30 s cut.
"""
from pathlib import Path
from types import SimpleNamespace

import moderngl as gl
import numpy as np

from engine import H, W, CHARS, spline, text_ids

DURATION = 15.0
FOCAL = 1870.0
R_IN, R_OUT = 2.95, 11.4
SPIN = 9.6                 # angular speed = SPIN * R^-1.5 (Kepler): inner rows lap the outer ones

#        t     dist  incl  azim  roll   lift(px)
SHORT = SimpleNamespace(
    arrive=(-1.3, 3.4),    # inner row lands first, outer row last
    stagger=.8,            # lower: the first rows stay alone for longer
    collapse=13.35, flight=2.1, scatter=1.0, planet=None, heat=lambda t: 0.0,
    keys=[(0.0, 19.0,  2.2,    0,   -9,    0),
        (2.2, 17.0,  2.8,   10,   -8,    0),
        (5.2,  8.6,  4.6,   42,    5,   60),
        (7.2, 12.5,  9.0,   70,    1,   30),
        (9.6, 20.5, 14.0,   96,  -13,    0),
        (12.6, 18.5, 8.5,  122,  -17,    0),
        (15.0, 16.0, 6.0,  138,  -19,    0)])

VERT = """#version 330
uniform sampler2D near0,far1;
uniform vec3 chat,right,up,fwd;uniform float D,t,focal,lift;uniform vec2 res;uniform int side;
uniform float collapse,flight,scatter,formed,heat;
in float R,phi,z,omega,order,glyph,bright,ta;in vec3 seed;
out vec3 st;out vec3 tint;out float occl;
const float PI=3.14159265;
float sat(float x){return clamp(x,0.,1.);}
vec2 at(float x,float y,sampler2D s){vec2 n=vec2(textureSize(s,0));return (vec2(x,y)*(n-1.)+.5)/n;}
bool good;vec3 beam;
vec2 lens(vec3 P){
 float r=length(P);vec3 h=P/r;float c=clamp(dot(h,chat),-1.,1.);float psi=acos(c);
 vec3 dir=h-chat*c;float l=length(dir);dir=l>1e-6?dir/l:up;
 float u=1./r/.6,th;
 if(order<.5)th=texture(near0,at(psi/PI,u,near0)).r+atan(r*sin(psi),D-r*c);
 else{float a=order<1.5?2.*PI-psi:2.*PI+psi;if(order<1.5)dir=-dir;
  th=texture(far1,at((a-PI)/(2.*PI),u,far1)).r;}
 vec3 ray=-chat*cos(th)+dir*sin(th);
 beam=ray;float f=dot(ray,fwd);good=f>.12;
 return vec2(dot(ray,right),dot(ray,up))/max(f,.12)*focal+vec2(0,lift);
}
float area,mx,filler;
// Lay one glyph along X with its top towards Y. False when it must not be drawn.
bool place(vec3 P,vec3 X,vec3 Y,float gh,vec2 q){
 vec2 p=lens(P);if(!good)return false;
 vec3 first=beam;
 vec2 ex=(lens(P+X*.02)-p)/.02,ey=(lens(P+Y*.02)-p)/.02;beam=first;
 ex*=gh*.30;ey*=gh*.5;
 // dy is always left of dx, so text stays readable even in mirrored images.
 float lx=length(ex);vec2 dx=ex/max(lx,1e-5);vec2 dy=vec2(-dx.y,dx.x);float ly=abs(dot(ey,dy));
 mx=length(P-chat*D);
 // Cap by the unlensed size: strong magnification must not turn letters into blobs.
 float cap=min(focal*gh*.30/max(mx,.3),40.)*(order>.5?1.7:2.1);
 // Filler glyphs only appear where magnification has pulled the row apart.
 filler=fract(order)>.1?smoothstep(1.2,3.2,lx/max(cap,1.)*2.):1.;if(filler<=0.)return false;
 if(order>.5)lx=min(lx,max(ly,2.6)*1.3);
 float Lx=clamp(lx,2.4,max(cap,2.4)),Ly=clamp(ly,max(3.4,Lx*1.05),max(cap*1.8,3.4));Lx=min(Lx,Ly*1.3);
 area=clamp(lx*ly/(Lx*Ly),.05,1.7);
 p+=dx*Lx*(q.x*2.-1.)+dy*Ly*(q.y*2.-1.);
 gl_Position=vec4(p*2./res,0.,1.);
 return true;
}
void main(){
 vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 float e=sat((t-ta)/flight);float s=1.-pow(1.-e,3.);float fl=1.-s;
 float r=R+fl*(5.+11.*seed.x)*scatter;
 float a=phi+omega*t-fl*(2.6+1.6*seed.y);
 float h=z+fl*(seed.z-.5)*13.*scatter*(.35+.65*fl);
 float k=sat((t-collapse-.085*(R-3.))/.95);k=k*k*k;
 r=mix(r,1.2,k);a+=k*2.4;h*=1.-k;
 vec3 rh=vec3(cos(a),sin(a),0),T=vec3(-sin(a),cos(a),0);
 vec3 P=rh*r+vec3(0,0,h);
 gl_Position=vec4(2.,2.,0.,1.);
 bool nearSide=dot(rh,chat)>0.;
 if(r<1.72||e<=0.||(side==1)!=nearSide)return;
 if(!place(P,T,-rh,.088+.0085*R,q))return;
 st=vec3(q,glyph);
 float temp=pow(3./r,.85)*(.55+.6*bright)*(1.+.7*heat);
 vec3 c=mix(vec3(1.,.30,.07),vec3(1.,.62,.26),smoothstep(.12,.55,temp));
 c=mix(c,vec3(1.,.90,.74),smoothstep(.55,1.25,temp));
 float I=bright*pow(3./r,1.15)*mix(area,1.,.16);
 I*=1.+.42*dot(T,-right);
 I=mix(I,.8+.9*seed.y,fl*.75)*smoothstep(0.,.12,e);
 I*=smoothstep(1.7,2.6,r)*smoothstep(.55+2.*fl,2.2+5.*fl,mx)*(1.+2.*k*(1.-k));
 I*=filler*(1.+1.1*heat)*(1.+1.1*smoothstep(7.,2.5,mx)*s);
 if(order>.5){
  I*=order>1.5?1.6:1.3;
  // The near half of the disk hides whatever is behind it.
  float s=-chat.z*D/(abs(beam.z)>1e-4?beam.z:1e-4);vec3 hit=chat*D+beam*s;float rad=length(hit.xy);
  if(s>0.&&dot(hit,chat)>0.)I*=1.-.85*smoothstep(2.9,3.3,rad)*(1.-smoothstep(8.,11.,rad))*formed;
 }
 tint=c*I*(nearSide&&order<.5?3.3:2.3);occl=(order<.5?.85:.2)*sat(I*5.);
}"""

FRAG = """#version 330
uniform sampler2DArray atlas;in vec3 st;in vec3 tint;in float occl;out vec4 o;
void main(){float a=texture(atlas,st).r;vec2 d=abs(st.xy-.5)*2.;
 float pad=(1.-d.x*d.x)*(1.-d.y*d.y);
 o=vec4(tint*(a+.045*pad),occl*max(a,pad*.75));}"""

HEAD = VERT[:VERT.index('float area,mx')]
STAR_VERT = HEAD.replace(
    'in float R,phi,z,omega,order,glyph,bright,ta;in vec3 seed;', 'const float order=0.;in vec3 pos;in vec2 look;') + """
void main(){
 vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 vec2 p=lens(pos);gl_Position=vec4(2.,2.,0.,1.);if(!good)return;
 float s=4.+5.*look.y;p+=(q*2.-1.)*vec2(.62,1.)*s;
 gl_Position=vec4(p*2./res,0.,1.);st=vec3(q,look.x);
 float tw=.75+.25*sin(t*2.+look.y*90.);
 tint=vec3(.72,.82,1.)*(.22+1.5*pow(look.y,6.))*tw*(1.-smoothstep(collapse+1.,collapse+1.6,t));occl=0.;
}"""


# A world made of glyphs. It passes behind the hole, where the lens opens it into a ring, then is torn into the disk.
PLANET_VERT = VERT[:VERT.index('void main(){')].replace(
    'in float R,phi,z,omega,order,glyph,bright,ta;in vec3 seed;',
    'uniform vec3 centre;uniform float size,align;in vec3 n,east,seed;in float order,glyph,tear,land;') + """
void main(){
 vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 float w=t*.55,cw=cos(w),sw=sin(w);mat3 M=mat3(cw,sw,0,-sw,cw,0,0,0,1);
 vec3 N=M*n,X=M*east,P=centre+N*size;
 vec3 Y=cross(N,X);
 float x=sat((t-tear)/(2.3+.9*seed.y)),e=x*x*(3.-2.*x);
 if(x>0.){
  float a=atan(P.y,P.x)+e*e*(4.6+1.8*seed.z)+max(t-tear-3.,0.)*9.6*pow(land,-1.5);
  float in_=1.-(1.-e)*(1.-e),r=mix(length(P.xy),land,in_),h=P.z*(1.-in_);
  float k=sat((t-collapse-.085*(land-3.))/.95);k=k*k*k;r=mix(r,1.2,k);a+=k*2.4;
  vec3 rh=vec3(cos(a),sin(a),0);P=rh*r+vec3(0,0,h);
  float m=smoothstep(0.,.35,x);
  X=normalize(mix(X,vec3(-rh.y,rh.x,0),m)+1e-4);Y=normalize(mix(Y,-rh,m)+1e-4);
 }
 gl_Position=vec4(2.,2.,0.,1.);
 float face=dot(N,normalize(chat*D-P));
 if(length(P)<1.72||(x<=0.&&order<.5&&face<-.02))return;
 if(!place(P,X,Y,mix(size*.095,.16,e),q))return;
 st=vec3(q,glyph);
 float lit=.35+.9*max(dot(N,-normalize(centre)),0.);
 vec3 cold=mix(vec3(.16,.42,.95),vec3(.72,.92,1.),seed.x*seed.x)*lit*(.6+.4*sat(face+.4));
 vec3 hot=mix(vec3(1.,.70,.36),vec3(1.,.93,.80),smoothstep(7.,3.,land));
 vec3 c=mix(cold,hot*(.55+.6*seed.x),smoothstep(.25,.95,x));
 float I=mix(1.15,1.,x)*max(area,.25)*filler*(1.+1.6*sin(PI*x));
 I*=smoothstep(2.,7.,mx)*(order>.5?.8*smoothstep(align-1.6,align-.5,t):1.);
 tint=c*I*1.9;occl=(order<.5?.7:.2)*sat(I);
}"""


def planet(rng, source, tear):
    """Rows of text around the globe. The side facing the hole is torn away first."""
    rows, seen = [], 0
    step = .095
    for lat in np.arange(-1.5, 1.51, step * .80):
        n = max(int(2 * np.pi * np.cos(lat) / (step * .62)), 1)
        lon = np.arange(n) / n * 2 * np.pi
        nrm = np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.full(n, np.sin(lat))])
        east = np.column_stack([-np.sin(lon), np.cos(lon), np.zeros(n)])
        # Dark seas: broad bands of dimmer text give the globe visible rotation.
        sea = .5 + .5 * np.sin(lon * 3 + 2 * np.sin(lat * 4)) * np.cos(lat * 2.5)
        rows.append(np.column_stack([nrm, east, np.clip(sea + rng.normal(0, .15, n), 0, 1), rng.random((n, 2)),
                                     text_ids(n, source, seen)]))
        seen += n
    base = np.concatenate(rows)
    out = []
    for order in (1, 0):
        for layer in range(4):
            k = base.copy()
            k[:, :3] += k[:, 3:6] * .015 * layer + [0, 0, .02 * layer]
            k[:, 9] = np.roll(k[:, 9], layer * 37)
            out.append(np.column_stack([k, np.full(len(k), order + (.25 if layer else 0))]))
    m = np.concatenate(out)
    when = tear[0] + (tear[1] - tear[0]) * np.clip(.5 + .42 * m[:, 0] + rng.normal(0, .10, len(m)), 0, 1)
    return dict(n=m[:, :3], east=m[:, 3:6], seed=m[:, 6:9], glyph=m[:, 9], order=m[:, 10], tear=when,
                land=3.1 + 4.6 * rng.random(len(m)) ** 1.4)


def disk(rng, source, arrive, stagger):
    parts, seen = [], 0
    R = R_IN
    while R < R_OUT:
        gh = .088 + .0085 * R
        step = gh * .62 / R
        a, end = rng.uniform(0, 6.28), 0.0
        while end < 2 * np.pi:
            span = min(np.radians(rng.uniform(14, 95)), 2 * np.pi - end)
            n = int(span / step)
            fade = np.clip((R - R_IN) / (R_OUT - R_IN), 0, 1)
            if n > 3 and rng.random() > .10 + .42 * fade ** 2:
                m = np.zeros((n, 10), 'f')
                f = np.arange(n) / n
                glow = np.exp(rng.normal(-.35, .55)) * (1.9 if rng.random() < .10 else 1)
                m[:, 0] = R
                m[:, 1] = a + end + np.arange(n) * step
                m[:, 2] = rng.normal(0, .010 * R)
                m[:, 3] = SPIN * R ** -1.5
                m[:, 5] = text_ids(n, source, seen)
                # Every arc has a bright head and a fading tail, so its motion can be read.
                m[:, 6] = glow * (.22 + .95 * f ** 1.7) * (1 - fade ** 3) * rng.uniform(.75, 1.2, n)
                m[:, 7] = arrive[0] + (arrive[1] - arrive[0]) * fade ** stagger + rng.random() * .7 + f * .45
                m[:, 8:10] = rng.random((1, 2)) * .94 + rng.random((n, 2)) * .06
                parts.append(m)
                seen += n
            end += span + np.radians(rng.uniform(1.5, 11))
        R += gh * .72
    m = np.concatenate(parts)
    # Orders 1 and 2 are light that wraps under and around the hole: the lower arc and the thin ring.
    out = []
    for order, keep in ((2, 5), (1, 2), (0, 1)):
        k = m[::keep].copy()
        k[:, 4] = order
        if order < 2:
            for i in range(1, 4):
                extra = k.copy()
                extra[:, 4] += .25
                extra[:, 0] += .028 * i
                extra[:, 1] += .27 * i * (.088 + .0085 * k[:, 0]) * .62 / k[:, 0]
                extra[:, 5] = np.roll(k[:, 5], i * 37)
                out.append(extra)
        out.append(k)
    m = np.concatenate(out)
    z = np.sin(m[:, 1] * 1.3 + m[:, 0] * 2.1) * .5 + .5 + rng.normal(0, .03, len(m))
    return dict(R=m[:, 0], phi=m[:, 1], z=m[:, 2], omega=m[:, 3], order=m[:, 4], glyph=m[:, 5], bright=m[:, 6],
                ta=m[:, 7], seed=np.column_stack([m[:, 8], m[:, 9], z]))


class Lens:
    """Schwarzschild rays from a camera at distance D, inverted to: image angle of a point (psi, r)."""
    NP, NU, STEPS = 256, 256, 600

    def __init__(self, ctx):
        self.near = ctx.texture((self.NP, self.NU), 1, dtype='f4')
        self.far = ctx.texture((self.NP * 2, self.NU), 1, dtype='f4')
        for s in (self.near, self.far):
            s.repeat_x = s.repeat_y = False

    def solve(self, D):
        crit = np.arcsin(1.5 * 3 ** .5 * np.sqrt(1 - 1 / D) / D)
        fine = np.logspace(-8, -.3, 260)
        th = np.concatenate([np.linspace(.004, np.pi - .004, 500), crit - fine, crit + fine,
                             np.logspace(-5, -2.4, 40), np.pi - np.logspace(-5, -2.4, 40)])
        th = np.unique(th[(th > 0) & (th < np.pi)])
        h = 3 * np.pi / self.STEPS
        u = np.full_like(th, 1 / D)
        v = np.sqrt(1 - 1 / D) / D / np.tan(th)
        path = np.empty((self.STEPS + 1, len(th)))
        for i in range(self.STEPS + 1):
            path[i] = u
            v = v + .5 * h * (1.5 * u * u - u)
            u = u + h * v
            u = np.where(path[i] >= 2, 2, np.where(path[i] < 0, -1, np.clip(u, -1, 2)))
            v = v + .5 * h * (1.5 * u * u - u)
        us = np.linspace(0, .6, self.NU)

        def image(phi):
            k = phi / h
            j = np.minimum(k.astype(int), self.STEPS - 1)
            w = (k - j)[:, None]
            rows = path[j] * (1 - w) + path[j + 1] * w
            return np.array([np.interp(us, r[::-1], th[::-1]) for r in rows]).T
        phi = np.linspace(0, np.pi, self.NP)
        r = 1 / np.maximum(us, 1e-4)[:, None]
        delta = image(phi) - np.arctan2(r * np.sin(phi), D - r * np.cos(phi))
        delta[:, 0] = 0
        self.near.write(np.clip(delta, -.1, 3).astype('f').tobytes())
        self.far.write(image(np.linspace(np.pi, 3 * np.pi, self.NP * 2)).astype('f').tobytes())


def make(engine, film=SHORT):
    ctx = engine.ctx
    rng = np.random.default_rng(7)
    source = Path(__file__).read_text(encoding='utf-8')
    prog, vao, n = engine.glyphs(VERT, FRAG, disk(rng, source, film.arrive, film.stagger))
    v = rng.normal(size=(5200, 3))
    pos = v / np.linalg.norm(v, axis=1)[:, None] * rng.uniform(45, 160, (len(v), 1))
    look = np.column_stack([rng.choice([CHARS.index(c) for c in '...::+*'], len(v)), rng.random(len(v))])
    sprog, svao, sn = engine.glyphs(STAR_VERT, FRAG, dict(pos=pos, look=look))
    if film.planet:
        pprog, pvao, pn = engine.glyphs(PLANET_VERT, FRAG, planet(rng, source, film.planet.tear))
    lens = Lens(ctx)
    engine.glow = 1.15
    print(n, 'glyphs')

    def draw(t):
        D, inc, az, roll, lift = spline(film.keys, t)
        inc, az, roll = np.radians([inc, az, roll])
        lens.solve(D)
        chat = np.array([np.cos(inc) * np.cos(az), np.cos(inc) * np.sin(az), np.sin(inc)])
        fwd = -chat
        right = np.cross(fwd, [0, 0, 1])
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        right, up = right * np.cos(roll) + up * np.sin(roll), up * np.cos(roll) - right * np.sin(roll)
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        lens.near.use(1)
        lens.far.use(2)
        formed = np.clip((t - film.arrive[0] - 2.8) / (film.arrive[1] * .73), 0, 1)
        for p in (sprog, prog) + ((pprog,) if film.planet else ()):
            for key, val in dict(near0=1, far1=2, chat=tuple(chat), right=tuple(right), up=tuple(up), fwd=tuple(fwd),
                                 D=D, t=t, focal=FOCAL, lift=lift, res=(W, H), collapse=film.collapse, flight=film.flight,
                                 scatter=film.scatter, formed=formed, heat=film.heat(t)).items():
                if key in p:
                    p[key] = val
        svao.render(gl.TRIANGLE_STRIP, vertices=4, instances=sn)
        for side in (0, 1):
            prog['side'] = side
            vao.render(gl.TRIANGLE_STRIP, vertices=4, instances=n)
            if side == 0 and film.planet and t > film.planet.enter:
                pprog['centre'] = tuple(film.planet.centre(t))
                pprog['size'] = film.planet.size
                pprog['align'] = film.planet.align
                pvao.render(gl.TRIANGLE_STRIP, vertices=4, instances=pn)
    return draw
