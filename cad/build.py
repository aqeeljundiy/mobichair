"""Build the MobiChair designs: fuse every rigid body into one solid, export the parts for the viewer and for CAD,
and run an exact clash check at sitting, mid-lift and standing.

    uv run --python 3.12 --with build123d python build.py            # all designs
    uv run --python 3.12 --with build123d python build.py v3         # one design
"""
import json, os, sys, time
from common import *
import parts as P
import designs as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'cadparts')


def item(name, shape, mat, attach='fixed', side='one', tier=None, addon=None, **kw):
    """side: 'one' as built, 'both' as built plus a mirrored copy, 'L' the mirrored copy only."""
    return dict(name=name, shape=shape, mat=mat, attach=attach, side=side, tier=tier, addon=addon, **kw)


def assemble(d, log):
    fz, ft = d['fz'], d['ft']; fo = fz + ft / 2; items = []
    # ---- frame: the design's own solids plus everything bolted to it, fused into one body ----
    proto = d.get('proto', False)
    fr = list(d['frame']) + P.seat_pan() + ([] if proto else P.gate_posts())
    for sgn in (1, -1):
        m = (lambda s: s) if sgn > 0 else mirror_z
        fr += [m(pin(P6[0], P6[1], fz, Z_BAR - 6)), m(pin(P7[0], P7[1], fz, Z_BAR - 6)), m(pin(A[0], A[1], fz, Z_SPRING - 8)), m(pin(F[0], F[1], fz, Z_OUT + 4)),
               m(pin(d['arm'][0], d['arm'][1], fz, Z_ARM + 12)), m(zcyl(0, 300, fz, 289.5, 12)), m(zcyl(300, 440, fz, 291.5, 8)),
               m(tube([(d['tip'][0], d['tip'][1], fz), (-150, 125, 165), (-190, 117, 165)], 11, bend=30))]
    frame = fuse(fr, blend=d.get('blend', 6), log=log, name=d['id'] + ' frame')
    hinge = d['foot']['parts']                       # footrest hinge rods and brackets: joined without blending (the kernel crashes on these blends)
    for hp in hinge: frame = frame + hp
    fr = fr + hinge
    frame = frame - zcyl(Q[0], Q[1], fz - 30, fz + 30, 6.0) - zcyl(Q[0], Q[1], -fz - 30, -fz + 30, 6.0)          # lever shaft holes
    log.append('%s frame volume %.0f cm3' % (d['id'], frame.volume / 1000))
    items.append(item('frame', frame, 'frame', src=fr))
    ft_ = d['foot']; items.append(item('footplate', ft_['shape'], 'dark', attach='foot', side='both', pivot=[ft_['hy'], ft_['hz']]))
    items.append(item('cushion', P.cushion(), 'soft', attach='seat'))
    items.append(item('seat_pan', P.seat_tilt(), 'frame', attach='seat'))
    for i, g in enumerate(d['grips']): items.append(item('grip%d' % i, g, 'grip', side='both'))
    wb, ty = P.wheel(d['wheel'])
    items.append(item('wheel', wb, 'wheel', attach='wheel', side='both')); items.append(item('tyre', ty, 'rubber', attach='wheel', side='both'))
    cf, cw = P.caster(*d['caster'])
    items.append(item('caster_fork', cf, 'frame', side='both')); items.append(item('caster_wheel', cw, 'rubber', side='both'))
    bl, sh = P.brake()
    items.append(item('brake', bl, 'frame', side='both')); items.append(item('brake_shoe', sh, 'rubber', side='both'))
    bg, bc = P.brake_grip(); items.append(item('brake_grip', bg, 'grip', side='both')); items.append(item('brake_cap', bc, 'chrome', side='both'))
    items.append(item('axle_qr', P.quick_release(), 'chrome', attach='wheel', side='both'))
    # ---- lift assembly ----
    items.append(item('lift', fuse(P.lift(d['back'], d['hx']), blend=5, log=log, name=d['id'] + ' lift'), 'frame', attach='lift'))
    items.append(item('saddle', P.saddle(), 'leather', attach='lift'))
    items.append(item('back', P.back_soft(d['back']), 'mesh' if d['back'] == 'hoop' else 'soft', attach='lift'))
    hb, hp = P.handle(d['hx'])
    items.append(item('handle', hb, 'frame', attach='hand', side='both')); items.append(item('handle_pad', hp, 'soft', attach='hand', side='both'))
    ab, ap = P.fixed_arm(*d['arm'])
    items.append(item('arm', ab, 'frame', attach='arm', side='both', pivot=list(d['arm']))); items.append(item('arm_pad', ap, 'soft', attach='arm', side='both'))
    if not proto:
        gb, gp, gc = P.gate()
        items.append(item('gate', gb, 'frame', attach='gate')); items.append(item('gate_pad', gp, 'soft', attach='gate'))
        items.append(item('catch', gc, 'accent', attach='catch', side='both'))
    for nm, fn, mat, at, sd in d.get('extras', []):
        items.append(item(nm, fn(), mat, attach=at, side=sd))
    # ---- linkage ----
    leg, tip = P.leg11(); cyl, rod = P.gas_spring(); cylE, _ = P.actuator()
    for nm, sh_, mat, kw in [('bar6', P.bar6(), 'frame', {}), ('bar7', P.bar7(), 'frame', {}), ('link8', P.link8(), 'frame', {}),
                             ('lever9', P.lever9(), 'frame', {}), ('link10', P.link10(), 'frame', {}), ('leg11', leg, 'frame', {}),
                             ('leg_tip', tip, 'rubber', {}), ('rod', rod, 'chrome', {}),
                             ('cyl', cyl, 'spring', dict(tier=['manual'])), ('cylE', cylE, 'actuator', dict(tier=['power', 'drive']))]:
        items.append(item(nm, sh_, mat, attach='link', side='both', link=nm.replace('cylE', 'cyl').replace('leg_tip', 'leg11'), **kw))
    # ---- tiers ----
    pod, btn, joy = P.control_pod()
    pe, pb, pp = P.paddle()
    items.append(item('release_perch', pe, 'dark', attach='hand', tier=['manual'])); items.append(item('release_lever', pb, 'accent', attach='hand', tier=['manual'])); items.append(item('release_pin', pp, 'chrome', attach='hand', tier=['manual']))
    items.append(item('pod', pod, 'dark', attach='hand', tier=['power', 'drive'])); items.append(item('pod_buttons', btn, 'light', attach='hand', tier=['power', 'drive']))
    items.append(item('joystick', joy, 'dark', attach='hand', tier=['drive']))
    items.append(item('battery', P.battery(), 'dark', tier=['power', 'drive']))
    items.append(item('battery_tray', Pos(120, 251, 0) * soften(Box(190, 8, 2 * (fz - ft / 2) - 1), 2), 'frame', tier=['power', 'drive']))
    items.append(item('battery2', P.battery(357, 58), 'dark', tier=['drive']))
    items.append(item('hub_motor', P.hub_motor(wb), 'dark', attach='wheel', side='both', tier=['drive']))
    # ---- add-ons ----
    b, bk = P.belt(); items.append(item('belt', b, 'webbing', attach='lift', addon='belt')); items.append(item('buckle', bk, 'chrome', attach='lift', addon='belt'))
    bt = P.back_top(d['back']); hs, hpad = P.headrest(bt, -0.0778 * (bt - 530)); items.append(item('headrest', hs, 'frame', attach='lift', addon='head')); items.append(item('headrest_pad', hpad, 'soft', attach='lift', addon='head'))
    cx = d['calf_x']
    items.append(item('calf_strap', P.strap([(cx, 300, fz - ft / 2 - 2), (cx - 45, 300, 130), (cx - 45, 300, -130), (cx, 300, -(fz - ft / 2 - 2))], 80, 60), 'webbing', addon='calf'))
    ta, tw = P.anti_tip(); items.append(item('antitip', ta, 'frame', side='both', addon='tip')); items.append(item('antitip_wheel', tw, 'rubber', side='both', addon='tip'))
    cr, cup = P.cup_holder(); items.append(item('cup_ring', cr, 'frame', attach='arm', side='L', addon='cup')); items.append(item('cup', cup, 'dark', attach='arm', side='L', addon='cup'))
    pa, ph = P.phone_mount(); items.append(item('phone_arm', pa, 'frame', attach='arm', addon='phone')); items.append(item('phone', ph, 'dark', attach='arm', addon='phone'))
    items.append(item('bag', P.bag(), 'soft', addon='bag', tier=['manual']))
    return items


# ---------------- clash check ----------------
FOLD = 88.0             # footrest flipped up, degrees


def placed(it, s, off, fold=0.0):
    """The part where it actually is for linkage state s (lift offset off). Linkage parts are built in their own frame.
    fold: footrest angle in degrees (0 down)."""
    sh = it['shape']; at = it['attach']
    if at == 'foot':
        hy, hz = it['pivot']; return Pos(0, hy, hz) * (Rot(fold, 0, 0) * (Pos(0, -hy, -hz) * sh))
    if it['side'] == 'L': sh = mirror_z(sh)           # fitted on the rider's left only
    if at in ('lift', 'hand'): return Pos(off[0], off[1], 0) * sh
    if at == 'seat': return Pos(P6[0], P6[1], 0) * (Rot(0, 0, -math.degrees(s['theta'])) * (Pos(-P6[0], -P6[1], 0) * sh))   # tilts with the upper lift bar
    if at == 'wheel': return Pos(0, 300, Z_WHEEL) * sh
    if at == 'link':
        k = it['link']; deg = math.degrees
        if k == 'bar6': o, ang = P6, deg(math.atan2(s['B6'][1] - P6[1], s['B6'][0] - P6[0]))
        elif k == 'bar7': o, ang = P7, deg(math.atan2(s['B7'][1] - P7[1], s['B7'][0] - P7[0]))
        elif k == 'link8': o, ang = s['E'], deg(math.atan2(s['G'][1] - s['E'][1], s['G'][0] - s['E'][0]))
        elif k == 'lever9': o, ang = Q, deg(s['psi'])
        elif k == 'link10': o, ang = F, deg(math.atan2(s['M'][1] - F[1], s['M'][0] - F[0]))
        elif k == 'leg11': o, ang = s['T'], deg(s['leg'])
        elif k == 'cyl': o, ang = A, deg(math.atan2(s['Sp'][1] - A[1], s['Sp'][0] - A[0]))
        else: o, ang = s['Sp'], deg(math.atan2(A[1] - s['Sp'][1], A[0] - s['Sp'][0]))        # rod
        return Pos(o[0], o[1], 0) * (Rot(0, 0, ang) * sh)
    return sh


def moves(it):
    return it['attach'] in ('lift', 'hand', 'link', 'seat', 'foot')


def clash_check(items, log, tiers=('manual', 'power', 'drive')):
    """Exact overlapping volume between every pair of separate parts. Returns a list of (mm3, text)."""
    found = {}; t0 = time.time(); npairs = 0
    def active(it, tier, addons):
        if it['tier'] and tier not in it['tier']: return False
        if it['addon'] and it['addon'] not in addons: return False
        return True
    passes = [('manual', ()), ('power', ()), ('drive', ('tip',)), ('manual', ('belt', 'head', 'calf', 'tip', 'cup', 'phone', 'bag'))]
    seen = set()
    for tier, addons in passes:
        if tier not in tiers: continue
        act = [it for it in items if active(it, tier, addons)]
        for u in (0.0, 0.5, 1.0, 'fold'):             # the footrests only fold while seated
            uu = 0.0 if u == 'fold' else u; fold = FOLD if u == 'fold' else 0.0
            s = solve(uu * TH); off = (s['B7'][0] - B7_0[0], s['B7'][1] - B7_0[1])
            pl = [(it, placed(it, s, off, fold)) for it in act]; bb = [p.bounding_box() for _, p in pl]
            for i in range(len(pl)):
                for j in range(i + 1, len(pl)):
                    a, b = pl[i][0], pl[j][0]
                    static = not moves(a) and not moves(b)
                    same_body = moves(a) and moves(b) and ((a['attach'] in ('lift', 'hand') and b['attach'] in ('lift', 'hand')) or (a['attach'] == 'seat' and b['attach'] == 'seat'))
                    key = (a['name'], b['name'], 0 if (static or same_body) else u)
                    if key in seen: continue
                    seen.add(key)
                    A_, B_ = bb[i], bb[j]
                    if A_.max.X < B_.min.X or B_.max.X < A_.min.X or A_.max.Y < B_.min.Y or B_.max.Y < A_.min.Y or A_.max.Z < B_.min.Z or B_.max.Z < A_.min.Z: continue
                    npairs += 1
                    try:
                        inter = pl[i][1] & pl[j][1]; vol = inter.volume if inter else 0.0
                    except Exception as ex:
                        vol = -1.0
                    # The kernel sometimes misreports an overlap against a blended body (a failure, or "the whole part").
                    # Cross-check those against the body's individual pieces, which it handles reliably.
                    try: small = min(pl[i][1].volume, pl[j][1].volume)
                    except Exception: small = 0
                    if (vol < 0 or vol > 0.85 * small) and (a.get('src') or b.get('src')):
                        srcs, other = (a['src'], pl[j][1]) if a.get('src') else (b['src'], pl[i][1])
                        ob = other.bounding_box(); vol = 0.0; inter = None
                        for sp in srcs:
                            sb = sp.bounding_box()
                            if sb.max.X < ob.min.X or ob.max.X < sb.min.X or sb.max.Y < ob.min.Y or ob.max.Y < sb.min.Y or sb.max.Z < ob.min.Z or ob.max.Z < sb.min.Z: continue
                            try:
                                k = sp & other; kv = k.volume if k else 0.0
                                if kv > vol: vol = kv; inter = k
                            except Exception:
                                pass
                    if vol > 2.0 or vol < 0:
                        k2 = (a['name'], b['name'])
                        if k2 not in found or vol > found[k2][0]:
                            c = inter.center() if vol > 0 else None
                            found[k2] = (vol, "%s x %s: %.0f mm3 at %s%s" % (a['name'], b['name'], vol, "footrests folded" if u == 'fold' else "sitting" if u == 0 else "mid-lift" if u == 0.5 else "standing",
                                         (" near (%.0f, %.0f, %.0f)" % (c.X, c.Y, c.Z)) if c else " (check failed)"))
    log.append("clash check: %d close pairs tested exactly in %.0f s, %d clashing" % (npairs, time.time() - t0, len(found)))
    return sorted(found.values(), reverse=True)


def export(d, items, log):
    out = os.path.join(OUT, d['id']); os.makedirs(out, exist_ok=True); man = []
    for it in items:
        fn = it['name'] + '.glb'
        export_gltf(it['shape'], os.path.join(out, fn), binary=True, linear_deflection=0.25, angular_deflection=0.3)
        man.append({k: v for k, v in it.items() if k not in ('shape', 'src')} | dict(file=fn))
    json.dump(dict(id=d['id'], name=d['name'], fz=d['fz'], hx=d['hx'], arm=list(d['arm']), caster=list(d['caster']), items=man),
              open(os.path.join(out, 'manifest.json'), 'w'), indent=1)
    s0 = solve(0.0)
    seated = [placed(it, s0, (0, 0)) for it in items if not it['tier'] or 'manual' in it['tier'] if not it['addon']]
    export_step(Compound(children=seated), os.path.join(OUT, 'MobiChair-%s-%s.step' % (d['id'].upper(), d['name'])))
    log.append("exported %d parts and a STEP file" % len(man))


if __name__ == '__main__':
    which = [a for a in sys.argv[1:] if a in D.ALL] or list(D.ALL)
    do_check = '--nocheck' not in sys.argv; report = {}
    for k in which:
        t0 = time.time(); log = []
        d = D.ALL[k](); items = assemble(d, log)
        clashes = clash_check(items, log) if do_check else []
        export(d, items, log)
        report[k] = dict(log=log, clashes=[c[1] for c in clashes], seconds=round(time.time() - t0))
        print("==== %s %s  (%d s)" % (k, d['name'], time.time() - t0))
        for l in log: print("  ", l)
        for c in clashes[:40]: print("   CLASH", c[1])
    os.makedirs(OUT, exist_ok=True)
    old = {}
    rp = os.path.join(OUT, 'report.json')
    if os.path.exists(rp):
        try: old = json.load(open(rp))
        except Exception: old = {}
    old.update(report); json.dump(old, open(rp, 'w'), indent=1)
