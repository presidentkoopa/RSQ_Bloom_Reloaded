#!/usr/bin/env python3
"""build.py: RSQ Bloom Reloaded, from the gun table (tools/lib/guns.py), the meshes (meshes/) and the hand-kept
source (src/) to the pack tree in out/tree, then the audits, then (with --pk3) pk3/RSQ_Bloom_Reloaded_<ver>.pk3.

    python3 tools/build.py            build out/tree and run the audits
    python3 tools/build.py --pk3      the same, then write the pk3 (only when the audits pass)

Generated, never patched: the part meshes (models/rsqbm/<gun>/*.obj), the off hand's held parts (*_h.obj), the gun classes
and their off-hand copies (zscript/rsqbm/guns.zs), MODELDEF, CVARINFO, MENUDEF, KEYCONF, SNDINFO, the tooltip texts.
Needs: RSQ_UBQ (the series repo, for tools/rsmenu), RSFX (RS CombatFX, for the set's own few sounds), and for the
sound audit BLOOM_PARENT (BloomFINALVERSION.pk3)."""
import os, sys, re, shutil, json, zipfile, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'lib'))
import mesh, guns, holds, looks, lookmerge, subprocess
from guns import G, ORDER, MESH
CUBE = '--look' in sys.argv and sys.argv[sys.argv.index('--look') + 1] == 'cube'
if CUBE:
    MESH = guns.MESH = guns.cube_mesh(); guns.SKIN = {}; guns.BODY_SKIN = {}
VERSION = '0.1'
CUBE_PRE = 'RX'		# cube-look sprite names: RX + the gun's two letters (no sprite of the parent's starts RX)
OUT = os.path.join(REPO, 'out', 'tree_cube' if CUBE else 'tree'); SRC = os.path.join(REPO, 'src')
HUB = os.environ.get('RSQ_UBQ', '/home/claude/rsq_ubqseries')
RSFX = os.environ.get('RSFX', '/home/claude/rs_combatfx')
PARENT = os.environ.get('BLOOM_PARENT', '/mnt/user-data/uploads/BloomBloodyHell/BloomFINALVERSION.pk3')
CALEB = ''
MD = 'models/rsqbm/'
NOTES = []
def note(s): NOTES.append(s); print(s)
def wr(rel, txt, enc='utf-8'):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding=enc).write(txt)
def v3(p): return '(%.4f, %.4f, %.4f)' % (p[0] / 100.0, p[1] / 100.0, p[2] / 100.0)	# cm -> metres

# ---------------------------------------------------------------------------------------------------------------------
# 1. meshes: the parts, in the gun frame
# ---------------------------------------------------------------------------------------------------------------------
def parts_of(key):
    """{'body': [surfaces], part: [surfaces]} in the gun frame (cm)"""
    spec = MESH[key]; S = mesh.to_gun(mesh.normalise(spec), spec['grip'])
    used = set(i for l in spec['parts'].values() for i in l)
    P = {'body': [s for s in S if s['index'] not in used]}
    for name, idx in spec['parts'].items(): P[name] = [dict(s) for s in S if s['index'] in idx]
    if key in guns.BODY_SKIN:		# a surface that is also a part stays in the body with its plain skin
        for i in guns.BODY_SKIN[key]: P['body'] += [dict(s, plain=True) for s in S if s['index'] == i]
    return P

def skin_name(key, s):
    if s.get('plain'): return guns.BODY_SKIN[key][s['index']]
    t = guns.SKIN.get(key, {})
    sh = s['shader'] if s['shader'] and os.path.isfile(os.path.join(os.path.dirname(MESH[key]['src']), s['shader'])) else None
    return t.get(s['index']) or sh or t.get(None)

def build_meshes():
    ALL = {}
    for key in ORDER:
        P = parts_of(key); ALL[key] = P; d = os.path.join(OUT, MD, key); os.makedirs(d, exist_ok=True)
        skins = set()
        for name, surfs in P.items():
            if not surfs: raise SystemExit('%s: part %s has no surface' % (key, name))
            mesh.write_obj(os.path.join(d, name + '.obj'), surfs, lambda s: skin_name(key, s))
            skins |= set(skin_name(key, s) for s in surfs)
        for sk in sorted(skins):
            if sk == 'RSQBMSCP': continue		# the scope's camera texture (ANIMDEFS.rsqbm)
            src = os.path.join(os.path.dirname(MESH[key]['src']), sk)
            if not os.path.isfile(src): raise SystemExit('%s: no texture %s' % (key, src))
            if CUBE: shutil.copyfile(src, os.path.join(d, sk))
            else: looks.retexture(key, sk, src, os.path.join(d, sk))
        lo, hi = mesh.box([s for l in P.values() for s in l])
        note('mesh %-11s %5.1f x %4.1f x %4.1f cm  parts %s' % (key, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], ' '.join(sorted(P))))
    return ALL

# ---------------------------------------------------------------------------------------------------------------------
# 2. the rig numbers, measured on the parts (cm, gun frame; written as metres)
# ---------------------------------------------------------------------------------------------------------------------
def ends(V, axis, band=1.5):
    """the middles of a part's two ends along an axis"""
    a = np.array(axis, float); a /= np.linalg.norm(a); s = V @ a
    return V[s > s.max() - band].mean(0), V[s < s.min() + band].mean(0)

def measure(key, P):
    g = G[key]; R = {}; pts = lambda n: mesh.pts(P[n])
    A = np.concatenate([pts(n) for n in P if n not in ('shell',)])
    tip = A[A[:, 0] > A[:, 0].max() - 0.5]
    R['muzzle'] = np.array([A[:, 0].max(), (tip[:, 1].min() + tip[:, 1].max()) / 2, (tip[:, 2].min() + tip[:, 2].max()) / 2])
    if g.get('extra', (None, None))[1] == 'X_SPIN':	# the barrels turn on their own axis
        Sp = pts(g['extra'][0]); R['spin'] = np.array([Sp[:, 0].min(), (Sp[:, 1].min() + Sp[:, 1].max()) / 2, (Sp[:, 2].min() + Sp[:, 2].max()) / 2])
    if key == 'cannon': R['muzzle'][1:] = [0.0, (A[:, 2].min() + A[:, 2].max()) / 2]
    if g.get('muzzle_top'): R['muzzle'] = np.array([A[:, 0].max(), 0.0, A[:, 2].max() - 1.0])	# a nozzle on top (the Spray Can)
    if g['kind'] == 'mag':
        # a magazine under the gun goes in upward; one on top goes in downward
        M = pts('mag'); body = pts('body'); up = M[:, 2].mean() < body[:, 2].mean() or g.get('mag_up')
        top, bot = ends(M, (0, 0, 1))
        if up: top[2] = M[:, 2].max(); bot[2] = M[:, 2].min()
        else: top, bot = bot, top; top[2] = M[:, 2].min(); bot[2] = M[:, 2].max()
        rail = np.array([0.0, 0.0, 1.0 if up else -1.0])
        if np.linalg.norm((top - bot)[:2]) > 0.4 * abs(top[2] - bot[2]):	# a tank, cell or housing that is not one straight stick: straight into its seat
            c = (M.min(0) + M.max(0)) / 2; top[:2] = c[:2]; bot[:2] = c[:2]
        R.update(magtop=top, magbot=bot, maggrab=bot + rail * min(6.0, abs(top[2] - bot[2]) * 0.4), rail=rail)
        if g.get('action') != 'A_NONE':		# a tank, cell or battery has nothing to rack
            Bt = pts('bolt'); side = Bt[np.abs(Bt[:, 1]) > np.abs(Bt[:, 1]).max() - 1.0]
            R['boltgrab'] = side.mean(0)
            c = Bt.mean(0)
            near = body[(np.abs(body[:, 0] - c[0]) < 5) & (np.abs(body[:, 2] - c[2]) < 3)]
            R['eject'] = np.array([c[0], (near[:, 1].min() if len(near) else -2.5) - 0.3, c[2]])
    if g['kind'] == 'muzzle':
        # one round at a time in at the muzzle, along the bore: the port a round's radius inside the mouth
        Bl = pts(g['held']); r = (Bl[:, 0].max() - Bl[:, 0].min()) / 2
        R.update(port=R['muzzle'] - np.array([r, 0.0, 0.0]))
    if g['kind'] == 'cylinder':
        C = pts('cylinder'); lo, hi = C.min(0), C.max(0); c = (lo + hi) / 2
        R.update(port=np.array([lo[0], c[1], c[2]]), grab=c)
    if g['kind'] == 'break':
        Bz = np.concatenate([s['xyz'] for s in P['barrels']]); lo, hi = Bz.min(0), Bz.max(0)
        zc = (lo[2] + hi[2]) / 2
        L = hi[0] - lo[0]		# a short barrel (the Flare Gun's) is grabbed near its muzzle and hinges near its breech
        R.update(port=np.array([lo[0], 0.0, zc]), grab=np.array([lo[0] + min(20.0, L - 2.0), 0.0, zc]), hinge=np.array([lo[0] + min(6.0, 0.3 * L), 0.0, lo[2] - 1.0]))
    if g['kind'] == 'pump':
        # all from our mesh (owner: the old RS VR Weapons cards are not to be trusted). Grip at the origin, cm.
        Pm = pts('pump'); body = pts('body'); R['grab'] = Pm.mean(0)
        plo, phi = Pm.min(0), Pm.max(0)
        # the pump slides back until it meets the receiver: the body's nearest point behind it, in the pump's own band
        band = body[(body[:, 0] < plo[0]) & (np.abs(body[:, 1]) <= max(abs(plo[1]), abs(phi[1]))) & (body[:, 2] >= plo[2]) & (body[:, 2] <= phi[2])]
        front = band[:, 0].max() if len(band) else plo[0] - 8.0
        gap = plo[0] - front
        # a forend that butts up to the receiver slides back along the tube under it, as on a real pump gun
        R['travel'] = gap if gap >= 6.0 else min(12.0, 0.5 * (phi[0] - plo[0]))
        # the side ejection port: the receiver (between the grip and where the pump stops, above the pump's line) on the
        # right side (-y), in its middle along and in the middle of its height
        rec = body[(body[:, 0] > 0) & (body[:, 0] < front) & (body[:, 2] > phi[2])]
        if not len(rec): rec = body[(body[:, 0] > 0) & (body[:, 0] < front)]
        x = (rec[:, 0].min() + rec[:, 0].max()) / 2; near = rec[np.abs(rec[:, 0] - x) < 2.0]
        R['port'] = np.array([x, near[:, 1].min() - 0.3, (near[:, 2].min() + near[:, 2].max()) / 2])
        note('pump %-9s grab %s travel %.1f cm, side port %s (cm, from the mesh)' % (key, R['grab'].round(1), R['travel'], R['port'].round(1)))
    if key == 'railbow':
        sc = np.concatenate([s['xyz'] for s in P['body'] if s['index'] == 3]); lo, hi = sc.min(0), sc.max(0)
        R['scope'] = np.array([hi[0] + 1.0, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2])
    return R

# ---------------------------------------------------------------------------------------------------------------------
# 3. the off hand's held parts
# ---------------------------------------------------------------------------------------------------------------------
def build_holds(ALL, RIG):
    holds.R = os.path.join(OUT, MD) + '/'
    H = {}
    for key in ORDER:
        g = G[key]
        if 'held' not in g: continue
        part = g['held']; R = RIG[key]
        if g['kind'] == 'mag':
            top = R['magtop'] / 100.0; rail = R['rail']
            h = holds.seat(key, part, 'mag', top, rail, g['hold'])
            h['mouth'], h['seat'], s1, s0 = holds.mouth_and_seat(key, g['cls'], top, rail, 0.08, h)
            note('hold %-11s %s: mouth %.1f cm, seats %.1f cm from home, controllers then %.1f cm apart' % (key, g['hold'], h['mouth'] * 100, h['seat'] * 100, s1))
        else:
            h = holds.seat(key, part, 'round', None, None, g['hold']); h['mouth'] = h['seat'] = 0.0
            note('hold %-11s %s: %s %.1f cm long' % (key, g['hold'], part, h['len']))
        H[key] = h
        # the loose magazine in the world: origin at its bottom middle
        if g['kind'] == 'mag':
            L = open(os.path.join(OUT, MD, key, part + '.obj')).read().split('\n')
            V = np.array([[float(x) for x in l.split()[1:4]] for l in L if l.startswith('v ')])
            c = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, V[:, 1].min(), (V[:, 2].min() + V[:, 2].max()) / 2]); out = []
            for l in L:
                if l.startswith('v '):
                    p = [float(x) for x in l.split()[1:4]]; out.append('v %.6f %.6f %.6f' % (p[0] - c[0], p[1] - c[1], p[2] - c[2]))
                else: out.append(l)
            open(os.path.join(OUT, MD, key, part + '_w.obj'), 'w').write('\n'.join(out))
    return H

# ---------------------------------------------------------------------------------------------------------------------
# 4. the gun classes
# ---------------------------------------------------------------------------------------------------------------------
OFF = '{ Default { +Weapon.OFFHANDWEAPON; +Weapon.CHEATNOTWEAPON; +Weapon.NOAUTOSWITCHTO; +Weapon.NO_AUTO_SWITCH; Weapon.SelectionOrder 99999; Weapon.SlotNumber -1; Inventory.PickupMessage ""; } }'
def zname(n): return "'%s'" % n if n else "'None'"
def frames(key):
    """sprite frame -> part: A body, B magazine, C action, D extra, E the loose round in the off hand"""
    g = G[key]; f = {}
    if g['kind'] == 'mag': f['B'] = 'mag'; f.update({'C': 'bolt'} if g.get('action') != 'A_NONE' else {})
    if g['kind'] == 'cylinder': f['C'] = 'cylinder'; f['E'] = g['held']
    if g['kind'] == 'break': f['C'] = 'barrels'; f['E'] = g['held']
    if g['kind'] == 'muzzle': f['E'] = g['held']
    if g['kind'] == 'pump': f['C'] = 'pump'; f['E'] = g['held']
    if 'extra' in g: f['D'] = g['extra'][0]
    return f

def gun_class(key, R, h):
    g = G[key]; s = g['snd']; L = []
    d = ['Weapon.SlotNumber %d;' % g['slot'], 'Weapon.SelectionOrder %d;' % g['order'], 'Inventory.PickupMessage "%s";' % g['msg'], 'Tag "%s";' % g['tag']]
    if g['obit']: d.append('Obituary "%s";' % g['obit'].replace('"', '\\"'))
    if 'bullets' in g: d.append('Decal "BulletChip";')
    # RSQ Wheel (owner, 2026-12-17: every weapon on the Wheel): its card is the class's AltHUDIcon / Icon or its Spawn frame;
    # ours spawn on TNT1 and draw their model at run time, so each names the parent's own pickup art as its Icon
    icon = g.get('icon') or ((g['floor'] + 'A0') if g.get('floor') else None)
    if icon: d.append('Inventory.Icon "%s";' % icon)
    if g['flags']: d.append(g['flags'])
    L.append('// Bloom\'s %s' % g['parent'])
    L.append('class %s : %s\n{\n\tDefault { %s }\n\toverride void SetupRig()\n\t{' % (g['cls'], g.get('base', 'RSQBM_Gun'), ' '.join(d)))
    a = lambda t: L.append('\t\t' + t)
    a("RigAmmo(%s, %s, %s, '%s', %d);" % (zname(g['parent']), zname(g['reserve']), zname(g['loaded']), g['spr'], g['cap']))
    if g['kind'] == 'mag':
        a('RigMag(%s, (%g, %g, %g), 0.08, %s, %s);' % (v3(R['magtop']), *R['rail'], v3(R['maggrab']), v3(R['magbot'])))	# rail: a direction, not cm
        if g.get('action') == 'A_NONE':		# a tank, cell or battery: out and in, nothing to rack
            a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['magout'], s['magin'], s['magin'], s['magin'], s['magin']))
        else:
            a('RigAction(%s, %s, (-1, 0, 0), %.3f);%s' % (g.get('action', 'A_CLOSED'), v3(R['boltgrab']), g['bolt_travel'] / 100.0, ' rLockBack = true;' if g.get('lock_back') else ''))
            a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['magout'], s['magin'], s['back'], s['fwd'], s['magin']))
            a('rEject = %s; rEjectMode = 1;' % v3(R['eject']))
    elif g['kind'] == 'cylinder':
        a('RigPort(%s, %s, %d, true);' % (v3(R['port']), v3(R['port']), g['per_load']))
        a('RigAction(A_BREAK, %s, (0, 1, 0), 0.040);	// the cylinder swings out to the left' % v3(R['grab']))
        a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['open'], s['close'], s['open'], s['close'], s['load']))
        a("rBreakCase = '%s'; sEject = \"%s\";" % (g['break_case'], s['eject']))
    elif g['kind'] == 'break':
        a('RigPort(%s, %s, %d, true);' % (v3(R['port']), v3(R['port']), g['per_load']))
        a('RigAction(A_BREAK, %s, (0, 0, -1), 0.0);' % v3(R['grab']))
        a('rHinge = %s; rHingeRot = (0, -30, 0);	// the barrels drop on the hinge' % v3(R['hinge']))
        a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['open'], s['close'], s['open'], s['close'], s['load']))
        a("rBreakCase = '%s'; sEject = \"%s\";" % (g['break_case'], s['eject']))
    elif g['kind'] == 'pump':
        # shells one at a time into the port with the action open; the pump: back to eject, forward to chamber (Brutal Wolf's trench gun's way)
        a('RigPort(%s, %s, %d, true);' % (v3(R['port']), v3(R['port']), g['per_load']))
        a('RigAction(A_MANUAL, %s, (-1, 0, 0), %.4f);	// the pump: back, then forward' % (v3(R['grab']), R['travel'] / 100.0))
        a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['load'], s['load'], s['back'], s['fwd'], s['load']))
        a('rEject = %s; rEjectMode = 1;	// the empty out of the side port' % v3(R['port']))
    elif g['kind'] == 'muzzle':
        # one at a time into the muzzle, nothing to open (what is loaded shows in the bore)
        a('RigPort(%s, %s, %d, false);	// the muzzle' % (v3(R['port']), v3(R['port']), g['per_load']))
        a('RigSounds("%s", "%s", "%s", "%s", "%s");' % (s['load'], s['load'], s['load'], s['load'], s['load']))
    else:
        a('rFeed = F_DIRECT;')
    if 'bullets' in g:
        b = g['bullets']
        a("RigBullets(\"%s\", %s, %s, %d, %d, '%s', %d, %s, %s);" % (b[0], b[1], b[2], b[3], b[4], g.get('puff', 'BulletPuff'), g['tics'], 'true' if g['auto'] else 'false', zname(g.get('casing'))))
        if g.get('case_flat'): a("rCaseFlat = '%s';" % g['case_flat'])
    elif 'missile' in g:
        a("RigMissile(\"%s\", '%s', %d, %s);" % (g['missile'][0], g['missile'][1], g['tics'], 'true' if g['auto'] else 'false'))
    elif 'rail' in g:
        a('rRail = true; sFire = "%s"; rDamage = %d; rTics = %d; rAuto = false; rTracer = false;' % (g['rail'][0], g['rail'][1], g['tics']))
    if 'alt' in g:
        a('rAlt = %s;%s' % (g['alt'][0], ''.join(' %s = %s;' % kv for kv in g['alt'][1].items())))
    if 'more' in g: a(' '.join('%s = %s;' % kv for kv in g['more'].items()))
    if 'extra' in g: a('rExtra = %s;%s' % (g['extra'][1], ' rExtraRides = true;' if g['kind'] in ('cylinder', 'break') else ''))
    if 'spin' in R: a('rSpinPivot = %s;' % v3(R['spin']))
    if 'scope' in R: a('rScope = %s;' % v3(R['scope']))
    a('rMuzzle = %s;' % v3(R['muzzle']))
    a('rKick = %.3f; rBuzz = %.2f; rBuzzTics = %d; rBuzzBoth = %s;' % (g['kick'], g['buzz'][0], g['buzz'][1], 'true' if g['buzz'][2] else 'false'))
    a('sDraw = "%s";' % s['draw'])
    if g.get('floor'): a("rFloorSpr = '%s';	// on the floor: Bloom's own pickup voxel" % g['floor'])
    if h is not None:
        a('rHoldFrame = %d; rHeldTop = (%.4f, %.4f, %.4f); rHeldAxis = (%.4f, %.4f, %.4f); rHeldGrip = (%.4f, %.4f, %.4f); rMagMouth = %.4f; rMagSeat = %.4f;'
          % (ord(h['letter']) - 65, *h['top'], *h['axis'], *h['grip'], h['mouth'], h['seat']))
    L.append('\t}\n}')
    L.append('class RSQBM_Off_%s : %s %s' % (g['cls'][6:], g['cls'], OFF))
    return '\n'.join(L) + '\n'

def build_zscript(RIG, H):
    L = ['// GENERATED by tools/build.py from tools/lib/guns.py. Do not edit: change the table and rebuild.',
         '// Every number of the attack (damage, spread, pellets, projectile, fire time, sound) is Bloom\'s own',
         '// (Actors/Blood_Weapons.txt, Actors/Doom_Weapons.txt); the rig numbers are measured on the meshes (gun frame: metres, x forward,',
         '// y left, z up, origin at the grip).', '']
    for key in ORDER: L.append(gun_class(key, RIG[key], H.get(key)))
    pairs = [(G[k]['parent'], G[k]['cls']) for k in ORDER] + [(a, G[k]['cls']) for k in ORDER for a in G[k].get('also', [])]
    L += ['// Bloom\'s weapon (and its Guns Akimbo twin) -> the VR gun that takes its place (handler.zs)', 'class RSQBM_Table abstract', '{',
          '\tstatic clearscope int Count() { return %d; }' % len(pairs), '\tstatic clearscope String From(int i)', '\t{', '\t\tswitch (i)', '\t\t{']
    L += ['\t\tcase %d: return "%s";' % (i, p[0]) for i, p in enumerate(pairs)] + ['\t\t}', '\t\treturn "";', '\t}', '\tstatic clearscope String To(int i)', '\t{', '\t\tswitch (i)', '\t\t{']
    L += ['\t\tcase %d: return "%s";' % (i, p[1]) for i, p in enumerate(pairs)] + ['\t\t}', '\t\treturn "";', '\t}', '}', '']
    # the hold, port and muzzle rows are in each gun's SetupRig: the engine's hooks for the old per-sprite tables are empty
    L += ['extend class RSQBM_Gun', '{', '\tvoid ApplyHold() {}', '\tvoid ApplyPort() {}', '\tvoid ApplyMuzzle() {}', '}', '']
    wr('zscript/rsqbm/guns.zs', '\n'.join(L))
    inc = ['util', 'gun', 'special', 'swing', 'hands', 'drop', 'handler', 'rounds', 'shotfx', 'ballistics', 'melee', 'guns', 'dual', 'ubq', 'hud', 'fx', 'rsmenu']
    for f in inc:
        if f in ('guns', 'rsmenu'): continue
        shutil.copyfile(os.path.join(SRC, 'zscript/rsqbm', f + '.zs'), os.path.join(OUT, 'zscript/rsqbm', f + '.zs'))
    wr('zscript.txt', 'version "4.14"\n\n// RSQ Bloom Reloaded %s (RSQBM) for QuestZDoom 17.3, on Bloom (final version)\n' % VERSION
       + ''.join('#include "zscript/rsqbm/%s.zs"\n' % f for f in inc))

# ---------------------------------------------------------------------------------------------------------------------
# 5. MODELDEF and the placeholder sprites
# ---------------------------------------------------------------------------------------------------------------------
HUD = '\tScale -100 100 100\n\tOffset 0 -30 -5\n'
WORLD = '\tScale 34 34 28.33\n'
HAND = '\tPath "models/rs_hands"\n\tModel 7 "%s"\n\tSkin 7 "fbx_hand.png"\n\tScale -1.0 1.0 1.0\n\tOffset 0.0 -24.0 -10.0\n'
def block(cls, key, models, scale, fr, extra=''):
    s = 'Model %s\n{\n\tPath "%s%s"\n' % (cls, MD, key)
    for i, m in enumerate(models): s += '\tModel %d "%s.obj"\n' % (i, m)
    s += scale + extra
    for spr, f, idx in fr: s += '\tFrameIndex %s %s %d 0\n' % (spr, f, idx)
    return s + '}\n'

def build_modeldef(PICK):
    out = ['// RSQ Bloom Reloaded: GENERATED by tools/build.py.',
           '// Gun meshes are metre-scale OBJs with the origin at the grip. HUD: Scale -100 = one OBJ unit is one metre in the',
           '// controller space, not mirrored; Offset cancels the engine\'s built-in (0, 5, 30) cm shift so the grip sits on the',
           '// controller. One part per block: a block draws every model it lists on each of its frames.', '']
    out.append('// the off hand, free: A open, B fist, C pinch')
    out.append('Model RSQ_Hands\n{\n' + HAND % 'fbx_oh_free_R.md3' + ''.join('\tFrameIndex RQWH %s 7 %d\n' % (c, i) for i, c in enumerate('ABC')) + '}\n')
    out.append('// the off hand, holding: one frame per kind of part (BD22 VR\'s hold frames, tools/lib/holdref.json)')
    out.append('Model RSQ_Hands\n{\n' + HAND % 'fbx_oh_hold_R.md3' + ''.join('\tFrameIndex RQWF %s 7 %d\n' % (chr(65 + i), i) for i in range(25)) + '}\n')
    out.append('// bare hands: the gun hand as a fist (BD22 VR\'s hand)')
    out.append('Model RSQBM_Fists\n{\n' + HAND % 'fbx_oh_free_R.md3' + '\tFrameIndex RQFS A 7 1\n}\n')
    sprites = ['RQWH' + c for c in 'ABC'] + ['RQFS' + c for c in 'ABCDEF'] + ['RQWF' + chr(65 + i) for i in range(25)] + ['QDBR' + c for c in 'ABCDEFGHIJKL']
    for key in ORDER:
        g = G[key]; spr = g['spr']; fr = frames(key); off = 'RSQBM_Off_' + g['cls'][6:]
        out.append('// ' + key)
        for cls in (g['cls'], off):
            out.append(block(cls, key, ['body'], HUD, [(spr, 'A', 0)]))
            for f in 'BCD':
                if f in fr: out.append(block(cls, key, [fr[f]], HUD, [(spr, f, 0)]))
        # on the floor: Bloom's own pickup voxel (rFloorSpr), else the gun mesh on frame F
        if not g.get('floor'): out.append(block(g['cls'], key, ['body'], WORLD, [(spr, 'F', 0)], '\tUSEACTORPITCH\n'))
        for f in 'BE':
            if f in fr: out.append(block('RSQ_Hands', key, [fr[f] + '_h'], HUD, [(spr, f, 0)]))
        if 'B' in fr: out.append(block('RSQBM_DropMag', key, [fr['B'] + '_w'], WORLD, [(spr, 'B', 0)], '\tUSEACTORPITCH\n\tUSEACTORROLL\n'))
        sprites += [spr + c for c in 'ABCDEF']
    out.append('// debris chips for the ballistics (BD22 VR): A-D chips, E-H chunks, I-L clods')
    for i, (m, sk) in enumerate([('chip%d' % k, 'debris_grey.png') for k in (1, 2, 3, 4)] + [('chunk%d' % k, 'debris_brick.png') for k in (1, 2, 3, 4)] + [('clod%d' % k, 'debris_dirt.png') for k in (1, 2, 3, 4)]):
        out.append('Model RSQBM_Debris\n{\n\tPath "models/rsqbm/debris"\n\tModel 0 "%s.md3"\n\tSkin 0 "%s"\n\tScale 1.6 1.6 1.6\n\tUSEACTORPITCH\n\tFrameIndex QDBR %s 0 0\n}\n' % (m, sk, chr(65 + i)))
    wr('MODELDEF.rsqbm', '\n'.join(out))
    # the engine takes a MODELDEF sprite only if some actor's states name it: one actor names them all
    names = {}
    for n in sprites: names.setdefault(n[:4], []).append(n[4])
    wr('zscript/rsqbm/sprnames.zs', '// GENERATED by tools/build.py: every sprite MODELDEF hangs a model on, named in a state so the engine knows it.\n'
       'class RSQBM_SpriteNames : Actor\n{\n\tStates\n\t{\n\tSpawn:\n'
       + ''.join('\t\t%s %s 0;\n' % (k, ''.join(v)) for k, v in sorted(names.items())) + '\t\tStop;\n\t}\n}\n')
    zt = os.path.join(OUT, 'zscript.txt'); t = open(zt).read()
    if 'sprnames.zs' not in t: open(zt, 'w').write(t + '#include "zscript/rsqbm/sprnames.zs"\n')
    from PIL import Image
    os.makedirs(os.path.join(OUT, 'sprites/rsqbm'), exist_ok=True)
    for n in sprites:
        im = Image.new('RGBA', (4, 4), (0, 0, 0, 0)); im.putpixel((1, 1), (128, 128, 128, 255)); im.save(os.path.join(OUT, 'sprites/rsqbm/%s0.png' % n))

# ---------------------------------------------------------------------------------------------------------------------
# 6. the lumps
# ---------------------------------------------------------------------------------------------------------------------
TONES = ['As Drawn', 'Porcelain', 'Fair', 'Light', 'Olive', 'Tan', 'Medium Brown', 'Brown', 'Dark Brown', 'Deep Brown', 'Ebony', 'Undead Gray', 'Green', 'Blue', 'Purple', 'Demon Red', 'Gold', 'Black Glove']
def dual_cvar(key): return 'rsq_dual_' + G[key]['cls'][6:].lower()
def build_lumps():
    cv = ['// RSQ Bloom Reloaded. GENERATED by tools/build.py. The names BD22 VR Reloaded uses are used for the same settings.',
          'user bool  rsq_hands = true;				// the VR hands are drawn',
          'user int   rsqbm_look = 1;					// Gun Look (owner: Cube by default): 1 cubes from Bloom\'s own voxels, 0 the guns\' own models',
          'user int   rsq_hand_tone = 0;				// 0 as drawn, 1..17 (BD22 VR\'s tones)',
          'user bool  rsqbm_offhud = true;			// the off hand\'s gun: its ammunition on the HUD',
          'user int   rsr_reload = 1;					// VR Reloading: 1 by hand, 0 the Reload button does the whole reload',
          'user int   rsq_reload_gesture = 1;			// Reload Gesture: 0 Point Down, Shoot, 1 Flick Down',
          'user bool  rsq_flick = true;				// Dual Reload Gesture: the gesture with a gun in each hand',
          'user float rsq_offscreen_deg = 85;			// Point Down Angle, degrees under where you look (40..85)',
          'user int   rsr_pouch = 0;					// Magazine From: 0 anywhere, 1 low (hip)',
          'user int   rsr_rig_pouch = 1;				// with RSQ Tactical Rig: ammunition only from the rig\'s pouch',
          'user float rsqbm_pouchdrop = 0.35;			// hip pouch: metres below the eyes',
          'user int   rsr_shell_credit = 4;			// Shells Per Insert',
          'user bool  rsqbm_slide_auto = false;		// Auto Slide Release (series standard: off, the hand pulls the handle, slide or bolt after the gun ran dry)',
          'user bool  rsqbm_manual = true;			// Manual Bolt And Pump: the hand works the Shotgun\'s pump after each shot; off, it pumps itself',
          'user bool  rsqbm_nonstandard = false;		// (no non-standard reload in this set)',
          'nosave bool  sv_rsq_true_bullets = true;	// hitscans fly as real rounds (rounds.zs)',
          'nosave float sv_rsq_round_speed = 80.0;		// map units a tic (BD22 VR\'s default)',
          'nosave int   rsq_ballistics = 2;			// impacts: 0 Stock, 1 Low, 2 Max',
          'user bool  rsqbm_punch = true;				// VR Punching: a fast swing of a free hand or of the fists hits',
          'user bool  rsqbm_altfire = true;			// the secondary trigger: both barrels, the spike bomb, the scope',
          'user int   rsq_recoil = 1;					// firing kicks the gun in the hand',
          'user bool  rsqbm_eject = true;				// empty cases leave from each gun\'s own ejection port',
          'user bool  rsqbm_dual = true;				// the Dual button puts the gun\'s twin in the off hand',
          'server bool sv_rsqbm_dual_second = true;	// dual wield needs a second gun: picking up one you already carry gives it',
          'server bool sv_rsqbm_replace = true;		// Bloom\'s weapons become the VR guns']
    cv += ['user bool  %s = %s;' % (dual_cvar(k), 'true' if G[k].get('dual_default', True) else 'false') for k in ORDER]
    wr('CVARINFO.rsqbm', '\n'.join(cv) + '\n')
    wr('KEYCONF.rsqbm', '// RSQ Bloom Reloaded. GENERATED by tools/build.py.\n'
       '// Caleb and DoomDude give their slots by class name, so the VR guns are put in the same slots, beside Bloom\'s own (guns.SLOT_KEEP). A weaponsection\n'
       '// that already exists in the player\'s ini keeps the slots saved there, so this is a section of its own.\n'
       'weaponsection "RSQBM"\n'
       + ''.join('setslot %d %s\n' % (sl, ' '.join(['%s %s' % (G[k]['cls'], G[k]['parent']) for k in ORDER if G[k]['slot'] == sl] + guns.SLOT_KEEP.get(sl, []))) for sl in sorted(set(G[k]['slot'] for k in ORDER)))
       + 'alias rsqbm_dual "netevent rsqbm_dual"\naddkeysection "Bloom VR Weapons" RSQBMKeys\naddmenukey "Dual Wield" rsqbm_dual\n')
    wr('MAPINFO.rsqbm', 'GameInfo\n{\n\tAddEventHandlers = "RSQBM_Handler", "RSQBM_Rounds", "RSQBM_Ballistics", "RSQBM_Dual", "RSQBM_ShotFX", "RSQBM_HUD"\n}\n')
    wr('ANIMDEFS.rsqbm', '// a scope\'s camera picture (gun.zs ScopeTick): no Bloom gun has a scope yet\ncameratexture RSQBMSCP 256 256 fit 240 200\n')
    wr('RQBMSURF.txt', '// Surface materials for the ballistics, by texture name (walls / flats / any). None listed: every surface is concrete.\n')
    sn = ['// RSQ Bloom Reloaded. GENERATED by tools/build.py. The guns play Bloom\'s own sounds by name; these are the',
          '// few it has none for (RS CombatFX).']
    os.makedirs(os.path.join(OUT, 'sounds/rsqbm'), exist_ok=True)
    for name, rel in sorted(guns.SOUNDS.items()):
        cut = None
        if isinstance(rel, tuple): rel, t0, t1 = rel; cut = (t0, t1)	# a stretch of a longer sound
        src = os.path.join(RSFX, 'sounds', rel)
        if not os.path.isfile(src): raise SystemExit('no sound file %s' % src)
        dst = 'sounds/rsqbm/' + name.split('/')[1] + ('.ogg' if cut else os.path.splitext(rel)[1].lower())
        if cut: subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', str(cut[0]), '-to', str(cut[1]), '-c:a', 'libvorbis', '-q:a', '6', os.path.join(OUT, dst)])
        else: shutil.copyfile(src, os.path.join(OUT, dst))
        sn.append('%s "%s"' % (name, dst))
    wr('SNDINFO.rsqbm', '\n'.join(sn) + '\n')
    row = lambda tip, line: '\t// tip: %s\n\t%s\n' % (tip, line)
    m = ['// RSQ Bloom Reloaded options. GENERATED by tools/build.py. Laid out as BD22 VR Reloaded\'s own page (its sections,',
         '// order and row names where the two share a setting). Every row has a "// tip:" line for the series\' tooltip panel.',
         'AddOptionMenu "OptionsMenu"\n{\n\tSubmenu "Bloom VR Weapons", "RSQBM_Options"\n}',
         'OptionValue "RSQBM_Look"\n{\n\t1, "Cube"\n\t0, "Original"\n}', 'OptionValue "RSQBM_Pouch"\n{\n\t0, "Anywhere"\n\t1, "Low"\n}', 'OptionValue "RSQBM_Gesture"\n{\n\t0, "Point Down, Shoot"\n\t1, "Flick Down"\n}',
         'OptionValue "RSQBM_ShellCredit"\n{\n\t1, "1"\n\t2, "2"\n\t3, "3"\n\t4, "4"\n}', 'OptionValue "RSQBM_Ballistics"\n{\n\t0, "Stock"\n\t1, "Low"\n\t2, "Max"\n}',
         'OptionValue "RSQBM_HandTone"\n{\n' + ''.join('\t%d, "%s"\n' % (i, t) for i, t in enumerate(TONES)) + '}',
         'OptionMenu "RSQBM_Options"\n{\n\tClass "RSQBM_TipMenu"\n\tTitle "BLOOM VR WEAPONS"\n'
         + row('Shows your guns as their own models, or built from cubes like Bloom\'s own voxels.', 'Option "Gun Look", "rsqbm_look", "RSQBM_Look"')
         + row('Shows your VR hands on the controllers.', 'Option "VR Hands", "rsq_hands", "OnOff"')
         + row('Changes the color of your VR hands.', 'Option "Hand Skin Tone", "rsq_hand_tone", "RSQBM_HandTone"')
         + row('Shows the loaded rounds of the gun in your off hand on the HUD.', 'Option "Off-Hand Ammo", "rsqbm_offhud", "OnOff"')
         + '\tStaticText " "\n\tStaticText "Reloading", 1\n'
         + row('Reload by hand: drop the magazine, take a new one and push it in. Off, the Reload button reloads the gun for you.', 'Option "VR Reloading", "rsr_reload", "OnOff"')
         + row('The move that reloads a gun by gesture: point it down and pull its trigger, or flick it down.', 'Option "Reload Gesture", "rsq_reload_gesture", "RSQBM_Gesture"')
         + row('Where your off hand can take a fresh magazine: anywhere away from the gun, or low by your belt.', 'Option "Magazine From", "rsr_pouch", "RSQBM_Pouch"')
         + row('With the Tactical Rig loaded, every reload takes its ammo from the rig\'s pouch only.', 'Option "Rig Pouch Only", "rsr_rig_pouch", "OnOff"')
         + row('How many shells one push loads into the Over and Under.', 'Option "Shells Per Insert", "rsr_shell_credit", "RSQBM_ShellCredit"')
         + row('A fresh magazine makes the gun ready to fire. Off, you pull the bolt yourself.', 'Option "Auto Slide Release", "rsqbm_slide_auto", "OnOff"')
         + row('Work the Shotgun\'s pump with your off hand after each shot. Off, it pumps itself.', 'Option "Manual Pump", "rsqbm_manual", "OnOff"')
         + row('With a gun in each hand, the reload gesture reloads the gun that makes it.', 'Option "Dual Reload Gesture", "rsq_flick", "OnOff"')
         + '\tStaticText " "\n\tStaticText "Combat", 1\n'
         + row('Your shots fly as real bullets with glowing trails. Off gives Bloom\'s instant shots.', 'Option "True Bullets", "sv_rsq_true_bullets", "OnOff"')
         + row('Extra hit effects: chips, dust and sparks off what you hit. Stock is Bloom\'s own.', 'Option "Ballistics", "rsq_ballistics", "RSQBM_Ballistics"')
         + row('A real punch with a free hand or the fists lands a hit.', 'Option "VR Punching", "rsqbm_punch", "OnOff"')
         + '\tStaticText " "\n\tStaticText "Weapons", 1\n'
         + row('The second trigger fires both barrels, throws the spike bomb and switches the RailBow scope.', 'Option "Alt-Fires", "rsqbm_altfire", "OnOff"')
         + row('Each gun kicks back in your hand when it fires.', 'Option "Recoil", "rsq_recoil", "OnOff"')
         + row('Hold a gun with both hands to steady your aim.', 'Option "Two-Hand Grip", "vr_two_handed_weapons", "OnOff"')
         + '\tStaticText " "\n\tStaticText "Casings", 1\n'
         + row('Empty cases fly from each gun\'s ejection port.', 'Option "Cases From The Port", "rsqbm_eject", "OnOff"')
         + '\tStaticText " "\n' + row('Pick which guns you can hold one of in each hand.', 'Submenu "Dual Wield", "RSQBM_DualOptions"')
         + '\tStaticText " "\n' + row('Fine-tuning sliders.', 'Submenu "Test and Debug", "RSQBM_Debug"') + '}',
         'OptionMenu "RSQBM_DualOptions"\n{\n\tClass "RSQBM_TipMenu"\n\tTitle "DUAL WIELD"\n'
         + row('The Dual button puts your gun\'s twin in your other hand.', 'Option "Dual Wield", "rsqbm_dual", "OnOff"')
         + row('You must pick up a second gun before you can carry a pair.', 'Option "Needs A Second Gun", "sv_rsqbm_dual_second", "OnOff"')
         + '\tStaticText " "\n\tStaticText "Guns", 1\n'
         + ''.join(row('Lets you hold %s %s in each hand.' % ('an' if G[k]['dual'][0] in 'AO' else 'a', G[k]['dual']), 'Option "%s", "%s", "OnOff"' % (G[k]['dual'], dual_cvar(k))) for k in ORDER) + '}',
         '// Test and Debug takes no Class (the series: no tooltip panel there); the tips are kept for the README\'s table.',
         'OptionMenu "RSQBM_Debug"\n{\n\tClass "RSQBM_TipMenu"\n\tTitle "TEST AND DEBUG"\n\tStaticText "Reloading", 1\n'
         + row('How far below where you look a gun must point for Point Down, Shoot to reload instead of fire, in degrees.', 'Slider "Point Down Angle", "rsq_offscreen_deg", 40, 85, 1, 0')
         + row('How far below your eyes the low magazine spot sits, in meters.', 'Slider "Hip Pouch Depth", "rsqbm_pouchdrop", 0.15, 0.80, 0.05, 2')
         + '\tStaticText " "\n\tStaticText "Bullets", 1\n'
         + row('How fast your bullets fly. 80 is the standard.', 'Slider "True Bullet Speed", "sv_rsq_round_speed", 20, 400, 10, 0')
         + '\tStaticText " "\n\tStaticText "Debug", 1\n'
         + row('Bloom\'s weapons become the VR guns. Off keeps its own weapons.', 'Option "Replace Weapons", "sv_rsqbm_replace", "OnOff"') + '}', '']
    wr('MENUDEF.rsqbm', '\n\n'.join(m))
    for f in ('CREDITS.txt',):
        if os.path.isfile(os.path.join(REPO, f)): shutil.copyfile(os.path.join(REPO, f), os.path.join(OUT, f))
    # the tooltip panel: the series' own tools
    RSM = os.path.join(HUB, 'tools', 'rsmenu'); sys.path.insert(0, RSM)
    import menutool, rstips
    wr('zscript/rsqbm/rsmenu.zs', open(os.path.join(RSM, 'rsmenu_template.zs')).read().replace('@P@', 'RSQBM'))
    missing = rstips.build(OUT, menutool)[4]
    if missing: raise SystemExit('rows without a "// tip:" line: ' + ', '.join(missing))
    rstips.run(OUT, menutool)

def copy_static():
    for d in ('models/rs_hands', 'models/rsqbm/debris', 'models/rsqbm/fx', 'sprites/rsqbm_fx'):
        shutil.copytree(os.path.join(SRC, d), os.path.join(OUT, d), dirs_exist_ok=True)

# ---------------------------------------------------------------------------------------------------------------------
# 7. the audits
# ---------------------------------------------------------------------------------------------------------------------
def sndinfo_names(path):
    names = set()
    for l in open(path, errors='replace'):
        l = l.split('//')[0].strip()
        if not l: continue
        t = [x.strip('"') for x in re.findall(r'"[^"]*"|\S+', l)]
        k = t[0].lower()
        if k in ('$random', '$alias') and len(t) > 1: names.add(t[1].lower())
        elif not k.startswith('$') and len(t) >= 2: names.add(k)
    return names

DOOM = {'misc/w_pkup', 'misc/i_pkup', 'weapons/pistol', 'weapons/rocklx', 'weapons/chngun', 'weapons/shotgf', 'weapons/sshotf', 'weapons/sshoto', 'weapons/sshotc', 'weapons/sshotl', 'weapons/rocklf', 'weapons/plasmaf', 'weapons/bfgf'}		# Doom's own (the IWAD / the engine's SNDINFO)
def audit():
    bad = 0
    # sounds: every name the scripts and the table play
    ours = sndinfo_names(os.path.join(OUT, 'SNDINFO.rsqbm'))
    for l in open(os.path.join(OUT, 'SNDINFO.rsqbm')):
        m = re.match(r'(\S+) "([^"]+)"', l)
        if m and not os.path.isfile(os.path.join(OUT, m.group(2))): print('AUDIT sound file missing: %s -> %s' % m.groups()); bad += 1
    parent = None
    if os.path.isfile(PARENT):
        parent = set()
        for pk in (PARENT, CALEB):
            if not pk or not os.path.isfile(pk): continue
            z = zipfile.ZipFile(pk)
            for n in z.namelist():
                if os.path.basename(n).lower().startswith('sndinfo'):
                    tmp = os.path.join(OUT, '..', 'parent_sndinfo.txt'); open(tmp, 'wb').write(z.read(n)); parent |= sndinfo_names(tmp)
    played = {}
    for f in glob.glob(os.path.join(OUT, 'zscript/rsqbm/*.zs')):
        if f.endswith('rsmenu.zs'): continue
        t = re.sub(r'//[^\n]*', '', open(f).read())
        for m in re.finditer(r'(?:A_StartSound|Snd|Later)\(\s*"([^"]+)"', t): played.setdefault(m.group(1).lower(), set()).add(os.path.basename(f))
        for m in re.finditer(r'\b(?:s[A-Z]\w*|AttackSound|SeeSound|DeathSound)\s*=?\s*"([^"]+)"', t): played.setdefault(m.group(1).lower(), set()).add(os.path.basename(f))
        for m in re.finditer(r'Rig(?:Bullets|Missile)\("([^"]+)"', t): played.setdefault(m.group(1).lower(), set()).add(os.path.basename(f))
        for m in re.finditer(r'RigSounds\(([^)]*)\)', t):
            for s in re.findall(r'"([^"]+)"', m.group(1)): played.setdefault(s.lower(), set()).add(os.path.basename(f))
    undefined = []; from_parent = []
    for n in sorted(played):
        if n in ours or n in DOOM: continue
        if parent is None: from_parent.append(n)
        elif n in parent: from_parent.append(n)
        else: undefined.append(n)
    for n in undefined: print('AUDIT sound undefined: %s (%s)' % (n, ', '.join(sorted(played[n])))); bad += 1
    note('audit sounds: %d names played, %d the set\'s own, %d Bloom\'s%s, %d undefined' % (len(played), len([n for n in played if n in ours]), len(from_parent),
         '' if parent is not None else ' (NOT CHECKED: no BLOOM_PARENT)', len(undefined)))
    # models: every MODELDEF model and skin, and every texture an OBJ names
    nm = 0; cams = set(re.findall(r'cameratexture\s+(\S+)', open(os.path.join(OUT, 'ANIMDEFS.rsqbm')).read()))
    for m in re.finditer(r'Model\s+\S+\s*\{(.*?)\n\}', open(os.path.join(OUT, 'MODELDEF.rsqbm')).read(), re.S):
        b = m.group(1); pm = re.search(r'Path\s+"([^"]+)"', b); path = pm.group(1) if pm else ''
        for f in re.findall(r'(?:Model|Skin)\s+\d+\s+"([^"]+)"', b):
            nm += 1
            p = os.path.join(OUT, path, f) if path else os.path.join(OUT, f)
            if not os.path.isfile(p): print('AUDIT model file missing: %s/%s' % (path, f)); bad += 1
            elif f.endswith('.obj'):
                for sk in set(re.findall(r'(?m)^usemtl (\S+)', open(p).read())):
                    nm += 1
                    if sk not in cams and not os.path.isfile(os.path.join(OUT, path, sk)): print('AUDIT skin missing: %s/%s (%s)' % (path, sk, f)); bad += 1
    note('audit models: %d model and skin files named, %s' % (nm, 'all present' if not bad else 'SEE ABOVE'))
    # sprites: every FrameIndex sprite has its placeholder
    for spr, fr in set(re.findall(r'FrameIndex\s+(\w{4})\s+(\w)', open(os.path.join(OUT, 'MODELDEF.rsqbm')).read())):
        if not glob.glob(os.path.join(OUT, 'sprites', '*', '%s%s0.png' % (spr, fr))):
            print('AUDIT sprite missing: %s%s' % (spr, fr)); bad += 1
    # no file of Bloom's in the tree
    return bad

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'zscript/rsqbm'))
    copy_static()
    ALL = build_meshes()
    RIG = {k: measure(k, ALL[k]) for k in ORDER}
    H = build_holds(ALL, RIG)
    PICK = {}
    build_zscript(RIG, H)
    build_modeldef(PICK)
    build_lumps()
    wr('BUILD.txt', 'RSQ Bloom Reloaded %s\n' % VERSION + '\n'.join(NOTES) + '\n')
    if not CUBE:
        # THE CUBE LOOK: built in its own tree from the cube meshes, then merged in (Gun Look in the options menu)
        subprocess.check_call([sys.executable, os.path.abspath(__file__), '--look', 'cube'], stdout=subprocess.DEVNULL)
        n = lookmerge.merge(OUT, os.path.join(REPO, 'out', 'tree_cube'), MD, [G[k]['spr'] for k in ORDER if k in guns.cube_mesh()], CUBE_PRE, 'MODELDEF.rsqbm', 'zscript/rsqbm')
        note('cube look: %d guns with their own cube measurements' % n)
    bad = audit()
    if bad: raise SystemExit('build: %d audit failure(s); no pk3' % bad)
    if CUBE and '--pk3' in sys.argv: raise SystemExit('build: the cube look ships inside the regular pk3 (Gun Look); build without --look')
    if '--pk3' in sys.argv:
        dst = os.path.join(REPO, 'pk3', 'RSQ_Bloom_Reloaded_%s.pk3' % VERSION); os.makedirs(os.path.dirname(dst), exist_ok=True)
        with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
            for dp, dn, fn in sorted(os.walk(OUT)):
                for f in sorted(fn):
                    p = os.path.join(dp, f); z.write(p, os.path.relpath(p, OUT))
        print('wrote %s (%.1f MB)' % (dst, os.path.getsize(dst) / 1e6))
    print('build ok')

if __name__ == '__main__': main()
