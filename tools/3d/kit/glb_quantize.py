"""Shrink a Blender-exported GLB for the phone: positions to int16 (KHR_mesh_quantization, one uniform scale per mesh
carried by its node, about 1 cm steps over a 800 m place), normals to int8, indices to uint16 where they fit.
three.js GLTFLoader reads KHR_mesh_quantization natively. Use only on GLBs whose mesh nodes have no rotation/scale.
usage: python3 glb_quantize.py in.glb out.glb"""
import json, struct, sys
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def main(src, dst):
    b = open(src, 'rb').read()
    magic, ver, total = struct.unpack_from('<III', b, 0)
    jl, jt = struct.unpack_from('<II', b, 12)
    J = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl, bt = struct.unpack_from('<II', b, off)
    BIN = b[off + 8:off + 8 + bl]

    def read(ai):
        a = J['accessors'][ai]
        bv = J['bufferViews'][a['bufferView']]
        n, c = a['count'], NC[a['type']]
        dt = CT[a['componentType']]
        start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        stride = bv.get('byteStride', 0)
        isz = np.dtype(dt).itemsize * c
        if stride and stride != isz:
            raw = np.frombuffer(BIN, np.uint8, count=stride * n, offset=start).reshape(n, stride)[:, :isz]
            return np.frombuffer(raw.tobytes(), dt).reshape(n, c)
        return np.frombuffer(BIN, dt, count=n * c, offset=start).reshape(n, c)

    out = bytearray()
    views, accs = [], []

    def add(arr, ctype, typ, stride=None, target=None, normalized=False, minmax=False):
        while len(out) % 4:
            out.append(0)
        data = arr
        if stride:
            n = arr.shape[0]
            pad = np.zeros((n, stride), np.uint8)
            raw = np.frombuffer(np.ascontiguousarray(arr).tobytes(), np.uint8).reshape(n, -1)
            pad[:, :raw.shape[1]] = raw
            data = pad
        bv = {'buffer': 0, 'byteOffset': len(out), 'byteLength': data.nbytes}
        if stride:
            bv['byteStride'] = stride
        if target:
            bv['target'] = target
        out.extend(np.ascontiguousarray(data).tobytes())
        views.append(bv)
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': arr.shape[0], 'type': typ}
        if normalized:
            a['normalized'] = True
        if minmax:
            a['min'] = [int(v) if ctype != 5126 else float(v) for v in arr.min(0)]
            a['max'] = [int(v) if ctype != 5126 else float(v) for v in arr.max(0)]
        accs.append(a)
        return len(accs) - 1

    node_of = {}
    for ni, nd in enumerate(J['nodes']):
        if 'mesh' in nd:
            node_of.setdefault(nd['mesh'], []).append(ni)
    for mi, me in enumerate(J['meshes']):
        P = [read(p['attributes']['POSITION']).astype(np.float64) for p in me['primitives']]
        allp = np.concatenate(P)
        lo, hi = allp.min(0), allp.max(0)
        c = (lo + hi) / 2
        s = max(1e-6, (hi - lo).max() / 65000)
        for nid in node_of.get(mi, []):
            nd = J['nodes'][nid]
            assert 'rotation' not in nd and 'scale' not in nd and 'matrix' not in nd, 'node has a transform'
            t = nd.get('translation', [0, 0, 0])
            nd['translation'] = [t[0] + c[0], t[1] + c[1], t[2] + c[2]]
            nd['scale'] = [s, s, s]
        for p, pos in zip(me['primitives'], P):
            at = p['attributes']
            q = np.round((pos - c) / s).astype(np.int16)
            na = {'POSITION': add(q, 5122, 'VEC3', stride=8, target=34962, minmax=True)}
            if 'NORMAL' in at:
                nrm = read(at['NORMAL']).astype(np.float64)
                na['NORMAL'] = add(np.clip(np.round(nrm * 127), -127, 127).astype(np.int8), 5120, 'VEC3', stride=4, target=34962, normalized=True)
            for k, v in at.items():
                if k not in ('POSITION', 'NORMAL'):
                    arr = read(v)
                    a0 = J['accessors'][v]
                    na[k] = add(arr, a0['componentType'], a0['type'], target=34962, normalized=a0.get('normalized', False))
            p['attributes'] = na
            if 'indices' in p:
                ix = read(p['indices']).reshape(-1)
                if ix.max() < 65536:
                    p['indices'] = add(ix.astype(np.uint16).reshape(-1, 1), 5123, 'SCALAR', target=34963)
                else:
                    p['indices'] = add(ix.astype(np.uint32).reshape(-1, 1), 5125, 'SCALAR', target=34963)
    J['accessors'] = accs
    J['bufferViews'] = views
    J['buffers'] = [{'byteLength': len(out)}]
    for k in ('extensionsUsed', 'extensionsRequired'):
        L = J.get(k, [])
        if 'KHR_mesh_quantization' not in L:
            L.append('KHR_mesh_quantization')
        J[k] = L
    js = json.dumps(J, separators=(',', ':')).encode()
    while len(js) % 4:
        js += b' '
    while len(out) % 4:
        out.append(0)
    blob = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
    open(dst, 'wb').write(blob)
    print(src, len(b), '->', dst, len(blob))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
