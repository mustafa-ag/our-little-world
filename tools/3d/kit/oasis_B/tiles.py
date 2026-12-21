# Oasis B, part 0.2: villa facade tiles, 12 x 10.8 m = 4 bays of 3 m x 3 storeys of 3.6 m, in 3 colourways, and one night map.
# Ground storey: a carved wood door with a fanlight in bay 0, tall windows in the others; storey 2: balcony doors with a
# dark rail alternating with shuttered windows; storey 3: arched window pairs. Same helpers as downtown_B/tiles.py.
import os, numpy as np, bpy
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
T = {'KIT': KIT, 'ONLY': ['__none__']}; exec(open(KIT + 'downtown_B/tiles.py').read(), T)
pnoise, uv_m, _cells, _glass, normal_from, R, _g = T['pnoise'], T['uv_m'], T['_cells'], T['_glass'], T['normal_from'], T['R'], T['_g']
_g['OUT'] = KIT + 'oasis_B/tex/'
save = _g['save']
TW, TH = 12.0, 10.8
a, y, cu, cv, rn = _cells(3.0, 3.6, TW, TH, 611); x = np.abs(a - 1.5); n1 = pnoise(612, 4, 60)[..., None]; n2 = pnoise(613, 1, 6)[..., None]
u, v = uv_m(TW, TH)
g_store, m_store = cv == 0, cv == 1
top = cv == 2


def shapes():
    """(glass, frame, extra masks): one boolean set per element."""
    door = g_store & (cu == 0); bal = m_store & (cu % 2 == 1); shut = m_store & (cu % 2 == 0); tall = g_store & (cu > 0)
    hw = np.where(door, .72, np.where(tall, .82, np.where(bal, .95, .62))); y0 = np.where(door, 0, np.where(tall, .75, np.where(bal, .12, 1.0))); y1 = np.where(door, 2.55, np.where(tall, 2.85, np.where(bal, 2.6, 2.6)))
    win = ~top & (x < hw) & (y > y0) & (y < y1); fr = ~top & (x < hw + .13) & (y > y0 - .13) & (y < y1 + .13)
    xs = np.abs(x - .52); q = np.clip((y - 2.1) / .42, 0, 1); hh = .34 * np.sqrt(1 - q ** 2); aw = top & (xs < np.where(y < 2.1, .34, hh)) & (y > 1.0) & (y < 2.52)
    q2 = np.clip((y - 2.1) / .55, 0, 1); hh2 = .47 * np.sqrt(1 - q2 ** 2); af = top & (xs < np.where(y < 2.1, .47, hh2)) & (y > .87) & (y < 2.65)
    return dict(door=door, bal=bal, shut=shut, tall=tall, win=win, fr=fr, aw=aw, af=af, hw=hw, y0=y0, y1=y1, xs=xs)


S = shapes()
def day(wall, trim, wood, shutter):
    wall, trim, wood, shutter = map(np.array, (wall, trim, wood, shutter)); w = wall * (.93 + .09 * n1) * (.93 + .14 * n2)
    w = np.where(((y < .12) & (cv > 0))[..., None], trim * .96, w); w = np.where(((y >= .12) & (y < .20) & (cv > 0))[..., None], w * .74, w)
    base = g_store & (y < .55); jt = base & ((np.mod(u + np.where(y > .275, .375, 0), .75) < .03) | (np.abs(y - .275) < .014)); w = np.where(base[..., None], trim * (.80 + .10 * n1), w); w = np.where(jt[..., None], trim * .55, w)
    col = w; fr = (S['fr'] | S['af']) & ~(S['win'] | S['aw']); col = np.where(fr[..., None], trim * (.96 + .06 * n1), col)
    drop = ((y > S['y0'] - .30) & (y <= S['y0'] - .13) & (x < S['hw'] + .13) & ~top & ~S['door']) | (top & (y > .70) & (y <= .87) & (S['xs'] < .47)); col = np.where(drop[..., None], w * .70, col)
    gl = _glass(a, y, 3.0, .4, 2.9, rn[0][cv, cu], rn[1][cv, cu]); cur = ((x > S['hw'] - .26) & (rn[2][cv, cu] < .65)) & ~top; gl = np.where(cur[..., None], gl * .3 + np.array((.95, .88, .74)) * .65, gl)
    glass = (S['win'] & ~S['door']) | S['aw']; col = np.where(glass[..., None], gl, col)
    mu = glass & np.where(top, S['xs'] < .02, (x < .032) | (np.abs(y - (S['y1'] - .55)) < .028)); col = np.where(mu[..., None], np.array((.30, .22, .15)), col)
    edge = glass & ((y > np.where(top, 2.35, S['y1'] - .10))); col = np.where(edge[..., None], col * .6, col)
    d = S['win'] & S['door']; pan = (np.abs(np.mod(x, .36) - .18) < .11) & ((np.abs(y - .65) < .40) | (np.abs(y - 1.60) < .40)); dc = np.where(pan[..., None], wood * 1.25, wood * .8); fan = y > 2.1; dc = np.where(fan[..., None], np.where((np.abs(np.mod(np.arctan2(y - 2.1, a - 1.5), .52) - .26) < .05)[..., None], wood, np.array((.98, .78, .42))), dc); dc = np.where((x < .02)[..., None], wood * .4, dc); col = np.where(d[..., None], dc, col)
    kn = d & (np.hypot(x - .09, y - 1.05) < .05); col = np.where(kn[..., None], np.array((.95, .70, .22)), col)
    sh = S['shut'] & (x > .78) & (x < 1.22) & (y > .98) & (y < 2.62); sl = np.mod(y, .13) < .045; col = np.where(sh[..., None], np.where((sl | (x < .82) | (x > 1.18))[..., None], shutter * .72, shutter), col)
    rail = S['bal'] & (x < 1.18) & (y > .12) & (y < 1.12) & ((np.mod(a, .17) < .05) | (y > 1.04) | (y < .2)); col = np.where(rail[..., None], np.array((.05, .10, .13)), col)
    h = np.where(S['win'] | S['aw'], 0, np.where(fr, .07, .04))
    return np.clip(col, 0, 1), h


done = {}
for i, c in enumerate((((.86, .56, .27), (.93, .85, .68), (.34, .15, .05), (.04, .34, .37)), ((.90, .74, .50), (.95, .89, .76), (.20, .10, .05), (.52, .20, .09)), ((.80, .37, .21), (.94, .84, .68), (.28, .12, .05), (.05, .22, .27)))):
    col, h = day(*c); done[i] = save('sB_villa%d' % i, col); save('sB_villa%d_n' % i, normal_from(h, (TW, TH), 1.0), srgb=False)
WARM, SOFT = np.array((1.0, .66, .32)), np.array((1.0, .80, .52)); lit = rn[4][cv, cu] < .6; c = np.where((rn[5][cv, cu] < .6)[..., None], WARM, SOFT) * (.6 + .4 * rn[3][cv, cu])[..., None]
m = ((S['win'] & ~S['door']) | S['aw']) & lit & (x > .032); rail = S['bal'] & (y < 1.12) & (np.mod(a, .17) < .05); fan = S['win'] & S['door'] & (y > 2.1)
save('sB_villa_night', np.where((m & ~rail)[..., None], c, np.where(fan[..., None], WARM, 0)))
print('RESULT', done)
