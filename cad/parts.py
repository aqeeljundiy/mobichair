"""Parts shared by every MobiChair design. Each function returns solids in the seated position (or, for links, in
their own frame: pivot at the origin, pointing along +x, already sitting in their lane across the width)."""
from common import *


def xcyl(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * (Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0)))


# ---------------- links (own frame) ----------------
def bar6():
    return slot(R, 30, 8, Z_BAR)


def bar7():
    # carries the pin for the spring rod (inward) and the pin for link 8 (outward)
    return fuse([slot(R, 30, 8, Z_BAR), pin(S_AT, 0, Z_BAR + 3, Z_SPRING + 7), pin(E_AT, 0, Z_BAR + 3, Z_L8 + 4)], blend=1.5)


def link8():
    return slot(L8, 20, 6, Z_L8)


def lever9():
    g = slot(G_LEN, 22, 8, Z_BAR, hole_ends=(False, False))
    t = Rot(0, 0, math.degrees(BETA)) * slot(T_LEN, 22, 6, Z_OUT, hole_ends=(False, False))
    tx, ty = T_LEN * math.cos(BETA), T_LEN * math.sin(BETA)
    return fuse([g, t, zcyl(0, 0, Z_BAR - 4, Z_OUT + 3, 5.5), pin(G_LEN, 0, Z_BAR + 3, Z_L8 + 4), pin(tx, ty, Z_OUT + 2, Z_LEG + 12)], blend=1.5)


def link10():
    return fuse([slot(L10, 20, 6, Z_OUT, hole_ends=(True, False)), pin(L10, 0, Z_OUT - 1, Z_LEG + 12)], blend=1.5)


def leg11():
    body = tube([(0, 0, Z_LEG), (LEG - 24, 0, Z_LEG)], 12)
    body = body - zcyl(0, 0, Z_LEG - 14, Z_LEG + 14, HOLE) - zcyl(M_AT, 0, Z_LEG - 14, Z_LEG + 14, HOLE)
    tip = soften(xcyl(LEG - 31, LEG - 2, 0, Z_LEG, 15.5), 5) - (xcyl(LEG - 60, LEG - 24, 0, Z_LEG, 12 + CLR) + Pos(LEG - 24, 0, Z_LEG) * Sphere(12 + CLR))
    return body, tip


def gas_spring():
    eye = zcyl(0, 0, Z_SPRING - 5, Z_SPRING + 5, 12)
    hole = zcyl(0, 0, Z_SPRING - 9, Z_SPRING + 9, HOLE)
    body = fuse([eye, xcyl(10, 235, 0, Z_SPRING, 12.5)], blend=2) - hole - xcyl(40, 236, 0, Z_SPRING, 6.5)
    rod = fuse([zcyl(0, 0, Z_SPRING - 5, Z_SPRING + 5, 10), xcyl(7, 250, 0, Z_SPRING, 6)], blend=1.5) - hole
    return body, rod


def actuator():
    """Powered version of the spring: same lane, with the gearbox at its base and the motor turned in under the seat,
    because there is no room for a motor beside the actuator."""
    body, rod = gas_spring()
    gear = Pos(39, -9, Z_SPRING) * soften(Box(50, 44, 25), 6)
    motor = zcyl(30, -18, Z_SPRING - 100, Z_SPRING - 10, 22) + Pos(30, -18, Z_SPRING - 100) * Sphere(22)
    whole = fuse([body, gear, motor], blend=3) - zcyl(0, 0, Z_SPRING - 9, Z_SPRING + 9, HOLE) - xcyl(40, 236, 0, Z_SPRING, 6.5)
    return whole, rod


# ---------------- seat ----------------
def saddle_face():
    hw, nw, x0, x1 = 78.0, 26.0, 35.0, 300.0
    edges = [Bezier((x0, -hw), (x0 - 20, 0), (x0, hw)), Bezier((x0, hw), (150, hw), (170, nw), (x1 - 20, nw)),
             Bezier((x1 - 20, nw), (x1, 0), (x1 - 20, -nw)), Bezier((x1 - 20, -nw), (170, -nw), (150, -hw), (x0, -hw))]
    return make_face(Wire(edges))


def flat_to_seat(solid, top):
    """A solid drawn flat (x forward, y across, extruded downward in z) placed with its top face at height `top`."""
    return Pos(0, top, 0) * (Rot(90, 0, 0) * solid)


def saddle():
    s = extrude(saddle_face(), 30)
    return flat_to_seat(soften(s, 9), 500)


def cushion():
    sk = Pos(260, 0) * RectangleRounded(400, 372, 50) - offset(saddle_face(), 6)
    s = extrude(sk, 52)
    return flat_to_seat(soften(s, 11), 502)


def seat_pan():
    """Fixed cross member under the front of the seat. The seat rests on it when sitting."""
    return [soften(Pos(468, 431, 0) * Box(35, 12, 2 * Z_FRAME), 3)]


def seat_tilt():
    """The tilting seat: a pan carried between the two upper lift bars, so the cushion on it rises with them and
    lies along the back of the thighs when standing. Why: with a fixed seat the thighs are unsupported once the
    user is up and all the weight goes onto the saddle."""
    pan = Pos(225, 443.5, 0) * Box(430, 12, 378) - Pos(142, 443.5, 0) * Box(320, 20, 190)        # opening for the saddle and its carrier
    parts = [soften(pan, 3)]
    for x in (150, 330):
        for sgn in (1, -1):
            parts.append(Pos(x, 475, sgn * 193.3) * soften(Box(40, 60, 12.6), 3))               # lugs up to the lift bars
    return fuse(parts, blend=2.5)


# ---------------- lift assembly ----------------
def lift(back, hx):
    """Everything that rises as one piece: carrier plates, backrest frame, saddle carrier. One fused, blended solid."""
    parts = []
    for sgn in (1, -1):
        cp = plate([(-12, 398), (88, 488), (15, 715), (-55, 705)], 8, Z_CARRIER, corner=30)   # reaches the straight part of the backrest tube
        cp = cp + pin(B7_0[0], B7_0[1], Z_CARRIER, Z_BAR + 6) + pin(B6_0[0], B6_0[1], Z_CARRIER, Z_BAR + 6) + pin(hx, 685, Z_CARRIER, Z_HAND + 12)
        parts.append(cp if sgn > 0 else mirror_z(cp))
        arm = tube([(0, 532, 70), (12, 462, 70), (64, 452, 52), (120, 452, 25)], 11, bend=28)   # inside the seat opening, so the tilting seat clears them
        parts.append(arm if sgn > 0 else mirror_z(arm))
    parts.append(Pos(140, 464, 0) * soften(Box(80, 10, 62), 3))                                  # saddle mount
    if back == 'hoop':
        parts.append(tube([(0, 530, 190), (-35, 980, 190), (-35, 980, -190), (0, 530, -190)], 13, bend=90, closed=True))
    else:
        top = back_top(back); x = -0.0778 * (top - 530)       # a closed loop behind the pad: it also carries the headrest
        parts.append(tube([(0, 530, 190), (x, top, 190), (x, top, -190), (0, 530, -190)], 13, bend=80, closed=True))
    return parts


def back_top(back):
    return {'hoop': 980.0, 'shell': 800.0, 'blade': 970.0}[back]


def back_soft(back):
    if back == 'hoop':        # mesh sheet stretched inside the hoop, in the hoop's own tilted plane
        ln = math.hypot(35, 450); sk = Pos(0, ln / 2) * RectangleRounded(360, ln - 20, 80)
        sheet = extrude(sk, 1.5, both=True)                       # drawn in x(across) - y(up the hoop)
        ang = math.degrees(math.atan2(35, 450))
        sheet = Pos(0, 530, 0) * (Rot(0, 0, ang) * (Rot(0, -90, 0) * sheet))
        return sheet - tube([(0, 530, 190), (-35, 980, 190), (-35, 980, -190), (0, 530, -190)], 13 + CLR, bend=90, closed=True)
    if back == 'shell':
        pad = soften(Box(50, 460, 372), 22); lum = Pos(22, -125, 0) * soften(Box(34, 130, 320), 15)   # narrower than the carrier plates beside it
        return Pos(22, 790, 0) * (Rot(0, 0, 4.45) * (pad + lum))
    pad = soften(Box(30, 360, 340), 13)
    return Pos(12, 775, 0) * (Rot(0, 0, 4.45) * pad)


def handle(hx):
    """Rising handle on one side (+z). Pivots on the lift at (hx, 685) so it can flip up with the armrest."""
    pts = [(hx, 685, Z_HAND), (350, 685, Z_HAND)]
    body = fuse([zcyl(hx, 685, Z_HAND - 5, Z_HAND + 5, 13), tube(pts, 10.5)], blend=3) - zcyl(hx, 685, Z_HAND - 13, Z_HAND + 13, HOLE)
    pad = Pos(205, 690, Z_HPAD) * soften(Box(260, 38, 44), 14) - tube(pts, 10.5 + CLR)
    return body, pad


def fixed_arm(px, py):
    """Fixed, flip-up armrest on one side (+z): what the rider pushes down on."""
    pts = [(px, py, Z_ARM), (70, 690, Z_ARM), (320, 690, Z_ARM)]
    body = fuse([zcyl(px, py, Z_ARM - 4.5, Z_ARM + 7, 15), tube(pts, 10.5, bend=40)], blend=4) - zcyl(px, py, Z_ARM - 13, Z_ARM + 13, HOLE)
    pad = Pos(205, 690, Z_ARM) * soften(Box(260, 38, 60), 15) - tube(pts, 10.5 + CLR, bend=40)
    return body, pad


def handle_end_cutter():
    return xcyl(300, 350, 685, Z_HAND, 10.5 + CLR) + Pos(350, 685, Z_HAND) * Sphere(10.5 + CLR)


def paddle():
    """Lift release, as on the working prototype: a bicycle-style squeeze lever under the front of the right armrest.
    Why: the rider's hand is already on the armrest when they want to stand or sit; squeezing the blade up towards the pad
    pulls a cable (hidden inside the handle tube) that frees the ratchet / gas-spring valve. Let go and it locks again.
    Returns (perch, blade, pivot pin): the perch clamps on the bare tube end, the blade hangs below the pad on a pin."""
    perch = (xcyl(336, 352, 685, Z_HAND, 14.5) + Pos(346, 671, Z_HAND) * soften(Box(18, 24, 16), 4)
                  + Pos(352, 685, Z_HAND) * Sphere(14.5)) - handle_end_cutter()
    pivot = (345.0, 664.0)
    perch = perch - zcyl(pivot[0], pivot[1], Z_HAND - 12, Z_HAND + 12, 3.0 + CLR) - Pos(pivot[0] - 4, pivot[1] - 4, Z_HAND) * Box(40, 36, 6 + 2 * CLR)   # slot: the lever turns between two cheeks
    arm = strut((pivot[0], pivot[1], Z_HAND), (pivot[0] - 4, 652, Z_HAND), 3.0)
    blade = Pos(0, 0, Z_HAND - 3) * extrude(Pos(305, 651) * (Rot(0, 0, 2) * SlotCenterToCenter(84, 12)), 6)
    lever = (soften(blade, 1.5) + zcyl(pivot[0], pivot[1], Z_HAND - 3, Z_HAND + 3, 6.5) + arm) - zcyl(pivot[0], pivot[1], Z_HAND - 12, Z_HAND + 12, 3.0 + CLR)
    pin_ = zcyl(pivot[0], pivot[1], Z_HAND - 9, Z_HAND + 9, 3.0) + zcyl(pivot[0], pivot[1], Z_HAND + 9, Z_HAND + 10.5, 5) + zcyl(pivot[0], pivot[1], Z_HAND - 10.5, Z_HAND - 9, 5)
    return perch, lever, pin_


def control_pod():
    """Hand control on the end of the right handle: up and down buttons, and a joystick on the drive tier."""
    pod = Pos(392, 692, Z_HAND) * soften(Box(96, 26, 48), 9) - handle_end_cutter()
    btn = ycyl(372, 705.5, 709, Z_HAND, 11) + ycyl(398, 705.5, 709, Z_HAND, 11)
    joy = ycyl(424, 705.5, 716, Z_HAND, 13) + ycyl(424, 716, 742, Z_HAND, 4) + Pos(424, 747, Z_HAND) * Sphere(12)
    return pod, btn, joy


# ---------------- knee gate ----------------
def gate():
    bpts = [(POST_X + 22, 500, Z_FRAME), (648, 500, 200), (648, 500, -200), (POST_X + 22, 500, -Z_FRAME)]
    bar = tube(bpts, 11, bend=60, caps=False)
    a = math.radians(-135); rr = 21.0
    start = (POST_X + rr * math.cos(a), 500, Z_FRAME - rr * math.sin(a))
    tan = (-math.sin(a), 0, -math.cos(a))
    clip = revolve(Plane(origin=start, z_dir=tan) * Circle(7.8), axis=Axis((POST_X, 500, Z_FRAME), (0, 1, 0)), revolution_arc=270)
    for s in (0, 1):
        ang = a + math.radians(270) * s
        clip = clip + Pos(POST_X + rr * math.cos(ang), 500, Z_FRAME - rr * math.sin(ang)) * Sphere(7.8)
    body = fuse([bar, clip, mirror_z(clip)], blend=3)
    pad = Pos(638, 455, 0) * soften(Box(52, 125, 320), 22) - tube(bpts, 11 + CLR, bend=60, caps=False)
    catch = soften(Pos(POST_X - 29, 500, Z_FRAME) * Box(9, 16, 30), 2.5) + soften(Pos(POST_X - 29, 500, Z_FRAME + 28) * Box(12, 20, 30), 4)
    return body, pad, catch


def gate_posts():
    out = []
    for sgn in (1, -1):
        z = sgn * Z_FRAME
        out += [ycyl(POST_X, 440, 537, z, 10.5), ycyl(POST_X, 478, 484, z, 18), ycyl(POST_X, 530, 536, z, 18)]
    return out


# ---------------- wheels, casters, brake ----------------
def wheel(kind):
    rim = ring(262, 11)
    if kind == 'disc':
        d = Cylinder(262, 10)
        for i in range(3):
            a = i * 2 * math.pi / 3 + 0.5
            d = d - Pos(145 * math.cos(a), 145 * math.sin(a), 0) * Cylinder(82, 20)
        mid = [soften(d, 2.5)]
    else:
        n = 3 if kind == 'tri' else 5; w = 40 if kind == 'tri' else 32
        mid = [Rot(0, 0, math.degrees(i * 2 * math.pi / n) + 17) * (Pos(0, 0, -6) * extrude(Pos(131, 0) * SlotCenterToCenter(236, w), 12)) for i in range(n)]
    hub = Cylinder(40, 30) + Pos(0, 0, 16) * Cylinder(22, 6)        # hub shell with an outer bearing flange
    hand = Pos(0, 0, 30) * ring(245, 7)
    mounts = []
    for i in range(6):
        a = i * math.pi / 3 + 0.1; c, s_ = math.cos(a), math.sin(a)
        mounts.append(strut((260 * c, 260 * s_, 1), (246 * c, 246 * s_, 29), 4.0))     # push-rim standoff from the rim to the push rim
    body = fuse([rim, hub] + mid + mounts + [hand], blend=0)
    tyre = revolve(Plane.XZ * (Pos(283, 0) * Circle(17) - Pos(262, 0) * Circle(11 + CLR)), axis=Axis.Z)
    return body, tyre


def quick_release():
    """Quick-release axle seen on the outer hub face: a stainless collar and the push button that frees the wheel."""
    return Pos(0, 0, 21.5) * Cylinder(11, 4) + Pos(0, 0, 25) * Cylinder(7, 5)


def hub_motor(wheel_body):
    return Pos(0, 0, -30.5) * Cylinder(70, 25) - Cylinder(13.5, 200)      # sits inboard of the wheel, round the axle, clear of every frame


def caster(cx, z):
    """5-inch caster: a swivel fork turning in a sealed headset under the frame post, wheel on a through-bolt with cap nuts."""
    fork = fuse([ycyl(cx, 131, 143, z, 24), Pos(cx - 6, 97, z + 21) * Box(24, 76, 4), Pos(cx - 6, 97, z - 21) * Box(24, 76, 4),
                 zcyl(cx - 12, 65, z - 25, z + 25, 4.5), zcyl(cx - 12, 65, z + 23, z + 27, 7.5), zcyl(cx - 12, 65, z - 27, z - 23, 7.5)], blend=1.2)
    w = zcyl(cx - 12, 65, z - 14, z + 14, 62)
    return fork, soften(w, 5) - zcyl(cx - 12, 65, z - 30, z + 30, 4.5 + CLR)


def brake():
    """Wheel lock, push-to-lock: the lever turns on a stainless pivot on the frame boss; pushing the grip forward swings the
    short arm back and presses the rubber shoe into the tyre. Pull it back to release."""
    lpts = [(258, 487, 300), (300, 440, 300), (392, 565, 300)]
    lever = fuse([zcyl(300, 440, 292, 308, 12), tube(lpts, 8, bend=18)], blend=3)
    shoe = soften(Pos(249, 495, 300) * (Rot(0, 0, 38) * Box(30, 18, 28)), 4) - tube(lpts, 8 + CLR, bend=18)
    return lever, shoe


def brake_grip():
    """Soft rubber grip on the end of the wheel-lock lever, and the stainless cap on its pivot."""
    a, b = Vector(352, 511, 300), Vector(392, 565, 300); d = (b - a).normalized()
    g = Plane(origin=(a + b) / 2, z_dir=d) * Cylinder(11.5, (b - a).length) + Pos(392, 565, 300) * Sphere(11.5)
    g = g - tube([(300, 440, 300), (392, 565, 300)], 8 + CLR)
    cap = zcyl(300, 440, 308, 311, 7.5)
    return g, cap


def grip(x0, y0, x1, y1, z, r=19.0):
    """Smooth push grip from (x0,y0) to (x1,y1): fuller in the palm, flared at the free end."""
    L = math.hypot(x1 - x0, y1 - y0); pts = [(0, 0)]
    for i in range(0, 25):
        t = i / 24.0
        rr = r * (0.96 + 0.14 * math.sin(math.pi * t / 0.86)) if t < 0.86 else r * (0.96 + 0.27 * math.sin(math.pi * (t - 0.86) / 0.28))
        pts.append((t * L, rr))
    for i in range(1, 6):
        q = i / 6.0 * math.pi / 2; pts.append((L + r * 0.5 * math.sin(q), r * 1.23 * math.cos(q)))
    pts.append((L + r * 0.5, 0))
    g = revolve(make_face(Polyline(*pts, close=True)), axis=Axis.X)
    return Pos(x0, y0, z) * (Rot(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))) * g)


# ---------------- add-ons ----------------
def strap(pts, bend, width=48.0, thick=3.5, closed=False, across=(0, 1, 0)):
    """Flat webbing along a path. `across` is the direction its width runs at the start of the path."""
    path = FilletPolyline(*pts, radius=bend, close=closed)
    t = path % 0; up = Vector(*across)
    up = (up - t * up.dot(t)).normalized()
    pl = Plane(origin=path @ 0, x_dir=up, z_dir=t)
    return sweep(pl * Rectangle(width, thick), path=path)


def belt():
    # anchored outside the backrest on each side and passing round it, so it never goes through the back
    b = strap([(-30, 920, 209), (110, 920, 207), (235, 920, 140), (235, 920, -140), (110, 920, -207), (-30, 920, -209)], 70)
    buckle = Pos(243, 920, 0) * soften(Box(10, 52, 66), 3)
    return b, buckle


def headrest(top, x):
    """Stands on the top of the backrest loop."""
    y0 = top + 13.5 + 8
    spts = [(x, y0, 55), (x - 15, 1235, 55), (x - 15, 1235, -55), (x, y0, -55)]
    stems = tube(spts, 8, bend=35)
    pad = Pos(x, 1275, 0) * (Rot(0, 0, 3.5) * soften(Box(60, 120, 230), 27)) - tube(spts, 8 + CLR, bend=35)
    return stems, pad


def anti_tip():
    """Bolts on behind the tip step: a short arm and a small wheel that stays clear of the floor."""
    arm = fuse([tube([(-212, 111, 165), (-240, 62, 165)], 9), zcyl(-240, 62, 165, 196, 4)], blend=0)
    w = zcyl(-240, 62, 176, 194, 28) - zcyl(-240, 62, 170, 200, 4 + CLR)
    return arm, w


def cup_holder():
    ring_ = Pos(388, 705, Z_ARM) * (Rot(90, 0, 0) * ring(40, 5))
    neck = strut((341.5, 693, Z_ARM), (349, 703, Z_ARM), 4.0)
    cup = revolve(make_face(Polyline((27, 0), (30, 0), (34.5, 86), (31.5, 86), (27.5, 4), (0, 4), (0, 0), close=True)), axis=Axis.Y)
    return fuse([ring_, neck], blend=2), Pos(388, 622, Z_ARM) * cup


def phone_mount():
    arm = tube([(342, 690, Z_ARM), (366, 704, Z_ARM + 6), (384, 786, Z_ARM + 6)], 6, bend=18)
    phone = Pos(417, 858, Z_ARM + 6) * (Rot(0, 0, -20) * soften(Box(9, 150, 74), 3.5))
    return arm, phone


def bag():
    return Pos(140, 372, 0) * soften(Box(240, 118, 290), 30)


def battery(y=290, h=70):
    return Pos(130, y, 0) * soften(Box(220, h, 270), 22)
