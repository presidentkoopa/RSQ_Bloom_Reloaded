#!/usr/bin/env python3
"""make_flare_shell.py: the Flare Gun's flare to hold and load (meshes/flaregun/flare.md3), so the Flare Gun breaks open and
takes one flare by hand (2026-12-17, the owner's charter: every gun moving parts and a real VR reload). A flare pistol
fires a 12-gauge-size flare shell, so this is the Super Shotgun model's own red shell (vp_ssg surface 2), scaled from that
model's units into the Flare Gun's (frame 3) so it stays a real 12-gauge size, laid at the barrel's breech. Run once; the
output is committed. Units: each model's length_cm over its raw length (tools/lib/guns.py MESH)."""
import os, sys, shutil, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, '/home/claude/presidentkoopa/rsq_brutaldoom_reloaded/tools/rsm_nades'); import md3io
M = os.path.join(REPO, 'meshes')
def raw_len(m, skip, fr=0):
    v = np.concatenate([np.asarray(s['xyz'][fr]) for i, s in enumerate(m['surfs']) if i not in skip]); return v[:, 0].max() - v[:, 0].min()
ssg = md3io.read(os.path.join(M, 'vp_ssg/gun.md3')); fg = md3io.read(os.path.join(M, 'flaregun/flaregun.md3'))
k = (70.0 / raw_len(ssg, [0, 1])) / (25.0 / raw_len(fg, [], 3))		# ssg raw unit in flare-gun raw units
s = dict(ssg['surfs'][2]); v = np.asarray(s['xyz'][0]); c = (v.max(0) + v.min(0)) / 2
# the breech: the barrel's rear end on its axis, flare-gun units of frame 3 (barrel 4.5..19.2 along, 3.8..9.7 up)
L = (v.max(0) - v.min(0)) * k; breech = np.array([4.5 + L[0] / 2 + 0.2, 0.0, 6.75])
s['xyz'] = (v - c) * k + breech; s['name'] = b'flare'
s['shader'] = b'WPN-GUNS-k1.png'
for key in ('nrm', 'st'):
    a = np.asarray(s[key]); s[key] = a[0] if (key == 'nrm' and a.ndim > 1) else a
# md3io.write writes one frame; the Flare Gun is read at frame 3, a merged MD3 at its frame 0
md3io.write(os.path.join(M, 'flaregun/flare.md3'), b'flare', [s])
shutil.copyfile(os.path.join(M, 'vp_ssg/WPN-GUNS-k1.png'), os.path.join(M, 'flaregun/WPN-GUNS-k1.png'))
print('flare %.1f x %.1f x %.1f cm' % tuple((v.max(0) - v.min(0)) * k * 25.0 / raw_len(fg, [], 3)))
