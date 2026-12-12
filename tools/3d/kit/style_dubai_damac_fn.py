# Damac Lagoons (dubai_damac), style B ("Cartoon"): Mediterranean townhouses round a glossy lagoon, and Mama's house.
# Builds scene "style_dubai_damac". Unlike Silicon Oasis this GLB holds SHAPES, not the laid-out place: the game already
# places ~440 townhouses, umbrellas, bougainvillea bushes, palms and lamps as instanced meshes; the Cartoon hook
# (tools/3d/v20/neighbourhoods_v20.js) reads those instance matrices and draws these shapes there instead (a detailed
# version near Juju, a light one further away). Mama's house goes at DMC.mama.
# Nodes (each an Empty with one mesh per material), all in the old set's local frame (front = +z, origin at the centre):
#   nbth_a, nbth_b, nbth_c (+ _far versions), nbmama, nbbush, nbumb, nbpalm, nblamp
# Run as is -> preview render of the kit and of a little street (kit/preview/damac_fn_*.png), EXPORT=<path> -> GLB.
import os, json, math, random
from math import sin, cos, pi, atan2, hypot
KITD = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit')
exec(compile(open(os.path.join(KITD, 'style_nb_lib.py')).read(), 'style_nb_lib.py', 'exec'), globals())
sc = nb_scene('style_dubai_damac')
exec(compile(open(os.path.join(KITD, 'style_nb_build.py')).read(), 'style_nb_build.py', 'exec'), globals())
random.seed(3)
THW = mat('thwall', (255, 255, 255), .82, coat=.05)  # tinted per house in the game (instance colour)
THT = mat('thtrim', (255, 250, 240), .5, coat=.25)
TERRA = mat('terra', (226, 104, 64), .5, coat=.3)
TERRAD = mat('terraD', (190, 80, 52), .5, coat=.3)
IRON = mat('iron', (46, 50, 58), .4, coat=.3, metal=.3)
BLUE = mat('mamaBlue', (40, 110, 200), .4, coat=.4)
BOUG = mat('boug', (240, 60, 150), .55, sheen=.3)
LEMON = mat('lemon', (255, 220, 50), .4, coat=.3)
LAWN = mat('lawn', (110, 200, 80), .85)
SAND = mat('sandLight', (250, 236, 206), .9)
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
W, D = 8.0, 11.0
NODES = {}


def node(name, prefix):
    """everything added since the last node() call becomes one node"""
    objs = finish(sc.collection, prefix)
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    for o in objs:
        o.parent = e
    NODES[name] = (e, objs)
    return e


def arch_pts(s, y0, w, h, n=8):
    """outline of an arched opening: up the left side, over the semicircle, down the right (wall coords s, y)"""
    r = w / 2
    yc = y0 + h - r
    P = [(s - r, y0)]
    for k in range(n + 1):
        a = pi - pi * k / n
        P.append((s + cos(a) * r, yc + sin(a) * r))
    P.append((s + r, y0))
    return P


def arch_door(Wl, s, w=1.3, h=2.5, y0=.45, col=WOODD, sur=THT, far=False):
    n3 = (Wl.n[0], 0, Wl.n[1])
    P = arch_pts(s, y0, w, h, 6 if far else 10)
    face(col, [Wl.p(a, b, .04) for a, b in P], n3)
    if far:
        return
    # planks and studs
    for k in (-1, 0, 1):
        Wl.box(col, s + k * w * .3, y0 + (h - w / 2) / 2, .07, .04, h - w / 2 - .1, .04, 0, 0)
    x, y, z = Wl.p(s + w * .3, y0 + h * .45, .12)
    box(IRON, x, y, z, .07, .2, .07)
    # stone surround: a band following the arch, sticking out
    Po = arch_pts(s, y0, w + .5, h + .25, 10)
    Pi = P
    for k in range(len(Pi) - 1):
        face(sur, [Wl.p(*Po[k], .12), Wl.p(*Po[k + 1], .12), Wl.p(*Pi[k + 1], .12), Wl.p(*Pi[k], .12)], n3)
        face(sur, [Wl.p(*Po[k], 0), Wl.p(*Po[k + 1], 0), Wl.p(*Po[k + 1], .12), Wl.p(*Po[k], .12)],
             (Wl.u[0] * (Po[k][0] - s), Po[k][1] - (y0 + h - w / 2), Wl.u[1] * (Po[k][0] - s)))
    Wl.box(STONE, s, .2, .45, w + 1.1, .4, .7, 0, 0)  # doorstep
    # lantern
    x, y, z = Wl.p(s - w / 2 - .55, y0 + 2.0, .2)
    box(IRON, x, y + .2, z, .06, .08, .2)
    lathe(IRON, [(0, .22), (.14, .18), (.1, .14), (0, .16)], (x, y, z + 0), 6)
    lathe(LAMP, [(0, -.18), (.1, -.18), (.12, 0), (.1, .14), (0, .14)], (x, y, z), 6)


def iron_balcony(Wl, s, y, w=2.4, dep=.9, far=False):
    Wl.box(THT, s, y, dep / 2, w, .18, dep, .04 if not far else 0, 1 if not far else 0)
    if far:
        Wl.box(IRON, s, y + .55, dep - .05, w - .1, .9, .04, 0, 0)
        return
    Wl.box(IRON, s, y + 1.0, dep - .05, w, .06, .06, 0, 0)
    Wl.box(IRON, s, y + .2, dep - .05, w, .05, .05, 0, 0)
    n = int(w / .2)
    for k in range(n + 1):
        Wl.box(IRON, s - w / 2 + w * k / n, y + .6, dep - .05, .035, .8, .035, 0, 0)
    for side in (-1, 1):
        Wl.box(IRON, s + side * w / 2, y + .6, dep / 2, .04, .8, .04, 0, 0)
        Wl.box(IRON, s + side * w / 2, y + 1.0, dep / 2, .05, .05, dep, 0, 0)
    # flowers spilling over
    rr = random.Random(int(s * 10 + y))
    for k in range(5):
        x, yy, z = Wl.p(s - w / 2 + .3 + k * (w - .6) / 4, y + .25, dep - .25)
        blob(LEAF, x, yy, z, .22, (1, .8, 1), 1, k + int(y))
        flower(BOUG if k % 2 else FLOWR, x, yy + .2, z + .0, .1)


def flower_box(Wl, s, y, w=1.3):
    Wl.box(TERRAD, s, y - .2, .2, w + .2, .26, .34, .03, 1)
    for k in range(5):
        x, yy, z = Wl.p(s - w / 2 + .1 + k * w / 4, y, .25)
        blob(LEAF if k % 2 else LEAFD, x, yy - .05, z, .16, (1, .9, 1), 1, k)
        flower([FLOWR, FLOWY, BOUG, FLOWW, FLOWO][k], x, yy + .1, z + .05, .11)


def climber(Wl, s, ytop, seed=0, far=False):
    """bougainvillea climbing the wall up to ytop: a twisting trunk, leafy lumps, pink bracts"""
    rr = random.Random(seed)
    if far:
        for k in range(3):
            x, y, z = Wl.p(s + rr.uniform(-.3, .3), 1.2 + k * (ytop - 1.2) / 2.5, .35)
            blob(LEAF, x, y, z, .7, (1, 1, .55), 0, seed + k, .05)
            ball(BOUG, x, y + .2, z + .35 * Wl.n[1], .3, seg=6)
        return
    path = [Wl.p(s + .2 * sin(k), k * ytop / 5, .15) for k in range(6)]
    tube(WOODD, path, .07, 5)
    for k in range(5):
        x, y, z = Wl.p(s + rr.uniform(-.6, .6), 1.0 + k * (ytop - 1) / 4.5, .45)
        blob(LEAF if k % 2 else LEAFD, x, y, z, .7, (1.25, .95, .6), 1, seed + k)
        for j in range(7):
            a = rr.random() * 6.28
            flower(BOUG, x + cos(a) * .45 * abs(Wl.u[0]) + Wl.n[0] * .35, y + sin(a) * .4, z + cos(a) * .45 * abs(Wl.u[1]) + Wl.n[1] * .5, .3, nrm=(Wl.n[0] + cos(a) * .4, sin(a) * .5, Wl.n[1] + sin(a) * .4))


def gable_roof(m, edge_m, cx, cz, hu, hv, y, rise, thick=.18, along_z=True):
    """gable roof, ridge along local z (front gable faces +z)"""
    if along_z:
        P = lambda a, b, yy: (cx + a, yy, cz + b)
    a, b = hu, hv
    L0, R0, L1, R1 = P(-a, -b, y), P(a, -b, y), P(-a, b, y), P(a, b, y)
    T0, T1 = P(0, -b, y + rise), P(0, b, y + rise)
    face(m, [L0, L1, T1, T0], (-1, 1, 0))
    face(m, [R1, R0, T0, T1], (1, 1, 0))
    for p, q in ((L0, T0), (T0, R0), (L1, T1), (T1, R1)):
        tube(edge_m, [(p[0], p[1] + .02, p[2]), (q[0], q[1] + .02, q[2])], .09, 4, False)
    tube(edge_m, [T0, T1], .1, 5)
    for k in range(1, 4):
        t = k / 4
        for sg in (-1, 1):
            tube(edge_m, [P(sg * a * (1 - t), -b, y + rise * t + .03), P(sg * a * (1 - t), b, y + rise * t + .03)], .045, 3, False)
    # eave edges and soffit
    for p, q, w in ((L0, L1, (-1, 0, 0)), (R1, R0, (1, 0, 0))):
        face(edge_m, [(p[0], p[1] - thick, p[2]), (q[0], q[1] - thick, q[2]), q, p], w)
    face(THT, [(L0[0], y - thick, L0[2]), (R0[0], y - thick, R0[2]), (R1[0], y - thick, R1[2]), (L1[0], y - thick, L1[2])], (0, -1, 0))


def body(r, y1, far=False, wall=THW, plinth=.45):
    rf = fillet(ccw(r), .22, 1 if not far else 0)
    prism(STONE, offset(rf, .05), 0, plinth, top=False)
    walls(wall, rf, plinth, y1)
    return rf


def win(Wl, s, y0, w=1.15, h=1.5, far=False, sh=None, glass=None, box_=False):
    g = glass or (GLASSW if hsh(s, y0) < .4 else GLASS)
    if far:
        Wl.quad(g, s - w / 2, s + w / 2, y0, y0 + h, .04)
        if sh:
            Wl.quad(sh, s - w / 2 - w * .5, s - w / 2 - .05, y0, y0 + h, .05)
            Wl.quad(sh, s + w / 2 + .05, s + w / 2 + w * .5, y0, y0 + h, .05)
        return
    window(Wl, s, y0, w, h, g, fr=THT, sill=STONE, cross=True, shutters=sh, detail=2)
    if box_:
        flower_box(Wl, s, y0 - .05, w)


def th_a(far=False):
    r = rect(-W / 2, -D / 2, W / 2, D / 2)
    rf = body(r, 6.6, far)
    slab(THT, offset(rf, .1), 3.45, 3.62, .04)
    slab(THT, offset(rf, .32), 6.5, 6.78, .06)
    if far:
        cx, cz, ux, uz, hu, hv = obb(ccw(r))
        hip_roof(TERRA, TERRAD, ccw(r), 6.78, .45, .55)
    else:
        hip_roof(TERRA, TERRAD, ccw(r), 6.78, .45, .55)
    E = edges(ccw(r))
    for (a, b, L, u, n) in E:
        Wl = Wall(a, u, n)
        if n[1] > .9:  # front (+z)
            arch_door(Wl, L / 2 - 1.8 if Wl.u[0] > 0 else L / 2 + 1.8, far=far)
            s_win = L / 2 + 1.8 if Wl.u[0] > 0 else L / 2 - 1.8
            win(Wl, s_win, 1.35, far=far, sh=SHUT[0], box_=True)
            sdoor = L / 2 - 1.8 if Wl.u[0] > 0 else L / 2 + 1.8
            win(Wl, sdoor, 4.1, 1.0, 2.0, far=far, glass=GLASSW)
            iron_balcony(Wl, sdoor, 4.0, 2.0, .8, far)
            win(Wl, s_win, 4.3, far=far, sh=SHUT[0])
            if not far:
                climber(Wl, .45, 6.2, 5)
            else:
                climber(Wl, .45, 6.2, 5, True)
        elif n[1] < -.9:  # back
            for s in (L / 2 - 1.8, L / 2 + 1.8):
                win(Wl, s, 1.35, far=far)
                win(Wl, s, 4.3, far=far, sh=SHUT[0])
        else:
            win(Wl, L / 2, 4.3, .9, 1.3, far=far)
            if not far:
                Wl.box(AC, L * .3, 2.2, .28, .9, .6, .4, .04, 1)


def th_b(far=False):
    r = rect(-W / 2, -D / 2, W / 2, D / 2)
    H = 9.8
    rf = body(r, H, far)
    for y in (3.45, 6.6):
        slab(THT, offset(rf, .1), y, y + .17, .04)
    # roof terrace: parapet, railing at the front, pergola, and a little tiled stair house at the back
    po, pi_ = offset(rf, .15), offset(rf, -.22)
    cap(ROOFG, pi_, H + .02, True)
    walls(THW, po, H - .1, H + .55)
    walls(THW, pi_, H, H + .55, outward=False)
    cap(THT, offset(rf, .22), H + .55, True, holes=[pi_[::-1]])
    walls(THT, offset(rf, .22), H + .45, H + .55)
    if not far:
        for x in (-3.3, 3.3):
            for z in (-.5, 3.0):
                lathe(WOOD, [(0, 0), (.1, 0), (.08, 2.4), (0, 2.4)], (x, H, z), 6)
        for k in range(8):
            rbox(WOOD, -3.5 + k * 1.0, H + 2.45, 1.25, .1, .16, 4.4, 0, 0, 0)
        for z in (-.5, 3.0):
            rbox(WOODD, 0, H + 2.3, z, 7.0, .2, .14, 0, 0, 0)
        planter_pot(-2.6, 4.2, 1.0, 3)
        planter_pot(2.6, 4.2, 1.0, 4)
        lathe(THT, [(0, 0), (.3, 0), (.3, .7), (0, .7)], (0, H, 2.0), 10)
    rbox(THW, 1.2, H + 1.3, -2.8, 4.2, 2.6, 3.6, 0, .1, 1)
    gable_roof(TERRA, TERRAD, 1.2, -2.8, 2.4, 2.1, H + 2.6, 1.2)
    E = edges(ccw(r))
    for (a, b, L, u, n) in E:
        Wl = Wall(a, u, n)
        if n[1] > .9:
            sl, sr = (L / 2 - 1.8, L / 2 + 1.8) if Wl.u[0] > 0 else (L / 2 + 1.8, L / 2 - 1.8)
            arch_door(Wl, sr, far=far)
            win(Wl, sl, 1.35, far=far, sh=SHUT[1], box_=True)
            for y in (4.25, 7.4):
                win(Wl, sl, y, far=far, sh=SHUT[1])
                win(Wl, sr, y, 1.0, 2.0 if y < 5 else 1.5, far=far, glass=GLASSW if y < 5 else None, sh=None if y < 5 else SHUT[1])
            iron_balcony(Wl, sr, 4.15, 2.2, .85, far)
            if not far:
                climber(Wl, .45, 8.8, 9)
        elif n[1] < -.9:
            for s in (L / 2 - 1.8, L / 2 + 1.8):
                for y in (1.35, 4.25, 7.4):
                    win(Wl, s, y, far=far)
        else:
            for y in (4.25, 7.4):
                win(Wl, L / 2, y, .9, 1.3, far=far)



def th_c(far=False):
    r = rect(-W / 2, -D / 2, W / 2, D / 2)
    rf = body(r, 6.6, far)
    slab(THT, offset(rf, .28), 6.55, 6.75, .05)
    gable_roof(TERRA, TERRAD, 0, 0, W / 2 + .45, D / 2 + .45, 6.75, 2.8)
    # front gable wall (triangle) over the cornice, with a round window
    face(THW, [(-W / 2, 6.75, D / 2 + .02), (W / 2, 6.75, D / 2 + .02), (0, 6.75 + 2.8 * (W / 2) / (W / 2 + .45), D / 2 + .02)], (0, 0, 1))
    face(THW, [(W / 2, 6.75, -D / 2 - .02), (-W / 2, 6.75, -D / 2 - .02), (0, 6.75 + 2.8 * (W / 2) / (W / 2 + .45), -D / 2 - .02)], (0, 0, -1))
    lathe(THT, [(0, 0), (.55, 0), (.55, .1), (0, .1)], (0, 7.9, D / 2 + .02), 14, pitch=pi / 2)
    lathe(GLASSW, [(0, 0), (.42, 0), (0, .01)], (0, 7.9, D / 2 + .13), 14, pitch=pi / 2)
    E = edges(ccw(r))
    for (a, b, L, u, n) in E:
        Wl = Wall(a, u, n)
        if n[1] > .9:
            # arched loggia: three arches on four columns, a shaded recess behind
            Wl.quad(mat('shade', (120, 96, 80), .9), .7, L - .7, .45, 2.9, .02)
            if not far:
                for k in range(4):
                    s = .55 + k * (L - 1.1) / 3
                    lathe(THT, [(0, 0), (.28, 0), (.28, .15), (.18, .3), (.16, 2.05), (.26, 2.2), (0, 2.2)], Wl.p(s, .45, .3), 10)
                for k in range(3):
                    s0 = .55 + k * (L - 1.1) / 3
                    s1 = .55 + (k + 1) * (L - 1.1) / 3
                    sm, rw = (s0 + s1) / 2, (s1 - s0) / 2
                    # spandrel above each arch: the wall closes in over a semicircle
                    P = [(s0, 2.65), (s0, 3.2), (s1, 3.2), (s1, 2.65)]
                    for q in range(7):
                        a_ = q / 6 * pi
                        P.append((sm + cos(a_) * (rw - .15), 2.65 + sin(a_) * .5))
                    face(THT, [Wl.p(x, y, .35) for x, y in P], (n[0], 0, n[1]))
                Wl.box(THT, L / 2, 3.25, .3, L - .6, .25, .7, .04, 1)
                arch_door(Wl, L / 2, 1.2, 2.3, far=False)
                for s in (L / 2 - 1.8, L / 2 + 1.8):
                    planter_pot(*[Wl.p(s, 0, -.4)[i] for i in (0, 2)], .8, int(s * 3))
            else:
                Wl.box(THT, L / 2, 3.0, .2, L - .6, .4, .4, 0, 0)
            for s in (L / 2 - 1.8, L / 2 + 1.8):
                win(Wl, s, 4.1, far=far, sh=SHUT[2], box_=not far)
        elif n[1] < -.9:
            for s in (L / 2 - 1.8, L / 2 + 1.8):
                win(Wl, s, 1.35, far=far)
                win(Wl, s, 4.1, far=far, sh=SHUT[2])
        else:
            win(Wl, L / 2 + 1.5, 1.4, .9, 1.3, far=far)
            win(Wl, L / 2 - 1.5, 4.1, .9, 1.3, far=far)


def mama():
    """Mama's house: front faces +z. House 11 x 12 (game solid +-5.6 x +-6.1), garden to z = 10.85 with a gate at x +-1.25"""
    MW, MD = 11.0, 12.0
    MWALL = mat('mamaWall', (255, 236, 210), .8, coat=.05)
    r = rect(-MW / 2, -MD / 2, MW / 2, MD / 2)
    rf = body(r, 7.2, False, MWALL)
    slab(THT, offset(rf, .1), 3.75, 3.92, .04)
    slab(THT, offset(rf, .32), 7.1, 7.4, .06)
    hip_roof(TERRA, TERRAD, ccw(r), 7.4, .45, .5)
    # the little tower room at the back right
    tr = fillet(ccw(rect(MW / 2 - 4.2, -MD / 2, MW / 2, -MD / 2 + 4.2)), .2, 1)
    walls(MWALL, tr, 7.3, 10.4)
    slab(THT, offset(tr, .25), 10.3, 10.55, .05)
    hip_roof(TERRA, TERRAD, ccw(rect(MW / 2 - 4.2, -MD / 2, MW / 2, -MD / 2 + 4.2)), 10.55, .4, .6)
    Wt = Wall((MW / 2 - 4.2, -MD / 2 + 4.2), (1, 0), (0, 1))
    win(Wt, 2.1, 8.2, 1.2, 1.4, sh=BLUE)
    E = edges(ccw(r))
    for (a, b, L, u, n) in E:
        Wl = Wall(a, u, n)
        if n[1] > .9:
            # the blue arched door with the "Mama's" tile, lanterns either side, a canopy
            s0 = L / 2
            arch_door(Wl, s0, 1.5, 2.6, col=BLUE)
            Wl.box(BLUE, s0 - 1.55, 1.75, .06, .95, .5, .04, .02, 1)
            text_mesh(SIGN, "Mama's", .2, Wl.p(s0 - 1.55, 1.72, .09), atan2(n[0], n[1]), .02)
            Wl.box(THT, s0, 3.5, .6, 2.6, .16, 1.2, .06, 1)
            for k in (-1, 1):
                Wl.box(IRON, s0 + k * 1.15, 3.15, .45, .05, .7, .05, 0, 0)
            for s in (s0 - 3.2, s0 + 3.2):
                win(Wl, s, 1.4, 1.3, 1.6, sh=BLUE, box_=True)
            for s in (s0 - 3.2, s0, s0 + 3.2):
                win(Wl, s, 4.7, 1.3, 1.6, sh=BLUE)
            iron_balcony(Wl, s0, 4.55, 2.4, .8)
            climber(Wl, .5, 6.8, 21)
            climber(Wl, L - .5, 5.8, 22)
        elif n[1] < -.9:
            for s in (L / 2 - 3, L / 2 + 3):
                win(Wl, s, 1.4, sh=BLUE)
                win(Wl, s, 4.7, sh=BLUE)
        else:
            for s in (L / 2 - 2.5, L / 2 + 2.5):
                win(Wl, s, 4.7, 1.0, 1.4, sh=BLUE)
            win(Wl, L / 2, 1.4, 1.0, 1.4, sh=BLUE)
    # ---- garden ----
    face(LAWN, [(-5.3, .04, 6.2), (5.3, .04, 6.2), (5.3, .04, 10.3), (-5.3, .04, 10.3)], (0, 1, 0))
    for k in range(6):  # stepping-stone path to the gate
        z = 6.6 + k * .66
        lathe(STONE, [(0, 0), (.42, 0), (.45, .03), (.42, .07), (0, .07)], (.05 * sin(k * 2), .02, z), 12, s=(1.1, 1, .8))
    GW = MWALL
    for sx in (-1, 1):
        # front wall pieces either side of the gate (solids z 10.35..10.85, x +-1.25..+-5.7, h 1.4)
        x0, x1 = sx * 1.25, sx * 5.7
        rbox(GW, (x0 + x1) / 2, .6, 10.6, abs(x1 - x0), 1.2, .45, 0, .08, 1)
        rbox(THT, (x0 + x1) / 2, 1.27, 10.6, abs(x1 - x0) + .1, .14, .55, 0, .05, 1)
        # side walls (solids x +-5.5 +-.2, z 6..10.8)
        rbox(GW, sx * 5.5, .6, 8.4, .4, 1.2, 4.8, 0, .08, 1)
        rbox(THT, sx * 5.5, 1.27, 8.4, .5, .14, 4.9, 0, .05, 1)
        # gate pillars with lanterns
        rbox(GW, sx * 1.25, .85, 10.6, .55, 1.7, .55, 0, .06, 1)
        rbox(THT, sx * 1.25, 1.75, 10.6, .66, .12, .66, 0, .04, 1)
        lathe(LAMP, [(0, 0), (.12, 0), (.16, .15), (.12, .3), (0, .32)], (sx * 1.25, 1.8, 10.6), 10)
        lathe(IRON, [(0, .3), (.15, .3), (.05, .42), (0, .42)], (sx * 1.25, 1.8, 10.6), 8)
        # bougainvillea spilling over the front wall
        for k in range(5):
            x = sx * (1.9 + k * .8)
            blob(LEAF if k % 2 else LEAFD, x, 1.45, 10.45, .42, (1.2, .8, 1), 1, 30 + k + sx * 5)
            for j in range(3):
                flower(BOUG, x + (j - 1) * .3, 1.6 + .15 * j, 10.8, .17, nrm=((j - 1) * .4, .5, 1))
    # open gate leaves (iron)
    for sx in (-1, 1):
        for k in range(6):
            x = sx * (1.1 - k * .02)
            box(IRON, sx * 1.1, .7, 10.4 - k * .14, .03, 1.1, .03)
        box(IRON, sx * 1.1, 1.25, 10.05, .04, .05, .8)
        box(IRON, sx * 1.1, .2, 10.05, .04, .05, .8)
    # lemon tree in a big pot, a bench, pots by the door
    lathe(POT, [(0, 0), (.4, 0), (.55, .65), (.6, .7), (0, .68)], (3.6, 0, 8.0), 14)
    tube(TRUNK, [(3.6, .6, 8.0), (3.65, 1.4, 8.0), (3.55, 1.9, 8.05)], [.08, .07, .05], 6)
    for k in range(4):
        a = k * 1.57
        blob(LEAFD if k % 2 else LEAF, 3.6 + cos(a) * .4, 2.2 + (k % 2) * .25, 8.0 + sin(a) * .4, .55, (1, .85, 1), 1, 50 + k)
    for k in range(9):
        a = k * 2.4
        ball(LEMON, 3.6 + cos(a) * .7, 2.0 + .4 * sin(k * 1.7), 8.0 + sin(a) * .7, .09, s=(1, .85, 1), seg=8)
    # bench
    for k in range(3):
        rbox(WOOD, -3.4, .48, 7.2 + k * .17, 1.7, .06, .14, 0, .02, 1)
    for k in range(3):
        rbox(WOOD, -3.4, .65 + k * .15, 6.75, 1.7, .1, .05, 0, .02, 1)
    for sx in (-1, 1):
        tube(IRON, [(-3.4 + sx * .75, 0, 7.5), (-3.4 + sx * .75, .45, 7.45), (-3.4 + sx * .75, .45, 6.85), (-3.4 + sx * .75, .95, 6.75)], .03, 5, False)
    for x in (-1.5, 1.5):
        planter_pot(x, 6.8, 1.0, int(x * 7) + 100, POT)
    for k in range(7):  # flower border along the house
        bush(-5.0 + k * .45 if k < 3 else 2.3 + k * .4, 6.5, .35, 60 + k, flowers=[FLOWR, FLOWY, BOUG, FLOWW][k % 4])


def bush_node():
    for k in range(6):
        a = k * 1.05
        blob(LEAF if k % 2 else LEAFD, .5 * cos(a), .6 + .25 * (k % 3), .5 * sin(a), .5, (1, .9, 1), 1, k)
    rr = random.Random(4)
    for k in range(18):
        a = rr.random() * 6.28
        e = rr.random() * 1.2
        flower(BOUG if k % 3 else FLOWR, .85 * cos(a) * cos(e * .6), .55 + .7 * sin(e * .8), .85 * sin(a) * cos(e * .6), .18, nrm=(cos(a), .4 + e * .5, sin(a)))


def umbrella_node():
    UA = mat('umbTeal', (30, 180, 190), .6, sheen=.3)
    UB = mat('umbWhite', (255, 250, 240), .6, sheen=.3)
    tube(THT, [(0, 0, 0), (0, 2.75, 0)], .045, 6)
    n, R, h = 10, 1.7, 2.45
    for k in range(n):
        a0, a1 = k / n * 2 * pi, (k + 1) / n * 2 * pi
        P = [(0, h + .5, 0)] + [(cos(a0 + (a1 - a0) * q / 3) * R, h, sin(a0 + (a1 - a0) * q / 3) * R) for q in range(4)]
        face(UA if k % 2 else UB, P, (0, 1, 0))
        am = (a0 + a1) / 2
        face(UA if k % 2 else UB, [(cos(a0) * R, h, sin(a0) * R), (cos(am) * R, h - .25, sin(am) * R), (cos(a1) * R, h, sin(a1) * R)], (cos(am), 0, sin(am)))
    ball(UB, 0, h + .52, 0, .07, seg=6)
    for sx in (-1, 1):  # two loungers with cushions
        x = sx * 1.0
        for z in (-.5, 1.1):
            box(THT, x, .16, z, .6, .32, .06)
        rbox(THT, x, .36, .55, .7, .08, 1.5, 0, .03, 1)
        put = UA if sx > 0 else UB
        rbox(put, x, .45, .6, .62, .1, 1.3, 0, .04, 1)
        rbox(put, x, .7, -.35, .62, .1, .7, 0, .04, 1, pitch=-.85)
        box(THT, x, .55, -.45, .6, .06, .5)


# ---------------- build all nodes ----------------
th_a(); node('nbth_a', 'tha')
th_a(True); node('nbth_a_far', 'thaf')
th_b(); node('nbth_b', 'thb')
th_b(True); node('nbth_b_far', 'thbf')
th_c(); node('nbth_c', 'thc')
th_c(True); node('nbth_c_far', 'thcf')
BLOBMIN[0] = 2
mama(); node('nbmama', 'mama')
BLOBMIN[0] = 0
bush_node(); node('nbbush', 'bush')
umbrella_node(); node('nbumb', 'umb')
# palms and street lamps come from the shared cartoon kit (people_v20.js)
TRIS = {k: tris_of(v[1]) for k, v in NODES.items()}

if globals().get('EXPORT'):
    for o in sc.collection.all_objects:
        o.select_set(False)
    for e, objs in NODES.values():
        e.select_set(True)
        for o in objs:
            o.select_set(True)
    import logging
    logging.disable(logging.INFO)
    try:
        bpy.ops.export_scene.gltf(filepath=EXPORT, **EXPORT_KW)
    finally:
        logging.disable(logging.NOTSET)
    result = {'export': EXPORT, 'bytes': os.path.getsize(EXPORT), 'tris': TRIS}
else:
    # preview: a little street of townhouses round Mama's house, sand, lagoon water
    lay = {'nbmama': (0, 0, 0), 'nbth_a': (-14, -1, 0), 'nbth_b': (14, -1, 0), 'nbth_c': (-24, -1, 0), 'nbth_a_far': (24, -1, 0),
           'nbbush': (-8, 13, 0), 'nbumb': (-4, 22, 0),
           'nbth_b_far': (-34, -1, 0), 'nbth_c_far': (34, -1, 0)}
    palm(7, 14, 1.0, seed=7)  # (the game uses the shared cartoon palms; this one is only for the preview)
    for k, (x, z, rot) in lay.items():
        e = NODES[k][0]
        e.location = G(x, 0, z)
    PV = mat('pvsand', (250, 232, 200), .9)
    face(PV, [(-60, 0, -30), (60, 0, -30), (60, 0, 40), (-60, 0, 40)], (0, 1, 0))
    face(WATER, [(-60, .03, 20), (60, .03, 20), (60, .03, 40), (-60, .03, 40)], (0, 1, 0))
    finish(sc.collection, 'pv')
    nb_light(sc, (48, 0, -25), night=bool(globals().get('NIGHT')))
    out = []
    V = {'a': ((10, 9, 36), (0, 4, 0), 30), 'b': ((3, 2.2, 16), (0, 3, 4), 24), 'c': ((-20, 6, 22), (-18, 4, 0), 30)}
    for k in globals().get('SHOTS', 'ab'):
        if k in V:
            loc, tgt, lens = V[k]
            out.append(nb_shot(sc, 'damac_fn_%s%s.png' % (k, '_n' if globals().get('NIGHT') else ''), loc, tgt, lens))
    result = {'tris': TRIS, 'shots': out}
