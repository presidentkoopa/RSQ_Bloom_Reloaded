"""guns.py: the set's one gun table. MESH: how each source mesh becomes gun-frame parts. GUN: what each gun is and does
(numbers are Bloom's own: Actors/Blood_Weapons.txt and Actors/Doom_Weapons.txt)."""
import os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = os.path.join(REPO, 'meshes') + '/'

# src, frame: the MD3 and its frame. length_cm: the real length the mesh is scaled to (x extent of the surfaces not in
# not_length). grip: the controller's place in the normalised frame (cm: x from the rear end, y from the bore's middle,
# z from the lowest point). parts: part name -> source surface indices; what is left over is the body.
MESH = {
 # Caleb's Blood guns: Ermac's meshes, as in RSQ Blood Reloaded
 'sawedoff': dict(src=M + 'shotgun/shotgun.md3', frame=3, length_cm=56.0, not_length=[2, 3], drop=[3], grip=(14.7, 0, 1.5),
                  parts={'barrels': [1], 'shell': [2]}),
 'tommygun': dict(src=M + 'tommygun/tommygun.md3', frame=3, length_cm=86.0, grip=(35.5, 0, 11.0),
                  cut={10: (0, (44.0, 51.5, -12, 12, -1, 23)), 11: (0, (31.5, 34.0, -1.5, 1.5, 25.5, 29))},
                  parts={'mag': [10], 'bolt': [11]}),
 'flaregun': dict(src=M + 'flaregun/flaregun.md3', frame=3, length_cm=25.0, grip=(5.7, 0, 3.3), cut={10: (0, (8.0, 25.5, -5, 5, 7.5, 15.5))},
                  merge={11: M + 'flaregun/flare.md3'}, not_length=[11], parts={'barrels': [10], 'flare': [11]}),	# the barrel tips down on its hinge; the flare: tools/make_flare_shell.py
 # weapons with no model of their own: the cube gun from Bloom's voxel is the model in both looks (cube_parts.json grip)
 'singleshot': dict(src=M + 'cube/singleshot.md3', length_cm=70.0, cube_only=True, parts={'barrels': [1], 'shell': [2]}),
 'pitchfork': dict(src=M + 'cube/pitchfork.md3', length_cm=110.0, cube_only=True, parts={}),
 'spraycan':   dict(src=M + 'cube/spraycan.md3', length_cm=6.5, cube_only=True, parts={}),
 'lifeleech':  dict(src=M + 'cube/lifeleech.md3', length_cm=60.0, cube_only=True, parts={}),
 'flamer':     dict(src=M + 'cube/flamer.md3', length_cm=70.0, cube_only=True, parts={'mag': []}),	# the fuel tank
 'frostgun':   dict(src=M + 'cube/frostgun.md3', length_cm=90.0, cube_only=True, parts={'mag': []}),	# the coolant cells
 'teslacannon': dict(src=M + 'cube/teslacannon.md3', length_cm=110.0, cube_only=True, parts={'mag': []}),	# the battery in the stock
 'napalm':   dict(src=M + 'napalm/napalm.md3', frame=3, length_cm=78.0, grip=(17.6, 0, 8.6), parts={'mag': [1]}),	# the fuel canister under it
 'tesla':    dict(src=M + 'teslagun/teslagun.md3', frame=4, length_cm=92.0, grip=(20.0, 0, 7.0), cut={10: (0, (35.0, 58.0, -8, 8, 15.0, 33.5))},
                  parts={'mag': [10]}),	# the coil housing on top lifts out: the battery
 # Caleb's Colt: Weapons of Saturn's 1911 (magazine, slide)
 'colt':     dict(src=M + 'ws_1911/bw_1911.md3', length_cm=21.6, grip=(5.3, 0, 4.4), parts={'mag': [4], 'bolt': [3]}),
 # DoomDude's Doom guns: Vanilla+'s meshes (grip: 3.5 cm behind and below each trigger)
 'pistol':   dict(src=M + 'vp_pistolet/gun.md3', length_cm=21.0, drop=[2], grip=(4.4, 0, 2.9), parts={'mag': [1, 3], 'bolt': [4]}),
 # the pump: surface 1 is the forend; the shell to hold is the Super Shotgun's (tools/make_pump_shell.py), merged in as 10
 'shotgun':  dict(src=M + 'vp_pumpdoom/gun.md3', length_cm=100.0, drop=[2], merge={10: M + 'vp_pumpdoom/shell.md3'}, not_length=[10],
                  grip=(40.5, 0, 7.2), parts={'pump': [1], 'shell': [10]}),
 'ssg':      dict(src=M + 'vp_ssg/gun.md3', length_cm=70.0, drop=[0, 1], grip=(25.5, 0, 7.0),
                  parts={'barrels': [4], 'shell': [2], 'shells': [2, 3]}),
 'chaingun': dict(src=M + 'vp_chaingun/gun.md3', length_cm=100.0, merge={10: M + 'vp_chaingun/rsr_mag.md3'}, not_length=[10],
                  grip=(8.3, 0, 15.4), parts={'mag': [10], 'bolt': [1], 'barrels': [2]}),	# the barrels spin
 'rocket':   dict(src=M + 'vp_rocketlauncher/rpg_wm.md3', length_cm=120.0, grip=(79.7, 0, 5.7),
                  parts={'cylinder': [2], 'rockets': [3, 4, 5, 6, 7, 8, 9], 'rocket': [3]}),	# its seven-rocket drum
 'plasma':   dict(src=M + 'vp_plasmarifle/gun.md3', length_cm=90.0, grip=(17.5, 0, 12.2), parts={'mag': [1], 'bolt': [2]}),
 'bfg':      dict(src=M + 'vp_bfgheavy/gun.md3', length_cm=110.0, grip=(29.7, 0, 10.4), cut={10: (0, (40.5, 67.2, -11, 11, 6.3, 13.2))},
                  parts={'mag': [10]}),	# the cell block under the barrel
}

# which texture a surface wears when the MD3 does not say (Vanilla+ and the 1911 name theirs in MODELDEF)
SKIN = {'napalm': {None: 'napalm1.png'}, 'tesla': {None: 'tesla1.png'}, 'colt': {None: '1911.png'},
        'pistol': {None: 'WPN-9mm.png'}, 'shotgun': {None: 'WPN-GUNS-k1.png'}, 'ssg': {None: 'WPN-GUNS-k1.png'},
        'chaingun': {None: 'Minigun.png', 10: 'AmmoBox.png'}, 'rocket': {None: 'rpg.png'}, 'plasma': {None: 'PlasmaRifle.png'},
        'bfg': {None: 'bfg.png'}}
BODY_SKIN = {}

# ---- what each gun is and does -------------------------------------------------------------------------------------
# parent: Bloom's class. slot / order: its Player.WeaponSlot and SelectionOrder. reserve / loaded: its ammo classes.
# fire: its A_FireBullets (spread x, spread y, pellets, damage) or its projectile. tics: its whole fire time.
# hold: the off hand's hold frame for the part it carries (lib/holds.py).  buzz: kick haptics (strength, tics, both hands).
G = {}
def gun(key, **k): k['key'] = key; G[key] = k

CALEB = '+INVENTORY.RESTRICTABSOLUTELY; Inventory.RestrictedTo "Caleb"; VisibleToPlayerClass "Caleb";'
DOOMDUDE = '+INVENTORY.RESTRICTABSOLUTELY; Inventory.RestrictedTo "DoomDude"; VisibleToPlayerClass "DoomDude";'
MAG = dict(magout='rsqbm/magout', magin='rsqbm/magin', back='rsqbm/boltback', fwd='rsqbm/boltfwd', draw='rsqbm/draw')
BRK = dict(open='rsqbm/breakopen', close='rsqbm/breakclose', load='rsqbm/shellin', eject='rsqbm/shellout', draw='rsqbm/draw')
# ---- Caleb (Bloom's Actors/Blood_Weapons.txt)
# The Pitchfork (Blood's Pitchfork Fire): no ammunition; a 2-tic wind-up, then Blood's own four short bullets and A_Punch (the
# gun's melee path: angles -4, 4, 10 at 8, 8, 5 damage within 60, and 12 at 4 x 4 within 64), then 12 tics. In VR the trigger
# stabs where the fork points (owner, 2026-12-17: the parent's damage and sounds, the rest ours). The model is ours.
gun('pitchfork', icon='PITCA0', cls='RSQBM_Pitchfork', parent='Pitchfork', spr='QMPF', tag='Pitchfork', slot=1, order=2400, flags=CALEB, base='RSQBM_ForkBase',
    msg='', obit='%o was poked by %k', puff='PitchforkPuff',
    reserve='None', loaded=None, cap=0, kind='direct', tics=12, auto=True,
    more={'rTics': '12', 'rAuto': 'true', 'rPreRefire': 'true', 'rPuff': "'PitchforkPuff'", 'rPreTics': '2', 'rMeleeShots': '4', 'rMeleePunch': 'true', 'rMeleeAng[0]': '-4', 'rMeleeAng[1]': '4', 'rMeleeAng[2]': '10', 'rMeleeAng[3]': '12',
          'rMeleeN[0]': '-1', 'rMeleeN[1]': '-1', 'rMeleeN[2]': '-1', 'rMeleeN[3]': '4', 'rMeleeDmg[0]': '8', 'rMeleeDmg[1]': '8', 'rMeleeDmg[2]': '5', 'rMeleeDmg[3]': '4',
          'rMeleeFlags[0]': 'FBF_EXPLICITANGLE | FBF_NORANDOM', 'rMeleeFlags[1]': 'FBF_EXPLICITANGLE | FBF_NORANDOM', 'rMeleeFlags[2]': 'FBF_EXPLICITANGLE | FBF_NORANDOM', 'rMeleeFlags[3]': '0',
          'rMeleeRange[0]': '60', 'rMeleeRange[1]': '60', 'rMeleeRange[2]': '60', 'rMeleeRange[3]': '64'},
    snd=dict(draw='rsqbm/draw'), kick=0.02, buzz=(0.5, 4, False), dual='Pitchfork', dual_default=False)
gun('sawedoff', floor='SOSP', cls='RSQBM_SawedOff', parent='SawedOff', spr='QMSO', tag='Sawed-Off', slot=3, order=55, flags=CALEB,
    msg='$SAWDPICK', obit='$OB_SOFF', puff='ZBBulletPuff',
    reserve='Shell2', loaded=None, cap=2, kind='break', per_load=0, hold='X', held='shell',
    bullets=('DSSAWFIR', 7.2, 6.4, 10, 5), tics=11, auto=False, casing=None, break_case='ShotgunCasing',
    alt=('ALT_BOTH', dict(rAltSpreadXY=7.2, rAltSpreadZ=6.4, rAltBullets=20, sFireBoth='"SAWNALT"')),
    snd=BRK, kick=0.04, buzz=(0.8, 8, True), dual='Sawed-Off', also=['DoubleSawedOff'])
# the Tommy Gun fires from an open bolt, as a real Thompson does (owner's list, 2026-12-16): cock it once, it stays back
gun('tommygun', floor='TOMP', cls='RSQBM_TommyGun', parent='TommyGun', spr='QMTG', tag='Tommy-Gun', slot=4, order=200, flags=CALEB,
    msg='$TOMMPICK', obit='%o sung %k\'s tommy tune', puff='BulletPuff',
    reserve='TommyClip', loaded=None, cap=50, kind='mag', action='A_OPEN', hold='A', held='mag', bolt_travel=5.0, lock_back=False,
    bullets=('weapons/TommyGun', 4.0, 3.0, 1, 5), tics=2, auto=True, casing='TommyGunCasing', case_flat='TommyGunCasing', eject='right',
    alt=('ALT_SPRAY', dict(rAltSpreadXY=12.0, rAltSpreadZ=1.8, rAltBullets=1, rAltTics=2)),
    snd=MAG, kick=0.012, buzz=(0.4, 3, False), dual='Tommy-Gun', also=['DoubleTommyGun'])
gun('flaregun', floor='FGRN', cls='RSQBM_Flaregun', parent='Flaregun', spr='QMFG', tag='Flaregun', slot=2, order=1500, flags=CALEB,
    msg='$FGUNPICK', obit='$OB_FGUN',
    # breaks open for one flare by hand (a real flare pistol); the starburst: the loaded flare and 7 more from the reserve
    reserve='Flares', loaded=None, cap=1, kind='break', per_load=1, hold='X', held='flare', break_case=None,
    missile=('DSFLRFIR', 'FlareFire2'), tics=19, auto=False,
    alt=('ALT_MISSILE', dict(rAltProjectile="'FlareAlt'", rAltCost=8, rAltTics=19, rAltInTics=3, rAltOnce='true', sAlt='"DSFLRFIR"')),
    snd=dict(open='rsqbm/breakopen', close='rsqbm/breakclose', load='rsqbm/shellin', eject='rsqbm/shellout', draw='rsqbm/draw'),
    kick=0.03, buzz=(0.6, 6, False), dual='Flaregun', also=['DoubleFlaregun'])
gun('colt', floor='COLT', cls='RSQBM_Colt', parent='Colt', spr='QMCT', tag='Colt', slot=2, order=2200, flags=CALEB,
    msg='$COLTPICK', obit='$OB_COLT', puff='BulletPuff',
    reserve='TommyClip', loaded=None, cap=7, kind='mag', hold='A', held='mag', bolt_travel=2.5, lock_back=True,
    bullets=('PISTOL', 5.6, 0, 1, 7), tics=12, auto=False, casing='TommyGunCasing', case_flat='TommyGunCasing', eject='right',
    snd=MAG, kick=0.025, buzz=(0.35, 3, False), dual='Colt')
gun('napalm', floor='NLAG', cls='RSQBM_Napalm', parent='NapalmLauncher', spr='QMNL', tag='Napalm Launcher', slot=5, order=900, flags=CALEB,
    msg='$NAPLPICK', obit='$OB_NAPL',
    # a 50-load fuel canister under it, swapped by hand (its alt takes 12 from it)
    reserve='GasolineCan', loaded=None, cap=50, kind='mag', action='A_NONE', hold='K', held='mag',
    missile=('DSnapalm', 'NapalmRocket'), tics=17, auto=False,
    alt=('ALT_MISSILE', dict(rAltProjectile="'NapalmRocketAlt1'", rAltCost=12, rAltTics=21, rAltInTics=1, rAltOnce='true', sAlt='"DSnaplm2"')),
    snd=dict(magout='rsqbm/magout', magin='rsqbm/magin', draw='rsqbm/draw'), kick=0.05, buzz=(0.9, 10, True), dual='Napalm Launcher', also=['DoubleNapalmLauncher'])
gun('tesla', floor='TSPI', cls='RSQBM_TeslaRifle', parent='TeslaRifle', spr='QMTS', tag='Tesla Rifle', slot=8, order=95, flags=CALEB,
    msg='$TESLPICK', obit='$OB_TESL',
    # a 100-charge battery, the coil housing on top, lifted out and set back by hand (its big ball takes 35 from it)
    reserve='TeslaCharge', loaded=None, cap=100, kind='mag', action='A_NONE', hold='G', held='mag',
    missile=('TESLFIR', 'TeslaProjectile'), tics=3, auto=True,
    alt=('ALT_MISSILE', dict(rAltProjectile="'TeslaBallBig'", rAltCost=35, rAltTics=16, rAltInTics=38, rAltOnce='true', sAlt='"TESLWIX"', sAltIn='"TESLWI"')),
    snd=dict(magout='rsqbm/celout', magin='rsqbm/celin', draw='rsqbm/draw'), kick=0.015, buzz=(0.45, 3, False), dual='Tesla Rifle', also=['DoubleTesla'])
# The Single Barrel Shotgun (Actors/Blood_Weapons.txt SingleShotgun: A_FireBullets(7.2, 6.4, 7, 5), DSSAWFIR, shell2): Bloom fires
# it straight from the reserve; a real single barrel breaks open, so here it does: one shell by hand (owner to confirm).
gun('singleshot', floor='SBSS', cls='RSQBM_SingleShotgun', parent='SingleShotgun', spr='QMS1', tag='Single Barrel Shotgun', slot=3, order=85, flags=CALEB,
    msg='$SINGPICK', obit='$OB_SSHOT', puff='BulletPuff',
    reserve='Shell2', loaded=None, cap=1, kind='break', per_load=0, hold='X', held='shell',
    bullets=('DSSAWFIR', 7.2, 6.4, 7, 5), tics=9, auto=False, casing=None, break_case='ShotgunCasing',
    snd=BRK, kick=0.04, buzz=(0.75, 7, True), dual='Single Barrel Shotgun')
# The Spray Can (Actors/Blood_Weapons.txt Spraycan): a SprayCanFire every 3 tics, +-1 across, sideways and up, Spray/Alt at the
# start and every 20 bursts, cut on release. Bloom's BurnTarget only resets its count, so no burn here.
gun('spraycan', floor='SPRY', cls='RSQBM_SprayCan', parent='Spraycan', spr='QMSC', tag='Spray Can', slot=7, order=600, flags=CALEB,
    msg='$SPRYPICK', obit='$OB_SCAN',
    reserve='SprayCanister', loaded=None, cap=0, kind='direct', muzzle_top=True,
    missile=('Spray/Alt', 'SprayCanFire'), tics=3, auto=True,
    more=dict(rMisAngRnd='1.0', rMisOfsRnd='1.0', rMisHgtRnd='1.0', rSoundEvery='20', rStopOnRelease='true'),
    snd=dict(draw='rsqbm/draw'), kick=0.0, buzz=(0.2, 3, False), dual='Spray Can')
# The Life Leech (LifeLeech): a 10-tic wind-up with LLFire, then a LifeLeechShot every 5 tics, +-8 across, +-4 up and down;
# its cost, light and twinkles: special.zs RSQBM_LeechBase. Held like a wand, the skull forward.
gun('lifeleech', floor='LLSP', cls='RSQBM_LifeLeech', parent='LifeLeech', spr='QMLL', tag='Life Leech', slot=9, order=500, flags=CALEB, base='RSQBM_LeechBase',
    msg='$LECHPICK', obit='$OB_LECH',
    reserve='EssencePower', loaded=None, cap=0, kind='direct',
    missile=('', 'LifeLeechShot'), tics=5, auto=True,
    more=dict(rMisAngRnd='8.0', rMisPitRnd='4.0', rPreTics='10', sPre='"LLFire"', rPreRefire='true', rPreOnce='true'),
    snd=dict(draw='rsqbm/draw'), kick=0.01, buzz=(0.4, 4, False), dual='Life Leech', dual_default=False)
# ---- DoomDude (Bloom's Actors/Doom_Weapons.txt): Doom's attacks at Bloom's speeds
gun('pistol', floor='PIST', cls='RSQBM_Pistol', parent='Pistol_', spr='QMPI', tag='Pistol', slot=2, order=1900, flags=DOOMDUDE,
    msg='$PICKUP_PISTOL_DROPPED', obit='$OB_MPPISTOL', puff='BulletPuff',
    reserve='Clip', loaded=None, cap=15, kind='mag', hold='A', held='mag', bolt_travel=2.5, lock_back=True,
    bullets=('weapons/pistol', 5.6, 0, 1, 5), tics=14, auto=False, casing='TommyGunCasing', case_flat='TommyGunCasing', eject='right',
    snd=MAG, kick=0.02, buzz=(0.3, 2, False), dual='Pistol', also=['DoublePistol_'])
gun('shotgun', floor='SHOT', cls='RSQBM_Shotgun', parent='Shotgun_', spr='QMSG', tag='Shotgun', slot=3, order=1300, flags=DOOMDUDE,
    msg='$GOTSHOTGUN', obit='$OB_MPSHOTGUN', puff='BulletPuff',
    # a pump gun (owner's list, 2026-12-16), as Vanilla+'s is with this same model: 8 shells, one at a time into the side
    # ejection port (owner, 2026-12-08); the pump worked by hand after each shot, or the gun works it itself (Manual Bolt And
    # Pump). The pump's grab and travel and the side port are measured on our mesh (build.py measure).
    reserve='Shell', loaded=None, cap=8, kind='pump', per_load=1, hold='X', held='shell',
    bullets=('weapons/shotgf', 5.6, 0, 7, 5), tics=12, auto=False, casing='ShotgunCasing', case_flat='ShotgunCasing',
    snd=dict(back='rsqbm/pumpback', fwd='rsqbm/pumpfwd', load='rsqbm/shellload', draw='rsqbm/draw'), kick=0.04, buzz=(0.7, 6, True), dual='Shotgun', also=['DualShotgun_'])
gun('ssg', floor='SGN2', cls='RSQBM_SuperShotgun', parent='SuperShotgun_', spr='QMSS', tag='Super Shotgun', slot=3, order=400, flags=DOOMDUDE,
    msg='$GOTSHOTGUN2', obit='$OB_MPSSHOTGUN', puff='BulletPuff',
    reserve='Shell', loaded=None, cap=2, kind='break', per_load=0, hold='X', held='shell', extra=('shells', 'X_LOADED'),
    bullets=('weapons/sshotf', 11.2, 7.1, 10, 5), tics=12, auto=False, casing=None, break_case='ShotgunCasing',
    alt=('ALT_BOTH', dict(rAltSpreadXY=11.2, rAltSpreadZ=7.1, rAltBullets=20, sFireBoth='"weapons/sshotf"')),
    snd=dict(open='weapons/sshoto', close='weapons/sshotc', load='weapons/sshotl', eject='rsqbm/shellout', draw='rsqbm/draw'),
    kick=0.045, buzz=(0.85, 8, True), dual='Super Shotgun', also=['DualSuperShotgun_'])
gun('chaingun', floor='MGUN', cls='RSQBM_Chaingun', parent='Chaingun_', spr='QMCG', tag='Chaingun', slot=4, order=700, flags=DOOMDUDE,
    msg='$GOTCHAINGUN', obit='$OB_MPCHAINGUN', puff='BulletPuff',
    reserve='Clip', loaded=None, cap=100, kind='mag', hold='E', held='mag', bolt_travel=1.0, lock_back=False, extra=('barrels', 'X_SPIN'),
    bullets=('weapons/chngun', 5.6, 0, 1, 5), tics=1, auto=True, casing=None, case_flat='TommyGunCasing',
    snd=MAG, kick=0.01, buzz=(0.4, 2, True), dual='Chaingun', also=['DoubleChaingun_'])
gun('rocket', floor='LAUN', cls='RSQBM_RocketLauncher', parent='RocketLauncher_', spr='QMRL', tag='Rocket Launcher', slot=5, order=2500, flags=DOOMDUDE,
    msg='$GOTLAUNCHER', obit='',
    # its seven-rocket drum swings out; rockets in one at a time by hand, the drum flicked shut
    reserve='RocketAmmo', loaded=None, cap=7, kind='cylinder', per_load=1, hold='T', held='rocket', extra=('rockets', 'X_LOADED'), break_case=None,
    missile=('weapons/rocklf', 'Rocket'), tics=20, auto=False,
    snd=dict(open='rsqbm/drumopen', close='rsqbm/drumclose', load='rsqbm/rocketin', eject='rsqbm/drumopen', draw='rsqbm/draw'), kick=0.06, buzz=(0.9, 10, True), dual='Rocket Launcher', also=['DoubleRocketLauncher_'])
gun('plasma', floor='PLAS', cls='RSQBM_PlasmaRifle', parent='PlasmaRifle_', spr='QMPR', tag='Plasma Rifle', slot=6, order=100, flags=DOOMDUDE,
    msg='$GOTPLASMA', obit='',
    reserve='Cell', loaded=None, cap=50, kind='mag', hold='E', held='mag', bolt_travel=1.0, lock_back=False,
    missile=('weapons/plasmaf', 'PlasmaBall'), tics=3, auto=True,
    snd=dict(magout='rsqbm/celout', magin='rsqbm/celin', back='rsqbm/celin', fwd='rsqbm/celin', draw='rsqbm/draw'),
    kick=0.012, buzz=(0.35, 2, False), dual='Plasma Rifle', also=['DoublePlasmaRifle_'])
gun('bfg', floor='BFUG', cls='RSQBM_BFG9000', parent='BFG9000_', spr='QMBF', tag='BFG 9000', slot=7, order=2800, flags=DOOMDUDE,
    msg='$GOTBFG9000', obit='',
    # a 200-cell block under the barrel (five shots), swapped by hand
    reserve='Cell', loaded=None, cap=200, kind='mag', action='A_NONE', hold='G', held='mag',
    missile=('', 'BFGBall'), tics=40, auto=False, more=dict(rPreTics=30, sPre='"weapons/bfgf"', rPerShot=40),
    snd=dict(magout='rsqbm/celout', magin='rsqbm/celin', draw='rsqbm/draw'), kick=0.08, buzz=(1.0, 16, True), dual='BFG 9000', also=['DualBFG9000_'])
# ---- Bloom's own (Actors/Bloom_Weapons.txt, BlooMW: the DoomDude's)
# The FlameThrower_: a FlamethrowFire every tic while held (+-1 across, sideways and up), flamethrower/Fire every 14.
gun('flamer', floor='PMAW', cls='RSQBM_FlameThrower', parent='FlameThrower_', spr='QMFT', tag='UAC FlameThrower', slot=6, order=650, flags=DOOMDUDE,
    msg='$FTHRPICK', obit='OB_FTHRW',
    # a 200-load fuel tank under it, swapped by hand
    reserve='FlameGas', loaded=None, cap=200, kind='mag', action='A_NONE', hold='K', held='mag',
    missile=('flamethrower/Fire', 'FlamethrowFire'), tics=1, auto=True,
    more=dict(rMisAngRnd='1.0', rMisOfsRnd='1.0', rMisHgtRnd='1.0', rSoundEvery='14'),
    snd=dict(magout='rsqbm/magout', magin='rsqbm/magin', draw='rsqbm/draw'), kick=0.0, buzz=(0.25, 2, False), dual='FlameThrower')
# The Frostgun_: a FrostPlasma every 4 tics while held, frostgun/Fire each.
gun('frostgun', floor='FROS', cls='RSQBM_FrostGun', parent='Frostgun_', spr='QMFR', tag='UAC FrostGun', slot=6, order=660, flags=DOOMDUDE,
    msg='$FROSPICK', obit='OB_FROST',
    # a 100-load pack of coolant cells, swapped by hand
    reserve='FrostAmmo', loaded=None, cap=100, kind='mag', action='A_NONE', hold='G', held='mag',
    missile=('frostgun/Fire', 'FrostPlasma'), tics=4, auto=True,
    snd=dict(magout='rsqbm/celout', magin='rsqbm/celin', draw='rsqbm/draw'), kick=0.015, buzz=(0.35, 3, False), dual='FrostGun')
# The TeslaCannon_: bursts of five TeslaProjectile, one every 4 tics, 26 tics before the next burst; second trigger: a 20-tic
# charge (TESLWI), then a TeslaProjectile every tic while held.
gun('teslacannon', floor='TEDW', cls='RSQBM_TeslaCannon', parent='TeslaCannon_', spr='QMTC', tag='UAC Tesla Cannon', slot=7, order=670, flags=DOOMDUDE,
    msg='$TESLPICK', obit='OB_TESDM',
    # a 100-charge battery in the stock, swapped by hand
    reserve='TeslaCharge', loaded=None, cap=100, kind='mag', action='A_NONE', hold='G', held='mag',
    missile=('', 'TeslaProjectile'), tics=4, auto=True, more=dict(rBurst='5', rBurstRest='26'),
    alt=('ALT_MISSILE', dict(rAltProjectile="'TeslaProjectile'", rAltCost=1, rAltTics=1, rAltInTics=20, sAltIn='"TESLWI"')),
    snd=dict(magout='rsqbm/celout', magin='rsqbm/celin', draw='rsqbm/draw'), kick=0.015, buzz=(0.45, 3, False), dual='Tesla Cannon')
ORDER = ['pitchfork', 'sawedoff', 'singleshot', 'tommygun', 'flaregun', 'colt', 'spraycan', 'napalm', 'tesla', 'lifeleech', 'pistol', 'shotgun', 'ssg', 'chaingun', 'flamer', 'frostgun', 'rocket', 'plasma', 'teslacannon', 'bfg']

# Bloom's other weapons in the slots this set lays out (KEYCONF setslot replaces a slot's whole list)
SLOT_KEEP = {6: ['ProximityDynamite', 'RemoteDynamite', 'Dynamite'], 8: ['HandGrenades']}

# the set's own sounds, where Bloom has none for the action: RS CombatFX (rs_combatfx/sounds/<file>)
SOUNDS = {
 'rsqbm/dry': 'shared/dry/DRYFIRE.wav',
 # the pump stroke split at its quiet point (0.18 s): back, then forward
 'rsqbm/pumpback': ('shotgun/cycle/STGNPUMP.ogg', 0.0, 0.18),
 'rsqbm/pumpfwd': ('shotgun/cycle/STGNPUMP.ogg', 0.17, 0.55),
 'rsqbm/shellload': 'shotgun/load/SHTLOAD1.ogg',
 'rsqbm/magout': 'rifle/magout/LMGOUT.ogg',
 'rsqbm/magin': 'rifle/magin/LMGIN.ogg',
 'rsqbm/boltback': 'shared/cycle/RCOCK.ogg',
 'rsqbm/boltfwd': 'shared/cycle/RCOCK.ogg',
 'rsqbm/breakclose': 'breakaction/close/DSDBCLS.ogg',
 'rsqbm/shellin': 'breakaction/unsorted/SSGINS1.ogg',
 'rsqbm/shellout': 'breakaction/open/SSGOPEN2.ogg',
 'rsqbm/draw': 'shared/draw/WEAPDRAW.ogg',
 'rsqbm/breakopen': 'breakaction/open/SSGOPEN.ogg',
 'rsqbm/celout': 'shared/magout/PCOUT.ogg',
 'rsqbm/celin': 'shared/magin/PCIN.ogg',
 'rsqbm/railon': 'pistol/magin/PSRLFIN.ogg',
 'rsqbm/pouch': 'pistol/pickup/PISTPKUP.wav',
 'rsqbm/magfloor': 'pistol/magdrop/DeagleMagToss.wav',
 'rsqbm/kick': 'melee/unsorted/SWING1.ogg',
 'rsqbm/kickhit': 'melee/unsorted/PUNCH.ogg',
 'rsqbm/drumopen': 'launcher/unsorted/RL_MagPop.ogg',		# the Rocket Launcher's drum swung out
 'rsqbm/drumclose': 'launcher/unsorted/RLCYCLE.ogg',		# and shut
 'rsqbm/rocketin': 'launcher/unsorted/RL_MagPlace.ogg',		# a rocket into a chamber
}

def _cube_grip():
    import json
    try: info = json.load(open(M + 'cube/cube_parts.json'))
    except OSError: return
    for key, spec in MESH.items():
        if spec.get('cube_only') and key in info:
            L = spec['length_cm']; f = info[key]['grip_frac']; spec['grip'] = (f[0] * L, 0, f[1] * L)
            spec['parts'] = {n: [info[key]['parts'][n]] for n in spec['parts'] if n in info[key]['parts']}
_cube_grip()

def cube_mesh():
    """THE CUBE LOOK's meshes (tools/cube_guns.py): same gun, same length, its own parts and grip."""
    import json
    info = json.load(open(M + 'cube/cube_parts.json'))
    out = {}
    for key, spec in MESH.items():
        if key not in info: continue
        i = info[key]; t = i['parts']; L = spec['length_cm']
        c = dict(src=M + 'cube/%s.md3' % key, length_cm=L)
        c['grip'] = (i['grip_frac'][0] * L, 0, i['grip_frac'][1] * L)
        c['parts'] = {n: [t[n]] for n in {'sawedoff': ('barrels', 'shell'), 'tommygun': ('mag', 'bolt'), 'colt': ('mag', 'bolt'), 'pistol': ('mag', 'bolt'), 'ssg': ('barrels', 'shell', 'shells'), 'shotgun': ('pump', 'shell'), 'singleshot': ('barrels', 'shell'), 'chaingun': ('mag', 'bolt', 'barrels'), 'plasma': ('mag', 'bolt'), 'rocket': ('cylinder', 'rockets', 'rocket'),
            'flaregun': ('barrels', 'flare'), 'napalm': ('mag',), 'tesla': ('mag',), 'bfg': ('mag',), 'flamer': ('mag',),
            'frostgun': ('mag',), 'teslacannon': ('mag',)}.get(key, ())}
        out[key] = c
    return out
