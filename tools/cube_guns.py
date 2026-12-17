#!/usr/bin/env python3
"""cube_guns.py: the Bloom guns as cube models (owner: Bloom's guns are Doom's and Blood's, not real-world: its own art).
The Colt alone (obj=True; its voxel is 4 thick) is our Colt model sampled into 2 mm cubes in the colours of Bloom's Colt voxel
(tools/lib/meshcube.py); the rest are for the cube look (Gun Look in the options menu), made from Bloom's own
pickup voxels (Bloom ships a KVX for every gun, Caleb's and the Marine's) in Voxel CubeKit's way: one voxel is one quarter cube, the
hollow inside is filled from the nearest outside voxel, the colours are cut to COLOURS, and every full one-colour block
of 4 x 4 x 4 is joined into one whole cube. Each voxel is first split PASSES times over with its edges rounded, for detail. The voxels have a real far side, which a sprite never gives.

Parts are boxes in voxel coordinates (x across, y along the gun from the stock to the muzzle, z down from the top);
each takes the voxels inside it. The Sawed Off's shell to hold is built from CubeKit shapes, as on Golden Souls' Over and
Under. Read straight from Bloom's pk3, so no file of Bloom's is kept here. A voxel whose long axis is x is turned to y.
    python3 tools/cube_guns.py            (needs presidentkoopa/blender-cubekit next to this repo, Pillow, numpy)
Writes meshes/cube/<gun>.md3 + <gun>_cube.png (a palette, 4 x 4 texels a colour) + cube_parts.json (part -> surface)."""
import os, sys, json, math, zipfile, tempfile
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
CK = os.environ.get('CUBEKIT', os.path.join(os.path.dirname(REPO), 'blender-cubekit'))
HUB = os.environ.get('RSQ_UBQ', os.path.join(os.path.dirname(REPO), 'rsq_ubqseries'))
sys.path[:0] = [CK, os.path.join(HUB, 'FlashFlare', 'tools'), '/home/claude/presidentkoopa/rsq_brutaldoom_reloaded/tools/rsm_nades']
import forge, forge_sprite, md3io, kvx
sys.path.insert(0, os.path.join(HERE, 'lib')); import meshcube
forge.NOISE = 0.0
BLOOD = os.environ.get('BLOOM_PK3', '/mnt/user-data/uploads/BloomBloodyHell/BloomFINALVERSION.pk3')
OUT = os.path.join(REPO, 'meshes', 'cube')
COLOURS = None		# every colour Blood's voxels use: maximum detail (owner, 2026-12-16)
PASSES = 3			# each pass splits every voxel in 8 with its outside edges rounded (a 3D Scale2x): 3 passes = 512 per voxel
UP = 2 ** PASSES

# vox: the file in Blood's pk3. parts: name -> (x0, x1, y0, y1, z0, z1) inclusive, voxel coordinates. grip: (y, z) voxel.
GUNS = {
 'sawedoff': dict(vox='Voxels/SOSPA.kvx', parts={'barrels': (0, 99, 26, 99, 0, 99)}, grip=(8, 8), shell=True),
 'tommygun': dict(vox='Voxels/TOMPA.kvx', parts={'mag': (0, 99, 69, 79, 7, 99), 'bolt': (10, 17, 38, 46, 0, 1)}, grip=(55, 15)),
 'flaregun': dict(vox='Voxels/FGRNA.kvx', parts={}, grip=(6, 12)),
 'colt':     dict(obj=True, vox='Voxels/COLTA.kvx', parts={}, grip=(0, 0)),
 'napalm':   dict(vox='Voxels/NLAGA.kvx', parts={}, grip=(8, 12)),
 'tesla':    dict(vox='Voxels/TSPIA.kvx', parts={}, grip=(14, 14)),
 'pistol':   dict(vox='Voxels/Vanilla/PISTA.kvx', parts={'mag': (0, 99, 2, 9, 8, 99), 'bolt': (0, 99, 5, 99, 0, 4)}, grip=(5, 9)),
 'shotgun':  dict(vox='Voxels/Vanilla/SHOTA.kvx', parts={'pump': (0, 99, 40, 56, 4, 8)}, grip=(15, 8), shell=True),	# the pump: its wooden forend
 'ssg':      dict(vox='Voxels/Vanilla/SGN2A.kvx', parts={'barrels': (0, 99, 25, 99, 0, 99)}, grip=(16, 8), shell=True, shells=(25, 2)),
 'chaingun': dict(vox='Voxels/Vanilla/MGUNA.kvx', parts={'mag': (0, 99, 15, 24, 0, 8), 'bolt': (0, 99, 25, 28, 0, 1)}, grip=(6, 12)),
 'rocket':   dict(vox='Voxels/Vanilla/LAUNA.kvx', parts={}, grip=(15, 12)),
 'plasma':   dict(vox='Voxels/Vanilla/PLASA.kvx', parts={'mag': (0, 99, 25, 38, 2, 11), 'bolt': (0, 99, 12, 16, 0, 2)}, grip=(9, 11)),
 'bfg':      dict(vox='Voxels/Vanilla/BFUGA.kvx', parts={}, grip=(25, 30)),
}


def read_vox(name):
    z = zipfile.ZipFile(BLOOD)
    real = {n.lower(): n for n in z.namelist()}[name.lower()]
    with tempfile.NamedTemporaryFile(suffix='.kvx', delete=False) as f:
        f.write(z.read(real)); p = f.name
    k = kvx.Kvx.read(p); os.unlink(p)
    return k


def part_of(g, x, y, z):
    for name, (x0, x1, y0, y1, z0, z1) in g['parts'].items():
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1: return name
    return 'body'


def voxel_side(key, k):
    """A voxel's side view as a sprite (muzzle right, up up): the colours a model of the same gun is painted with."""
    xs, ys, zs = k.size; alongx = xs > ys
    L = xs if alongx else ys
    im = Image.new('RGBA', (L, zs), (0, 0, 0, 0)); near = {}
    for (x, y, z), c in k.vox.items():
        l, t = (x, y) if alongx else (y, x)
        if (l, z) not in near or t < near[(l, z)][0]: near[(l, z)] = (t, c)
    for (l, z), (t, c) in near.items(): im.putpixel((l, z), tuple(min(255, v * 4) for v in k.pal[c]) + (255,))
    path = '/tmp/cube_%s_side.png' % key; im.save(path)
    return path


def voxel_model(key, g):
    k = read_vox(g['vox']); xs, ys, zs = k.size
    col = {p: tuple(min(255, v * 4) for v in k.pal[c]) for p, c in k.vox.items()}
    if xs > ys:		# long along x: turn it so y runs from the stock to the muzzle
        col = {(y, x, z): c for (x, y, z), c in col.items()}; xs, ys = ys, xs
    # fill the hollow inside: a cell inside the outline across (x) and down (z) takes the nearest outside voxel's colour
    rows = {}
    for (x, y, z) in col: rows.setdefault((y, z), []).append(x)
    cols = {}
    for (x, y, z) in col: cols.setdefault((x, y), []).append(z)
    filled = dict(col)
    for (y, z), xsr in rows.items():
        lo, hi = min(xsr), max(xsr)
        for x in range(lo, hi + 1):
            if (x, y, z) in filled: continue
            zc = cols.get((x, y))
            if not zc or not (min(zc) < z < max(zc)): continue
            near = min(xsr, key=lambda v: abs(v - x))
            filled[(x, y, z)] = col[(near, y, z)]
    # blow up: every voxel becomes UP x UP x UP; a sub-voxel on an outside corner is dropped when the two neighbours it
    # faces across are both empty (Scale2x's rule in each plane), so steps round off instead of growing
    for _ in range(PASSES):
        big = {}
        for (x, y, z), c in filled.items():
            for a in (0, 1):
                for b in (0, 1):
                    for e in (0, 1):
                        dx, dy, dz = (a * 2 - 1, b * 2 - 1, e * 2 - 1)
                        ex = (x + dx, y, z) not in filled; ey = (x, y + dy, z) not in filled; ez = (x, y, z + dz) not in filled
                        if (ex and ey) or (ex and ez) or (ey and ez): continue
                        big[(x * 2 + a, y * 2 + b, z * 2 + e)] = c
        filled = big
        xs, ys, zs = xs * 2, ys * 2, zs * 2
    keys = list(filled)
    if COLOURS:
        strip = Image.new('RGB', (len(keys), 1)); strip.putdata([filled[p] for p in keys])
        q = strip.quantize(colors=COLOURS, method=Image.Quantize.MEDIANCUT).convert('RGB').getdata()
    else:
        q = [filled[p] for p in keys]
    m = forge.Model('blood_' + key)
    # forge axes: x along the gun (muzzle +x), y across (centred), z up; one voxel = one quarter cube
    for p, c in zip(keys, q):
        x, y, z = p
        m.put_q(y, x - xs // 2, zs - 1 - z, tuple(c), cid=1, part=part_of(g, x // UP, y // UP, z // UP))
    if g.get('shell'):		# the shell to hold: red hull, brass head, laid by the stock (it shows only in the off hand)
        m.part = 'shell'
        top = zs / 4.0 + 0.6 * UP
        m.cyl(0.5 * UP, 2.4 * UP, 0.0, top, 0.32 * UP, (170, 30, 26), size=0.25, edge=0.25)
        m.cyl(0.25 * UP, 0.75 * UP, 0.0, top, 0.34 * UP, (200, 160, 70), size=0.25, edge=0.25)
    if g.get('shells'):		# two loaded shells at the breech, side by side: red hull, brass head
        by, bz = g['shells']; m.part = 'shells'
        cz = (zs - 1 - bz * UP + 0.5) / 4.0; r = 0.45 * UP / 4.0 * 2
        for cy in (-0.55 * UP / 2.0, 0.55 * UP / 2.0):
            m.cyl(by * UP / 4.0 - 0.1, by * UP / 4.0 + 2.0 * UP / 4.0 * 2, cy, cz, r, (170, 30, 26), size=0.25, edge=0.25)
            m.cyl(by * UP / 4.0 - 0.1, by * UP / 4.0 + 0.3 * UP / 4.0 * 2, cy, cz, r * 1.06, (200, 160, 70), size=0.25, edge=0.25)
    joined = forge_sprite.join_blocks(m)
    m.vox_px = lambda vy, vz, zs=zs: (vy * UP / 4.0, 0.0, (zs - 1 - vz * UP + 0.5) / 4.0)
    m.notes.append('%s: %d x %d x %d voxels, %d filled, %d blocks joined' % (g['vox'], xs, ys, zs, len(filled), joined))
    return m


def enc(n):
    x, y, z = n
    lat = int(round(math.atan2(y, x) * 255 / (2 * math.pi))) & 255 if (abs(x) > 1e-6 or abs(y) > 1e-6) else 0
    lng = int(round(math.acos(max(-1, min(1, z))) * 255 / (2 * math.pi))) & 255
    return np.int16(np.uint16((lng << 8) | lat).view(np.int16))


def write(key, m):
    F = m.faces(); parts = sorted(set(f[0] for f in F), key=lambda p: (p != 'body', p))
    pal = sorted(set(tuple(int(c) for c in f[3]) for f in F)); idx = {c: i for i, c in enumerate(pal)}
    per = 64; W = per * 4; H = max(4, 4 * ((len(pal) + per - 1) // per)); tex = Image.new('RGB', (W, H))
    for c, i in idx.items():
        for dy in range(4):
            for dx in range(4): tex.putpixel(((i % per) * 4 + dx, (i // per) * 4 + dy), c)
    skin = '%s_cube.png' % key; tex.save(os.path.join(OUT, skin))
    surfs = []; table = {}
    for si, p in enumerate(parts):
        xyz = []; st = []; nrm = []; tris = []
        for part, corners, d, rgb in F:
            if part != p: continue
            i = idx[tuple(int(c) for c in rgb)]; u = ((i % per) * 4 + 2) / W; v = ((i // per) * 4 + 2) / H
            b = len(xyz)
            for c in corners: xyz.append(c); st.append((u, v)); nrm.append(enc(d))
            a0, a1, a2 = (np.array(corners[k]) for k in (0, 1, 2))
            if np.dot(np.cross(a1 - a0, a2 - a0), d) > 0: tris += [(b, b + 2, b + 1), (b, b + 3, b + 2)]
            else: tris += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        surfs.append(dict(name=p.encode(), tris=np.array(tris), st=np.array(st), xyz=np.array(xyz, float), nrm=np.array(nrm, dtype='<i2'), shader=skin.encode()))
        table[p] = si
    md3io.write(os.path.join(OUT, key + '.md3'), key.encode(), surfs)
    print('cube %-9s parts %-30s faces %5d  colours %3d' % (key, ' '.join('%s:%d' % kv for kv in table.items()), len(F), len(pal)))
    return table, len(F)


def main():
    os.makedirs(OUT, exist_ok=True); info = {}
    for key, g in GUNS.items():
        if g.get('obj'):	# a real-world gun (owner): our model's shape, the parent's colours for it
            # painted from Bloom's own voxel: its side view is the sprite, the model's texture only shades it
            m = meshcube.model(forge, forge_sprite.join_blocks, os.path.join(REPO, 'out', 'tree', 'models', 'rsqbm', key), key,
                               paint=meshcube.SpritePaint(voxel_side(key, read_vox(g['vox']))))
            m.vox_px = lambda a, b: (0.0, 0.0, 0.0); g['grip'] = (0, 0)	# the grip is the model's origin
        else:
            m = voxel_model(key, g)
        t, nf = write(key, m)
        pts = np.array([c for f in m.faces() for c in f[1]]); lo, hi = pts.min(0), pts.max(0)
        gx, gy, gz = m.vox_px(*g['grip'])
        info[key] = dict(parts=t, faces=nf, grip_frac=((gx - lo[0]) / (hi[0] - lo[0]), (gz - lo[2]) / (hi[0] - lo[0])))
    json.dump(info, open(os.path.join(OUT, 'cube_parts.json'), 'w'), indent=1)


if __name__ == '__main__': main()
