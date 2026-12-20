"""立體記憶翻牌：用 Blender 建 24 個模型，輸出 models.glb 與 models.blend
用法（兩種都可以）：
  blender -b --factory-startup -P build_models.py
  python build_models.py        （先 pip install bpy）
每個模型是一個網格，用頂點色上色（mat 霧面、shine 亮面兩種材質），高度約 1 公尺、底部在 z=0、正面朝 -y。
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from math import sin, cos, pi, radians as rad
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)

def lin(h):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v)+(1,)
def mix(a, b, t): t = max(0, min(1, t)); return tuple(x+(y-x)*t for x, y in zip(a, b))
def material(n, r):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = r; return m
MATS = [material('mat', .7), material('shine', .25)]

class Model:
    def __init__(s, name): s.n = name; s.v = []; s.f = []; s.c = []; s.m = []
    def add(s, v, f, col, shine=0, loc=(0, 0, 0), rot=(0, 0, 0), sc=1):
        S = (sc, sc, sc) if isinstance(sc, (int, float)) else sc
        M = Matrix.LocRotScale(Vector(loc), Euler([rad(a) for a in rot]), Vector(S)); k = len(s.v); fn = callable(col); c0 = None if fn else lin(col)
        for p in v: s.c.append(col(*p) if fn else c0); s.v.append(M @ Vector(p))
        for q in f: s.f.append([i+k for i in q]); s.m.append(shine)
        return s
    def bm(s, b, col, shine=0, **k):
        b.verts.ensure_lookup_table(); s.add([tuple(v.co) for v in b.verts], [[v.index for v in f.verts] for f in b.faces], col, shine, **k); b.free(); return s
    def ball(s, r, col, shine=0, n=20, **k):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=n, v_segments=max(6, n//2+2), radius=r); b.verts.index_update(); return s.bm(b, col, shine, **k)
    def box(s, x, y, z, col, shine=0, r=.03, seg=2, **k):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(x, y, z), verts=b.verts)
        r = min(r, x/2.2, y/2.2, z/2.2)
        if r > .004: bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
        b.verts.index_update(); return s.bm(b, col, shine, **k)
    def lathe(s, prof, col, shine=0, n=28, shape=None, **k):
        """prof: [(半徑, 高)…] 由下往上；shape(角度, 比例, r) 可做瓜棱"""
        v = []; f = []; L = len(prof)
        for j, (r, z) in enumerate(prof):
            for i in range(n):
                a = 2*pi*i/n; q = shape(a, j/(L-1), r) if shape else r; v.append((q*cos(a), q*sin(a), z))
        for j in range(L-1):
            for i in range(n): f.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
        if prof[0][0] > .001: f.append(tuple(reversed(range(n))))
        if prof[-1][0] > .001: f.append(tuple(range((L-1)*n, L*n)))
        return s.add(v, f, col, shine, **k)
    def cyl(s, r, h, col, shine=0, r2=None, n=24, bv=.015, **k):
        r2 = r if r2 is None else r2; b = min(bv, h/3, max(r, .01)/3)
        return s.lathe([(max(r-b, .0005), 0), (r, b), (r2, h-b), (max(r2-b, .0005), h)], col, shine, n, **k)
    def tube(s, pts, rs, col, shine=0, n=10, cap=True, **k):
        P = [Vector(p) for p in pts]; L = len(P); R = [rs]*L if isinstance(rs, (int, float)) else rs; v = []; f = []; up = None
        for j in range(L):
            t = (P[min(j+1, L-1)]-P[max(j-1, 0)]).normalized()
            if up is None: up = t.orthogonal().normalized()
            else: up = (up-t*up.dot(t)).normalized()
            w = t.cross(up)
            for i in range(n): a = 2*pi*i/n; v.append(tuple(P[j]+(up*cos(a)+w*sin(a))*R[j]))
        for j in range(L-1):
            for i in range(n): f.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
        if cap: f += [tuple(reversed(range(n))), tuple(range((L-1)*n, L*n))]
        return s.add(v, f, col, shine, **k)
    def ring(s, R, r, col, shine=0, n=32, m=8, a0=0, a1=360, **k):
        full = a1-a0 >= 360; N = n+(0 if full else 1); v = []; f = []
        for i in range(N):
            a = rad(a0+(a1-a0)*i/n)
            for j in range(m): b = 2*pi*j/m; v.append(((R+r*cos(b))*cos(a), (R+r*cos(b))*sin(a), r*sin(b)))
        for i in range(n if full else N-1):
            for j in range(m): q = (i+1) % N; f.append((i*m+j, q*m+j, q*m+(j+1) % m, i*m+(j+1) % m))
        return s.add(v, f, col, shine, **k)
    def leaf(s, L, w, col, curl=.3, fold=.15, **k):
        """葉片：由原點往 +x 長，兩面都有"""
        v = []; f = []; N = 8
        for i in range(N+1):
            t = i/N; q = w*sin(pi*min(1, t*.96+.04))**.8; z = curl*L*(t*t)
            v += [(t*L, -q, z+fold*q), (t*L, 0, z), (t*L, q, z+fold*q)]
        for i in range(N): a = i*3; f += [(a, a+3, a+4, a+1), (a+1, a+4, a+5, a+2)]
        m = len(v); v2 = [(x, y, z-.012) for x, y, z in v]; f2 = [tuple(reversed([i+m for i in q])) for q in f]
        return s.add(v+v2, f+f2, col, 0, **k)
    def done(s):
        P = s.v; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
        k = min(1.0/(hi[2]-lo[2]), 1.08/max(hi[0]-lo[0], (hi[1]-lo[1])*.95)); c = ((lo[0]+hi[0])/2, (lo[1]+hi[1])/2)
        me = bpy.data.meshes.new(s.n); me.from_pydata([((p[0]-c[0])*k, (p[1]-c[1])*k, (p[2]-lo[2])*k) for p in P], [], s.f)
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, q in enumerate(s.c): at.data[i].color = q
        me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
        for m in MATS: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(42)); me.validate(); me.update()
        o = bpy.data.objects.new(s.n, me); bpy.context.scene.collection.objects.link(o); return o

G1, G2, G3, STEM = '#4E9A3B', '#2F7A34', '#8BC34A', '#7A5A2E'
def grad(a, b, f): A, B = lin(a), lin(b); return lambda x, y, z: mix(A, B, f(x, y, z))
def egg(a, z0, z1, p=1.0, n=18): return [(a*max(0, sin(pi*(i/n)**p)), z0+(z1-z0)*(1-cos(pi*i/n))/2) for i in range(n+1)]

# ================= 蔬果 =================
def mango():
    m = Model('mango'); pr = egg(.36, 0, 1, 1.12)
    m.lathe(pr, grad('#F7B21C', '#E2572B', lambda x, y, z: (z-.45)*1.3+x*.9), 1, shape=lambda a, t, r: r*(1+.10*cos(a)), rot=(0, 24, 0), sc=(1.12, .9, 1))
    m.tube([(.38, 0, .90), (.42, 0, 1.0), (.43, 0, 1.06)], .022, STEM); m.leaf(.5, .12, G2, -.25, loc=(.42, 0, 1.0), rot=(0, -8, 190)); m.leaf(.4, .10, G1, -.2, loc=(.42, 0, 1.0), rot=(0, -12, -25)); return m.done()
def banana():
    m = Model('banana')
    for k, (ry, rz) in enumerate(((-16, 20), (0, 0), (15, -22))):
        n = 16; P = []; R = []
        for i in range(n+1): t = i/n; a = rad(200+118*t); P.append((.62*cos(a), 0, .62*sin(a))); R.append(.028 if i in (0, n) else .035+.085*sin(pi*(.12+.80*t))**.6)
        def c(x, y, z, A=lin('#FFD52E'), B=lin('#8A6A1E'), g=lin('#B9C94A')): a = math.degrees(math.atan2(z, x)) % 360; return B if a < 204 else mix(g, A, (308-a)/12) if a > 296 else A
        m.tube(P, R, c, 1, 6 if False else 12, rot=(ry*1.6, 0, rz*.6), loc=(0, .02*k, 0))
    m.tube([(.28, 0, -.56), (.36, 0, -.44), (.40, 0, -.34)], [.06, .075, .06], '#7E7A2B', rot=(0, -8, 0)); return m.done()
def pineapple():
    m = Model('pineapple'); n = 40; pr = [(.30*max(.42, sin(pi*(.12+.80*i/30)))**.75, .62*i/30) for i in range(31)]
    d = lambda a, t: max(abs(sin(a*5+t*20)), 0)*max(abs(sin(a*5-t*20)), 0)
    def c(x, y, z): return mix(lin('#A8641A'), lin('#F6B32A'), d(math.atan2(y, x), z/.62)*1.7)
    m.lathe(pr, c, 0, 60, lambda a, t, r: r*(1+.13*d(a, t)))
    for j, (k, L, up) in enumerate(((7, .30, 30), (7, .36, 50), (6, .40, 66), (4, .42, 80))):
        for i in range(k): m.leaf(L, .055, [G2, G1, G1, G3][j], -.12 if j < 2 else .05, .3, loc=(0, 0, .60+j*.015), rot=(0, -up, 360*i/k+j*23))
    return m.done()
def watermelon():
    m = Model('watermelon')
    def c(x, y, z): a = math.atan2(y, x); return lin('#1F5E2C') if sin(a*9+.5*sin(z*14)) > .15 else lin('#6DB04A')
    m.ball(.40, c, 1, 72, loc=(-.14, .16, .40)); m.tube([(-.14, .16, .79), (-.12, .14, .86), (-.05, .10, .88)], .018, STEM)
    def wedge(r, y0, y1, col, sh=0, z=0, e=0):     # e：內層夾角略大，避免側面共平面閃爍
        N = 18; v = [(0, y0, z), (0, y1, z)]; f = []
        for i in range(N+1): a = rad(50-e+(80+2*e)*i/N); v += [(r*cos(a), y0, z-r*sin(a)), (r*cos(a), y1, z-r*sin(a))]
        for i in range(N): a = 2+2*i; f += [(0, a+2, a), (1, a+1, a+3), (a, a+2, a+3, a+1)]
        f += [(0, 2, 3, 1), (0, 1, 2+2*N+1, 2+2*N)]; m.add(v, f, col, sh, loc=(.28, -.28, 0))
    wedge(.62, -.07, .07, '#2E7D32', 1, .62); wedge(.585, -.074, .074, '#F2F5D0', 0, .62, .5); wedge(.55, -.078, .078, '#E8323C', 0, .62, 1)
    for x, z in ((0, .34), (-.1, .22), (.1, .22), (0, .16), (-.2, .13), (.2, .13)): m.ball(.018, '#2A1A14', 1, 8, loc=(.28+x, -.362, z), sc=(1, .6, 1.6))
    return m.done()
def waxapple():
    m = Model('waxapple'); pr = [(.001, .06), (.14, .03), (.27, 0), (.36, .06), (.385, .17), (.36, .32), (.29, .50), (.21, .66), (.15, .78), (.10, .85), (.001, .87)]
    col = grad('#C81E3A', '#F48A93', lambda x, y, z: (z-.1)*1.0)
    m.lathe(pr, col, 1, 40, lambda a, t, r: r*(1+(.07*cos(4*a) if t < .55 else .02*cos(4*a))), rot=(0, 10, 0))
    m.tube([(.15, 0, .84), (.17, 0, .95), (.2, 0, 1.0)], .02, STEM); m.leaf(.42, .11, G1, -.25, loc=(.16, 0, .9), rot=(0, -15, -20))
# 前面這顆露出底部：凹進去的底和四瓣萼片，是蓮霧最好認的地方
    K = dict(loc=(-.40, -.10, .30), rot=(-68, 0, -14)); pb = [(q*.80, z*.80) for q, z in pr]
    m.lathe(pb, col, 1, 36, lambda a, t, r: r*(1+(.09*cos(4*a) if t < .55 else 0)), **K)
    T = Matrix.LocRotScale(Vector(K['loc']), Euler([rad(x) for x in K['rot']]), None); m.cyl(.125, .02, '#7C1226', 0, loc=tuple(T @ Vector((0, 0, .0))), rot=K['rot'])
    for i in range(4): m.ball(.075, '#E3607A', 1, 12, loc=tuple(T @ Vector((.11*cos(pi/2*i), .11*sin(pi/2*i), .0))), rot=K['rot'], sc=(1, 1, .6))
    return m.done()
def papaya():
    m = Model('papaya'); pr = [(0.001, 0), (.15, .02), (.26, .10), (.315, .24), (.30, .42), (.24, .60), (.17, .78), (.11, .91), (.05, .98), (.001, 1)]
    m.lathe(pr, grad('#F39A1F', '#5E9B3C', lambda x, y, z: (z-.35)*1.5), 1, loc=(.2, .22, 0), rot=(0, 9, 0)); m.cyl(.035, .08, STEM, loc=(.355, .22, .95))
    def half(k, col, dy, sh=0, cut=0):
        v = []; f = []; n = 18
        for r, z in pr:
            for i in range(n+1): a = pi*i/n; v.append((r*k*cos(a), r*k*sin(a)*(0 if cut else 1), .5+(z-.5)*k))
        L = len(pr)
        for j in range(L-1):
            for i in range(n): f.append((j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i))
        if cut: v = [(x, 0, z) for x, y, z in v]; f = [tuple(range(0, 0))]; v = [(-r*k, 0, .5+(z-.5)*k) for r, z in pr]+[(r*k, 0, .5+(z-.5)*k) for r, z in reversed(pr)]; f = [tuple(range(len(v)))]
        m.add(v, f, col, sh, loc=(-.20, dy, 0), rot=(0, -7, 0))
    half(1, '#E9A32B', -.2, 1); half(1, '#F6C544', -.2, 0, 1); half(.93, '#F47A2A', -.204, 0, 1)
    c = [(-.10*cos(t)*1, .34+.22*sin(t)) for t in [0]]; m.ball(.1, '#C9501A', 0, 20, loc=(-.235, -.205, .32), sc=(1.15, .12, 2.1), rot=(0, -7, 0)); R = random.Random(3)
    for i in range(26): a = R.uniform(0, 2*pi); q = R.random()**.5; m.ball(.021, '#231A18', 1, 8, loc=(-.235+q*.088*cos(a)-(q*.17*sin(a))*.12, -.222, .32+q*.175*sin(a)))
    return m.done()
def grape():
    m = Model('grape'); R = random.Random(5)
    for j, (k, r) in enumerate(((1, 0), (3, .09), (5, .15), (7, .205), (8, .24), (8, .22), (5, .13))):
        for i in range(k): a = 2*pi*i/k+j*.6; m.ball(.088, ['#5B2A86', '#6C3599', '#4D2276'][(i+j) % 3], 1, 14, loc=(r*cos(a), r*sin(a), .09+j*.112))
    m.tube([(0, 0, .80), (.01, 0, .95), (.05, 0, 1.05)], .02, STEM); m.leaf(.34, .16, G1, -.3, loc=(0, 0, .9), rot=(0, -10, -35)); m.leaf(.32, .15, G2, -.3, loc=(0, 0, .9), rot=(0, -10, 205)); return m.done()
def tomato():
    m = Model('tomato'); pr = [(.001, .03)]+[(.46*sin(rad(q))**.85, .36-.36*cos(rad(q))) for q in range(16, 160, 9)]+[(.10, .665), (.001, .63)]
    m.lathe(pr, '#E23B2A', 1, 40, lambda a, t, r: r*(1+.035*cos(5*a)))
    for i in range(6): m.leaf(.27, .05, G2, -.28, .1, loc=(0, 0, .675), rot=(0, 0, 60*i+10))
    m.tube([(0, 0, .65), (.01, 0, .74), (.05, 0, .80)], .025, G1); return m.done()
def corn():
    m = Model('corn')
    m.lathe([(.12, .04), (.17, .2), (.165, .5), (.13, .78), (.06, .95), (.001, .99)], '#E9B81C')
    for j in range(17):
        z = .10+j*.051; r = .168*(1-max(0, (z-.45)/.62)**2.2)
        for i in range(14): a = 2*pi*(i+.5*(j % 2))/14; m.ball(.036*(.7+.3*r/.168), '#FFD23A' if (i*7+j*3) % 5 else '#FFC01E', 1, 6, loc=(r*cos(a), r*sin(a), z))
    for i, (a, t) in enumerate(((200, 74), (-20, 74), (90, 80), (235, 62), (-55, 60))): m.leaf(.78-.05*i, .15, [G1, G1, G2, G3, G3][i], -.22, .5, loc=(.05*cos(rad(a)), .05*sin(rad(a)), 0), rot=(0, -t, a))
    m.cyl(.06, .1, G3, loc=(0, 0, -.06)); return m.done()
def carrot():
    m = Model('carrot'); pr = []
    for i in range(27): t = i/26; pr.append(((.02+.17*t**.62)*(1-(.05 if i % 4 == 2 else 0)), .70*t))
    pr += [(.12, .735), (.001, .73)]; m.lathe(pr, grad('#F58A1F', '#E86A12', lambda x, y, z: z), 1, 28)
    for i in range(9):
        a = 2*pi*i/9; q = .02 if i == 0 else .05; h = .36-.05*(i % 3); ex = (.05+.09*(i % 3)) if i else 0; P = [(q*cos(a), q*sin(a), .72), ((q+ex*.4)*cos(a), (q+ex*.4)*sin(a), .72+h*.55), ((q+ex)*cos(a), (q+ex)*sin(a), .72+h)]; m.tube(P, .013, G1)
        for s in range(4): b = Vector(P[1]).lerp(Vector(P[2]), s/3); m.ball(.042, [G1, G2, G3][(i+s) % 3], 0, 8, loc=tuple(b), sc=(1, 1, .8))
    return m.done()
def eggplant():
    m = Model('eggplant'); n = 22; P = []; R = []
    for i in range(n+1): t = i/n; P.append((.20*sin(t*pi*.75)-.06, 0, .84*t)); R.append(.195*max(.02, sin(pi*(.04+.80*t))**.62)*(1-.36*t))
    m.tube(P, R, grad('#4A1F6B', '#6E3596', lambda x, y, z: (x+.2)*1.2), 1, 24); e = P[-1]
    for i in range(6): m.leaf(.20, .06, G2, -.75, .1, loc=(e[0], 0, e[2]+.01), rot=(0, 12, 60*i))
    m.tube([(e[0], 0, e[2]-.01), (e[0]-.01, 0, e[2]+.1), (e[0]-.05, 0, e[2]+.17)], [.05, .035, .035], G1); return m.done()
def pumpkin():
    m = Model('pumpkin'); pr = [(.001, .05)]+[(.5*sin(rad(q))**.8, .31-.31*cos(rad(q))) for q in range(14, 168, 8)]+[(.001, .55)]
    m.lathe(pr, lambda x, y, z: mix(lin('#C9540F'), lin('#F28C28'), (abs(sin(math.atan2(y, x)*5))*1.6)), 1, 80, lambda a, t, r: r*(.86+.14*abs(sin(5*a))**.6))
    m.tube([(0, 0, .54), (.01, 0, .66), (.07, 0, .76)], [.07, .045, .05], '#6B7A34', n=7); m.leaf(.34, .15, G1, -.2, loc=(.03, -.02, .6), rot=(0, -8, -40)); return m.done()

# ================= 古早物 =================
CHROME, BLACK, WOOD, WOOD2, CREAM, RED, GOLD = '#D5DADD', '#23262B', '#A9652F', '#7B4420', '#FFF4DC', '#C8242C', '#E8B33A'
def cooker():
    m = Model('cooker'); m.lathe([(.36, 0), (.40, .03), (.42, .10), (.42, .44), (.44, .46), (.44, .50)], '#3E8E5A', 1, 40); m.lathe([(.43, .50), (.42, .54), (.32, .60), (.16, .64), (.001, .65)], CHROME, 1, 40)
    m.cyl(.045, .05, BLACK, loc=(0, 0, .64)); m.ball(.07, BLACK, 1, loc=(0, 0, .72), sc=(1, 1, .7))
    for s in (-1, 1): m.box(.14, .22, .06, BLACK, 1, loc=(s*.48, 0, .36))
    m.box(.26, .05, .22, CREAM, 1, loc=(0, -.42, .20)); m.box(.07, .06, .11, RED, 1, loc=(0, -.45, .18)); m.ball(.022, '#FF9A2E', 1, 10, loc=(0, -.445, .275))
    for x in (-.24, .24): m.cyl(.05, .04, BLACK, loc=(x, -.2, -.03)); m.cyl(.05, .04, BLACK, loc=(x, .2, -.03))
    return m.done()
def phone():
    m = Model('phone'); v = [(-.40, -.34, 0), (.40, -.34, 0), (.40, .30, 0), (-.40, .30, 0), (-.36, -.30, .12), (.36, -.30, .12), (.27, .20, .40), (-.27, .20, .40), (-.27, .28, .40), (.27, .28, .40)]
    b = bmesh.new(); V = [b.verts.new(p) for p in v]
    for f in ((3, 2, 1, 0), (0, 1, 5, 4), (4, 5, 6, 7), (7, 6, 9, 8), (8, 9, 2, 3), (1, 2, 9, 6, 5), (3, 0, 4, 7, 8)): b.faces.new([V[i] for i in f])
    bmesh.ops.bevel(b, geom=b.edges[:], offset=.045, segments=3, profile=.5, affect='EDGES'); b.verts.index_update(); m.bm(b, '#B3262E', 1)
    T = Matrix.Translation((0, -.075, .265)) @ Euler((rad(29.5), 0, 0)).to_matrix().to_4x4()
    def on(x, y, z): return tuple(T @ Vector((x, y, z)))
    R = (29.5, 0, 0); m.cyl(.235, .035, CREAM, 1, n=36, loc=on(0, 0, 0), rot=R); m.cyl(.215, .02, CHROME, 1, n=36, loc=on(0, 0, .03), rot=R)
    for i in range(10): a = rad(55+i*29); m.cyl(.034, .012, BLACK, 0, n=14, loc=on(.155*cos(a), .155*sin(a), .044), rot=R)
    m.cyl(.075, .025, RED, 1, loc=on(0, 0, .045), rot=R); m.box(.03, .07, .02, CHROME, 1, loc=on(.2, -.1, .055), rot=(29.5, 0, 50))
    for s in (-1, 1): m.box(.08, .10, .10, '#8E1C23', 1, loc=(s*.17, .23, .43)); m.cyl(.115, .13, '#B3262E', 1, loc=(s*.36, .23, .42), r2=.08)
    m.tube([(-.36, .23, .53), (-.26, .23, .60), (0, .23, .625), (.26, .23, .60), (.36, .23, .53)], [.065, .062, .055, .062, .065], '#B3262E', 1, 14); return m.done()
def radio():
    m = Model('radio'); m.box(1, .30, .60, WOOD, 1, .07, 3, loc=(0, 0, .33)); m.box(.90, .04, .50, CREAM, 0, .03, loc=(0, -.145, .33)); m.box(.44, .03, .40, '#8A6A45', 0, .02, loc=(-.19, -.165, .33))
    for i in range(9): m.box(.40, .02, .018, '#4B3621', 0, .004, loc=(-.19, -.182, .17+i*.04))
    m.box(.34, .03, .13, '#FFD873', 1, .01, loc=(.25, -.165, .47)); m.box(.012, .02, .11, RED, 0, 0, loc=(.28, -.185, .47))
    for i in range(6): m.box(.006, .02, .05, BLACK, 0, 0, loc=(.12+i*.05, -.182, .49))
    for x in (.16, .35): m.cyl(.075, .06, WOOD2, 1, loc=(x, -.16, .27), rot=(90, 0, 0)); m.cyl(.045, .02, GOLD, 1, loc=(x, -.215, .27), rot=(90, 0, 0))
    m.tube([(-.36, 0, .62), (-.34, 0, .75), (.34, 0, .75), (.36, 0, .62)], .025, WOOD2, 1); m.tube([(.43, .08, .6), (.56, .08, 1.0)], .010, CHROME, 1); m.ball(.022, CHROME, 1, 10, loc=(.56, .08, 1.0))
    for x in (-.38, .38): m.cyl(.05, .05, BLACK, loc=(x, 0, 0))
    return m.done()
def tv():
    m = Model('tv'); m.box(1, .46, .70, WOOD, 1, .05, 3, loc=(0, 0, .58)); m.box(.92, .04, .62, WOOD2, 0, .03, loc=(0, -.225, .58)); m.box(.64, .05, .52, CREAM, 1, .06, 3, loc=(-.11, -.235, .58))
    m.ball(.5, '#5F7F86', 1, 28, loc=(-.11, -.245, .58), sc=(.56, .07, .44)); m.ball(.06, '#B9D3D6', 1, 12, loc=(-.25, -.275, .70), sc=(1.1, .15, .5), rot=(0, 25, 0))
    for z in (.76, .60): m.cyl(.065, .05, CHROME, 1, loc=(.345, -.24, z), rot=(90, 0, 0)); m.box(.02, .03, .10, BLACK, 0, .005, loc=(.345, -.295, z))
    for i in range(5): m.box(.13, .02, .016, GOLD, 0, 0, loc=(.345, -.245, .36+i*.032))
    for x in (-.4, .4):
        for y in (-.15, .15): m.cyl(.022, .26, WOOD2, 1, r2=.035, loc=(x*1.04, y, 0), rot=(0, -5 if x > 0 else 5, 0))
    m.ball(.07, BLACK, 1, loc=(0, .05, .94), sc=(1.3, 1, .6)); m.tube([(0, .05, .96), (-.30, .05, 1.28)], .010, CHROME, 1); m.tube([(0, .05, .96), (.30, .05, 1.28)], .010, CHROME, 1); return m.done()
def bicycle():
    m = Model('bicycle'); A, B = (-.42, 0, .30), (.42, 0, .30); F = '#2B6CB0'
    for c in (A, B):
        m.ring(.28, .024, BLACK, loc=c, rot=(90, 0, 0)); m.ring(.25, .010, CHROME, 1, loc=c, rot=(90, 0, 0)); m.cyl(.03, .08, CHROME, 1, loc=(c[0], .04, c[2]), rot=(90, 0, 0))
        for i in range(8): a = pi*i/8; m.tube([(c[0]-.25*cos(a), 0, c[2]-.25*sin(a)), (c[0]+.25*cos(a), 0, c[2]+.25*sin(a))], .0055, CHROME, 1, 5)
        m.ring(.325, .014, F, 1, 20, 6, 20, 160, loc=c, rot=(90, 0, 0))
    bb, st, hd = (-.04, 0, .30), (-.15, 0, .66), (.30, 0, .68)
    for a, b, r in ((bb, st, .022), (st, hd, .022), (bb, hd, .024), (A, bb, .016), (A, st, .016), (hd, B, .02), (st, (-.17, 0, .74), .016), (hd, (.275, 0, .84), .018)): m.tube([a, b], r, F if r > .0165 or a == A else CHROME, 1)
    m.box(.24, .12, .06, '#6B3A1E', 1, .03, loc=(-.18, 0, .765)); m.tube([(.14, -.20, .84), (.24, -.16, .87), (.275, 0, .84), (.24, .16, .87), (.14, .20, .84)], .016, CHROME, 1)
    for s in (-1, 1): m.tube([(.06, s*.205, .835), (.16, s*.20, .845)], .024, BLACK)
    m.cyl(.07, .02, CHROME, 1, loc=(-.04, -.03, .30), rot=(90, 0, 0)); m.tube([(-.04, -.05, .30), (.06, -.05, .20)], .012, CHROME, 1); m.box(.1, .07, .02, BLACK, loc=(.06, -.09, .20)); m.tube([(-.04, .05, .30), (-.14, .05, .40)], .012, CHROME, 1); m.box(.1, .07, .02, BLACK, loc=(-.14, .09, .40))
    m.box(.2, .24, .16, '#B88A4A', 0, .02, loc=(.44, 0, .78)); m.box(.17, .21, .02, '#5E4420', 0, 0, loc=(.44, 0, .862)); m.box(.26, .14, .02, CHROME, 1, 0, loc=(-.46, 0, .66)); m.tube([(-.56, 0, .65), A], .008, CHROME, 1); return m.done()
def top():
    m = Model('top'); cs = [(0, .12, WOOD2), (.12, .24, '#D9A15C'), (.24, .33, RED), (.33, .42, GOLD), (.42, .50, '#2E7D6B'), (.50, .58, '#D9A15C')]
    pf = lambda z: .40*(z/.46)**.72 if z < .46 else .40-.10*((z-.46)/.12)**2
    R = (0, 58, 0); L = (-.30, 0, .30)        # 斜躺，側面的彩色條紋才看得到
    for a, b, c in cs: m.lathe([(max(.02, pf(a+(b-a)*i/6)), a+(b-a)*i/6) for i in range(7)], c, 1, 36, loc=L, rot=R)
    m.lathe([(.005, -.12), (.018, 0), (.02, .04)], CHROME, 1, 10, loc=L, rot=R); m.lathe([(.05, .57), (.05, .72), (.06, .74), (.06, .79), (.001, .81)], WOOD2, 1, 18, loc=L, rot=R)
    m.tube([(.42+.16*cos(a*.35)*(1-a*.012), -.34+.10*sin(a*.35)*(1-a*.012), .02) for a in range(44)], .016, CREAM); return m.done()
def teapot():
    m = Model('teapot'); C = '#9B4A2C'; m.lathe([(.22, 0), (.25, .02), (.36, .12), (.41, .26), (.38, .40), (.27, .50), (.20, .53)], C, 1, 36); m.lathe([(.215, .53), (.22, .55), (.15, .60), (.05, .63), (.001, .63)], '#86391F', 1, 30); m.ball(.055, '#86391F', 1, loc=(0, 0, .68))
    m.tube([(.33, 0, .20), (.46, 0, .25), (.54, 0, .38), (.62, 0, .52)], [.085, .065, .045, .038], C, 1, 14); m.cyl(.026, .006, BLACK, loc=(.622, 0, .518), rot=(0, 30, 0))
    m.tube([(-.33, 0, .42), (-.48, 0, .47), (-.58, 0, .36), (-.55, 0, .22), (-.38, 0, .15)], .032, C, 1, 12)
    for i in range(5): a = 2*pi*i/5; m.ball(.045, GOLD, 0, 10, loc=(.06*cos(a), -.385, .27+.06*sin(a)), sc=(1, .35, 1))
    m.ball(.032, CREAM, 0, 10, loc=(0, -.40, .27), sc=(1, .4, 1)); return m.done()
def thermos():
    m = Model('thermos'); m.lathe([(.22, 0), (.24, .02), (.24, .08)], CHROME, 1); m.lathe([(.23, .08), (.235, .12), (.235, .66), (.20, .74)], '#D93A4A', 1, 32); m.lathe([(.205, .74), (.19, .79), (.13, .84)], CHROME, 1); m.lathe([(.135, .84), (.14, .97), (.12, 1), (.001, 1.0)], CREAM, 1)
    R = random.Random(2)
    for i in range(12):
        a = rad(-90+[-58, -20, 24, 60][i % 4]+(i//4)*14); z = .22+.18*(i//4)+[0, .05, -.02, .04][i % 4]; c = [CREAM, '#FFC2CF', GOLD][i % 3]
        for k in range(5): b = 2*pi*k/5; m.ball(.03, c, 0, 8, loc=(.233*cos(a)-.034*cos(b)*sin(a), .233*sin(a)+.034*cos(b)*cos(a), z+.034*sin(b)), sc=.9)
        m.ball(.02, '#F2A516', 0, 8, loc=(.256*cos(a), .256*sin(a), z))
    m.tube([(.20, 0, .72), (.36, 0, .70), (.39, 0, .5), (.35, 0, .28), (.23, 0, .24)], .027, BLACK, 1); return m.done()
def strawhat():
    m = Model('strawhat'); N = 22; S1, S2 = lin('#E9CF8C'), lin('#C79F55')
    def c(x, y, z): a = math.atan2(y, x); return mix(S2, S1, .5+.5*sin(a*22)*.8+(.2 if int(z*30) % 2 else -.1))
    pr = [(.60*(1-i/N)**1.0, .02+.50*(i/N)**.93) for i in range(N)]+[(.001, .53)]
    m.lathe(pr, c, 0, 88, loc=(0, 0, .1), rot=(14, 0, 0)); m.ring(.60, .016, '#9A6B2C', 0, 60, 8, loc=(0, 0, .12), rot=(14, 0, 0))
    for r, z in ((.42, .185), (.23, .345)): m.ring(r+.006, .010, '#A87B38', 0, 48, 6, loc=tuple(Vector((0, 0, .1))+Euler((rad(14), 0, 0)).to_matrix() @ Vector((0, 0, z-.005))), rot=(14, 0, 0))
    m.tube([(-.42, -.02, .13), (-.30, -.22, -.08), (0, -.30, -.18), (.30, -.22, -.08), (.42, -.02, .13)], .016, RED); return m.done()
def clock():
    m = Model('clock'); m.cyl(.36, .20, '#2E7F8C', 1, n=44, bv=.04, loc=(0, .10, .46), rot=(90, 0, 0)); m.ring(.335, .032, CHROME, 1, 44, 10, loc=(0, -.10, .46), rot=(90, 0, 0)); m.cyl(.315, .02, CREAM, 0, n=44, loc=(0, -.085, .46), rot=(90, 0, 0))
    for i in range(12): a = rad(30*i); L = .06 if i % 3 == 0 else .03; m.box(.020 if i % 3 == 0 else .012, .012, L, BLACK, 0, 0, loc=(.265*sin(a), -.108, .46+.265*cos(a)), rot=(0, 30*i, 0))
    for ang, L, w in ((-55, .15, .034), (50, .22, .024)): a = rad(ang); m.box(w, .014, L, BLACK, 0, .004, loc=(L/2*sin(a), -.115, .46+L/2*cos(a)), rot=(0, ang, 0))
    m.ball(.028, RED, 1, 12, loc=(0, -.12, .46), sc=(1, .6, 1))
    for s in (-1, 1): m.lathe([(.15, 0), (.145, .05), (.10, .11), (.001, .135)], GOLD, 1, 26, loc=(s*.20, 0, .79), rot=(0, s*28, 0)); m.tube([(s*.17, 0, .74), (s*.2, 0, .80)], .018, CHROME, 1); m.tube([(s*.18, 0, .16), (s*.28, 0, 0)], [.03, .035], CHROME, 1)
    m.tube([(0, 0, .80), (0, 0, .94)], .012, CHROME, 1); m.box(.09, .05, .05, CHROME, 1, .015, loc=(0, 0, .95)); m.ring(.10, .014, CHROME, 1, 20, 6, 0, 180, loc=(0, 0, .95), rot=(90, 0, 0)); return m.done()
def lantern():
    m = Model('lantern'); pr = [(.16+.28*sin(pi*i/20)**.75, .26+.50*i/20) for i in range(21)]
    m.lathe(pr, lambda x, y, z: mix(lin('#B5161D'), lin('#EE3B33'), abs(cos(math.atan2(y, x)*8))), 1, 96, lambda a, t, r: r*(.95+.05*abs(cos(8*a))))
    for z in (.215, .745): m.cyl(.18, .06, GOLD, 1, loc=(0, 0, z), n=32)
    m.ring(.10, .012, GOLD, 1, 24, 6, 0, 180, loc=(0, 0, .80), rot=(90, 0, 0)); m.tube([(0, 0, .22), (0, 0, .14)], .012, GOLD); m.ball(.045, GOLD, 1, 14, loc=(0, 0, .14))
    for i in range(12): a = 2*pi*i/12; m.tube([(.018*cos(a), .018*sin(a), .12), (.04*cos(a), .04*sin(a), -.06)], .011, RED, 0, 5)
    for a in range(4):
        t = rad(-90+90*a)
        for dx, dz, w, h in ((0, .07, .16, .022), (0, 0, .20, .022), (0, -.07, .16, .022), (0, 0, .022, .20)): m.box(w, .02, h, GOLD, 0, .004, loc=(.425*cos(t)-dx*sin(t), .425*sin(t), .51+dz), rot=(0, 0, 90*a))
    return m.done()
def sewing():
    m = Model('sewing'); m.box(1.02, .40, .09, WOOD, 1, .03, loc=(0, 0, .045)); m.box(.86, .26, .07, BLACK, 1, .025, loc=(0, 0, .12)); m.box(.17, .17, .42, BLACK, 1, .06, 3, loc=(.30, 0, .34)); m.box(.72, .15, .16, BLACK, 1, .06, 3, loc=(.02, 0, .55)); m.box(.15, .16, .28, BLACK, 1, .05, 3, loc=(-.30, 0, .48))
    m.cyl(.13, .05, CHROME, 1, n=28, loc=(.40, 0, .53), rot=(0, 90, 0)); m.cyl(.04, .05, BLACK, 1, loc=(.45, 0, .53), rot=(0, 90, 0)); m.tube([(.49, 0, .62), (.55, 0, .62)], .018, WOOD2)
    m.tube([(-.30, 0, .36), (-.30, 0, .17)], .012, CHROME, 1); m.box(.06, .07, .012, CHROME, 1, 0, loc=(-.30, 0, .18)); m.cyl(.04, .01, CHROME, 1, loc=(-.30, 0, .72-.10))
    m.cyl(.012, .16, CHROME, 1, loc=(.12, 0, .62)); m.cyl(.045, .10, RED, 0, loc=(.12, 0, .64)); m.cyl(.055, .02, CREAM, loc=(.12, 0, .63)); m.cyl(.055, .02, CREAM, loc=(.12, 0, .735))
    for x in (-.12, 0, .12): m.ball(.035, GOLD, 0, 10, loc=(x, -.078, .55), sc=(1.4, .15, .8))
    m.box(.5, .01, .012, GOLD, 0, 0, loc=(.02, -.078, .50)); m.ball(.03, GOLD, 0, 10, loc=(.30, -.088, .34), sc=(1, .15, 2)); m.box(.30, .02, .24, '#E77FA0', 0, 0, loc=(-.34, -.07, .165), rot=(88, 0, 4)); return m.done()

FRUIT = [mango, banana, pineapple, watermelon, waxapple, papaya, grape, tomato, corn, carrot, eggplant, pumpkin]
OLD = [cooker, phone, radio, tv, bicycle, top, teapot, thermos, strawhat, clock, lantern, sewing]
obs = [f() for f in FRUIT+OLD]
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'models.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_yup=True, export_apply=True)
for i, o in enumerate(obs): o.location = ((i % 6)*1.5, -(i//6)*1.6, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'models.blend'), compress=True)
print('三角面', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs})
