"""Copy node, mesh and material names from an original GLB onto a re-exported one (e.g. after a Blender
import -> Draco export, where Blender appends .001 to names that already exist in the open file).
Names are matched after stripping Blender's .NNN suffix; anything without a match keeps its name.
usage: python3 glb_fixnames.py <original.glb> <reexported.glb> <out.glb>"""
import json, re, struct, sys


def read(p):
    b = open(p, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20 + n])
    rest = b[20 + n:]
    return j, rest


def write(p, j, rest):
    s = json.dumps(j, separators=(',', ':')).encode()
    s += b' ' * ((4 - len(s) % 4) % 4)
    total = 12 + 8 + len(s) + len(rest)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(s), b'JSON') + s + rest)


strip = lambda n: re.sub(r'\.\d{3}$', '', n or '')
orig, _ = read(sys.argv[1])
new, rest = read(sys.argv[2])
fixed = 0
for key in ('nodes', 'meshes', 'materials'):
    want = {strip(x.get('name')): x.get('name') for x in orig.get(key, [])}
    for x in new.get(key, []):
        n = x.get('name')
        if n not in want.values() and strip(n) in want:
            x['name'] = want[strip(n)]
            fixed += 1
missing = sorted(set(x.get('name') for x in orig.get('nodes', [])) - set(x.get('name') for x in new.get('nodes', [])))
write(sys.argv[3], new, rest)
print('renamed', fixed, 'node names missing vs original:', missing[:10])
