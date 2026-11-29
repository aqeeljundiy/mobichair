"""MobiChair CAD: shared geometry, helpers and the mechanism common to every design.
Units are millimetres. x is forward, y is up, z is to the rider's right. Origin is on the floor under the rear axle.
Run through build.py."""
import math
from build123d import *

# ---------------- mechanism numbers (the patent linkage) ----------------
TH = math.radians(58)                 # lift bar travel
R = 400.0                             # lift bar length
P7, P6 = (420.0, 440.0), (440.0, 490.0)
A, S_AT = (340.0, 180.0), 240.0       # actuator frame anchor, attach distance along bar 7
E_AT = 63.6                           # link 8 attach distance along bar 7
Q = (473.4, 407.2)                    # lever 9 pivot
G_LEN, L8, BETA, T_LEN = 73.1, 119.5, 3.382, 63.3
F = (446.6, 286.0)                    # link 10 pivot
M_AT, L10, LEG = 206.3, 146.5, 471.8
B7_0, B6_0 = (P7[0] - R, P7[1]), (P6[0] - R, P6[1])

# ---------------- lanes across the width: each moving part has its own, with clearance ----------------
# The seat cushion ends at 188. Everything that rises beside it has to fit between there and the wheel.
Z_CARRIER = 194.0    # lift carrier plate, 8 thick       190 .. 198
Z_BAR = 204.0        # lift bars 6 and 7, lever G-arm    200 .. 208
Z_L8 = 214.0         # link 8, 6 thick                   211 .. 217   (ahead of the spring, never level with it)
Z_SPRING = 222.0     # slim gas spring, radius 12.5      209.5 .. 234.5
Z_FRAME = 245.0      # side frame plane
Z_OUT = 262.0        # lever T-arm and link 10, 6 thick  259 .. 265
Z_LEG = 277.0        # support leg 11, radius 12         265 .. 289
Z_ARM = 272.0        # fixed armrest, clear of the widest frame tube
Z_HAND = 216.0       # rising handle tube
Z_HPAD = 208.0       # its pad strip, 44 wide            186 .. 230
Z_WHEEL = 305.0
POST_X = 515.0       # knee gate posts
PIN, HOLE = 5.0, 5.3


def cc(c1, r1, c2, r2):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]; d = math.hypot(dx, dy)
    x = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = math.sqrt(max(0.0, r1 * r1 - x * x)); ex, ey = dx / d, dy / d
    return (c1[0] + x * ex - h * ey, c1[1] + x * ey + h * ex), (c1[0] + x * ex + h * ey, c1[1] + x * ey - h * ex)


def solve(t):
    d = (-math.cos(t), math.sin(t))
    at = lambda p, k: (p[0] + k * d[0], p[1] + k * d[1])
    B7, B6, Sp, E = at(P7, R), at(P6, R), at(P7, S_AT), at(P7, E_AT)
    g1, g2 = cc(Q, G_LEN, E, L8); Gp = g1 if g1[0] < g2[0] else g2
    psi = math.atan2(Gp[1] - Q[1], Gp[0] - Q[0])
    T = (Q[0] + T_LEN * math.cos(psi + BETA), Q[1] + T_LEN * math.sin(psi + BETA))
    m1, m2 = cc(T, M_AT, F, L10); Mp = m1 if m1[0] > m2[0] else m2
    return dict(B7=B7, B6=B6, Sp=Sp, E=E, G=Gp, psi=psi, T=T, M=Mp, theta=t,
                leg=math.atan2(Mp[1] - T[1], Mp[0] - T[0]), L=math.hypot(Sp[0] - A[0], Sp[1] - A[1]))


# ---------------- helpers ----------------
def tube(pts, r, bend=40.0, caps=True, closed=False):
    """Round tube through the points, with smoothly bent corners and rounded ends."""
    path = None
    if len(pts) == 2 and not closed:            # straight: a plain cylinder is the most robust
        a, b = Vector(*pts[0]), Vector(*pts[1]); d = b - a
        s = Plane(origin=(a + b) / 2, z_dir=d.normalized()) * Cylinder(r, d.length)
        if caps: s = s + Pos(*pts[0]) * Sphere(r) + Pos(*pts[1]) * Sphere(r)
        return s
    else:
        for b in (bend, bend * 0.7, bend * 0.45, bend * 0.25, 6.0):
            try:
                path = FilletPolyline(*pts, radius=b, close=closed); break
            except Exception:
                path = None
        if path is None:
            path = Polyline(*pts, close=closed)
    s = sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(r), path=path)
    if caps and not closed:
        s = s + Pos(*pts[0]) * Sphere(r) + Pos(*pts[-1]) * Sphere(r)
    return s


CLR = 0.4            # clearance used wherever one part fits around another


def ring(R, r):
    """Ring around the z axis. Built flat at z = 0: move it afterwards, do not build it offset."""
    return revolve(Plane.XZ * (Pos(R, 0) * Circle(r)), axis=Axis.Z)


def strut(a, b, r):
    a, b = Vector(*a), Vector(*b); d = b - a
    return Plane(origin=(a + b) / 2, z_dir=d.normalized()) * Box(2 * r, 2 * r, d.length)


def zcyl(x, y, z0, z1, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, abs(z1 - z0))


def ycyl(x, y0, y1, z, r):
    return Pos(x, (y0 + y1) / 2, z) * (Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0)))


def soften(shape, r):
    """Round every edge; fall back to smaller radii, then to the raw shape."""
    for k in (r, r * 0.6, r * 0.3):
        try:
            out = fillet(shape.edges(), k)
            if out.is_valid: return out
        except Exception:
            pass
    return shape


def rbox(l, h, w, x, y, z, r):
    return Pos(x, y, z) * soften(Box(l, h, w), r)


def sketch_poly(pts, corner):
    sk = Polygon(*pts, align=None)
    for c in (corner, corner * 0.6, corner * 0.3):
        try:
            return fillet(sk.vertices(), c)
        except Exception:
            pass
    return sk


def plate(pts, t, z, corner=40.0, holes=(), hole_corner=30.0, edge=3.0, extra=()):
    """Flat part in the x-y plane, centred on z, with rounded outline, optional windows and softened edges.
    extra = (x, y, r) round ears added to the outline, for a pivot that sits just outside it."""
    sk = sketch_poly(pts, corner)
    for (cx, cy, cr) in extra:
        sk = sk + Pos(cx, cy) * Circle(cr)
    for h in holes:
        sk = sk - sketch_poly(h, hole_corner)
    return Pos(0, 0, z - t / 2) * soften(extrude(sk, t), edge)


def slot(length, w, t, z, hole_ends=(True, True), edge=1.5):
    """Flat link from the origin along +x: round ends, pin holes, centred on lane z."""
    sk = Pos(length / 2, 0) * SlotCenterToCenter(length, w)
    if hole_ends[0]: sk = sk - Circle(HOLE)
    if hole_ends[1]: sk = sk - Pos(length, 0) * Circle(HOLE)
    return Pos(0, 0, z - t / 2) * soften(extrude(sk, t), edge)


def pin(x, y, z0, z1, head=True):
    """Pivot pin from z0 to z1, with a retaining head just past z1."""
    s = zcyl(x, y, z0, z1, PIN)
    if head:
        d = 1 if z1 > z0 else -1
        s = s + zcyl(x, y, z1, z1 + 2.0 * d, 8.0)
    return s


def seams(shape, body, part, tol=0.03):
    """Edges of `shape` (= body fused with part) that lie on both of them: the joint line. Only the area round
    the new part is examined, so this stays fast however large the body has grown."""
    bb = part.bounding_box(); out = []
    for e in shape.edges():
        p = e @ 0.5
        if p.X < bb.min.X - 1 or p.X > bb.max.X + 1 or p.Y < bb.min.Y - 1 or p.Y > bb.max.Y + 1 or p.Z < bb.min.Z - 1 or p.Z > bb.max.Z + 1: continue
        v = Vertex(p.X, p.Y, p.Z)
        if part.distance_to(v) < tol and body.distance_to(v) < tol: out.append(e)
    return out


def sane(cand, ref):
    """A blend is only accepted if it left the body essentially the same size and in the same place."""
    try:
        if not cand.is_valid or len(cand.solids()) != len(ref.solids()): return False
        v0, v1 = ref.volume, cand.volume
        if v1 <= 0 or abs(v1 - v0) > max(1500.0, 0.004 * v0): return False      # a blend only ever shifts a few cubic millimetres
        a, b = ref.bounding_box(), cand.bounding_box()
        return all(abs(getattr(a.min, k) - getattr(b.min, k)) < 1.0 and abs(getattr(a.max, k) - getattr(b.max, k)) < 1.0 for k in 'XYZ')
    except Exception:
        return False


def fuse(parts, blend=6.0, log=None, name=""):
    """Fuse parts into one solid. Each part is added in turn and the joint it makes is blended straight away,
    which is far more reliable than blending every joint of a finished body at once."""
    import time
    parts = [p for p in parts if p is not None]
    body = parts[0]; ok = bad = 0; t0 = time.time()
    for p in parts[1:]:
        new = body + p
        if blend:
            try: sm = seams(new, body, p)
            except Exception: sm = []
            done = False
            for r in (blend, blend * 0.6, blend * 0.35) if sm else ():
                try:
                    cand = fillet(sm, r)
                    if sane(cand, new):
                        new = cand; done = True; break
                except Exception:
                    pass
            if sm:
                ok += 1 if done else 0; bad += 0 if done else 1
        body = new
    if log is not None:
        log.append("%s: %d solid(s), %s, %d joints blended, %d left sharp, %.0f s" % (name, len(body.solids()), "valid" if body.is_valid else "INVALID", ok, bad, time.time() - t0))
    return body


def mirror_z(shape):
    return mirror(shape, about=Plane.XY)


def both(fn):
    """Build the +z part and its mirror."""
    a = fn(); return [a, mirror_z(a)]
