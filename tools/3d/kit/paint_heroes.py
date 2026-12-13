# Hand-painted atlases for the "pro" heroes, painted procedurally from maps baked in Blender (style_*pro.py PHASE 'b'):
# colour from the sources, object-space position + normal, AO, part id (all in the atlas UV layout).
# Runs outside Blender (numpy, scipy, OpenCV, Pillow):  python3 paint_heroes.py <dir with *_*.npy> mm|jj
import sys, os, math, numpy as np, cv2
import scipy.ndimage as nd
from PIL import Image

def load(d, pre):
    M = {}
    for k in ('col', 'pos', 'nrm', 'ao', 'part', 'aux'):
        f = os.path.join(d, pre + '_' + k + '.npy')
        if os.path.exists(f): M[k] = np.load(f).astype(np.float32)[::-1].copy()
    M['valid'] = M['part'][..., 1] > .5
    M['pid'] = np.where(M['valid'], (M['part'][..., 0] * 16).astype(int), -1)
    c = M['col'][..., :3]; M['srgb'] = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055).clip(0, 1)
    return M

def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lum(c): return c[..., 0] * .3 + c[..., 1] * .59 + c[..., 2] * .11
def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim >= 2 and t.shape[-1] != 3: t = t[..., None]
    return a + (b - a) * t
def blur_masked(img, mask, s):
    """gaussian blur that only averages texels inside mask (no bleeding from the black background)"""
    m = mask.astype(np.float32); w = cv2.GaussianBlur(m, (0, 0), s) + 1e-6
    if img.ndim == 3: return np.stack([cv2.GaussianBlur(img[..., k] * m, (0, 0), s) / w for k in range(img.shape[2])], -1)
    return cv2.GaussianBlur(img * m, (0, 0), s) / w
def bilateral(img, d=9, sc=.08, ss=4, it=2):
    x = img.astype(np.float32)
    for _ in range(it): x = cv2.bilateralFilter(x, d, sc, ss)
    return x
def noise(shape, s, seed=0):
    r = np.random.default_rng(seed).random(shape).astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), s); r -= r.mean(); return r / (r.std() + 1e-6)
def fbm3(P, f, seed=0):
    """cheap 3D value noise sampled at texel positions (P in metres): sum of sines, smooth and seamless across UV islands"""
    rng = np.random.default_rng(seed); out = np.zeros(P.shape[:-1], np.float32); amp = 1.
    for o in range(4):
        for _ in range(3):
            d = rng.normal(size=3); d /= np.linalg.norm(d); ph = rng.random() * 6.283
            out += amp * np.sin((P @ d) * f * (2 ** o) + ph)
        amp *= .5
    return out / 3.
def dilate(img, valid, n=12):
    """pad islands outwards so mip-maps and bilinear lookups never see the background"""
    x = img.copy(); m = valid.copy()
    for _ in range(n):
        if m.all(): break
        w = cv2.blur(m.astype(np.float32), (3, 3)); s = np.stack([cv2.blur(x[..., k] * m, (3, 3)) for k in range(3)], -1)
        new = (~m) & (w > 0); x[new] = s[new] / w[new][:, None]; m = m | new
    x[~m] = x[m].mean(0)
    return x
def curvature(N, valid):
    """convexity from the normal map: + on ridges/edges, - in creases (UV space, within islands)"""
    gx = np.zeros(N.shape[:2], np.float32); 
    for ax in (0, 1):
        a = np.roll(N, 1, ax); b = np.roll(N, -1, ax); va = np.roll(valid, 1, ax) & np.roll(valid, -1, ax)
        d = 1 - (a * b).sum(-1); gx += np.where(va & valid, d, 0)
    return gx
def shade_paint(base, M, sel, ao_tint, top=.08, ao_k=.75, edge=.0, rim_cool=0.):
    """the painted light: AO in the creases (tinted), a soft top-light gradient, brighter worn edges"""
    ao = np.clip(M['ao'][..., 0], 0, 1); ao = blur_masked(ao, M['valid'], 1.2)
    n = M['nrm'][..., :3]
    a = ao ** 1.3
    sh = mix(np.ones(3, np.float32) * 1., ao_tint, (1 - a) * ao_k)
    out = base * sh * (1 + top * n[..., 2:3])
    if edge:
        cv = curvature(n, M['valid']); cv = cv2.GaussianBlur(cv, (0, 0), 1.); out = out * (1 + edge * np.clip(cv * 40, 0, 1))[..., None]
    return np.where(sel[..., None], out, base)

def island_seams(M, sel, c, dark, light, w=1.6):
    """garment seams where the UV islands (pattern pieces) end: a crisp darker seam line and a dashed stitch just inside"""
    d = cv2.distanceTransform(sel.astype(np.uint8), cv2.DIST_L2, 5)
    line = sel & (d < w + .5)
    P = M['pos'][..., :3]; dash = (np.sin((P[..., 0] + P[..., 1] + P[..., 2]) * 900) > .1)
    stitch = sel & (np.abs(d - (w + 3.)) < .7) & dash
    c = mix(c, dark, line * .55); c = mix(c, light, stitch * .45)
    return c
def plane_light(M, sel, c, k=.16, soft=.25):
    """stylized form shading painted in: a soft key from the upper front-left, clean planes (no texture noise)"""
    n = M['nrm'][..., :3]; L_ = np.array([-.35, -.55, .76], np.float32); L_ /= np.linalg.norm(L_)
    nl = (n * L_).sum(-1); f = sstep(-.15, .55, nl)
    return np.where(sel[..., None], c * (1 - k * (1 - f))[..., None], c)
def paint_hair(M, sel, c, base, mid, hl, axis_light=(.2, -.5, .84), roots='#120d0b'):
    """sculpted hair clumps: dark roots and undersides, warm mid-lengths, darker clump edges, fine strand lines, and a
    crisp painted highlight band where the clump turns towards the light"""
    A = M['aux']; tone = A[..., 0]; along = A[..., 1]; ar = A[..., 2]
    n = M['nrm'][..., :3]; L_ = np.array(axis_light, np.float32); L_ /= np.linalg.norm(L_); nl = (n * L_).sum(-1)
    h = mix(hexc(base), hexc(mid), np.clip(along * 1.2, 0, 1) * .8) * (.85 + .3 * tone)[..., None]
    edge = np.abs(np.cos(ar * 2 * math.pi)) ** 4
    h = h * (1 - .45 * edge)[..., None]
    strand = np.sin(ar * 2 * math.pi * 5 + tone * 9 + 2 * np.sin(along * 7)) * .5 + .5
    h = h * (.9 + .14 * strand)[..., None]
    band = sstep(.56, .61, nl) * (1 - sstep(.74, .79, nl)) * (1 - edge) * sstep(.05, .15, along)
    band = band * (.75 + .25 * strand)
    h = mix(h, hexc(hl), np.clip(band, 0, 1) * .85)
    h = h * (.55 + .45 * np.clip(M['ao'][..., 0], 0, 1) ** 1.5)[..., None]
    h = mix(h, hexc(roots), (along < .02) * .8)
    return np.where(sel[..., None], h, c)

def paint_hair_mass(M, sel, c, base, mid, hl, axis_light=(.2, -.5, .84)):
    """a sculpted hair mass: dark brown base, darker in the carved crevices (AO), warm mid-tones on the forms, crisp warm
    highlight bands where the clumps turn to the light, a fine curl texture"""
    P = M['pos'][..., :3]; n = M['nrm'][..., :3]; L_ = np.array(axis_light, np.float32); L_ /= np.linalg.norm(L_); nl = (n * L_).sum(-1)
    ao = np.clip(M['ao'][..., 0], 0, 1)
    h = mix(hexc(base), hexc(mid), sstep(-.1, .7, nl) * .8)
    h = h * (.45 + .55 * ao ** 1.6)[..., None]
    curl = np.sin(fbm3(P, 260, 11) * 5) * .5 + .5
    h = h * (.88 + .16 * curl)[..., None]
    band = sstep(.6, .66, nl) * (1 - sstep(.8, .86, nl)) * sstep(.55, .8, ao)
    h = mix(h, hexc(hl), np.clip(band * (.7 + .3 * curl), 0, 1) * .8)
    return np.where(sel[..., None], h, c)

# ======================================================================================================== Moomoo
def paint_mm(M, head_scale=1.0, dleg=0.):
    P = M['pos'][..., :3].copy(); N = M['nrm'][..., :3]; S = M['srgb'].copy(); V = M['valid']; pid = M['pid']
    # the landmarks below were measured with the head scaled 1.085 and the original legs: map the texels into that frame
    P[..., 2] -= dleg * np.clip((P[..., 2] - .95 - dleg) / .05, 0, 1)
    piv = np.array([0, .0302, 1.5956]); k = 1.085 / head_scale; w = np.clip((P[..., 2] - 1.56) / .05, 0, 1)[..., None]
    P = P + (piv + (P - piv) * k - P) * w
    out = np.zeros_like(S)
    HD = np.array([0, .0252, 1.6406])
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    # ---------------- skin ----------------
    sk = pid == 0
    sm = bilateral(np.where(sk[..., None], S, 0), 9, .08, 4, 2)
    low = blur_masked(sm, sk, 14)
    L0 = lum(sm); Ll = lum(low)
    feat = sstep(.025, .11, Ll - L0)                         # darker than the surroundings: brows, lids, beard, nostrils
    flat = mix(low, sm, .35)                                 # flattened, even skin
    skin = mix(flat, sm, feat)
    # warm, clean olive tone: pull the colour towards a painted target, keeping the light/dark structure
    tgt = hexc('#c99172'); m_l = np.median(lum(skin)[sk & (Z > 1.62) & (Y < -.05)])
    skin = mix(skin, tgt * (.75 + .25 * lum(skin) / m_l)[..., None], .8)   # clean, even skin: the photo only as a faint guide
    face = sk & (Y < HD[1] - .02)
    # --- scalp under the curls: dark, so nothing pale shows between them
    r = P - HD
    scalp = sk & (r[..., 2] > .05) & ~((r[..., 1] < -.04) & (r[..., 2] < .15)) & ~((r[..., 1] < .0) & (np.abs(r[..., 0]) > .06) & (r[..., 2] < .10))
    sc_ = blur_masked((scalp * sstep(.0, .04, r[..., 2] - .05)).astype(np.float32), sk, 7.)
    stub = (fbm3(P, 900, 12) > .2).astype(np.float32)
    skin = mix(skin, hexc('#241a14'), np.clip(sc_ * 1.3, 0, 1) * (.75 + .25 * stub) * .9)
    # --- beard: a clean sculpted goatee + moustache in dark brown with combed strokes (shape from his photo, cleaned up)
    lowf = sk & (r[..., 1] < -.035) & (Z < 1.678) & (Z > 1.555) & (np.abs(X) < .065)
    dark = sstep(.32, .17, lum(blur_masked(S, sk, 2.)))
    lips = sk & (np.abs(Z - 1.6555) < .0062 * np.sqrt(np.clip(1 - (X / .027) ** 2, 0, 1))) & (Y < -.06)
    bm = blur_masked((dark * lowf * (Z < 1.663)).astype(np.float32), sk, 6.); bm = sstep(.46, .54, bm)
    # moustache: a neat band over the upper lip that turns down at the corners
    mz = 1.6645 - 4.5 * X ** 2
    must = sk & (np.abs(X) < .031) & (Z > mz - .0035) & (Z < mz + .006 - 4 * np.abs(X) * .05) & (Y < -.05)
    bm = np.maximum(bm, sstep(.3, .55, blur_masked(must.astype(np.float32), sk, 1.2)))
    bm = bm * lowf * (1 - blur_masked(lips.astype(np.float32), sk, 1.))
    strokes = np.sin(X * 700 + 2 * fbm3(P, 200, 7)) * .5 + .5
    bcol = mix(hexc('#241912'), hexc('#3a2a20'), np.clip(.3 + .35 * strokes, 0, 1))
    bsoft = blur_masked(np.clip(bm, 0, 1).astype(np.float32), sk, 2.5)
    halo = np.clip(blur_masked(np.clip(bm, 0, 1).astype(np.float32), sk, 9.) * 1.6, 0, 1) * lowf
    stub = (fbm3(P, 1400, 13) > .05).astype(np.float32)
    skin = mix(skin, hexc('#4a3328'), halo * stub * .35)
    skin = mix(skin, bcol, sstep(.15, .75, bsoft) * .93)
    # a faint shadow of stubble along the jaw
    jaw = sk & (r[..., 2] < .03) & (r[..., 2] > -.09) & (np.abs(X) > .03) & (Y < .02)
    skin = mix(skin, hexc('#6b4a3a'), (jaw * dark * .25))
    # --- brows: thick, clean, dark
    eyeL = np.array([.0404, -.0765, 1.7376]); eyeR = np.array([-.0343, -.0778, 1.7376])
    brow = np.zeros(S.shape[:2], np.float32)
    for e in (eyeL, eyeR):
        dx = (X - e[0]); dz = (Z - (e[2] + .019 + .004 * np.cos(dx / .03 * 1.2)))
        brow = np.maximum(brow, sstep(1., .8, np.sqrt((dx / .027) ** 2 + (dz / .0062) ** 2)) * (Y < -.05))
    brow = np.clip(brow, 0, 1) * sk
    skin = mix(skin, mix(hexc('#1d1511'), hexc('#3a2a20'), np.clip(.5 + .3 * strokes, 0, 1)), sstep(.15, .6, brow))
    # --- eyes: bright whites, a rich brown iris with a dark ring, pupil, a painted catchlight, a defined lash line
    for e in (eyeL, eyeR):
        dx = X - e[0]; dz = Z - e[2]; d = np.sqrt(dx * dx + dz * dz); near = sk & (d < .016) & (Y < -.06)
        white = near & (lum(S) > .45) & (d < .014)
        skin = mix(skin, hexc('#efe6dc'), white * .85)
        ir = .0071
        skin = mix(skin, hexc('#5a3520'), (near & (d < ir)) * 1.)
        skin = mix(skin, hexc('#24140c'), (near & (d < ir) & (d > ir * .78)) * .9)
        skin = mix(skin, hexc('#120b08'), (near & (d < ir * .45)) * 1.)
        hl = np.sqrt((dx + .0021) ** 2 + (dz - .0022) ** 2)
        skin = mix(skin, hexc('#ffffff'), (near & (hl < .0017)) * 1.)
        hl2 = np.sqrt((dx - .0024) ** 2 + (dz + .002) ** 2); skin = mix(skin, hexc('#f4ece6'), (near & (hl2 < .0008)) * .9)
        # lash line: the dark band just above the eye opening
        lash = sk & (np.abs(dx) < .016) & (dz > .003) & (dz < .0075 - (dx / .016) ** 2 * .003) & (Y < -.05) & (lum(S) < .45)
        skin = mix(skin, hexc('#1a110c'), lash * .8)
    # --- lips: an even, warm rose-brown
    redness = sstep(.03, .10, S[..., 0] - S[..., 1])
    skin = mix(skin, hexc('#a0604f'), sstep(.3, .6, blur_masked((lips * np.maximum(redness, .5)).astype(np.float32), sk, 1.2)) * .8)
    # the lip line
    skin = mix(skin, hexc('#5a2e26'), (lips & (np.abs(Z - 1.6553) < .0008) & (np.abs(X) < .022)) * .7)
    # --- cheeks: a touch of warmth
    for sx in (-1, 1):
        d = np.sqrt(((X - sx * .047) / .022) ** 2 + ((Z - 1.705) / .017) ** 2)
        skin = mix(skin, hexc('#c98066'), (sstep(1, 0, d) * .06) * (face & (Y < -.05)))
    # the painted light: warm red in the creases (subsurface feel), a soft top light
    skin = plane_light(M, sk & (Z > 1.5), skin, .14)
    skin = shade_paint(skin, M, sk, hexc('#7a3a2c'), top=.07, ao_k=.8)
    out[sk] = skin[sk]
    # ---------------- clothes (shirt, jeans, belt) ----------------
    cl = pid == 1
    sm = bilateral(np.where(cl[..., None], S, 0), 7, .12, 3, 2)
    low = blur_masked(sm, cl, 4)
    hi = lum(S) - lum(low)
    shirt = cl & (S[..., 2] > .55) & (lum(low) > .45)
    jeans = cl & ~shirt & (S[..., 2] > S[..., 0] + .04)
    belt = cl & ~shirt & ~jeans
    c = sm.copy()
    # shirt: crisp light-blue with the small diamond print kept but cleaner, soft cool shadows
    sh = mix(low, sm, .45)
    sh = mix(sh, hexc('#a8d4f0') * (lum(sh) / max(1e-3, np.median(lum(sh)[shirt])))[..., None], .35)
    c = np.where(shirt[..., None], sh, c)
    # jeans: smooth denim, the stitching kept as bright golden seams
    jn = mix(low, sm, .35); jn = mix(jn, hexc('#2c4a7c') * (lum(jn) / max(1e-3, np.median(lum(jn)[jeans])))[..., None], .5)
    stitch = jeans & (hi > .08)
    jn = mix(jn, hexc('#e0b467'), stitch * .9)
    jn = jn * (1 + .05 * noise(S.shape[:2], 1.5, 5))[..., None]
    c = np.where(jeans[..., None], jn, c)
    c = np.where(belt[..., None], mix(sm, hexc('#1b1a1e'), .4), c)
    c = shade_paint(c, M, cl & ~belt, hexc('#40507a'), top=.10, ao_k=.85, edge=.35)
    c = shade_paint(c, M, belt, hexc('#202028'), top=.15, ao_k=.6, edge=.8)
    c = island_seams(M, cl, c, hexc('#2a3a58'), hexc('#f2efe6'))
    out[cl] = c[cl]
    # ---------------- shoes ----------------
    so = pid == 2
    sm = bilateral(np.where(so[..., None], S, 0), 7, .12, 3, 2)
    sm = shade_paint(sm, M, so, hexc('#303a60'), top=.1, ao_k=.8, edge=.5)
    sm = island_seams(M, so, sm, hexc('#141a30'), hexc('#e8e6e0'), 1.2)
    out[so] = sm[so]
    hr = pid == 3
    out = paint_hair_mass(M, hr, out, '#1d140f', '#3a2a20', '#8a6a52')
    return out

# ======================================================================================================== Juju
def paint_jj(M, meta):
    P = M['pos'][..., :3]; N = M['nrm'][..., :3]; V = M['valid']; pid = M['pid']
    X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    out = np.zeros(P.shape, np.float32)
    lc = meta['lips']; CX = lc[0]; HJ = np.array(meta['head'])
    EYE = {1: np.array(meta['eye1']), -1: np.array(meta['eye-1'])}
    EZ = (EYE[1][2] + EYE[-1][2]) / 2
    var = fbm3(P, 70, 2)
    # ---------------- skin ----------------
    sk = pid == 0
    skin = np.broadcast_to(hexc('#ebb898'), P.shape).copy()
    skin = skin * (1 + .02 * var)[..., None]
    # soft warmth on the cheeks, nose tip and ears (natural, not a blush spot)
    for sx in (-1, 1):
        d = np.sqrt(((X - CX - sx * .042) / .025) ** 2 + ((Z - (EZ - .03)) / .02) ** 2)
        skin = mix(skin, hexc('#e8907c'), sstep(1, 0, d) ** 1.5 * .22 * (sk & (Y < -.06)))
    # hairline / scalp under the hair: dark brown with a soft edge
    C = HJ + np.array([0, -.028, .088]); r = P - C
    hair_cover = ((r[..., 2] > .062 + .01 * np.clip(-(r[..., 1] + .07) / .03, 0, 1)) | ((r[..., 1] > .0) & (r[..., 2] > -.09)))
    hc = blur_masked((hair_cover & sk).astype(np.float32), sk, 2.5)
    skin = mix(skin, hexc('#2b1d17'), sstep(.25, .7, hc) * sk)
    # brows: a soft arch, dark brown, tapered
    for sx, e in EYE.items():
        u = (X - CX) * sx                      # 0 at the middle of the face, + outwards
        t = (u - .011) / (.054 - .011)
        zc = EZ + .0175 + .0065 * np.sin(np.clip(t, 0, 1) * math.pi * .8) - .002 * np.clip(t - .8, 0, 1) * 5
        th = .0034 * (1 - .5 * np.clip(t, 0, 1)) + .0008
        b = sstep(1.15, .75, np.abs(Z - zc) / th) * sstep(-.05, .08, t) * sstep(1.08, .9, t) * (Y < -.07)
        b = blur_masked((b * sk).astype(np.float32), sk, 1.6)
        skin = mix(skin, mix(hexc('#3b2820'), hexc('#2a1c17'), np.clip(t, 0, 1)), sstep(.15, .7, b) * .92 * sk)
        # lids: lash line along the top of the eye opening with a small wing, soft warm shadow above
        dx = (X - e[0]) * sx; dz = Z - e[2]
        rr = np.sqrt((dx / .0158) ** 2 + ((dz - .0005) / .0072) ** 2)
        lash = sstep(1.42, 1.15, rr) * sstep(.93, 1.05, rr) * (dz > -.0025)
        wing = sstep(.0026, .0009, np.abs(dz - .0022 - (dx - .013) * .38)) * (dx > .011) * (dx < .021)
        lw_ = blur_masked((np.clip(lash + wing, 0, 1) * sk * (Y < -.07)).astype(np.float32), sk, 1.)
        skin = mix(skin, hexc('#1a0f0c'), sstep(.1, .6, lw_) * .96)
        shadow = sstep(1.9, 1.2, rr) * (dz > .002) * sstep(.012, .004, dz)
        skin = mix(skin, hexc('#c79a88'), shadow * .3 * sk)
        lower = sstep(1.25, 1.05, rr) * sstep(.95, 1.1, rr) * (dz < -.002)
        skin = mix(skin, hexc('#9b6d60'), lower * .35 * sk)
    # lips: natural red-rose, a fuller lower lip, a clean lip line
    lw = (lc[4] - lc[3]) / 2 * .92; lx = (X - CX) / lw; mz = lc[1] + .47 * (lc[2] - lc[1])
    uh = (lc[2] - mz) * .9; lh = (mz - lc[1]) * .95
    upper = (Z >= mz) & (Z < mz + uh * np.sqrt(np.clip(1 - lx ** 2, 0, 1)) * (1 - .22 * np.exp(-(lx / .22) ** 2)))
    lower = (Z < mz) & (Z > mz - lh * np.sqrt(np.clip(1 - (lx * .97) ** 2, 0, 1)))
    lips = (upper | lower) & sk & (Y < lc[5] + .012)
    lm = blur_masked(lips.astype(np.float32), sk, 1.)
    skin = mix(skin, mix(hexc('#b8424f'), hexc('#d0646c'), (lower & (Z < mz - .003)) * .6), lm * .92)
    skin = mix(skin, hexc('#6e2630'), (sk & (np.abs(Z - mz) < .0007) & (np.abs(lx) < .92) & (Y < lc[5] + .012)) * .75)
    skin = plane_light(M, sk & (Z > HJ[2] - .05), skin, .2)
    # cheekbone and jaw form: a soft warm shadow under the cheekbones and along the jaw
    for sx in (-1, 1):
        d = np.sqrt(((X - CX - sx * .045) / .02) ** 2 + ((Z - (EZ - .052)) / .014) ** 2)
        skin = mix(skin, skin * hexc('#c98f80') / hexc('#ebb898'), sstep(1, 0, d) * .45 * (sk & (Y < -.04)))
    jaw = sk & (Z < mz - .01) & (Z > HJ[2] - .09) & (N[..., 2] < -.25)
    skin = mix(skin, skin * .82, blur_masked(jaw.astype(np.float32), sk, 3.) * .6)
    skin = shade_paint(skin, M, sk, hexc('#b5675a'), top=.06, ao_k=.7)
    out[sk] = skin[sk]
    # ---------------- eyes ----------------
    ey = pid == 1
    e_ = np.broadcast_to(hexc('#ece5de'), P.shape).copy()
    for sx, e in EYE.items():
        d = np.sqrt((X - e[0]) ** 2 + (Z - e[2]) ** 2); m = ey & ((X - CX) * sx > 0) & (Y < e[1] + .009)
        e_ = mix(e_, hexc('#5a3724'), (m & (d < .0068)) * 1.)
        e_ = mix(e_, hexc('#8a5a36'), (m & (d < .0050) & (d > .0028)) * .6)
        e_ = mix(e_, hexc('#1c110b'), (m & (d < .0068) & (d > .0055)) * .9)
        e_ = mix(e_, hexc('#0c0806'), (m & (d < .0026)) * 1.)
        hl = np.sqrt((X - e[0] + sx * .002) ** 2 + (Z - e[2] - .0021) ** 2)
        e_ = mix(e_, hexc('#ffffff'), (m & (hl < .0013)) * 1.)
        hl2 = np.sqrt((X - e[0] - sx * .0022) ** 2 + (Z - e[2] + .0022) ** 2)
        e_ = mix(e_, hexc('#f6efe8'), (m & (hl2 < .0006)) * .9)
    e_ = e_ * (1 - .3 * np.clip((Z - EZ + .002) / .012, 0, 1))[..., None]   # the lid's shadow on the top of the eyeball
    out[ey] = e_[ey]
    # ---------------- white long-sleeved top (fine rib knit) ----------------
    tp = pid == 2
    ang = np.arctan2(Y + .0, X - CX)
    rib = np.sin(ang * 90)                                                       # torso ribs
    for sx in (-1, 1):                                                            # sleeve ribs, around each arm
        armz = tp & ((X - CX) * sx > .13)
        a2 = np.arctan2(Y, Z - 1.2); rib = np.where(armz, np.sin(a2 * 60 + X * 400), rib)
    c = np.broadcast_to(hexc('#f2eee6'), P.shape).copy() * (1 + .035 * rib + .015 * var)[..., None]
    # cuffs and the neckline trim: a slightly denser rib, a touch greyer
    cuff = tp & (Z < HJ[2] - .44) & (np.abs(X - CX) > .2)
    c = np.where(cuff[..., None], c * (1 + .03 * np.sin(ang * 200))[..., None] * hexc('#ebe7df') / hexc('#f2eee6'), c)
    c = shade_paint(c, M, tp, hexc('#8f93ad'), top=.08, ao_k=.8, edge=.25)
    out[tp] = c[tp]
    # ---------------- skirt + waistband (dark teal, matte cotton) ----------------
    st = pid == 3
    c = np.broadcast_to(hexc('#2b5055'), P.shape).copy() * (1 + .04 * var + .02 * fbm3(P, 400, 4))[..., None]
    WA = meta.get('waist', 1.111); band = st & (Z > WA - .051)
    c = np.where(band[..., None], c * .88, c)
    seam = st & ((np.abs(Z - (WA - .0405)) < .0012) | (np.abs(Z - (WA + .0134)) < .001))
    c = mix(c, hexc('#5f8a8c'), seam * .6)
    hem = st & (Z < .21)
    c = np.where(hem[..., None], c * .9, c)
    stitch = st & (np.abs(Z - .19) < .0009) & (np.sin(np.arctan2(Y, X) * 260) > -.2)
    c = mix(c, hexc('#6f9a9a'), stitch * .55)
    side = st & (np.abs(np.abs(np.arctan2(Y, X - CX)) - math.pi / 2) < .012) & (Z < WA - .051)
    c = mix(c, hexc('#1c383c'), side * .5)
    c = shade_paint(c, M, st, hexc('#0f2430'), top=.12, ao_k=.85, edge=.6)
    out[st] = c[st]
    # ---------------- boots (dark brown leather) ----------------
    bt = pid == 4
    c = np.broadcast_to(hexc('#4b2d22'), P.shape).copy() * (1 + .05 * fbm3(P, 160, 5))[..., None]
    c = np.where((bt & (Z < .022))[..., None], hexc('#231512'), c)
    c = mix(c, hexc('#7a5240'), (bt & (np.abs(Z - .27) < .004)) * .5)
    c = shade_paint(c, M, bt, hexc('#1a0f0c'), top=.2, ao_k=.7, edge=1.2)
    # leather sheen: brighter where the surface faces up/front
    sh = np.clip(N[..., 2] * .5 - N[..., 1] * .5, 0, 1) ** 3
    c = mix(c, hexc('#9a7260'), sh * .35 * bt)
    out[bt] = c[bt]
    out = paint_hair(M, pid == 5, out, '#1d130e', '#3a261c', '#a07c62', roots='#1a110c')
    # a soft halo highlight band round the crown
    hr = pid == 5; crown = np.exp(-((Z - (HJ[2] + .155)) / .018) ** 2) * sstep(.2, .6, N[..., 2] * .6 - N[..., 1] * .4)
    out = mix(out, hexc('#8a6a54'), crown * hr * .55)
    return out

def finish(out, M, path, size=1024, white_corner=True):
    o = dilate(out, M['valid'], 16)
    if white_corner: o[:6, -6:] = np.maximum(o[:6, -6:], 0)
    im = Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype('uint8'))
    if im.size[0] != size: im = im.resize((size, size), Image.LANCZOS)
    im.save(path, quality=92)
    return path

if __name__ == '__main__':
    d, who = sys.argv[1], sys.argv[2]; M = load(d, who)
    import json
    meta = json.load(open(os.path.join(d, who + '_meta.json')))
    out = paint_mm(M, 1.0, meta['dleg']) if who == 'mm' else paint_jj(M, meta)
    print(finish(out, M, os.path.join(sys.argv[3] if len(sys.argv) > 3 else d, who + '_atlas.png')))
