#!/usr/bin/env python3
"""make_pump_shell.py: the pump Shotgun's shell to hold (meshes/vp_pumpdoom/shell.md3): the Super Shotgun model's own shell
(vp_ssg surface 2), scaled from that model's units to the pump model's so it stays a real 12-gauge size, laid at the side
port. Run once; the output is committed. Units: each model's length_cm over its raw length (tools/lib/guns.py MESH)."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE)
sys.path.insert(0, '/home/claude/presidentkoopa/rsq_brutaldoom_reloaded/tools/rsm_nades'); import md3io
M = os.path.join(REPO, 'meshes')
def raw_len(m, skip):
    v = np.concatenate([s['xyz'][0] for i, s in enumerate(m['surfs']) if i not in skip]); return v[:, 0].max() - v[:, 0].min()
ssg = md3io.read(os.path.join(M, 'vp_ssg/gun.md3')); pump = md3io.read(os.path.join(M, 'vp_pumpdoom/gun.md3'))
k = (70.0 / raw_len(ssg, [0, 1])) / (100.0 / raw_len(pump, [2]))		# ssg raw unit in pump raw units
s = dict(ssg['surfs'][2]); v = s['xyz'][0]; c = (v.max(0) + v.min(0)) / 2
port = np.array([30.0, -2.5, -1.0])		# beside the side port, pump-model units (only its size matters: the hand holds it)
s['xyz'] = (v - c) * k + port; s['name'] = b'shell'
s['shader'] = s.get('shaders', [b'WPN-GUNS-k1.png'])[0] if isinstance(s.get('shaders'), list) and s.get('shaders') else b'WPN-GUNS-k1.png'
for key in ('nrm', 'st'):
    a = np.asarray(s[key]); s[key] = a[0] if (key == 'nrm' and a.ndim > 1) else a
md3io.write(os.path.join(M, 'vp_pumpdoom/shell.md3'), b'shell', [s])
w = (v.max(0) - v.min(0)) * k * 100.0 / raw_len(pump, [2]); print('shell %.1f x %.1f x %.1f cm' % tuple(w))
