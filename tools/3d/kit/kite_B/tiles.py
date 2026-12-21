# Kite B, part 0: own tiles, painted with numpy (seamless): sand 4 m, deck planks 2 m, thatch 2 m, tower strips day + night. Run: bl.sh - tiles.py
import numpy as np, math, os
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/'); OUT = KIT + 'kite_B/tex/'
g = {'OUTDIR': OUT, 'ONLY': ['__none__']}; exec(open(KIT + 'style_B_tex.py').read(), g); pnoise, smooth, R = g['pnoise'], g['smooth'], g['R']
z = lambda n: (n - .5) / .1
y_, x_ = np.mgrid[0:R, 0:R]; U = (x_ + .5) / R; W = 1 - (y_ + .5) / R
A = lambda *c: np.array(c)
def lerp(a, b, t): return a + (b - a) * np.clip(t, 0, 1)[..., None]

def sand():
    """Pale warm beach sand: soft wind ripples that fork and fade, lit crest and cool hollow, grains, tiny shell bits."""
    w = .020 * z(pnoise(11, 1, 5)) + .006 * z(pnoise(12, 5, 14)); ph = (W + w) * 11 * 2 * math.pi + .9 * np.sin(U * 2 * math.pi * 2 + 3 * w * 20)
    r = np.sin(ph); r2 = np.sin(ph + .9 + .4 * r); k = np.clip(.55 + .40 * z(pnoise(13, 1, 4)), .05, 1)
    t = .56 + .15 * r2 * k + .045 * z(pnoise(14, 90, 380)) + .06 * z(pnoise(15, 5, 26)) + .05 * z(pnoise(16, 1, 4))
    c = lerp(A(.56, .435, .30), A(.90, .775, .575), t); c = c * (1 + .06 * np.clip(-r, 0, 1) * k)[..., None] ** -1
    c = np.where((z(pnoise(17, 100, 220)) > 3.0)[..., None], c * .74, c); c = np.where((z(pnoise(18, 60, 150)) > 3.35)[..., None], A(.95, .88, .80), c)
    return np.clip(c, 0, 1)

def deck():
    """Weathered boards running along v, 10 across 2 m: per-board tone, long grain, worn light edges, dark gaps, two nails at each joist."""
    n = 10; b = U * n; i = np.floor(b).astype(int) % n; f = b % 1; rg = np.random.default_rng(5); tone = rg.random(n)[i]; hue = rg.random(n)[i]; off = rg.random(n)[i]
    F = np.fft.fft2(np.random.default_rng(6).standard_normal((R, R))); fy = np.abs(np.fft.fftfreq(R) * R)[:, None]; fx = np.abs(np.fft.fftfreq(R) * R)[None]
    gr = np.real(np.fft.ifft2(F * ((fx > 30) & (fx < 260) & (fy < 5)))); gr = gr / gr.std()
    c = lerp(A(.36, .20, .105), A(.62, .41, .24), .18 + .62 * tone + .11 * gr); c = c * (1 + (hue - .5) * .14)[..., None] ** A(1, 0, -1)
    c = lerp(c, A(.66, .56, .44), .16 + .10 * z(pnoise(21, 2, 9)))
    e = np.minimum(f, 1 - f) * .2; c = c * (.30 + .70 * smooth(.003, .010, e))[..., None]; c = lerp(c, np.minimum(c * 1.25, 1), .7 * smooth(.010, .014, e) * (1 - smooth(.014, .030, e)))
    v = (W * 1 + off) % 1; j = np.minimum(v, 1 - v) * 2; c = c * (.35 + .65 * smooth(.002, .008, j))[..., None]
    for q in (.27, .73): c = np.where((np.hypot((f - q) * .2, j - .06) < .009)[..., None], A(.14, .10, .08), c)
    return np.clip(c, 0, 1)

def thatch():
    """Palm thatch: 4 overlapping layers, loose straws, dark under each layer."""
    n = 4; v = W * n; l = np.floor(v).astype(int) % n; F = np.fft.fft2(np.random.default_rng(31).standard_normal((R, R))); fy = np.abs(np.fft.fftfreq(R) * R)[:, None]; fx = np.abs(np.fft.fftfreq(R) * R)[None]
    st = np.real(np.fft.ifft2(F * ((fx > 24) & (fx < 200) & (fy < 9)))); st = st / st.std(); col = np.real(np.fft.ifft2(F * ((fx > 5) & (fx < 30) & (fy < 2)))); col = col / col.std()
    f = (v + .055 * col + .02 * st) % 1; c = lerp(A(.34, .20, .075), A(.78, .56, .27), .46 + .20 * st + .10 * col + .15 * f)
    c = c * (.36 + .64 * smooth(0, .16, 1 - f) )[..., None] if False else c * (.40 + .60 * smooth(-.02, .22, f))[..., None]; return np.clip(c * (1 + .05 * z(pnoise(33, 2, 9)))[..., None], 0, 1)

def tower():
    """8 facade strips side by side, 16 floors high (repeats upwards). Day and night (lit rooms)."""
    s = np.floor(U * 8).astype(int); a = (U * 8) % 1; fl = np.floor(W * 16).astype(int); b = (W * 16) % 1; rg = np.random.default_rng(77)
    day = np.zeros((R, R, 3)); nig = np.zeros((R, R, 3)); sky = lerp(A(.07, .22, .36), A(.36, .62, .80), .25 + .5 * W % 1 + .16 * z(pnoise(41, 1, 6)))
    #        bays wall colour            glass a0,a1  b0,b1   style
    S = [(5, (.88, .82, .72), .16, .84, .22, .86, 'bal'), (6, (.30, .55, .68), .05, .95, .10, .92, 'glass'), (4, (.80, .64, .46), .14, .86, .24, .84, 'bal'), (8, (.84, .84, .82), .20, .80, .0, 1.0, 'fin'),
         (5, (.56, .74, .78), .06, .94, .18, .90, 'glass'), (4, (.90, .88, .84), .10, .90, .30, .90, 'band'), (6, (.70, .50, .38), .22, .78, .20, .82, 'win'), (5, (.92, .86, .78), .18, .82, .16, .84, 'win')]
    for k, (n, wall, a0, a1, b0, b1, st) in enumerate(S):
        m = s == k; q = a * n; i = np.floor(q).astype(int); f = q % 1; wa = A(*wall)
        gl = smooth(a0 - .03, a0 + .03, f) * (1 - smooth(a1 - .03, a1 + .03, f)) * smooth(b0 - .04, b0 + .04, b) * (1 - smooth(b1 - .04, b1 + .04, b))
        if st == 'band': gl = smooth(b0 - .04, b0 + .04, b) * (1 - smooth(b1 - .04, b1 + .04, b)) * (.35 + .65 * (np.abs(f - .5) < .46))
        r = rg.random((16, n)); room = r[fl % 16, np.minimum(i, n - 1)]
        c = np.ones((R, R, 3)) * wa * (1 + .03 * z(pnoise(50 + k, 2, 30)))[..., None]; gc = sky * (.72 + .5 * room)[..., None]
        if st in ('glass', 'fin'): gc = lerp(gc, wa, .35)
        c = lerp(c, gc, gl)
        c = c * (1 - .42 * (smooth(b1 - .16, b1, b) * (1 - smooth(b1, b1 + .02, b)) * gl))[..., None]                 # shade under the slab
        if st == 'bal':                                                                                       # balcony: pale rail, slab line
            rail = (b > .20) & (b < .40) & (f > .06) & (f < .94); c = np.where(rail[..., None], lerp(wa * 1.05, A(.55, .72, .80), .45 * np.ones_like(b)), c); c = np.where(((b < .10))[..., None], np.minimum(wa * 1.12, 1), c); c = np.where(((b >= .10) & (b < .20) & (f > .06) & (f < .94))[..., None], wa * .55, c)
        if st == 'win': c = np.where(((b > b0 - .08) & (b < b0) & (f > a0 - .06) & (f < a1 + .06))[..., None], np.minimum(wa * 1.15, 1), c)
        if st == 'glass': c = np.where((b < .08)[..., None], wa * .8, c)
        day = np.where(m[..., None], c, day)
        on = (rg.random((16, n)) < {'glass': .42, 'fin': .35}.get(st, .5))[fl % 16, np.minimum(i, n - 1)]; warm = lerp(A(1, .56, .20), A(1, .80, .50), room)
        nn = warm * (gl * on * (.45 + .6 * room))[..., None] + A(.05, .09, .15) * (gl * (1 - on))[..., None] * .6; nig = np.where(m[..., None], nn, nig)
    return np.clip(day, 0, 1), np.clip(nig, 0, 1)
for n, f in (('sand', sand), ('deck', deck), ('thatch', thatch)): g['save']('kb_' + n, f()[...])
d, n = tower(); g['save']('kb_tower', d); g['save']('kb_tower_night', n); print(os.listdir(OUT))
