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
 # the Pitchfork: ours, from its first-person sprite (pitchfork_model)
 'pitchfork': dict(forge='pitchfork', parts={}, grip=(0, 0)),
 'sawedoff': dict(vox='Voxels/SOSPA.kvx', parts={'barrels': (0, 99, 26, 99, 0, 99)}, grip=(8, 8), shell=True),
 'tommygun': dict(vox='Voxels/TOMPA.kvx', parts={'mag': (0, 99, 69, 79, 7, 99), 'bolt': (10, 17, 38, 46, 0, 1)}, grip=(55, 15)),
 'flaregun': dict(vox='Voxels/FGRNA.kvx', parts={'barrels': (0, 99, 21, 99, 0, 5)}, grip=(6, 12), flare=25.0),	# the barrel tips down; a flare to hold
 'colt':     dict(obj=True, vox='Voxels/COLTA.kvx', parts={}, grip=(0, 0)),
 'napalm':   dict(vox='Voxels/NLAGA.kvx', parts={'mag': (0, 99, 33, 58, 7, 15)}, grip=(8, 12)),	# the fuel canister under the barrel
 'tesla':    dict(vox='Voxels/TSPIA.kvx', parts={'mag': (0, 99, 19, 39, 0, 11)}, grip=(14, 14)),	# the copper coil housing: the battery
 'pistol':   dict(vox='Voxels/Vanilla/PISTA.kvx', parts={'mag': (0, 99, 2, 9, 8, 99), 'bolt': (0, 99, 5, 99, 0, 4)}, grip=(5, 9)),
 'shotgun':  dict(vox='Voxels/Vanilla/SHOTA.kvx', parts={'pump': (0, 99, 40, 56, 4, 8)}, grip=(15, 8), shell=True),	# the pump: its wooden forend
 'ssg':      dict(vox='Voxels/Vanilla/SGN2A.kvx', parts={'barrels': (0, 99, 25, 99, 0, 99)}, grip=(16, 8), shell=True, shells=(25, 2)),
 'chaingun': dict(vox='Voxels/Vanilla/MGUNA.kvx', parts={'mag': (0, 99, 15, 24, 0, 8), 'bolt': (0, 99, 25, 28, 0, 1), 'barrels': (0, 99, 29, 99, 0, 9)}, grip=(6, 12)),
 'rocket':   dict(vox='Voxels/Vanilla/LAUNA.kvx', parts={'cylinder': (0, 99, 28, 44, 5, 11)}, grip=(15, 12), rockets=(120.0, 44, 8)),	# the ribbed drum; its rockets
 'plasma':   dict(vox='Voxels/Vanilla/PLASA.kvx', parts={'mag': (0, 99, 25, 38, 2, 11), 'bolt': (0, 99, 12, 16, 0, 2)}, grip=(9, 11)),
 'bfg':      dict(vox='Voxels/Vanilla/BFUGA.kvx', parts={'mag': (0, 99, 38, 52, 25, 34)}, grip=(25, 30)),	# the cell block under the barrel
 # the rest of Caleb's and Bloom's own: no model of their own, so this is their model in both looks
 'singleshot':  dict(vox='Voxels/SBSSA.kvx', parts={'barrels': (0, 99, 25, 99, 0, 99)}, grip=(7, 10), shell=True),
 'spraycan':    dict(vox='Voxels/SPRYA.kvx', parts={}, grip=(6, 20)),
 'lifeleech':   dict(vox='Voxels/LLSPA.kvx', parts={}, grip=(36, 9), turn='zfwd'),
 # the pickup is the tank and the wand side by side: only the wand is held (keep: x0 x1 y0 y1 z0 z1 of the voxel, owner to confirm)
 'flamer':      dict(vox='Voxels/PMAWA.kvx', parts={'mag': (0, 99, 25, 35, 24, 28)}, grip=(22, 27), keep=(14, 99, 0, 99, 16, 99)),	# the fuel tank
 'frostgun':    dict(vox='Voxels/FROSA.kvx', parts={'mag': (0, 99, 25, 35, 3, 6)}, grip=(11, 10)),	# the coolant cells
 'teslacannon': dict(vox='Voxels/TEDWA.kvx', parts={'mag': (0, 99, 1, 9, 3, 7)}, grip=(12, 10)),	# the battery in the stock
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
    if g.get('keep'):		# only part of the pickup is the weapon in the hand
        x0, x1, y0, y1, z0, z1 = g['keep']; col = {p: c for p, c in col.items() if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1}
    if g.get('turn') == 'zfwd':		# KVX z (down) becomes along the gun, its top (z = 0) at the muzzle; KVX y becomes down
        col = {(x, zs - 1 - z, y): c for (x, y, z), c in col.items()}; ys, zs = zs, ys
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
    # main cubes from voxel coordinates (as m.vox_px below), and per centimetre of the real gun
    vx = lambda vy: vy * UP / 4.0
    vz = lambda v: (zs - 1 - v * UP + 0.5) / 4.0
    if g.get('flare'):		# the Flare Gun's flare to hold (12-gauge size: 7 x 2.4 cm), red hull and brass head, by the stock
        cm = ys / 4.0 / g['flare']; m.part = 'flare'; top = zs / 4.0 + 1.5 * cm
        m.cyl(0.5 * cm, 7.5 * cm, 0.0, top, 1.2 * cm, (170, 30, 26), size=0.25, edge=0.25)
        m.cyl(0.3 * cm, 1.5 * cm, 0.0, top, 1.3 * cm, (200, 160, 70), size=0.25, edge=0.25)
    if g.get('rockets'):	# the Rocket Launcher: a rocket to hold, and the noses of the seven loaded ones in the drum's front
        L, dy, dz = g['rockets']; cm = ys / 4.0 / L
        olive, nose, steel = (96, 100, 60), (150, 40, 30), (110, 110, 116)		# Doom's rocket: olive body, red nose
        m.part = 'rocket'; top = zs / 4.0 + 4.0 * cm
        m.cyl(1.0 * cm, 15.0 * cm, 0.0, top, 2.5 * cm, olive, size=0.25, edge=0.25)
        m.cyl(15.0 * cm, 20.0 * cm, 0.0, top, 2.5 * cm, nose, r1=0.6 * cm, size=0.25, edge=0.25)
        m.cyl(0.0, 1.0 * cm, 0.0, top, 2.0 * cm, steel, size=0.25, edge=0.25)
        m.part = 'rockets'; cx, cz = vx(dy), vz(dz)
        for i in range(7):
            a = 2 * math.pi * i / 7; ry, rz = 3.2 * cm * math.cos(a), 3.2 * cm * math.sin(a)
            m.cyl(cx - 1.0 * cm, cx + 3.0 * cm, ry, cz + rz, 1.4 * cm, nose, r1=0.4 * cm, size=0.25, edge=0.25)
    joined = forge_sprite.join_blocks(m)
    m.vox_px = lambda vy, vz, zs=zs: (vy * UP / 4.0, 0.0, (zs - 1 - vz * UP + 0.5) / 4.0)
    m.notes.append('%s: %d x %d x %d voxels, %d filled, %d blocks joined' % (g['vox'], xs, ys, zs, len(filled), joined))
    return m


def pitchfork_model():
    """The Pitchfork: Blood has no side view of it (only its first-person sprite, sprites/Weapons/Pitchfork/PITCA0), so this is
    ours, from that sprite: a wooden shaft thickening toward the head, an iron socket, a crossbar and four rusted tines, in
    the sprite's own colours. Units: one main cube a centimetre before the build scales it to its length."""
    m = forge.Model('pitchfork')
    wood, wood2, dark = (103, 59, 38), (124, 84, 55), (46, 20, 14)
    rust, rust2, edge = (90, 41, 22), (70, 30, 16), (136, 102, 76)
    m.part = 'body'
    m.cyl(0.0, 80.0, 0.0, 0.0, 1.5, wood, r1=2.1, size=0.25, edge=0.25)		# the shaft
    for x in (6.0, 30.0, 55.0): m.cyl(x, x + 1.0, 0.0, 0.0, 1.6 + x / 200.0, wood2, size=0.25, edge=0.25)	# worn bands
    m.cyl(-0.6, 0.0, 0.0, 0.0, 1.5, dark, size=0.25, edge=0.25)		# the butt
    m.cyl(80.0, 86.0, 0.0, 0.0, 2.2, rust2, r1=1.4, size=0.25, edge=0.25)		# the socket
    m.cyl(-9.5, 9.5, 86.5, 0.0, 0.8, rust, axis='y', size=0.25, edge=0.25)	# the crossbar
    for y in (-9.0, -3.0, 3.0, 9.0):
        m.cyl(86.0, 114.0, y, 0.0, 0.65, rust, r1=0.2, size=0.25, edge=0.25)	# a tine
        m.cyl(86.0, 112.0, y, 0.45, 0.25, edge, r1=0.1, size=0.25, edge=0.25)	# its worn top edge
    forge_sprite.join_blocks(m)
    m.vox_px = lambda a, b: (25.0, 0.0, 0.0)		# held a third of the way up the shaft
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
    only = [k for k in os.environ.get('ONLY', '').split(',') if k]		# ONLY=rocket,bfg: remake just these
    if only: info = json.load(open(os.path.join(OUT, 'cube_parts.json')))
    for key, g in GUNS.items():
        if only and key not in only: continue
        if g.get('obj'):	# a real-world gun (owner): our model's shape, the parent's colours for it
            # painted from Bloom's own voxel: its side view is the sprite, the model's texture only shades it
            m = meshcube.model(forge, forge_sprite.join_blocks, os.path.join(REPO, 'out', 'tree', 'models', 'rsqbm', key), key,
                               paint=meshcube.SpritePaint(voxel_side(key, read_vox(g['vox']))))
            m.vox_px = lambda a, b: (0.0, 0.0, 0.0); g['grip'] = (0, 0)	# the grip is the model's origin
        elif g.get('forge') == 'pitchfork':
            m = pitchfork_model()
        else:
            m = voxel_model(key, g)
        t, nf = write(key, m)
        pts = np.array([c for f in m.faces() for c in f[1]]); lo, hi = pts.min(0), pts.max(0)
        gx, gy, gz = m.vox_px(*g['grip'])
        info[key] = dict(parts=t, faces=nf, grip_frac=((gx - lo[0]) / (hi[0] - lo[0]), (gz - lo[2]) / (hi[0] - lo[0])))
    json.dump(info, open(os.path.join(OUT, 'cube_parts.json'), 'w'), indent=1)


if __name__ == '__main__': main()
