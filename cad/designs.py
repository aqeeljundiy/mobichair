"""The four MobiChair frames. Each returns the frame's own solids (both sides) plus the few numbers the shared
build needs: where the frame plane is, where the armrest pivots, where the casters and tip steps attach."""
from common import *
import parts as P


def footplate(x, top, width, corner=60.0):
    plate_ = P.flat_to_seat(extrude(Pos(x, 0) * RectangleRounded(250, width, corner), 16), top)
    lip = Pos(x - 118, top + 14, 0) * soften(Box(14, 30, width - 80), 6)
    return [plate_, lip]


def foot_split(x, top, hz, brackets, corner=40.0):
    """Footrest in two halves, one per foot, each hinged along its outer edge so it flips up out of the way.
    Why: to get in and out (or put the feet on the floor) the rider needs the space in front clear.
    Checks: whole foot heel to toe when down, heel lip, each side folds on its own, folds inward-up so it never
    swings into the frame, the frame keeps a rod through every knuckle (no loose hinge pins).
    Returns the frame pieces (both sides) and the +z half plate with its hinge axis (y, z)."""
    hy = top - 8.0
    ax = lambda r, L, cx=x: Pos(cx, hy, hz) * (Rot(0, 90, 0) * Cylinder(r, L))           # round bar along x on the hinge axis
    pl = soften(P.flat_to_seat(extrude(Pos(x, (3 + hz) / 2) * RectangleRounded(250, hz - 3, corner), 16), top), 3)
    for sgn in (-1, 1):                                                                     # room for the frame's knuckles at each end
        pl = pl - Pos(x + sgn * 95.75, hy, hz + 4) * Box(68.5, 40, 32)
    lip = Pos(x - 118, top + 7, hz / 2) * soften(Box(14, 18, hz - 40), 5)       # heel stop, 16 above the plate: low enough to clear the frame when folded
    plate_ = pl + ax(8, 122) + lip - ax(4.5 + CLR, 140)
    def side():
        return [ax(4.5, 236) + ax(8, 56, x - 90) + ax(8, 56, x + 90)] + [tube(b, 5) for b in brackets]
    fr = []
    for piece in side(): fr += [piece, mirror_z(piece)]
    return fr, dict(shape=plate_, hy=hy, hz=hz, parts=fr)


def cross(x, y, fz, r=12.0):
    return tube([(x, y, -fz), (x, y, fz)], r, caps=False)


def band(a, b, w, fz, t=8.0):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    return Pos(a[0], a[1], 0) * (Rot(0, 0, ang) * slot(L, w, t, fz, hole_ends=(False, False), edge=2.5))


def sides(fn):
    a = fn(); return [a, mirror_z(a)]


def v3():
    fz, ft = Z_FRAME, 12.0
    half = [(-300, 900, fz), (-40, 900, fz), (-40, 160, fz), (460, 160, fz), (560, 55, 190), (700, 55, 190)]
    loop = tube(half + [(x, y, -z) for x, y, z in reversed(half)], 15, bend=70)
    panel = lambda: plate([(-65, 150), (490, 150), (535, 300), (535, 455), (480, 477), (-65, 475)], ft, fz, corner=45,
                          holes=[[(70, 215), (240, 215), (310, 385), (70, 385)]], hole_corner=40, extra=[(P6[0], P6[1], 28)])
    ff, foot = foot_split(592, 88, 163, [[(682, 80, 163), (682, 80, 170), (682, 55, 190)]])   # sits above the loop's front cross bar
    fr = [loop] + sides(panel) + [cross(-40, 400, fz), cross(440, 220, fz)]
    fr += sides(lambda: ycyl(400, 143.5, 160, fz, 11))
    grips = [P.grip(-185, 900, -310, 900, fz, 19.5) - P.xcyl(-316, -170, 900, fz, 15 + CLR)]
    return dict(id='v3', name='Loop', fz=fz, ft=ft, back='hoop', hx=-12.0, wheel='tri', arm=(-40.0, 665.0), tip=(-40.0, 180.0),
                caster=(400.0, fz), calf_x=505.0, frame=fr, grips=grips, foot=foot)


def v4():
    fz, ft = Z_FRAME, 16.0
    side = lambda: plate([(-75, 250), (20, 125), (400, 125), (600, 30), (730, 30), (730, 75), (630, 85), (545, 300), (545, 455), (485, 478),
                          (30, 538), (-15, 885), (-92, 885)], ft, fz, corner=55,
                         holes=[[(70, 215), (250, 215), (330, 385), (70, 385)]], hole_corner=45, extra=[(P6[0], P6[1], 28)], edge=5)
    handle = lambda: tube([(-55, 868, fz), (-290, 868, fz)], 14)
    ff, foot = foot_split(600, 56, 210, [[(690, 48, 210), (690, 48, 222), (690, 44, 240)], [(510, 48, 210), (510, 48, 224), (510, 90, 240)]])
    fr = sides(side) + sides(handle) + [cross(-30, 420, fz), cross(400, 166, fz)]
    fr += sides(lambda: ycyl(400, 143.5, 166, 200, 11))
    grips = [P.grip(-175, 868, -300, 868, fz, 20) - P.xcyl(-304.5, -160, 868, fz, 14 + CLR)]
    return dict(id='v4', name='Monocoque', fz=fz, ft=ft, back='shell', hx=-10.3, wheel='five', arm=(-40.0, 690.0), tip=(-55.0, 220.0),
                caster=(400.0, 200.0), calf_x=505.0, frame=fr, grips=grips, foot=foot)


def v5():
    fz, ft = Z_FRAME, 16.0
    side = lambda: plate([(-80, 260), (0, 135), (500, 135), (545, 300), (545, 455), (485, 478), (40, 538), (10, 775), (-72, 775), (-86, 640)],
                         ft, fz, corner=60, extra=[(P6[0], P6[1], 28)], edge=5)
    handle = lambda: tube([(-32, 735, fz), (-150, 930, fz), (-290, 930, fz)], 14, bend=70)
    arm = [(440, 150, fz), (560, 58, 190), (700, 58, 190)]
    hoop = tube(arm + [(x, y, -z) for x, y, z in reversed(arm)], 14, bend=70)
    ff, foot = foot_split(592, 90, 164, [[(682, 82, 164), (682, 82, 171), (682, 58, 190)]])   # sits above the hoop's front cross bar
    fr = sides(side) + sides(handle) + [hoop, cross(-30, 420, fz), cross(420, 166, fz)]
    fr += sides(lambda: ycyl(420, 143.5, 166, 200, 11))
    grips = [P.grip(-195, 930, -300, 930, fz, 20) - P.xcyl(-304.5, -180, 930, fz, 14 + CLR)]
    return dict(id='v5', name='Arc', fz=fz, ft=ft, back='shell', hx=-10.3, wheel='disc', arm=(-45.0, 690.0), tip=(-50.0, 210.0),
                caster=(420.0, 200.0), calf_x=505.0, frame=fr, grips=grips, foot=foot)


def v6():
    fz, ft = Z_FRAME, 8.0
    def side():
        s = band((-205, 925), (640, 50), 60, fz) + band((-20, 270), (440, 464.3), 60, fz) + band((0, 300), (575, 113), 45, fz)
        head = zcyl(455, 450, fz - 4, fz + 4, 62) - Pos(502, 502, fz) * Box(48, 32, 20)        # notched so the gate catch has room
        return s + head + zcyl(0, 300, fz - 4, fz + 4, 34) + zcyl(POST_X, 452, fz - 4, fz + 4, 22)
    handle = lambda: tube([(-195, 925, fz), (-318, 925, fz)], 13)
    fr = sides(side) + sides(handle) + [cross(450, 247, fz, 11), cross(0, 300, fz, 11), cross(-100, 816, fz, 11), cross(660, 28, fz, 11)]
    ff, foot = foot_split(592, 58, 198, [[(682, 50, 198), (682, 40, 198), (662, 30, 198)]])

    fr += sides(lambda: ycyl(380, 143.5, 170, fz, 11))
    grips = [P.grip(-242, 925, -330, 925, fz, 19) - P.xcyl(-331.5, -230, 925, fz, 13 + CLR)]
    return dict(id='v6', name='Blade', fz=fz, ft=ft, back='blade', hx=-10.3, wheel='tri', arm=(35.0, 676.0), tip=(0.0, 300.0),
                caster=(380.0, fz), calf_x=412.0, frame=fr, grips=grips, foot=foot)


def proto(pid, name):
    """The prototype as built: welded round tube, every link exposed. No knee gate, as on the real one."""
    fz, r = Z_FRAME, 10.0
    rs = r - 0.5                                    # rails are let into the main tube, a hair smaller so the joints are clean
    def side():
        end = lambda pts, rr: tube(pts, rr, caps=False) + Pos(*pts[-1]) * Sphere(rr)
        return [tube([(-300, 900, fz), (-40, 900, fz), (-40, 160, fz), (450, 160, fz), (450, 505, fz)], r, bend=28),   # one bent tube: handle, rear post, lower rail, front post
                tube([(-40, 440, fz), (450, 440, fz)], rs, caps=False),                                             # seat rail
                end([(-40, 300, fz), (0, 300, fz)], 12), end([(450, 187, 172), (505, 58, 186)], rs - 1.5),                  # axle mount, footrest hanger
                zcyl(P6[0], P6[1], fz - 4, fz + 4, 16), zcyl(Q[0], Q[1], fz - 4, fz + 4, 17), zcyl(A[0], A[1], fz - 4, fz + 4, 15)]
    fr = []
    for s_ in side(): fr += [s_, mirror_z(s_)]
    ff, foot = foot_split(590, 56, 144, [[(502, 48, 144), (502, 48, 156), (505, 58, 186)]])
    fr += [cross(-40, 185, fz, rs), cross(450, 185, fz, rs), cross(-40, 400, fz, rs)]
    fr += sides(lambda: ycyl(450, 143.5, 166, fz, rs))
    grips = [P.grip(-185, 900, -310, 900, fz, 18) - P.xcyl(-316, -170, 900, fz, r + CLR)]
    return dict(id=pid, name=name, fz=fz, ft=2 * r, back='blade', hx=-12.0, wheel='five', arm=(-40.0, 665.0), tip=(-40.0, 160.0),
                caster=(450.0, fz), calf_x=448.0, frame=fr, grips=grips, foot=foot, proto=True, blend=0)


def p1():
    return proto('p1', 'Prototype-Manual')


def p2():
    d = proto('p2', 'Prototype-Electric')
    def harness():
        a = P.strap([(-30, 992, 110), (72, 1140, 110), (222, 1020, 80), (216, 760, 52)], 60, 50, 3.5, across=(0, 0, 1))
        return a
    d['extras'] = [('harness', harness, 'webbing', 'lift', 'both')]
    return d


ALL = dict(p1=p1, p2=p2, v3=v3, v4=v4, v5=v5, v6=v6)
