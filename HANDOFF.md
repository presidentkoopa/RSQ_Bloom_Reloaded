# HANDOFF (2026-12-16)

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
