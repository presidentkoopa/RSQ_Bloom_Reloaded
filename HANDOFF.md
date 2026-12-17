# HANDOFF (2026-12-16)

## UNDONE (next session, 2026-12-17 05:00; owner's order: GNRC, WoS, then the rest)
- Today's code is built and audited but NOT loaded in the engine: gun.zs AltHas/AltSpend (alt costs from the loaded
  rounds; a gun holding fewer than the cost pays the rest from the reserve), Chaingun barrel spin, Rocket Launcher drum
  (cylinder, 7, one at a time), Flare Gun break action, and the hand-swapped tank / battery / cells of the Napalm Launcher,
  Tesla Rifle, BFG, Flamethrower, Frost Gun and UAC Tesla Cannon (kind mag, action A_NONE). Load check, then
  `python3 tools/build.py --pk3`, deliver.
- Engine launches need the owner's word each time (owner 2026-12-17: "code fixes only"; auto mode blocked a launch). Ask
  for one batched load check, then build the pk3 and deliver to C:\Users\Command\Desktop\WEAPONTEST.
- The rig robot does not know the new reloads yet: a magazine going in downward (rail (0, 0, -1)), a tank with nothing to
  rack (A_NONE), the drum loading one rocket at a time. Teach it (rsq_ubqseries tools/wskit/rig) before a rig suite.
- Bug, open: Caleb's Pitchfork test took 19 health with god mode on. Not found.
- No reload by design (owner): Pitchfork (melee), Spray Can, Life Leech.

2026-12-17, the owner's charter (moving parts and a real hand reload on every gun, the parent's sounds and damage):
Chaingun barrels spin (X_SPIN on the barrels, rSpinPivot measured); Rocket Launcher: its 7-rocket drum swings out, rockets
one at a time (kind cylinder; cube: the ribbed drum box and CubeKit rockets); Flare Gun breaks open for one flare (the barrel
cut from the mesh, the flare = the SSG's shell at 12-gauge size, tools/make_flare_shell.py; the starburst: the loaded flare
and 7 from the reserve, gun.zs AltHas/AltSpend); Napalm Launcher, Tesla Rifle, BFG, Flamethrower, Frost Gun, UAC Tesla Cannon:
a tank, battery or cell block swapped by hand (kind mag, action A_NONE: nothing to rack; caps 50/100/200/200/100/100; alt
costs paid from it). build.py: a magazine on top goes in downward; a tank wider than tall seats straight. Pitchfork, Spray
Can and Life Leech have no reload (melee, a spray can, a staff). Built and audited; not yet loaded in the engine.

0.1: thirteen guns built from tools/lib/guns.py on RSQ Blood Reloaded's code (prefix RSQBM). Two rig runs on doom2 +
BloomFINALVERSION.pk3 + RSQ Grenade, god mode, one per player class (+playerclass Caleb / Marine: DoomDude's display
name is Marine). Bloom's screen shaders do not compile on the rig's software GL, so rig runs load /tmp/bloom_rigshaders.pk3
(pass-through shaders) after Bloom; that file is never shipped. No RSQ Controls in rig runs.
Shown: loads with no script error; every gun fires Bloom's shot and sound (FlareFire2, FlareAlt, NapalmRocket,
NapalmRocketAlt1, TeslaProjectile, TeslaBallBig, RocketX, PlasmaBallX, BFGBallX); alts work; reloads start; kick on every
gun; the off-hand Colt and Pistol fire after Dual; RSQ Grenade throws. Not shown: a full hand reload, left hand.

Known: the chaingun fires every 2nd tic (a shot takes 2 tics in gun.zs); Bloom's fires every tic.
Choices the owner may change: magazine sizes (tommy 50, Colt 7, pistol 15, chaingun 100, plasma 50); Super Shotgun
primary is one barrel, alt both (Bloom's fires both every pull); shotgun, rocket launcher and BFG never reload.
Next: the rest of Bloom's weapons (see README), Bloom's hybrids need meshes; full hand-reload test.

Reload by hand (2026-12-16): the rig robot (RSQ_UBQSeries tools/wskit/rig/run_robot.py) reloads every
hand-reload gun from empty to full with the off hand, right- and left-handed, then fires. See that README for counts.

Dual-wield reloads (2026-12-16, rig gs_dualreload): the Reload button now answers QuestZDoom's three reload buttons
(BT_RELOAD, BT_MAINHANDRELOAD, BT_OFFHANDRELOAD) as WoS does. With a gun in each hand one press reloads both (AK47s 0 -> 30
each); the Flick Down gesture reloads only the gun that flicked (off-hand AK 0 -> 30, main left at 0).

Chaingun rate (2026-12-16, rig bm_chaingun_rate): a gun whose fire time is 1 tic skips the wait frame, so the chaingun fires
every tic as Bloom's does: 70 shots in 70 tics held, loaded 95 -> 25.

Gun Look (2026-12-16, owner: cube models as a menu option, Cube by default, maximum detail): tools/cube_guns.py makes all
13 guns of cubes from Bloom's own voxels (Voxels/*.kvx and Voxels/Vanilla/*.kvx in BloomFINALVERSION.pk3), 512 per voxel with
rounded edges, every colour kept; the Super Shotgun gets forged shells. Faces: Tommy Gun 24910, BFG 17935, Chaingun 17303,
Rocket Launcher 13818, Incinerator 11616, Plasma Rifle 10476, Tesla 6908, Super Shotgun 6791, Sawed Off 6617, Shotgun 6073,
Flare Gun 5033, Pistol 4836. The Colt (owner: Bloom's 4-thick Colt voxel not good enough) is our own Colt model's shape painted from Bloom's Colt
voxel (its side view as the sprite, shaded by the model: meshcube.SpritePaint), 2 mm cubes. Bloom's guns are Doom's and
Blood's (owner), so every other gun stays its own voxel, now 512 cubes a voxel. Rig robot, both hands, both
looks, Caleb and Marine: Sawed Off 2, Tommy Gun 50, Colt 7, Pistol 15, Super Shotgun 2, Chaingun 100, Plasma Rifle 50 by
hand, all pass (robot_bm_{c,m}_{cube,orig}).

Next (owner's plan, 2026-12-16): FX Lab: Guns' looks on the cube guns. They are MD3 already; FX Lab keys its looks on skin
textures, so each cube skin (a palette, one 4 x 4 cell a colour) needs GLDEFS entries and masks laid out by colour cell
(which colours are metal, wood, glow), which can be generated, not painted.

Rig robot, cube look, both hands (2026-12-16, robot_*_c2): every hand reload passes, 29 of 30 test shots fired (the last, a Tommy
Gun loaded and chambered, never saw its trigger press: the rig's slow software GL; the test shot now holds 20 tics).

Actions and menus (2026-12-17): Auto Slide Release is off by default (series standard): after a dry reload the off hand pulls
the charging handle, slide or bolt; the rig robot racks every such gun in both hands and it chambers and fires. The Test and
Debug page now shows its tooltips (it lacked the tooltip menu class).

Pump Shotgun (2026-12-17, owner list): the Marine's Shotgun is a pump gun: 8 shells one at a time into the side ejection port
(owner rule), pump worked by hand after each shot (Manual Pump, on by default; off, it pumps itself). Grab, travel and port
measured on our mesh (owner: no RS VR Weapons cards): original 11.6 cm travel, cube 12 cm. Pump sounds: RS CombatFX STGNPUMP
split at its quiet point; shell: SHTLOAD1. Robot (robot_bm_pump, robot_bm_pump_o): opens, loads to 8, pushes home, chambers,
fires, both hands, both looks.

Agent C pass (2026-12-17). Owner rule: parent's sounds and damage exact, the rest ours; choices noted here.
- Tommy Gun: open bolt (as Blood). Shared gun code hooks as Blood's HANDOFF lists (identical code).
- New: Single Barrel Shotgun (Bloom fires it from the reserve; choice: a real single barrel breaks open, so one shell by hand),
  Spray Can (no burn: Bloom's BurnTarget only resets its count), Life Leech (cost: ZBloody Hell's script 603; Bloom ships its
  LifeLeechCheck compiled only, so this is the script it came from - check in play), Pitchfork (Blood's stab, our model),
  FlameThrower (FlamethrowFire every tic, sound every 14), FrostGun (FrostPlasma every 4 tics), Tesla Cannon (bursts of five,
  4 tics apart, 26 tics between bursts; alt: 20-tic TESLWI charge then a TeslaProjectile every tic).
- Choices: the FlameThrower's model is only the wand of its pickup voxel (tank left out); Life Leech wand-style; dual off for
  Life Leech and Pitchfork. Models: Bloom's voxels (SBSSA, SPRYA, LLSPA, PMAWA, FROSA, TEDWA) in both looks, the Pitchfork ours.
- SLOT_KEEP now only the dynamite family and HandGrenades (left for a later pass, with the Voodoo Doll, Chainsaw_ and Fist_).

RSQ Wheel (owner, 2026-12-17: every weapon on the Wheel): each class names the parent's own pickup art as Inventory.Icon (our
weapons spawn on TNT1 and draw their model at run time, so the Wheel had no card art); the Pitchfork its first-person sprite.

Rig status (2026-12-17, owner: no more rig launches without his permission): c_bloom_marine 30/30 (reloads, racks, pump,
every weapon both looks), c_bloom_caleb all but one reload (a lost Reload press, since fixed in the robot) and every weapon both
looks, w_bloom_caleb all 8 reloads both hands; Wheel: 12 cards for 10 weapons, both classes. Not seen: why health fell 19
during the Caleb Pitchfork test with god on (not in Blood's run).
