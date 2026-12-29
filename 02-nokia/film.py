"""Can a Nokia stop an incursion?

One sentence: two Earths are about to crush a phone, and we wait to see what breaks (18.3 s).

 time    object                                                    camera
  0- 3   The question, in solid letters, between two closing Earths  slow push in
  3- 7   The letters unwind and wrap themselves into a phone          comes closer, turning
  7- 9   Both Earths hit the phone and stop dead                      far away, both worlds in frame
  9-13   The phone is playing Snake                                   dives to the screen
 13-16   Oceans pour round the phone, the ground cracks               low, along the contact
 16-18   Cracks cross both worlds; they draw one breath in            pulls back to see it all
 18-19   White. Crust in slabs, slabs into boulders                  thrown backwards
 19-21   Fire rolls out and turns to smoke                           the smoke catches up
 21-24   Nothing but smoke. Did it survive?                          drifts, almost still
 24-27   A green light in the smoke; the smoke parts                 goes to the light
 27-30   The screen lights up: 1 missed call                          stops at the screen
"""
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import earth
import phone
from engine import CHARS, H, W, monospace, spline, text_ids

DURATION = 30.0
BREAK, SLAM, BOOM, CALL = 3.0, 8.4, 18.3, 27.3
FOCAL = 1870.0
R = 6.0
S = .6                                 # size of the phone next to the worlds
TOP = phone.HEIGHT / 2 * S

#        t     dist  elev  azim  roll  target y
KEYS = [(0.0,  25.0,  4.0, -16,   -6,   0.0),
        (1.0,  20.0,  2.0,  -5,   -2,   0.0),
        (2.6,  18.6,  1.0,   3,    1,   0.0),
        (5.2,  16.5,  5.0,  26,    5,  -0.1),
        (7.4,  27.0,  4.0,  44,    2,   0.0),
        (8.8,  27.5,  2.0,  40,    0,   0.0),
        (10.8,  4.6,  4.0,  20,   -4,   0.5),
        (12.6,  3.1,  1.0,  -8,   -5,   0.5),
        (14.6,  6.0, 13.0, -34,    7,  -1.0),
        (16.8, 26.5,  3.0, -44,    3,   0.0),
        (18.3, 23.0,  1.0, -40,    0,   0.0),
        (19.4, 27.0,  5.0, -36,   -5,   0.0),
        (21.2, 25.0,  6.0, -28,   -8,   0.0),
        (23.6, 16.0,  4.0, -16,   -4,   0.1),
        (25.4,  8.2,  5.0,  -5,   -7,   0.25),
        (26.9,  4.5,  3.0,   5,   -4,   0.42),
        (28.0,  3.0,  2.0,   9,   -2,   0.57),
        (30.0,  2.52, 0.5,   3,    0,   0.63)]

#        t    yaw  pitch  roll  height      (degrees; the phone turns freely only when nothing holds it)
POSE = [(0.0, -300,  0,    0,  0.0),
        (SLAM - 1.2, 28, 0, 0, 0.0),
        (SLAM, 30,   0,    0,  0.0),
        (11.5,  12,  0,    0,  0.0),
        (BOOM, -28,  0,    0,  0.0),
        (20.5, -58, -12,  20,  0.1),
        (23.5, -44, 10,   16,  0.3),
        (25.4, -30,  8,  -13,  0.15),
        (27.4,   2,  0,   -3,  0.0),
        (30.0,   6,  0,    0,  0.0)]

COMMON = """#version 330
uniform vec3 eye,right,up,fwd;uniform float t,solid,slam,boom,call,R,sgn,hot;uniform vec2 res;uniform vec3 centre;
out vec3 st;out vec3 tint_;out float body;
#define tint tint_
const float PI=3.14159265,F=1870.,S=%.3f,TOP=%.3f;
float sat(float x){return clamp(x,0.,1.);}
float hash(float x){return fract(sin(x*12.9898)*43758.5453);}
void hide(){gl_Position=vec4(3.,3.,3.,1.);}
vec2 q;float mx;
// One glyph: centre P, text runs along X, its top points to Y, half size h. The solid cell sits just behind it.
void put(vec3 P,vec3 X,vec3 Y,vec2 h){
 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 vec3 c=P-eye;mx=length(c);
 vec3 A=P+X*h.x*(q.x*2.-1.)*(1.+.12*solid)+Y*h.y*(q.y*2.-1.)*(1.+.12*solid);
 vec3 v=A-eye;v*=1.+(solid>.5?.0012:-.0008);
 float w=dot(v,fwd);
 gl_Position=vec4(dot(v,right)*F*2./res.x,dot(v,up)*F*2./res.y,(1.002-.2/max(w,.01))*w,w);
}
float ease(float x){x=sat(x);return x*x*x*(x*(x*6.-15.)+10.);}
vec3 turn(vec3 v,vec3 k,float a){float c=cos(a),s=sin(a);return v*c+cross(k,v)*s+k*dot(k,v)*(1.-c);}
// The two worlds: one lives in blue, the other in red.
vec3 sea(){return sgn>0.?vec3(.05,.26,.95):vec3(.95,.13,.05);}
vec3 soil(){return sgn>0.?vec3(.42,.92,.86):vec3(1.,.66,.22);}
vec3 lava(float k){return mix(vec3(1.,.20,.03),vec3(1.,.86,.55),sat(k));}
""" % (S, TOP)

FRAG = """#version 330
uniform sampler2DArray atlas;uniform float solid;in vec3 st;in vec3 tint_;in float body;out vec4 o;
void main(){
 // One broken value would spread through the glow, so none gets out.
 vec3 tint=any(isnan(tint_))||any(isinf(tint_))?vec3(0):clamp(tint_,0.,40.);
 if(solid>.5){if(body<=0.)discard;o=vec4(tint*body,1.);return;}
 float a=texture(atlas,st).r;
 if(body<0.){o=vec4(tint*a,body<-.5?a:0.);return;}   // printed labels cover, pure light adds
 o=vec4(tint*a,a*.8*min(max(max(tint.r,tint.g),tint.b)*5.,1.));}"""

EARTH = COMMON + """
uniform float spin;uniform vec3 sun;
in vec3 n,east,plate,pseed,chunk,cseed,text,colour,relief;in vec4 ground;in vec2 seed,crack;in float size;
#define cr crack.x
#define csize crack.y
#define glyph text.x
#define idx text.y
#define row text.z
#define land ground.x
#define shore ground.y
#define edge ground.z
#define town ground.w
void main(){
 float cw=cos(spin),sw=sin(spin);mat3 M=mat3(cw,0,-sw,0,1,0,sw,0,cw);
 vec3 N=M*n,X=M*east,Pl=M*plate,Y=cross(N,X);
 // Angle from the point where the phone presses in.
 float far=acos(clamp(-sgn*N.y,-1.,1.)),since=t-slam;
 float wave=exp(-pow((far-since*1.15)/.10,2.))*exp(-since*.55)*step(0.,since);
 float wave2=exp(-pow((far-(since-.35)*1.05)/.16,2.))*exp(-since*.7)*step(.35,since);
 float lift=.42*wave+.16*wave2;
 // Cracks run outwards from the contact, slowly at first.
 float strain=sat((t-slam)/(boom-slam)),reach=3.4*pow(strain,3.)+.40*sat(since*2.);
 float open=sat((reach-far)*2.2)*step(0.,since);
 float width=(.012+.075*strain*strain)*open*(.35+.65*smoothstep(.15,1.1,far));
 float rift=1.-smoothstep(width*.55,width+.004,edge);if(open<=0.)rift=0.;
 float heave=open*(strain*strain*(.10+.45*pseed.x));
 // One breath in before it goes.
 float breath=ease((t-boom+1.)/.95);
 vec3 P=centre+N*(R*(1.-.13*breath)+lift+heave*(1.-rift)+.17*relief.x);
 // Burst: slabs of crust first; each slab breaks into patches, and each patch curls up into a boulder.
 float b=t-boom-.05*far;vec2 h=size*vec2(.31,.5);float s2=0.,fade=1.;
 if(b>0.){
  vec3 away=normalize(Pl+vec3(0,-sgn*.10,0)+(pseed-.5)*.6);
  float v=6.+13.*pseed.y,go=v*(1.-exp(-b*1.15))/1.15+.25*b;
  vec3 C=centre+Pl*R*.87,ax=normalize(pseed-.5+vec3(.01));float an=(1.-exp(-b*.8))*(1.0+2.6*pseed.z);
  vec3 K=M*chunk,K0=C+turn(centre+K*R*.87-C,ax,an)+away*go,L=turn(P-(centre+K*R*.87),ax,an);
  N=turn(N,ax,an);X=turn(X,ax,an);Y=turn(Y,ax,an);K=turn(K,ax,an);
  float bs=max(b-.22-.55*pseed.x,0.);s2=ease(bs/.75);
  if(bs>0.){
   float big=.75+1.15*cseed.x*cseed.x,rb=csize*R*.5*big;
   vec3 g=normalize(turn(M*(n-chunk*dot(n,chunk)),ax,an)+1e-5);
   float ct=1.-2.*cr*cr,sn=2.*cr*sqrt(max(1.-cr*cr,0.));
   float lump=1.+.20*sin(dot(g,vec3(5.,3.,4.))+cseed.y*9.)*sn+.12*sin(ct*7.+cseed.z*20.);
   vec3 Nb=K*ct+g*sn,Xb=normalize(cross(K,g)+1e-5);
   L=mix(L,Nb*rb*lump,s2);N=normalize(mix(N,Nb,s2)+1e-4);X=normalize(mix(X,Xb,s2)+1e-4);Y=normalize(cross(N,X)+1e-4);
   vec3 a2=normalize(cseed-.5+vec3(.02));float sp=bs*(.5+1.6*cseed.z)*exp(-bs*.10);
   L=turn(L,a2,sp);N=turn(N,a2,sp);X=turn(X,a2,sp);Y=turn(Y,a2,sp);
   K0+=normalize(K+(cseed-.5)*1.5)*(1.5+6.*cseed.y)*(1.-exp(-bs*.8))/.8;
   h*=mix(vec2(1.),big*vec2(1.25,1.6),s2);
   // While the smoke hides everything, only some of the rock is kept, and none between us and the phone.
   if(b>3.6&&(cseed.x*.6+cseed.z*.4<.36||length(K0.xy)<2.6||(K0.z>0.&&length(K0.xy)<9.))){hide();return;}
   if(b>2.7&&b<6.5&&length(K0-eye)<13.){hide();return;}
   K0*=1.-.30*smoothstep(3.6,6.5,b);
  }
  P=K0+L;
 }
 vec3 V=normalize(eye-P);float face=dot(N,V);
 if((b<=0.||s2>.98)&&face<-.03){hide();return;}
 put(P,X,Y,h);st=vec3(q,glyph);
 float limb=pow(1.-abs(face),3.);
 // Mountains catch the light on one side and fall into shadow on the other.
 vec3 Nr=normalize(N-(X*relief.y+Y*relief.z)*.30);
 float day=smoothstep(-.18,.55,dot(N,sun)),slope=clamp(1.+1.9*(dot(Nr,sun)-dot(N,sun)),.42,1.7);
 // Water: every row is a string of currents, each with a bright head and a fading tail.
 float f=fract(idx/(46.+30.*seed.x)-t*(.10+.16*seed.x)*(seed.x>.5?1.:-1.)+seed.x*9.);
 float flow=.16+1.1*pow(f,5.)*step(.25,hash(row+floor(idx/90.)));
 float shallow=smoothstep(.03,.42,shore),shine=pow(sat(dot(N,normalize(sun+V))),40.);
 vec3 water=mix(vec3(.025,.15,.52),vec3(.07,.52,.66),shallow)*(.30+.75*flow+.45*shallow)*(.10+1.15*day);
 water+=vec3(.25,.35,.45)*pow(f,9.)*flow*day+vec3(1.,.85,.62)*shine*(.25+.9*flow);
 vec3 soil_=colour*(.06+1.35*day)*slope*(.80+.28*seed.y);
 soil_+=vec3(1.,.80,.42)*town*(1.-day)*1.7;
 vec3 c=mix(water,soil_,land);
 c*=.42+.70*sat(face);
 c+=sea()*limb*(.9+1.5*day)+vec3(.22,.26,.32)*limb*(.4+day);
 c+=(sea()*.6+vec3(1.,.8,.6))*(wave*2.6+wave2*1.2);
 float pulse=.75+.25*sin(t*7.+far*6.+edge*40.);
 c=mix(c,mix(lava(.25+.75*strain*(1.-edge/max(width,1e-3)))*(1.3+2.2*strain)*pulse,vec3(5.,4.4,3.6),breath*.8),rift);
 c+=lava(.1)*open*exp(-edge/(.05+.10*strain))*strain*.75;
 float blast=exp(-max(b,0.)*2.2)*step(0.,b);
 if(b>0.){
  float under=step(face,0.);
  float vein=pow(.5+.5*sin(n.x*31.+4.*sin(n.y*19.))*sin(n.y*27.+3.*sin(n.z*23.)),2.5);
  c=mix(c*(.8+.6*sat(face)),lava(vein*.9)*(.10+1.5*vein)*(.35+1.2*exp(-b*.7)),under);
  c+=lava(.9-edge*7.)*exp(-edge*22.)*exp(-b*.5)*2.6;
  // Boulders: scorched rock with embers in the seams, cooling.
  float ember=pow(cr,7.)*exp(-b*.12)+.5*vein*exp(-b*.5);
  vec3 L1=normalize(vec3(-.5,.75,.6));
  vec3 rock=mix(vec3(.42,.39,.40),colour*.7+.08,.45*land)*(.10+.95*sat(dot(N,L1)))*(.55+.7*seed.y);
  rock+=lava(.15+.9*ember)*ember*3.0+vec3(1.,.45,.15)*pow(1.-sat(face),3.)*exp(-b*.5)*.9;
  c=mix(c,rock,s2);
  c=mix(c,vec3(7.,6.3,5.4),exp(-(t-boom)*(t-boom)*40.));
 }
 float close=smoothstep(.8,3.4,mx);
 tint=c*fade*mix(1.,close,step(0.,b));
 body=b>0.?mix(.20,.85,exp(-b*b*30.)):mix(.20,.34,max(land,rift));if(mx<.9&&solid>.5)hide();
}"""

CLOUD = COMMON + """
uniform float spin;uniform vec3 sun;
in vec3 n,east;in vec2 seed;in float glyph,puff,size;
void main(){
 float s=spin+t*.035;float cw=cos(s),sw=sin(s);mat3 M=mat3(cw,0,-sw,0,1,0,sw,0,cw);
 vec3 N=M*n,X=M*east;float far=acos(clamp(-sgn*N.y,-1.,1.)),since=max(t-slam,0.);
 // The first shock sweeps the sky clean.
 // It drifts back thinner, but never over the wound.
 float gone=step(slam,t)*smoothstep(far-.05,far+.12,since*1.15)*(1.-.8*smoothstep(1.6,3.4,since)*smoothstep(.16,.40,far));
 float rise=1.030+.002*seed.x+.12*gone*seed.y*exp(-since*.8);
 vec3 P=centre+N*R*rise;float face=dot(N,normalize(eye-P));
 if((solid>.5&&(puff<.45||gone>.3||mx<2.))||face<.20||gone>=1.||t>boom){hide();return;}
 put(P,X,cross(N,X),size*vec2(.31,.5));st=vec3(q,glyph);
 float day=smoothstep(-.18,.55,dot(N,sun));
 tint=mix(vec3(.90,.95,1.),sea()+.5,.12)*puff*(.05+1.3*day)*(1.-gone)*sat((face-.20)*3.)*smoothstep(.6,2.2,mx);body=.42;
}"""

CORE = COMMON + """
in vec3 n,east,text;in vec2 seed;in float size;
#define glyph text.x
#define idx text.y
#define row text.z
void main(){
 float b=t-boom;if(t<slam){hide();return;}
 float strain=sat((t-slam)/(boom-slam));
 float v=22.+40.*pow(hash(row+floor(idx/64.)*3.7),2.);
 float r=R*.965*(1.-.13*ease((t-boom+1.)/.95))+step(0.,b)*v*(1.-exp(-b*.9))/.9;
 vec3 N=n;if(b>0.)N=turn(n,vec3(0,1,0),b*.5*(seed.x>.5?1.:-1.)*exp(-b*.4));
 vec3 P=centre+N*r;if(b<=0.&&dot(N,eye-P)<0.||b>1.4||(b>0.&&b<.24)||(b>0.&&solid>.5)){hide();return;}
 put(P,east,cross(n,east),size*vec2(.31,.5)*(1.+.35*sat(b)));st=vec3(q,glyph);
 float cool=b>0.?exp(-b*1.15):1.;
 vec3 hue=mix(lava(seed.y),mix(sea()*1.4+.25,vec3(1.,.9,.7),cool),step(0.,b)*.75);
 tint=hue*(b>0.?2.6*exp(-b*2.6)+5.*exp(-b*6.):.7+1.3*strain+3.*pow(strain,14.))*smoothstep(.6,3.,mx);body=.5;
}"""

STREAM = COMMON + """
in float lag,born,azim,low,kind,glyph,world;in vec3 seed;
vec3 ocean(float u){
 // From the open sea, down to the contact, then round the phone like a thread round a spool.
 float s=ease(u/.55),th=mix(low,.42,s),a=azim+2.2*u*u+world*.0;
 vec3 A=vec3(0,world*(TOP+R),0)+R*(1.012+.03*sin(PI*s)*seed.z)*vec3(sin(th)*cos(a),-world*cos(th),sin(th)*sin(a));
 float d=max(u-.42,0.)/.58,rr=(2.35+.75*seed.x+.5*sin(d*3.)*seed.y)*S;
 float a2=a+d*3.6;
 vec3 B=vec3(rr*cos(a2),world*(2.35-3.9*d)*S,rr*sin(a2));
 return mix(A,B,smoothstep(.36,.60,u));
}
// The part of w that points at the middle of the phone, on the level.
vec3 back_(vec3 w){vec3 d=normalize(vec3(-eye.x,0,-eye.z));return d*dot(w,d)+vec3(0,w.y,0);}
vec3 spark(float s){
 float v=3.+15.*seed.x*seed.x;float g=v*(1.-exp(-s*1.5))/1.5;
 vec3 D=normalize(vec3(cos(azim),-world*(.10+.35*seed.y)*(seed.z-.35),sin(azim)));
 return vec3(0,world*(TOP-.03),0)+D*(.8+g);
}
void main(){
 vec3 P,Pn;float I;vec3 c;
 if(kind<.5){
  float u=(t-born-lag*.021)/4.3;if(u<0.||u>1.||solid>.5||t>boom){hide();return;}
  P=ocean(u);Pn=ocean(u+.004);
  float e=max(t-boom,0.);P.xz*=1.+e*7.;Pn.xz*=1.+e*7.;
  vec3 w=P-eye;float side=length(w-back_(w));
  I=smoothstep(0.,.10,u)*(1.-smoothstep(.86,1.,u))*mix(1.,0.,step(dot(P.xz,eye.xz),0.)<.5&&abs(P.y)<2.7*S?smoothstep(1.9*S,1.2*S,side):0.)*(.25+1.5*pow(1.-lag/64.,1.6))*exp(-e*2.5);
  c=mix(world>0.?vec3(.10,.42,1.):vec3(1.,.25,.07),world>0.?vec3(.72,.95,1.):vec3(1.,.82,.45),pow(1.-lag/64.,3.)*.8+.2*seed.z);
 }else{
  if(kind>1.5){
   // Burning rock: a bright head and a tail of cooling text.
   float s=t-boom-.12-lag*.017;if(s<0.||s>4.||solid>.5){hide();return;}
   float v=7.+17.*seed.x;vec3 D=normalize(vec3(sin(low)*cos(azim),cos(low),sin(low)*sin(azim)));
   vec3 O=vec3(0,world*(TOP+R),0)+D*4.;
   P=O+D*v*(1.-exp(-s*.9))/.9+vec3(0,-.25*s*s,0);Pn=O+D*v*(1.-exp(-(s+.01)*.9))/.9+vec3(0,-.25*(s+.01)*(s+.01),0);
   float hd=1.-lag/40.;I=3.2*hd*hd*exp(-s*.75);c=mix(vec3(1.,.22,.05),vec3(1.,.90,.66),hd*hd*exp(-s*.6));
  }else{
  float s=t-slam-lag*.012-.05*seed.z;if(s<0.||s>2.6||solid>.5){hide();return;}
  P=spark(s);Pn=spark(s+.01);
  I=2.6*exp(-s*1.7)*(1.-lag/40.);c=mix(world>0.?vec3(.4,.7,1.):vec3(1.,.5,.2),vec3(1.,.93,.8),exp(-s*2.));
  }}
 vec3 X=normalize(Pn-P+1e-5);if(dot(X,right)<0.)X=-X;
 vec3 V=normalize(eye-P);X=normalize(X-V*dot(X,V)*.7);vec3 Y=normalize(cross(V,X));
 float g=kind<.5?.038:.060;
 put(P,X,Y,vec2(g*.62,g));st=vec3(q,glyph);
 tint=c*I*smoothstep(.6,2.,mx);body=0.;
}"""

SMOKE = COMMON + """
uniform vec3 lamp;uniform float lampOn;
in vec3 n,dir,look;in vec2 seed;in float glyph,world,reach,big,born;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
// Round heads with sharp creases between them, like a cauliflower.
float billow(vec3 p){return abs(2.*noise(p)-1.)*.62+abs(2.*noise(p*2.3+7.)-1.)*.38;}
void main(){
 float b=t-boom-born;if(b<=0.){hide();return;}
 float e=1.-exp(-b*1.25);
 float rad=big*(.18+.82*(1.-exp(-b*.95)))+.10*b;
 vec3 C=vec3(0,world*(TOP+R),0)+dir*(reach*e+.42*b);
 // The smoke rolls: its skin turns outwards from the middle of the blast.
 vec3 ax=normalize(cross(dir,vec3(.3,1.,.2))+1e-4);
 vec3 N=turn(n,ax,.75*b+look.x*6.);
 float d=billow(n*1.9+look*40.+vec3(0,b*.12,0)),big_=noise(n*1.15+look.zxy*50.+b*.05);
 // Parting: each cloud slides away from the line of sight and thins out.
 float gone=sat((t-boom-5.4-1.5*look.y)/1.6),after=step(dot(eye,-fwd)+3.5,dot(C-eye,fwd));
 gone*=mix(1.,.62,after);
 // Clouds that reach the lens thin out letter by letter.
 float thin=1.-smoothstep(1.5,7.,length(C-eye)-rad);
 vec3 off=C-eye;off-=fwd*dot(off,fwd);C+=normalize(off+right*.01)*gone*gone*7.*(1.-after);
 vec3 P=C+N*rad*(.28+.70*d+1.15*big_*big_+.10*noise(n*9.+look*20.));
 vec3 V=normalize(eye-P);float f=dot(N,V);
 float dice=hash(seed.x*91.+seed.y);
 // Ragged edges: fewer letters where the surface turns away.
 if(f<-.05||dice<max(gone,thin)*1.05||dice>.25+f*5.||(solid>.5&&gone>.35)){hide();return;}
 vec3 X=normalize(cross(up,N)+1e-4),Y=cross(N,X);
 // Cooling smoke is only letters: smaller, turned to the lens, with no lit cell behind them.
 float cold=smoothstep(1.4,3.2,b);
 X=normalize(mix(X,right,.75*cold)+1e-4);Y=normalize(mix(Y,up,.75*cold)+1e-4);
 float g=rad*.086;g=min(g,mix(.016,.0125,cold)*length(P-eye));
 put(P,X,Y,vec2(g*.66,g));st=vec3(q,glyph);
 if(mx<1.6){hide();return;}
 float key=sat(dot(N,normalize(right*-.55+up*.75+fwd*-.30)));
 // Fire shows in the creases and dies from the outside in.
 float temp=exp(-b*.54)*(1.25+.5*look.z);
 float k=sat(temp*(1.45-1.5*d)-.12-.10*sat(b-1.));
 vec3 c=mix(vec3(.21,.20,.23),vec3(.50,.45,.43),look.y)*mix((.09+1.25*key*key)*(.18+1.5*d),(.07+1.9*key*key)*(.12+1.9*d*d+.5*big_)*(1.-.85*thin),cold)*(1.25-.95*smoothstep(10.,34.,mx));
 c+=vec3(.95,.34,.10)*exp(-b*.75)*(.30+.7*(1.-d))*.55;
 c+=mix(vec3(1.,.16,.02),vec3(1.,.80,.42),k)*k*k*4.2;
 // Lightning somewhere inside, once the fire is out.
 float beat=floor(t*2.3),into=fract(t*2.3);vec3 at=vec3(hash(beat)-.5,hash(beat+5.)-.5,hash(beat+9.)-.5)*vec3(12.,20.,8.);
 float zap=exp(-into*4.5)*(.6+.4*sin(into*60.))*smoothstep(2.5,3.0,t-boom)*(1.-smoothstep(5.,5.8,t-boom));
 vec3 to=P-at;c+=vec3(.50,.62,1.)*zap*exp(-dot(to,to)*.045)*(.25+1.1*d)*5.;
 // The phone's screen, seen through the smoke.
 vec3 w=P-eye,l=lamp-eye;vec2 s=vec2(dot(w,right),dot(w,up))/dot(w,fwd)-vec2(dot(l,right),dot(l,up))/dot(l,fwd);
 float near=length(s)*length(l);
 c+=vec3(.42,1.,.16)*lampOn*(exp(-near*near*.16)*1.5+exp(-near*.42)*.35)*(.25+1.1*d);
 c*=mix(.62+.75*seed.y,.85+.3*seed.y,cold);
 c*=1.+1.1*cold;
 tint=c*(1.-gone*.75);body=mix(.36,.13,cold)*(1.-.6*thin*cold);
}"""

FLASH = COMMON + """
in vec2 at;in float glyph;
void main(){
 // A wall of light behind the phone: for a moment the phone is only an outline.
 float b=t-boom;float I=exp(-b*b*34.);if(b<0.||I<.01){hide();return;}
 put(fwd*14.+right*at.x+up*at.y,right,up,vec2(.31,.5));st=vec3(q,glyph);
 tint=vec3(7.,6.4*sqrt(I),5.6*I)*I;body=.9;
}"""

EMBER = COMMON + """
in vec3 pos;in vec2 look;
void main(){
 float b=t-boom-4.6;if(b<0.||solid>.5){hide();return;}
 vec3 P=pos*(1.+.02*b)+.35*vec3(sin(t*.5+look.y*40.),sin(t*.4+look.y*70.)+.3*b,cos(t*.45+look.y*90.));
 float s=.035+.05*look.y;put(P,right,up,vec2(.62,1.)*s);st=vec3(q,look.x);
 tint=mix(vec3(1.,.20,.04),vec3(1.,.62,.25),look.y)*(.5+.5*sin(t*(2.+5.*look.y)+look.y*300.))*2.2*sat(b)*smoothstep(1.5,4.,mx);body=0.;
}"""

SHOCK = COMMON + """
in float a,lane,glyph;in vec2 seed;
void main(){
 float b=t-boom-.10;if(b<0.||b>1.5||solid>.5){hide();return;}
 float r=2.+26.*(1.-exp(-b*2.6))-lane*(.12+.5*b);if(r<2.){hide();return;}
 float w=a+.12*b*(lane-4.);vec3 O=vec3(cos(w),0,sin(w)),T=vec3(-sin(w),0,cos(w));
 vec3 P=O*r+vec3(0,(seed.x-.5)*(.05+.25*b)*sin(a*9.+lane),0);
 if(dot(T,right)<0.)T=-T;
 float g=.10+.012*r;put(P,T,normalize(up+O*.3),vec2(g*.62,g));st=vec3(q,glyph);
 tint=mix(vec3(1.,.70,.42),vec3(1.,.95,.88),exp(-lane*.35))*4.5*exp(-lane*.22)*exp(-b*1.7)*(.4+seed.y)*smoothstep(5.,12.,mx)*(1.-smoothstep(9.,19.,r));body=-.25;if(mx<6.)hide();
}"""

PHONE = COMMON + """
uniform mat3 pose;uniform float after,rise,glowUp,glowDown,shine,backlight;
in vec3 pos,ex,ey,col,from,hue;in vec2 half_,small;in float glyph,mark,start,face0;
void main(){
 float x=sat((t-start)/1.9),e=ease(x);
 vec3 P=pose*pos*S+vec3(0,rise,0),X=pose*ex,Y=pose*ey,N=cross(X,Y);
 vec2 h=half_*S;vec3 A=from;
 if(x<1.){
  // From the letter, round the axis, onto the shell.
  A.z+=.10*sin(A.x*1.3+t*1.6);
  float a0=atan(A.z,A.x),a1=atan(P.z,P.x);if(a1<a0)a1+=2.*PI;a1+=2.*PI;
  float r0=length(A.xz),r1=length(P.xz),a=mix(a0,a1,e),r=mix(r0,r1,ease(x*1.1))+1.1*sin(PI*e);
  vec3 B=vec3(cos(a)*r,mix(A.y,P.y,ease(x*1.25)),sin(a)*r);
  vec3 T=vec3(-sin(a),0,cos(a));if(dot(T,right)<0.)T=-T;
  float m=smoothstep(0.,.10,e)*(1.-smoothstep(.86,1.,e));
  P=x<=0.?A:B;
  X=normalize(mix(mix(vec3(1,0,0),X,step(.5,e)),T,m));Y=normalize(mix(mix(vec3(0,1,0),Y,step(.5,e)),vec3(0,1,0),m));
  h=mix(small,half_*S,e);if(mark<0.)h*=e;
 }
 float fly=x>0.&&x<1.?1.:0.;
 if(solid>.5&&(fly>.5||mark<0.)){hide();return;}
 vec3 V=normalize(eye-P);float f=dot(N,V);
 if(x>=1.&&f<-.02){hide();return;}
 if(x<=0.&&mark<0.){hide();return;}
 put(P,X,Y,h);st=vec3(q,glyph);
 if(t>boom&&t<boom+.34)gl_Position.z=gl_Position.w*.1+.1*gl_Position.z;   // the outline stays whole
 vec3 key=normalize(V+vec3(-.35,.55,.1));
 float d=sat(dot(N,key)),s=pow(sat(dot(N,normalize(key+V))),26.);
 vec3 c=col*(.22+1.25*d*d)+vec3(.8,.88,1.)*s*.8*(col.b+.12);
 c+=mix(vec3(1.,.62,.30),vec3(.35,.65,1.),.5+.5*N.x)*after*(.15+.8*pow(1.-sat(f),1.6)+.35*sat(-N.y))*(.25+col.b);
 c+=(vec3(.12,.42,1.)*glowUp*sat(N.y*.8+.35)+vec3(1.,.22,.05)*glowDown*sat(-N.y*.8+.35))*(.18+col.b)*(.5+.9*pow(1.-sat(f),2.));
 c+=vec3(1.,.86,.66)*shine*(.10+.9*pow(1.-sat(f),1.5));
 // A slow glint of brighter text travels down the shell.
 c*=.85+.5*pow(.5+.5*sin(pos.y*2.2+pos.x*.8+t*1.5),8.);
 // Light from the screen spills onto the frame around it.
 vec2 k=max(abs(pos.xy-vec2(0,1.18))-vec2(.74,.48),0.);c+=vec3(.45,1.,.22)*backlight*exp(-length(k)*7.)*step(0.,pos.z)*.30*(1.-step(mark,-.5));
 if(mark<0.)c=vec3(.004,.010,.03);
 c*=1.-.97*(t>boom?exp(-(t-boom)*(t-boom)*12.):0.);
 float sweep=pow(.5+.5*sin(from.x*.55+from.y*.5-t*2.6),10.);
 vec3 title=hue*(face0>.5?1.75+1.8*sweep:.13)*(.8+.35*hash(glyph+from.x));
 if(x<1.)c=mix(title,mix(vec3(.75,.85,1.),hue,.5)*1.1,smoothstep(0.,.25,e));
 if(x>=1.)c+=vec3(.7,.9,1.)*exp(-(t-start-1.9)*3.5)*1.3;
 tint=c*(mark<0.?1.:mix(1.,smoothstep(1.,3.,mx),fly));
 body=x<=0.?(face0>.5?.36:.22):.38;
 if(mark<0.)body=-1.;
}"""

LCD = COMMON + """
uniform sampler2D lcd;uniform mat3 pose;uniform float rise,backlight,ready,shine;
in vec3 pos;in vec2 cell_;in float glyph;
void main(){
 float on=sat((ready-cell_.y/48.)*6.);
 vec3 P=pose*pos*S+vec3(0,rise,0),X=pose*vec3(1,0,0),Y=pose*vec3(0,1,0),N=pose[2];
 if(on<=0.||dot(N,eye-P)<0.){hide();return;}
 put(P,X,Y,vec2(.0088,.0100)*S*mix(3.,1.,on));st=vec3(q,glyph);
 if(t>boom&&t<boom+.34)gl_Position.z=gl_Position.w*.1+.1*gl_Position.z;
 float ink=texelFetch(lcd,ivec2(cell_),0).r;
 vec3 lit=mix(vec3(.30,.36,.16)*.20,vec3(.50,.95,.16)*1.0,backlight);
 vec3 c=mix(lit*(.86+.14*hash(cell_.x+cell_.y*91.)),vec3(.004,.016,.006),ink);
 c*=1.-.9*(t>boom?exp(-(t-boom)*(t-boom)*12.):0.);
 tint=c*on+vec3(1.,.9,.7)*shine*.10;body=.80;
}"""

STAR = COMMON + """
in vec3 pos;in vec2 look;
void main(){
 if(solid>.5){hide();return;}
 float s=.10+.16*look.y;put(pos,right,up,vec2(.62,1.)*s);st=vec3(q,look.x);
 tint=vec3(.72,.82,1.)*(.18+1.3*pow(look.y,6.))*(.75+.25*sin(t*2.+look.y*90.));body=0.;
}"""

TITLE = [('CAN A', 3.42, 2.42, 5.2), ('NOKIA', 2.16, -.10, 8.6), ('STOP AN', -.38, -1.38, 6.6), ('INCURSION?', -1.68, -3.28, 8.9)]


def display(size):
    for name in ('ariblk.ttf', 'Impact.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return monospace(size)


def title(source, gh=.108):
    """Letters filled with rows of code, four layers deep."""
    font, rows, seen = display(300), [], 0
    for word, top, bottom, wide in TITLE:
        box = font.getbbox(word)
        im = Image.new('L', (box[2] - box[0], box[3] - box[1]))
        ImageDraw.Draw(im).text((-box[0], -box[1]), word, font=font, fill=255)
        mask = np.asarray(im) > 127
        ys = np.arange(top - gh / 2, bottom, -gh * .94)
        xs = np.arange(-wide / 2, wide / 2, gh * .62)
        for y in ys:
            v = int((top - y) / (top - bottom) * (mask.shape[0] - 1))
            u = ((xs + wide / 2) / wide * (mask.shape[1] - 1)).astype(int)
            x = xs[mask[v, u]]
            hue = (.62, 1.0, .26) if word == 'NOKIA' else (.95, .97, 1.0)
            for layer in range(4):
                n = len(x)
                rows.append(np.column_stack([x, np.full(n, y), np.full(n, .35 - .15 * layer), np.tile(hue, (n, 1)),
                                             np.full(n, float(layer == 0)), text_ids(n, source, seen + layer * 31)]))
            seen += len(x)
    return np.concatenate(rows[::-1]), (gh * .31, gh / 2)


def threads(rng, source):
    out = []
    for i in range(1240):
        ocean = i < 560
        n = 64 if ocean else 40
        k = np.zeros((n, 10))
        k[:, 0] = np.arange(n)
        k[:, 1] = SLAM + .9 + (BOOM - SLAM - 2.2) * rng.random() ** .8
        k[:, 2] = rng.random() * 2 * np.pi
        k[:, 3] = rng.uniform(.75, 1.5) if i < 900 else np.arccos(rng.uniform(-1, 1))
        k[:, 4] = 0 if ocean else 1 if i < 900 else 2
        k[:, 5] = text_ids(n, source, int(rng.integers(9000)))
        k[:, 6] = 1 if i % 2 else -1
        k[:, 7:] = rng.random(3)
        out.append(k)
    m = np.concatenate(out)
    return dict(lag=m[:, 0], born=m[:, 1], azim=m[:, 2], low=m[:, 3], kind=m[:, 4], glyph=m[:, 5], world=m[:, 6], seed=m[:, 7:])


def smoke(rng, source, clouds=440, each=1000):
    """Clouds are balls of text. Two blasts, one from each Earth, and a belt pushed out from between them."""
    i = np.arange(each)
    z = 1 - 2 * (i + .5) / each
    a = i * np.pi * (3 - 5 ** .5)
    ball = np.column_stack([np.sqrt(1 - z * z) * np.cos(a), z, np.sqrt(1 - z * z) * np.sin(a)])
    out = []
    for c in range(clouds):
        d = rng.normal(size=3)
        belt = c % 5 == 0
        if belt:
            d[1] *= .25
        d /= np.linalg.norm(d)
        reach = rng.uniform(3, 12) if belt else 14 * rng.random() ** .6
        out.append(np.column_stack([ball, np.tile(d, (each, 1)), np.tile(rng.random(3), (each, 1)), rng.random((each, 2)),
                                    text_ids(each, source, int(rng.integers(20000))),
                                    np.tile([0 if belt else 1 if c % 2 else -1, reach, rng.uniform(1.5, 3.7),
                                             .10 + .035 * reach * rng.random()], (each, 1))]))
    m = np.concatenate(out)
    return dict(n=m[:, :3], dir=m[:, 3:6], look=m[:, 6:9], seed=m[:, 9:11], glyph=m[:, 11], world=m[:, 12], reach=m[:, 13],
                big=m[:, 14], born=m[:, 15])


def gap(t):
    """Distance between each Earth and the end of the phone. Negative: the phone is sinking in."""
    if t < SLAM:
        x = t / SLAM
        return 1.3 * (1 - x) + 2.79 * (1 - x ** 13)
    s = t - SLAM
    return -.07 * (1 - np.exp(-7 * s) * np.cos(16 * s)) - .42 * (s / (BOOM - SLAM)) ** 2.2


def shake(t):
    a = sum(k * np.exp(-(t - at) * d) for at, k, d in ((SLAM, .42, 2.6), (BOOM, .75, 1.7)) if t >= at)
    if SLAM < t < BOOM:
        a += .035 * ((t - SLAM) / (BOOM - SLAM)) ** 3
    return a * np.array([np.sin(t * 47) + .5 * np.sin(t * 83 + 1), np.sin(t * 53 + 2) + .5 * np.sin(t * 91)]) * .6


def turn(yaw, pitch, roll):
    a, b, c = np.radians([yaw, pitch, roll])
    ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    return rz @ rx @ ry


def make(engine):
    ctx = engine.ctx
    rng = np.random.default_rng(11)
    source = ''.join(Path(m).read_text(encoding='utf-8') for m in (__file__, earth.__file__, phone.__file__))
    code = source[source.index('uniform vec3 eye'):]

    # Phone and title share their glyphs: the question becomes the answer.
    ph = phone.build(code)
    slots, small = title(code)
    order = np.argsort(np.round(ph['pos'][:, 1] / .08), kind='stable')
    n = max(len(order), len(slots))
    a, b = order[np.arange(n) * len(order) // n], np.arange(n) * len(slots) // n
    shell = {k: v[a] for k, v in ph.items()}
    s = slots[b]
    start = BREAK + 2.1 * np.arange(n) / n + .006 * (np.arange(n) % 64)
    vao_phone = engine.glyphs(PHONE, FRAG, dict(pos=shell['pos'], ex=shell['ex'], ey=shell['ey'], col=shell['col'],
                                               half_=shell['half'], glyph=shell['glyph'], mark=shell['mark'], start=start, hue=s[:, 3:6],
                                               small=np.tile(small, (n, 1)), face0=s[:, 6], **{'from': s[:, :3]}))
    px = phone.pixels()
    vao_lcd = engine.glyphs(LCD, FRAG, dict(pos=px['pos'], cell_=px['cell'], glyph=px['glyph']))
    lcd = ctx.texture(phone.LCD, 1)
    lcd.filter = gl.NEAREST, gl.NEAREST

    # The phone meets both worlds on dry land: the tip of Africa above, the foot of the Alps below.
    worlds, extra = [], 0
    for sign, contact, facing in ((1, (27, -26), 48), (-1, (12, 49), 120)):
        g = earth.globe(rng, code, R, contact, facing, sign)
        N = g['n']
        bend = N + .22 * np.column_stack([earth.noise(N * 3 + 9 * k, 20 + k) for k in range(3)])
        puff = (.55 * earth.noise(bend * [3.2, 6.5, 3.2], 24) + .30 * earth.noise(bend * [8, 15, 8], 25) + .15 * earth.noise(bend * 34, 26))
        keep = puff > .53
        cloud = engine.glyphs(CLOUD, FRAG, dict(n=N[keep], east=g['east'][keep], seed=g['seed'][keep], glyph=g['text'][keep, 0],
                                                size=g['size'][keep], puff=np.minimum((puff[keep] - .52) * 11, 1.1)))
        some = (g['text'][:, 1] // 64 + g['text'][:, 2]) % 2 == 0
        core = engine.glyphs(CORE, FRAG, {k: g[k][some] for k in ('n', 'east', 'seed', 'text', 'size')})
        worlds.append((sign, engine.glyphs(EARTH, FRAG, g), cloud, core))
        extra += len(N) + cloud[2] + core[2]
    stream = engine.glyphs(STREAM, FRAG, threads(rng, code))
    cloudy = engine.glyphs(SMOKE, FRAG, smoke(rng, code))
    gx, gy = np.meshgrid(np.arange(-20, 20, .62), np.arange(-32, 32, 1.0))
    wall = engine.glyphs(FLASH, FRAG, dict(at=np.column_stack([gx.ravel(), gy.ravel()]), glyph=text_ids(gx.size, code)))
    lane, around = np.meshgrid(np.arange(14), np.arange(900) / 900 * 2 * np.pi, indexing='ij')
    shock = engine.glyphs(SHOCK, FRAG, dict(a=around.ravel(), lane=lane.ravel(), glyph=text_ids(lane.size, code),
                                            seed=rng.random((lane.size, 2))))
    pos = rng.uniform(-1, 1, (1500, 3)) * [9, 14, 11]
    pos = pos[(np.abs(pos[:, 0]) > 1.9) | (pos[:, 2] < -1.5)]
    ember = engine.glyphs(EMBER, FRAG, dict(pos=pos, look=np.column_stack([text_ids(len(pos), code), rng.random(len(pos))])))
    v = rng.normal(size=(2600, 3))
    pos = v / np.linalg.norm(v, axis=1)[:, None] * rng.uniform(48, 68, (len(v), 1))
    star = engine.glyphs(STAR, FRAG, dict(pos=pos, look=np.column_stack(
        [rng.choice([CHARS.index(c) for c in '...::+*'], len(v)), rng.random(len(v))])))
    total = n + len(px['pos']) + extra + stream[2] + star[2] + cloudy[2] + wall[2] + shock[2] + ember[2]
    print(total, 'glyphs')

    def draw(t):
        D, el, az, roll, ty = spline(KEYS, t)
        el, az, roll = np.radians([el, az, roll])
        back = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)])
        right = np.array([np.cos(az), 0, -np.sin(az)])
        up = np.cross(back, right)
        jolt = shake(t) * min(D / 20, 1)
        eye = np.array([0, ty, 0]) + back * D + right * jolt[0] + up * jolt[1]
        right, up = right * np.cos(roll) + up * np.sin(roll), up * np.cos(roll) - right * np.sin(roll)

        yaw, pitch, tilt, rise = spline(POSE, t)
        ring = t - CALL
        if ring > 0:
            tilt += 1.6 * np.sin(ring * 95) * (np.sin(ring * 2 * np.pi * .75) > 0)
        pose = turn(yaw, pitch, tilt)
        g_ = gap(t)
        spin = -.80 + .184 * min(t, SLAM) + .184 * (1 - np.exp(-max(t - SLAM, 0) * 3)) / 3 + .012 * max(t - SLAM, 0)
        near = np.exp(-max(g_, 0) * .8) if t < BOOM else np.exp(-(t - BOOM) * .8)
        lit = np.clip((t - 6.6) / .7, 0, 1)
        backlight = lit * (1 if t < CALL - 1.6 else 1 - .8 * np.clip((t - CALL + 1.6) * 2, 0, 1) + .8 * np.clip((t - CALL) * 12, 0, 1))
        shine = 2.2 * np.exp(-(t - BOOM) * 1.1) if t >= BOOM else .9 * np.exp(-(t - SLAM) * 4) if t >= SLAM else 0
        dots = phone.screen(t, SLAM, BOOM, CALL)
        lcd.write((dots * 255).astype('u1').tobytes(), alignment=1)
        lcd.use(1)
        engine.glow = 1.15 + (1.1 * np.exp(-((t - BOOM) / .2) ** 2) if t >= BOOM else 0)
        sun = np.array([-.55, .30, .78])
        sun = sun[0] * right + sun[1] * np.array([0, 1, 0]) + sun[2] * back
        shared = dict(eye=tuple(eye), right=tuple(right), up=tuple(up), fwd=tuple(-back), t=t, slam=SLAM, boom=BOOM, call=CALL, R=R,
                      res=(W, H), sun=tuple(sun / np.linalg.norm(sun)), spin=spin,
                      pose=tuple(pose.T.ravel()), rise=rise, glowUp=1.5 * near, glowDown=1.5 * near, shine=shine, backlight=backlight, after=np.clip((t - BOOM - 1) / 3, 0, 1),
                      ready=2 * lit, lcd=1, lamp=tuple(pose @ [0, 1.18 * S, .5 * S] + [0, rise, 0]),
                      lampOn=np.clip((t - BOOM - 4.3) / 1.5, 0, 1) * (1 - .75 * np.clip(t - 25.4, 0, 1)) * (.8 + .2 * np.sin(t * 5)))

        def show(item, solid, sign=0):
            p, vao, count = item
            for key, val in shared.items():
                if key in p:
                    p[key] = val
            if 'solid' in p:
                p['solid'] = solid
            if 'sgn' in p:
                p['sgn'] = sign
            if 'centre' in p:
                p['centre'] = 0, sign * (TOP + R + g_), 0
            vao.render(gl.TRIANGLE_STRIP, vertices=4, instances=count)

        ctx.enable(gl.DEPTH_TEST)
        ctx.disable(gl.BLEND)
        ctx.depth_func = '<='
        for solid in (1, 0):
            if not solid:
                ctx.enable(gl.BLEND)
                ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
                engine.hdr.depth_mask = False
                show(star, 0)
            if BOOM <= t < BOOM + .5:
                show(wall, solid)
            for sign, item, cloud, core in worlds:
                if t > SLAM:
                    show(core, solid, sign)
                show(item, solid, sign)
                show(cloud, solid, sign)
            show(vao_phone, solid)
            if lit > 0:
                show(vao_lcd, solid)
            if t > BOOM:
                show(cloudy, solid)
            if not solid and t > SLAM:
                show(stream, 0)
                if t > BOOM:
                    show(shock, 0)
                    show(ember, 0)
        engine.hdr.depth_mask = True
    return draw
