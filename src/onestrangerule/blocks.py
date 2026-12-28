"""Draws the blocky 3D town on the graphics card: rounded boxes, light, shadows and faces.

Knows nothing about stories, see film.py."""

import math
import os

import cairo
import moderngl
import numpy as np

W, H = (1080, 1920)

SS = 1.5

TAU = math.tau

I4 = np.eye(4)


def mv(x=0, y=0, z=0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def rx(a):
    c, s = (math.cos(a), math.sin(a))
    m = np.eye(4)
    m[1, 1] = c
    m[1, 2] = -s
    m[2, 1] = s
    m[2, 2] = c
    return m


def ry(a):
    c, s = (math.cos(a), math.sin(a))
    m = np.eye(4)
    m[0, 0] = c
    m[0, 2] = s
    m[2, 0] = -s
    m[2, 2] = c
    return m


def rz(a):
    c, s = (math.cos(a), math.sin(a))
    m = np.eye(4)
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    return m


def sc(k):
    m = np.eye(4)
    m[0, 0] = m[1, 1] = m[2, 2] = k
    return m


def sm(x, a=0.0, b=1.0):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


def rgb(h):
    return tuple((int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)))


class Bag:
    """A list of shapes. Surface: 0 plain, above 0 glows, -1 grass, -2 bricks, -3 planks, -4 tiles."""

    def __init__(self):
        self.d = {"box": [], "cyl": [], "wedge": []}
        self.faces = []
        self.lamps = []

    def add(self, kind, M, x, y, z, hx, hy, hz, col, r=0.06, em=0.0, rot=None):
        m = M.copy()
        m[:3, 3] = M[:3, 0] * x + M[:3, 1] * y + M[:3, 2] * z + M[:3, 3]
        if rot is not None:
            m = m @ rot
        k = math.sqrt(m[0, 0] ** 2 + m[1, 0] ** 2 + m[2, 0] ** 2)
        q = m[:3, :3] / k
        self.d[kind].append(
            (*q[0], m[0, 3], *q[1], m[1, 3], *q[2], m[2, 3], hx * k, hy * k, hz * k, min(r, hx, hy, hz) * k, *col, em)
        )

    def box(self, *a, **k):
        self.add("box", *a, **k)

    def cyl(self, *a, **k):
        self.add("cyl", *a, **k)

    def wedge(self, *a, **k):
        self.add("wedge", *a, **k)

    def ball(self, M, x, y, z, r, col, em=0.0):
        self.add("box", M, x, y, z, r, r, r, col, r=r, em=em)

    def face(self, M, x, y, z, w, h, cell):
        m = M @ mv(x, y, z)
        self.faces.append((*m[0], *m[1], *m[2], w, h, *cell))


def _box():
    a = [-math.pi / 4, -math.pi / 8, 0, 0, math.pi / 8, math.pi / 4]
    sg = [-1, -1, -1, 1, 1, 1]
    v = []
    for ax in range(3):
        for f in (-1, 1):

            def P(i, j):
                d = np.zeros(3)
                s = np.zeros(3)
                u, w = ((ax + 1) % 3, (ax + 2) % 3)
                d[ax] = f
                d[u] = math.tan(a[i])
                d[w] = math.tan(a[j])
                s[ax] = f
                s[u] = sg[i]
                s[w] = sg[j]
                return [*s, *d / np.linalg.norm(d)]

            for i in range(5):
                for j in range(5):
                    q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                    q = q if f > 0 else q[::-1]
                    v += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return np.array(v, "f4")


def _cyl(n=28):
    v = []
    for i in range(n):
        a, b = (i * TAU / n, (i + 1) * TAU / n)
        p = lambda t, y, nn: [math.cos(t), y, math.sin(t), *nn]
        na, nb = ((math.cos(a), 0, math.sin(a)), (math.cos(b), 0, math.sin(b)))
        v += [p(a, -1, na), p(a, 1, na), p(b, 1, nb), p(a, -1, na), p(b, 1, nb), p(b, -1, nb)]
        for y in (-1, 1):
            t = [[0, y, 0, 0, y, 0], p(a, y, (0, y, 0)), p(b, y, (0, y, 0))]
            v += t if y < 0 else t[::-1]
    return np.array(v, "f4")


def _wedge():
    """A roof: ridge along x."""
    v = []
    A, B, C, D = ((-1, -1, 1), (1, -1, 1), (1, -1, -1), (-1, -1, -1))
    E, F = ((-1, 1, 0), (1, 1, 0))

    def tri(a, b, c):
        n = np.cross(np.subtract(b, a), np.subtract(c, a))
        n = n / np.linalg.norm(n)
        v.extend([[*q, *n] for q in (a, b, c)])

    for t in ((A, B, F), (A, F, E), (C, D, E), (C, E, F), (D, A, E), (B, C, F), (D, C, B), (D, B, A)):
        tri(*t)
    return np.array(v, "f4")


VS = """#version 330
in vec3 a; in vec3 n; in vec4 m0; in vec4 m1; in vec4 m2; in vec4 h; in vec4 c; uniform mat4 VP; uniform mat4 LP; uniform int shape;
out vec3 P; out vec3 N; out vec4 C; out vec4 L; out vec3 O; flat out vec3 S;
void main(){ vec3 p,q=n; if(shape==0) p=a*(h.xyz-h.w)+n*h.w; else { p=a*h.xyz; q=normalize(n/max(h.xyz,vec3(1e-4))); }
 vec4 w=vec4(p,1); P=vec3(dot(m0,w),dot(m1,w),dot(m2,w)); N=vec3(dot(m0.xyz,q),dot(m1.xyz,q),dot(m2.xyz,q)); C=c; O=p; S=q; L=LP*vec4(P+N*.05,1); gl_Position=VP*vec4(P,1); }"""

LIGHT = """
uniform vec3 eye,sunD,sunC,skyC,gndC,fogC; uniform float fogK,night; uniform sampler2DShadow sh; uniform vec3 lp[6]; uniform vec3 lc[6]; uniform int nl;
float shade(vec4 L){ vec3 p=L.xyz/L.w*.5+.5; if(p.x<0||p.x>1||p.y<0||p.y>1||p.z>1) return 1.; float s=0; for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++) s+=texture(sh,vec3(p.xy+vec2(i,j)*.00042,p.z-.0009)); return s/25.; }
vec3 lit(vec3 k,vec3 N,vec3 P,vec4 L,float em){ k=pow(k,vec3(2.2)); vec3 V=normalize(eye-P); float d=max(dot(N,sunD),0.); d*=d>0?shade(L):0.; vec3 l=mix(gndC,skyC,N.y*.5+.5)+sunC*d; float sp=pow(max(dot(N,normalize(V+sunD)),0.),38.)*d*.22;
 for(int i=0;i<nl;i++){ vec3 t=lp[i]-P; float r=length(t); l+=lc[i]*max(dot(N,t/r)*.75+.25,0.)/(1.+.05*r*r); }
 l+=(skyC+.12)*.38*max(dot(N,V),0.); l+=skyC*.35*pow(1.-max(dot(N,V),0.),3.); vec3 o=k*l+sunC*sp; if(em>0) o=mix(o,k*1.7,min(em,1.)); float f=1.-exp(-pow(length(eye-P)*fogK,1.6)); o=mix(o,pow(fogC,vec3(2.2)),f);
 o=o*1.12*(1.+o*.10)/(1.+o*.56); return pow(max(o*1.12,0.),vec3(1/2.2)); }
"""

FS = (
    "#version 330\nin vec3 P; in vec3 N; in vec4 C; in vec4 L; in vec3 O; flat in vec3 S; out vec4 o;"
    + LIGHT
    + """
float rnd(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5); }
void main(){ vec3 k=C.rgb; vec3 n=normalize(N); float e=C.a; vec2 u=abs(n.y)>.6?P.xz:(abs(n.x)>abs(n.z)?P.zy:P.xy);
 if(e<-3.5){ vec2 g=floor(u/2.); k*=mod(g.x+g.y,2.)<1.?1.:.86; } else if(e<-2.5){ float r=floor(u.y/.9); k*=.93+.12*rnd(vec2(r,floor(u.x/7.+r*.37))); k*=1.-.22*smoothstep(.05,.0,abs(fract(u.y/.9)-.03)); }
 else if(e<-1.5){ float r=floor(u.y/.55); vec2 b=vec2(u.x/1.3+mod(r,2.)*.5,u.y/.55); k*=.94+.12*rnd(floor(b)); vec2 f=fract(b); k=mix(k,k*1.16,step(f.x,.05)+step(f.y,.10)); }
 else if(e<-.5){ vec2 g=floor(u/3.); k*=.97+.06*mod(g.x+g.y,2.)+.05*(rnd(floor(u*2.))-.5); }
 o=vec4(lit(k,n,P,L,max(e,0.)),max(e,0.)); }"""
)

FVS = """#version 330
in vec2 q; in vec4 m0; in vec4 m1; in vec4 m2; in vec2 s; in vec4 uv; uniform mat4 VP; uniform mat4 LP; out vec2 t; out vec3 P; out vec3 N; out vec4 L;
void main(){ vec4 w=vec4(q*s,0,1); P=vec3(dot(m0,w),dot(m1,w),dot(m2,w)); N=normalize(vec3(m0.z,m1.z,m2.z)); L=LP*vec4(P+N*.05,1); t=uv.xy+(q*vec2(.5,-.5)+.5)*uv.zw; gl_Position=VP*vec4(P,1); gl_Position.z-=.0004*gl_Position.w; }"""

FFS = (
    "#version 330\nin vec2 t; in vec3 P; in vec3 N; in vec4 L; uniform sampler2D tx; uniform float flat_; out vec4 o;"
    + LIGHT
    + "void main(){ vec4 c=texture(tx,t); if(c.a<.02) discard; c.rgb/=c.a; o=vec4(lit(c.rgb,N,P,L,flat_),c.a); }"
)

QV = "#version 330\nin vec2 q; out vec2 t; void main(){ t=q*.5+.5; gl_Position=vec4(q,0.99999,1); }"

SKY = """#version 330
in vec2 t; out vec4 o; uniform vec3 top,low; uniform float night,pitch,seed; float r(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5); }
void main(){ float y=clamp(t.y*.9+pitch,0.,1.); vec3 c=mix(low,top,pow(y,.8)); if(night>.5){ vec2 g=floor(t*vec2(60,106)); float s=r(g+seed); vec2 f=fract(t*vec2(60,106))-.5; if(s>.975) c+=smoothstep(.22,.0,length(f))*(s-.96)*22.*vec3(.9,.95,1); } o=vec4(c,0); }"""

AO = """#version 330
in vec2 t; out float o; uniform sampler2D d; uniform mat4 IP; uniform float nr,fr,sx,sy; float lz(vec2 u){ float z=texture(d,u).r*2.-1.; return 2.*nr*fr/(fr+nr-z*(fr-nr)); }
vec3 pos(vec2 u){ float z=lz(u); return vec3((u*2.-1.)*vec2(sx,sy)*z,-z); }
void main(){ vec3 p=pos(t); if(-p.z>120.){ o=1.; return; } vec2 e=1./vec2(textureSize(d,0)); vec3 a=pos(t+vec2(e.x*1.5,0))-p,b=p-pos(t-vec2(e.x*1.5,0)),c=pos(t+vec2(0,e.y*1.5))-p,f=p-pos(t-vec2(0,e.y*1.5)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(f.z)?c:f));
 float g=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283,s=0.; for(int i=0;i<16;i++){ float r=(float(i)+.5)/16.,an=g+float(i)*2.4; vec2 u=t+vec2(cos(an),sin(an))*r*1.1/vec2(sx,sy)/-p.z*.5; vec3 v=pos(u)-p; float l=length(v); s+=max(0.,dot(v/l,n)-.08)*smoothstep(1.6,.2,l); } o=clamp(1.-s/16.*1.9,0.,1.); }"""

POST = """#version 330
in vec2 t; out vec4 o; uniform sampler2D c,a,d; uniform float dark,dof,focus,nr,fr; float lz(vec2 u){ float z=texture(d,u).r*2.-1.; return 2.*nr*fr/(fr+nr-z*(fr-nr)); }
void main(){ vec2 e=1./vec2(1080,1920); vec3 k=texture(c,t).rgb; float z=lz(t);
 float b=dof*clamp((z-focus*1.35)/(focus*2.2),0.,1.); if(b>.04){ vec3 s=k; float w=1.; for(int i=0;i<28;i++){ float r=sqrt((float(i)+.5)/28.),g=float(i)*2.4; vec2 u=t+vec2(cos(g),sin(g))*r*b*9.*e; if(lz(u)>focus*1.3){ s+=texture(c,u).rgb; w+=1.; } } k=s/w; }
 float q=0.; vec2 f=1./vec2(textureSize(a,0)); for(int i=-2;i<2;i++) for(int j=-2;j<2;j++) q+=texture(a,t+(vec2(i,j)+.5)*f).r; k*=mix(vec3(.30,.27,.42),vec3(1),q/16.);
 vec3 g=vec3(0); for(int i=0;i<24;i++){ float r=sqrt((float(i)+.5)/24.)*46.,n=float(i)*2.4; vec4 s=textureLod(c,t+vec2(cos(n),sin(n))*r*e,2.); g+=s.rgb*min(s.a,1.); } k+=g/24.*.55;
 float l=dot(k,vec3(.3,.59,.11)); k=mix(vec3(l),k,1.16); vec2 v=t-.5; k*=1.-.42*dot(v,v); o=vec4((k*(1.-dark)).bgr,1); }"""


def persp(fov, near, far):
    f = 1 / math.tan(fov / 2)
    a = W / H
    return np.array(
        [
            [f / a, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)],
            [0, 0, -1, 0],
        ]
    )


def look(e, t, roll=0):
    e, t = (np.array(e, float), np.array(t, float))
    f = t - e
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 1, 0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[0, :3] = r
    m[1, :3] = u
    m[2, :3] = -f
    m[:3, 3] = -m[:3, :3] @ e
    return rz(roll) @ m


TIMES = dict(
    morning=((-0.55, 0.62, 0.62), (2.5, 2.0, 1.45), (0.62, 0.7, 0.88), (0.42, 0.36, 0.32), "5aa9e6", "ffe3c2", 0),
    day=((0.45, 0.8, 0.52), (2.5, 2.3, 1.95), (0.66, 0.8, 1.0), (0.4, 0.4, 0.34), "3f9bf0", "c9ecff", 0),
    sunset=((-0.75, 0.36, 0.5), (3.0, 1.45, 0.62), (0.58, 0.48, 0.72), (0.44, 0.28, 0.3), "5a4fa3", "ffab66", 0),
    night=((0.4, 0.75, 0.55), (0.3, 0.42, 0.8), (0.17, 0.22, 0.44), (0.08, 0.09, 0.18), "0a1030", "2c3a78", 1),
)

FONT = os.environ.get("ONESTRANGERULE_FONT", "Ubuntu Sans")  # cairo falls back to another font when it is missing


def _context():
    """A drawing context without a window: EGL works on servers, the default is for Windows and macOS."""
    try:
        return moderngl.create_standalone_context(backend="egl")
    except Exception:
        return moderngl.create_standalone_context()


class Stage:
    """Owns everything on the graphics card, and turns a Bag of shapes into a picture."""

    def __init__(self):
        c = self.c = _context()
        self.w, self.h = (int(W * SS), int(H * SS))
        self.p = c.program(vertex_shader=VS, fragment_shader=FS)
        self.ps = c.program(
            vertex_shader=VS.replace("L=LP*vec4(P+N*.05,1); ", "")
            .replace("out vec4 L;", "")
            .replace("uniform mat4 LP;", ""),
            fragment_shader="#version 330\nvoid main(){}",
        )
        self.pf = c.program(vertex_shader=FVS, fragment_shader=FFS)
        self.sky = c.program(vertex_shader=QV, fragment_shader=SKY)
        self.ao = c.program(vertex_shader=QV, fragment_shader=AO)
        self.post = c.program(vertex_shader=QV, fragment_shader=POST)
        self.quad = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4"))
        self.mesh = {k: c.buffer(f().tobytes()) for k, f in (("box", _box), ("cyl", _cyl), ("wedge", _wedge))}
        self.dep = c.depth_texture((self.w, self.h))
        self.dep.compare_func = ""
        self.dep.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.col = c.texture((self.w, self.h), 4)
        self.fb = c.framebuffer([self.col], self.dep)
        self.sm = c.depth_texture((3072, 3072))
        self.sm.compare_func = "<="
        self.sm.repeat_x = self.sm.repeat_y = False
        self.sf = c.framebuffer(depth_attachment=self.sm)
        self.at = c.texture((W // 2, H // 2), 1)
        self.at.repeat_x = self.at.repeat_y = False
        self.af = c.framebuffer([self.at])
        self.out = c.framebuffer([c.texture((W, H), 4)])
        self.atlas = self.texture(faces())
        self.sign = None
        self.sets = {}
        self.q = {
            n: c.vertex_array(p, [(self.quad, "2f", "q")])
            for n, p in (("sky", self.sky), ("ao", self.ao), ("post", self.post))
        }
        self.inst = {k: c.buffer(reserve=80 * 9000, dynamic=True) for k in self.mesh}
        self.va = {}

    def texture(self, surf):
        a = np.ndarray((surf.get_height(), surf.get_width(), 4), np.uint8, surf.get_data()).copy()
        t = self.c.texture(a.shape[1::-1], 4, a.tobytes())
        t.swizzle = "BGRA"
        t.build_mipmaps()
        t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        t.anisotropy = 8
        return t

    def arrays(self, prog, k, buf):
        names = [n for n in ("m0", "m1", "m2", "h", "c") if n in prog]
        fmt = " ".join(("4f" if n in names else "16x" for n in ("m0", "m1", "m2", "h", "c")))
        mesh = (self.mesh[k], "3f 3f", "a", "n")
        return self.c.vertex_array(prog, [mesh, (buf, fmt + "/i", *names)], skip_errors=True)

    def keep(self, key, bag):
        """Uploads a set that does not move."""
        self.sets[key] = [
            (k, b, len(v)) for k, v in bag.d.items() if v for b in [self.c.buffer(np.array(v, "f4").tobytes())]
        ]
        self.sets[key] = [(k, n, self.arrays(self.p, k, b), self.arrays(self.ps, k, b)) for k, b, n in self.sets[key]]

    def frame(self, static, bag, cam, when, centre, lamps=(), fog=0.0, dark=0.0, dof=0.0, seed=0, dim=1.0):
        """cam: eye, target, vertical field of view in degrees, roll. Returns raw BGRA bytes, top row last."""
        c = self.c
        e, t, fov, roll = cam
        near, far = (0.4, 400.0)
        pr = persp(math.radians(fov), near, far)
        view = look(e, t, roll)
        vp = pr @ view
        sd, sun, sky, gnd, top, low, night = TIMES[when]
        sd = np.array(sd) / np.linalg.norm(sd)
        R = 34.0
        cx = np.array(centre, float)
        lv = look(cx + sd * 90, cx)
        o = np.diag([1 / R, 1 / R, -2 / 180, 1.0])
        o[2, 3] = -1.0
        q = o @ lv @ np.array([0, 0, 0, 1.0])
        k = 3072 / 2
        off = np.round(q[:2] * k) / k - q[:2]
        o[0, 3] += off[0]
        o[1, 3] += off[1]
        lp = o @ lv
        moving = []
        for k_, v in bag.d.items():
            if v:
                a = np.array(v[:9000], "f4").tobytes()
                self.inst[k_].orphan()
                self.inst[k_].write(a)
                self.va.setdefault(
                    k_, (self.arrays(self.p, k_, self.inst[k_]), self.arrays(self.ps, k_, self.inst[k_]))
                )
                moving.append((k_, len(v[:9000]), *self.va[k_]))
        every = self.sets.get(static, []) + moving
        num = {"box": 0, "cyl": 1, "wedge": 1}
        mat = lambda m: m.T.astype("f4").tobytes()
        self.sf.use()
        self.sf.clear(depth=1.0)
        c.enable(moderngl.DEPTH_TEST)
        c.disable(moderngl.BLEND | moderngl.CULL_FACE)
        self.ps["VP"].write(mat(lp))
        for k_, n, _, va in every:
            self.ps["shape"].value = num[k_]
            va.render(instances=n)
        self.fb.use()
        self.fb.clear(depth=1.0)
        c.disable(moderngl.DEPTH_TEST)
        fogc = rgb(low)
        f3 = lambda v: tuple((float(x) for x in v))
        self.sky["top"].value = rgb(top)
        self.sky["low"].value = fogc
        self.sky["night"].value = night
        self.sky["seed"].value = float(seed % 97)
        self.sky["pitch"].value = float(max(-0.6, min(0.5, (t[1] - e[1]) / max(1, math.dist(e, t)) * 0.8)))
        self.q["sky"].render(moderngl.TRIANGLE_STRIP)
        c.enable(moderngl.DEPTH_TEST)
        self.sm.use(0)
        near_l = sorted(lamps, key=lambda l: math.dist(l[0], centre))[:6]
        for p in (self.p, self.pf):
            p["VP"].write(mat(vp))
            p["LP"].write(mat(lp))
            p["eye"].value = f3(e)
            p["sunD"].value = f3(sd)
            p["sunC"].value = f3((x * dim for x in sun))
            p["skyC"].value = f3((x * dim for x in sky))
            p["gndC"].value = f3((x * dim for x in gnd))
            p["fogC"].value = fogc
            p["fogK"].value = 0.0085 + fog
            p["sh"].value = 0
            p["nl"].value = len(near_l)
            z = [(0.0, 0.0, 0.0)] * (6 - len(near_l))
            p["lp"].value = [f3(l[0]) for l in near_l] + z
            p["lc"].value = [f3(l[1]) for l in near_l] + z
            if "night" in p:
                p["night"].value = night
        for k_, n, va, _ in every:
            self.p["shape"].value = num[k_]
            va.render(instances=n)
        c.enable(moderngl.BLEND)
        c.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE)
        self.pf["tx"].value = 1
        for tex, fs in (
            (self.atlas, [f for f in bag.faces if f[14] >= 0]),
            (self.sign, [f for f in bag.faces if f[14] < 0]),
        ):
            if fs and tex:
                a = np.array(fs, "f4")
                a[:, 14] = np.maximum(a[:, 14], 0)
                tex.use(1)
                self.pf["flat_"].value = 0.0
                b = c.buffer(a.tobytes())
                va = c.vertex_array(
                    self.pf, [(self.quad, "2f", "q"), (b, "4f 4f 4f 2f 4f/i", "m0", "m1", "m2", "s", "uv")]
                )
                va.render(moderngl.TRIANGLE_STRIP, instances=len(fs))
                va.release()
                b.release()
        c.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.col.build_mipmaps(max_level=3)
        self.col.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.col.repeat_x = self.col.repeat_y = False
        ty = math.tan(math.radians(fov) / 2)
        for p in (self.ao, self.post):
            for n, v in dict(
                nr=near, fr=far, sx=ty * W / H, sy=ty, dark=float(dark), dof=float(dof), focus=float(math.dist(e, t))
            ).items():
                if n in p:
                    p[n].value = v
        self.af.use()
        self.dep.use(0)
        self.ao["d"].value = 0
        self.q["ao"].render(moderngl.TRIANGLE_STRIP)
        self.out.use()
        self.col.use(0)
        self.at.use(1)
        self.dep.use(2)
        self.post["c"].value = 0
        self.post["a"].value = 1
        self.post["d"].value = 2
        self.q["post"].render(moderngl.TRIANGLE_STRIP)
        return self.out.read(components=4)


EYES = ("calm", "happy", "sad", "scared", "angry", "shocked", "sly", "shut")

MOUTHS = ("flat", "smile", "frown", "small", "open", "grin", "wavy", "creepy")


def cell(row, name):
    i = (EYES, MOUTHS)[row].index(name)
    return (i / 8, row / 2, 1 / 8, 1 / 2)


def faces(n=256):
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, n * 8, n * 2)
    c = cairo.Context(S)
    c.set_line_cap(1)
    ink = (0.09, 0.07, 0.12)

    def oval(x, y, a, b, col):
        c.save()
        c.translate(x, y)
        c.scale(a, b)
        c.new_path()
        c.arc(0, 0, 1, 0, TAU)
        c.restore()
        c.set_source_rgb(*col)
        c.fill()

    def line(w, *p):
        c.new_path()
        c.move_to(*p[0])
        for q in p[1:]:
            c.line_to(*q)
        c.set_source_rgb(*ink)
        c.set_line_width(w)
        c.stroke()

    def curve(w, x0, y0, x1, y1, b):
        c.new_path()
        c.move_to(x0, y0)
        c.curve_to(x0 + (x1 - x0) * 0.3, y0 + b, x0 + (x1 - x0) * 0.7, y1 + b, x1, y1)
        c.set_source_rgb(*ink)
        c.set_line_width(w)
        c.stroke()

    for i, e in enumerate(EYES):
        c.save()
        c.translate(i * n, 0)
        for s, x in ((-1, 74), (1, 182)):
            if e == "happy":
                curve(15, x - 24, 142, x + 24, 142, -42)
            elif e == "shut":
                curve(14, x - 24, 130, x + 24, 130, 20)
            else:
                a, b = dict(scared=(25, 36), shocked=(29, 42), sly=(23, 19), angry=(22, 28)).get(e, (21, 33))
                y = 130
                if e in ("scared", "shocked"):
                    oval(x, y, a + 5, b + 5, ink)
                    oval(x, y, a, b, (1, 1, 1))
                    oval(x, y + 3, a * 0.46, b * 0.42, ink)
                else:
                    oval(x, y, a, b, ink)
                    oval(x - 6, y - b * 0.38, 7, 8, (1, 1, 1))
            if e == "angry":
                line(16, (x + s * 28, 74), (x - s * 30, 100))
            if e in ("sad", "scared"):
                line(12, (x - s * 26, 68), (x + s * 26, 86))
            if e == "shocked":
                curve(12, x - 26, 66, x + 26, 66, -16)
            if e == "sly":
                line(14, (x - 30, 106), (x + 30, 106))
        c.restore()
    for i, m in enumerate(MOUTHS):
        c.save()
        c.translate(i * n, n)
        x, y = (128, 110)
        if m == "flat":
            line(13, (x - 32, y), (x + 32, y))
        elif m == "smile":
            curve(14, x - 44, y - 12, x + 44, y - 12, 40)
        elif m == "frown":
            curve(14, x - 38, y + 16, x + 38, y + 16, -36)
        elif m == "small":
            oval(x, y, 22, 17, (0.3, 0.07, 0.12))
        elif m == "open":
            oval(x, y + 4, 36, 34, (0.3, 0.07, 0.12))
            oval(x, y + 21, 22, 13, (0.93, 0.42, 0.46))
        elif m == "wavy":
            c.new_path()
            c.move_to(x - 46, y)
            for k in range(24):
                c.line_to(x - 46 + k * 4, y + 9 * math.sin(k * 1.05))
            c.set_source_rgb(*ink)
            c.set_line_width(11)
            c.stroke()
        else:
            w = dict(grin=48, creepy=74)[m]
            up = dict(grin=0, creepy=26)[m]
            c.new_path()
            c.move_to(x - w, y - 14 - up)
            c.curve_to(x - w * 0.5, y + 4, x + w * 0.5, y + 4, x + w, y - 14 - up)
            c.curve_to(x + w * 0.7, y + 48, x - w * 0.7, y + 48, x - w, y - 14 - up)
            c.set_source_rgb(1, 1, 1)
            c.fill_preserve()
            c.set_source_rgb(*ink)
            c.set_line_width(10)
            c.stroke()
        c.restore()
    S.flush()
    return S


def board(text):
    """The writing on the town sign."""
    S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1024, 512)
    c = cairo.Context(S)
    c.select_font_face(FONT, 0, 1)
    ws = text.upper().split()
    best = None
    for n in range(1, min(4, len(ws)) + 1):
        rows = []
        per = len(" ".join(ws)) / n
        cur = ""
        for w in ws:
            if cur and len(cur) + len(w) / 2 > per and (len(rows) < n - 1):
                rows.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        c.set_font_size(100)
        k = min(100 * 940 / max((c.text_extents(r).x_advance for r in rows)), 430 / len(rows) / 1.02, 210)
        best = max(best or (0,), (k, rows))
    k, rows = best
    c.set_font_size(k)
    c.set_source_rgb(1, 0.98, 0.9)
    for i, r in enumerate(rows):
        c.move_to(512 - c.text_extents(r).x_advance / 2, 256 + (i - (len(rows) - 1) / 2) * k * 1.02 + k * 0.35)
        c.show_text(r)
    S.flush()
    return S
