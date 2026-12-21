# Downtown B, part 2.4: numeric checks of the mall (no renders).
#  - below 3 m nothing lies outside the footprint line by more than 0.05 (collision = the line)
#  - hero piers' fronts lie on the line (within 0.05)
#  - every hero bay lintel top meets the shell's LED band bottom (6.0) and the shell sits on the line
#  - nothing within the rocket ring (32..56 m round the fountain) above 5 m; top of everything
#  - triangles per zone (hero < 160 m, mid < 320 m, far)
import os, math
import numpy as np
KIT = os.path.expanduser('~/Pictures/InkDefenders3D/our-little-world-3d/kit/')
L = {}; exec(open(KIT + 'downtown_B/lib.py').read(), L)
bpy = L['bpy']
ring = np.array(L['clean_ring'](L['DATA']['L'][76]['r'])); A_ = ring; B_ = np.roll(ring, -1, 0); D_ = B_ - A_
def dline(P):
    """signed distance of points P (N,2) to the line: + outside, - inside."""
    out = np.empty(len(P))
    for i in range(0, len(P), 4000):
        p = P[i:i + 4000, None, :]
        t = np.clip(((p[..., 0] - A_[:, 0]) * D_[:, 0] + (p[..., 1] - A_[:, 1]) * D_[:, 1]) / (D_ ** 2).sum(1), 0, 1)
        d = np.hypot(A_[:, 0] + t * D_[:, 0] - p[..., 0], A_[:, 1] + t * D_[:, 1] - p[..., 1]).min(1)
        x0, z0, x1, z1 = A_[:, 0], A_[:, 1], B_[:, 0], B_[:, 1]
        px, pz = p[..., 0], p[..., 1]
        cr = (((z0 > pz) != (z1 > pz)) & (px < (x1 - x0) * (pz - z0) / np.where(z1 == z0, 1e-12, z1 - z0) + x0)).sum(1) % 2
        out[i:i + 4000] = np.where(cr == 1, -d, d)
    return out
dg = bpy.context.evaluated_depsgraph_get()
objs = [o for o in bpy.data.collections['dtB_mall'].objects if o.type == 'MESH' and not o.hide_render]
empty = []; allv = []; zone = {'hero': 0, 'mid': 0, 'far': 0}; ring_hi = -9; top = -9
for o in objs:
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
    V = np.array([tuple(mw @ v.co) for v in me.vertices])                  # blender coords
    if not len(V): empty.append(o.name); e.to_mesh_clear(); continue
    G_ = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)                          # game x, y, z
    allv.append((o.name, G_))
    top = max(top, G_[:, 1].max())
    rd = np.hypot(G_[:, 0] - L['FC'][0], G_[:, 2] - L['FC'][1]); m = (rd >= 32) & (rd <= 56)
    if m.any(): ring_hi = max(ring_hi, G_[m, 1].max())
    for p in me.polygons:
        w = mw @ p.center; d = L['zone_d'](w.x, -w.y); n = len(p.vertices) - 2
        zone['hero' if d < 160 else 'mid' if d < 320 else 'far'] += n
    e.to_mesh_clear()
low_out = []; pier_front = []
for name, G_ in allv:
    m = G_[:, 1] < 3.0
    if m.any():
        d = dline(G_[m][:, [0, 2]])
        if (d > .05).any(): low_out.append([name, int((d > .05).sum()), round(float(d.max()), 3)])
    if name == 'dtB_mall_bays':
        m2 = G_[:, 1] < 3.0
        d = dline(G_[m2][:, [0, 2]]); pier_front = [round(float(d.max()), 3), round(float(np.percentile(d, 99)), 3)]
# lintel tops vs LED band bottom
by = dict(allv)
lin = by['dtB_mall_bays'][:, 1]; lintel_top = round(float(lin.max()), 3)
shell = by['dtB_mall_shell_upper'][:, 1]; shell_bottom = round(float(shell.min()), 3)
sd = dline(by['dtB_mall_shell_upper'][by['dtB_mall_shell_upper'][:, 1] < 6.01][:, [0, 2]])
result = {'empty_objects': empty, 'objects': len(objs), 'below3m_outside_line': low_out, 'pier_front_max_out': pier_front,
          'bays_top': lintel_top, 'shell_bottom': shell_bottom, 'shell_base_on_line_max': round(float(np.abs(sd).max()), 3),
          'rocket_ring_max_y': round(ring_hi, 2), 'top_y': round(float(top), 2), 'tris_by_zone': zone,
          'tris_total': sum(zone.values())}
