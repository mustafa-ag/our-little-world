# Street furniture for Our Little World: two lamp posts (heritage + modern), 3 LODs each. Height matches the old 3.87 m lamp.
import sys, os, math, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitlib import *
OUT = sys.argv[sys.argv.index('--') + 1]
IRON = ('#1b211f', .5, .65, 0., 0.); IRON2 = ('#262d2a', .42, .7, 0., 0.); GOLD = ('#b89243', .3, 1., 0., 0.)
GLOW = ('#ffe3b3', .25, 0., 1., 2.); ANTH = ('#34373c', .42, .75, 0., 0.); ANTH2 = ('#4a4e55', .35, .8, 0., 0.); GLOWM = ('#fff2d6', .3, 0., 1., 2.)
Q4 = math.pi / 4

def lamp_old(lod):
    B = Buf()
    if lod == 2:
        B.add(*lathe_y([(.06, 0), (.045, 3.02)], 4), *IRON); B.add(*lathe_y([(.15, 3.04), (.24, 3.45)], 4, a0=Q4, a1=Q4 + math.tau), *GLOW)
        B.add(*lathe_y([(.27, 3.45), (.02, 3.75)], 4, a0=Q4, a1=Q4 + math.tau), *IRON); return B
    s = 10 if lod == 0 else 6
    if lod == 0:
        B.add(*lathe_y([(.20, 0), (.20, .055), (.155, .10), (.155, .36), (.12, .43), (.095, .50)], 8), *IRON)
        B.add(*lathe_y([(.095, .50), (.072, .60), (.064, .88), (.086, .915), (.086, .965), (.060, 1.0), (.046, 2.70), (.066, 2.735), (.066, 2.80), (.040, 2.84), (.036, 3.0)], s), *IRON2)
        B.add(*box(0, 2.60, 0, .52, .028, .028), *IRON); 
        for sx in (-1, 1):
            v, f = lathe_y([(.001, -.03), (.026, -.015), (.026, .015), (.001, .03)], 6); B.add([(sx * .27 + p[1], 2.60 + p[0], p[2]) for p in v], [tuple(reversed(ff)) for ff in f], *IRON)
    else:
        B.add(*lathe_y([(.19, 0), (.15, .10), (.15, .38), (.085, .50)], 6), *IRON)
        B.add(*lathe_y([(.085, .50), (.062, .95), (.046, 2.72), (.066, 2.78), (.038, 2.86), (.036, 3.0)], s), *IRON2)
    # lantern: square tapered glass box, corner bars, roof, finial
    B.add(*lathe_y([(.036, 3.0), (.15, 3.025), (.155, 3.045)], 4, a0=Q4, a1=Q4 + math.tau), *IRON)
    B.add(*lathe_y([(.145, 3.045), (.235, 3.45)], 4, a0=Q4, a1=Q4 + math.tau), *GLOW)
    if lod == 0:
        for k in range(4):
            a = Q4 + k * math.pi / 2; p0 = (.15 * math.sin(a), 3.045, .15 * math.cos(a)); p1 = (.24 * math.sin(a), 3.45, .24 * math.cos(a)); t = .012
            v = []
            for p in (p0, p1):
                for (dx, dz) in ((-t, -t), (t, -t), (t, t), (-t, t)): v.append((p[0] + dx, p[1], p[2] + dz))
            B.add(v, [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], *IRON)
        B.add(*lathe_y([(.25, 3.445), (.275, 3.46), (.27, 3.485), (.075, 3.64), (.045, 3.665)], 4, a0=Q4, a1=Q4 + math.tau), *IRON)
        B.add(*lathe_y([(.045, 3.665), (.03, 3.70), (.05, 3.74), (.03, 3.785), (.012, 3.81), (.001, 3.87)], 6), *GOLD)
    else:
        B.add(*lathe_y([(.27, 3.45), (.07, 3.64), (.03, 3.70), (.001, 3.85)], 4, a0=Q4, a1=Q4 + math.tau), *IRON)
    return B

def lamp_mod(lod):
    B = Buf()
    if lod == 2:
        B.add(*lathe_y([(.065, 0), (.045, 3.27)], 4), *ANTH); B.add(*lathe_y([(.17, 3.29), (.17, 3.52)], 4), *GLOWM); B.add(*lathe_y([(.22, 3.52), (.02, 3.64)], 4), *ANTH); return B
    s = 10 if lod == 0 else 6
    if lod == 0:
        B.add(*lathe_y([(.15, 0), (.15, .03), (.082, .06), (.082, .34), (.064, .40)], s), *ANTH2)
        B.add(*lathe_y([(.064, .40), (.044, 3.18), (.05, 3.2), (.05, 3.24)], s), *ANTH)
        B.add(*lathe_y([(.05, 3.24), (.165, 3.265), (.18, 3.275), (.18, 3.30)], s), *ANTH2)
        B.add(*lathe_y([(.158, 3.30), (.158, 3.52)], s), *GLOWM)
        B.add(*lathe_y([(.20, 3.515), (.215, 3.53), (.215, 3.56), (.19, 3.60), (.04, 3.66), (.001, 3.665)], s), *ANTH)
        for k in range(4):
            a = k * math.pi / 2 + Q4; B.add(*box(.168 * math.sin(a), 3.41, .168 * math.cos(a), .016, .22, .016), *ANTH2)
    else:
        B.add(*lathe_y([(.14, 0), (.08, .06), (.064, .40), (.044, 3.2), (.05, 3.24), (.18, 3.275), (.18, 3.30)], s), *ANTH)
        B.add(*lathe_y([(.158, 3.30), (.158, 3.52)], s), *GLOWM)
        B.add(*lathe_y([(.215, 3.52), (.19, 3.60), (.001, 3.665)], s), *ANTH)
    return B

WOOD = ('#8f5f38', .62, 0., 0., 0.); WOOD2 = ('#7d5230', .66, 0., 0., 0.); STEEL = ('#c3c7cc', .3, 1., 0., 0.); BING = ('#2a3a31', .5, .5, 0., 0.); REFL = ('#e9e4d2', .35, .2, 0., 0.)
def rot_x(v, ang, cy, cz):
    c, s = math.cos(ang), math.sin(ang); return [(p[0], cy + (p[1] - cy) * c - (p[2] - cz) * s, cz + (p[1] - cy) * s + (p[2] - cz) * c) for p in v]
def bench(lod):
    B = Buf()
    if lod == 1:
        B.add(*box(0, .455, 0, 1.8, .035, .42), *WOOD); v, f = box(0, .70, -.275, 1.8, .30, .03); B.add(rot_x(v, -.2, .70, -.275), f, *WOOD2)
        for sx in (-.8, .8): B.add(*box(sx, .33, -.04, .05, .66, .5), *IRON)
        return B
    for i, z in enumerate((-.165, -.055, .055, .165)): B.add(*box(0, .455 - (.012 if i == 3 else 0), z, 1.8, .03, .088), *(WOOD if i % 2 else WOOD2))
    for i, (y, z) in enumerate(((.60, -.252), (.705, -.273), (.81, -.294))):
        v, f = box(0, y, z, 1.8, .088, .028); B.add(rot_x(v, -.2, y, z), f, *(WOOD2 if i % 2 else WOOD))
    for sx in (-.8, 0., .8):
        w = .05 if sx else .04
        B.add(*box(sx, .215, .17, w, .43, .055), *IRON)                                   # front leg
        v, f = box(sx, .44, -.235, w, .92, .055); B.add(rot_x(v, -.2, .44, -.235), f, *IRON)  # rear leg + back post
        B.add(*box(sx, .425, -.02, w, .035, .40), *IRON)                                   # seat rail
        if sx:
            B.add(*box(sx, .665, -.04, w + .012, .032, .46), *IRON2)                       # armrest
            B.add(*box(sx, .55, .185, w, .23, .035), *IRON)
            v, f = lathe_y([(.001, -.03), (.03, -.03), (.03, .03), (.001, .03)], 8); B.add([(sx + p[1], .665 + p[2], .205 + p[0]) for p in v], f, *IRON2)
    return B
def bin_(lod):
    B = Buf(); s = 12 if lod == 0 else 6
    B.add(*lathe_y([(.205, 0), (.235, .025), (.25, .74), (.268, .765), (.268, .83)], s), *BING)
    B.add(*lathe_y([(.268, .83), (.21, .895), (.12, .915)], s), *ANTH)
    B.add(*lathe_y([(.12, .915), (.11, .86), (.001, .86)], s), '#050505', .9)
    if lod == 0:
        for y in (.20, .60): B.add(*lathe_y([(.252, y - .012), (.258, y), (.252, y + .012)], s), *STEEL)
    return B
def bollard(lod, mat):
    B = Buf(); s = 10 if lod == 0 else 5
    if lod == 0:
        B.add(*lathe_y([(.105, 0), (.105, .05), (.078, .09), (.072, .56)], s), *mat); B.add(*lathe_y([(.074, .56), (.074, .63)], s), *REFL)
        B.add(*lathe_y([(.072, .63), (.07, .73), (.088, .755), (.088, .80), (.06, .86), (.02, .895), (.001, .90)], s), *mat)
    else: B.add(*lathe_y([(.1, 0), (.072, .1), (.07, .75), (.088, .8), (.001, .9)], s), *mat)
    return B

def build_all(objs, mats):
    for name, fn in (('bench', bench), ('bin', bin_), ('bollard_steel', lambda l: bollard(l, STEEL)), ('bollard_iron', lambda l: bollard(l, IRON))):
        for lod in range(2):
            b = fn(lod); objs.append(buf_object('%s_%d' % (name, lod), b, sharp=38., mat=mats[1])); print(name, lod, b.tris())
    for name, fn in (('lamp_old', lamp_old), ('lamp_mod', lamp_mod)):
        for lod in range(3):
            b = fn(lod); objs.append(buf_object('%s_%d' % (name, lod), b, sharp=38., mat=mats[1])); print(name, lod, b.tris())
if __name__ == '__main__':
    try:
        reset(); mats = [material('KitPaint'), material('KitDetail')]; objs = []
        build_all(objs, mats); export_glb(os.path.join(OUT, 'kit_props.glb'), objs); print('EXPORTED', len(objs))
    except Exception: traceback.print_exc(); sys.exit(1)
