# RSQ Bloom Reloaded

VR weapons for BlooM (Blood and Doom in one game, by Drugod, Rolls3D and Ozymandias81) on QuestZDoom 17.3. Part of the
RSQ UBQ series. It loads on top of Bloom and needs it underneath.

Load order: `doom2.wad` as the IWAD, `BloomFINALVERSION.pk3`, then `pk3/RSQ_Bloom_Reloaded_0.1.pk3`, then any RSQ
series mods.

## Gun Look

Gun Look, at the top of the options menu, switches every gun between cubes and its own model; Cube is the default (owner).
The cube guns are made from Bloom's own pickup voxels (every gun has one, Caleb's and the Marine's; the Colt's is too thin,
so its cube gun is our own Colt model sampled into cubes), each voxel split 512
ways with its edges rounded and every colour kept. Both looks are in the one pk3 and each reloads against its own
measurements; a gun changes look when the off hand is empty and it is not firing. `tools/cube_guns.py` makes the meshes
(`meshes/cube/`), reading the voxels from Bloom's pk3 (`BLOOM_PK3`); `python3 tools/build.py` builds the cube tree too and
merges it in (`tools/lib/lookmerge.py`, sprite names RX + the gun's two letters).

## The guns (0.1)

Bloom has two players. Each VR gun stays locked to its player, as Bloom's own guns are.

| Player | Bloom weapon | Mesh | Reload | Alt |
| --- | --- | --- | --- | --- |
| Caleb | Sawed-Off | Ermac's | Break open, two shells by hand | Both barrels |
| Caleb | Tommy-Gun | Ermac's, drum cut out | Drum by hand, 50 rounds | Sweeping spray |
| Caleb | Flaregun | Ermac's | None, as in Bloom | The big flare, 8 flares |
| Caleb | Colt | Weapons of Saturn's 1911 | Magazine by hand, 7 rounds | None |
| Caleb | Napalm Launcher | Ermac's | None, as in Bloom | Napalm bomb, 12 cans |
| Caleb | Tesla Rifle | Ermac's | None, as in Bloom | Charged ball, 35 charges |
| Marine | Pistol | Vanilla+'s | Magazine by hand, 15 rounds | None |
| Marine | Shotgun | Vanilla+'s | None, as in Doom | None |
| Marine | Super Shotgun | Vanilla+'s | Break open, two shells by hand | Both barrels |
| Marine | Chaingun | Vanilla+'s | Ammo box by hand, 100 rounds | None |
| Marine | Rocket Launcher | Vanilla's | None, as in Doom | None |
| Marine | Plasma Rifle | Vanilla+'s | Cell by hand, 50 shots | None |
| Marine | BFG 9000 | Vanilla+'s | None, as in Doom | None |

Every shot, projectile, damage figure and fire sound is Bloom's own. Reload sounds come from RS Combat FX. On the floor
the guns show Bloom's own pickup voxels. Still Bloom's own weapons: Pitchfork, Fist, Chainsaw, Single Shotgun, the
dynamite family, Spray Can, Life Leech, Voodoo Doll, Hand Grenades, UAC Flamethrower, UAC Frost Gun, UAC Tesla Cannon.
Bloom's Guns Akimbo twins become the same VR gun; dual wield is a second pickup, then Dual.

Rebuild: `python3 tools/build.py --pk3` (audits every sound and model file first). Part maps are in `docs/`.
