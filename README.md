<h1 align="center"><img src="docs/img/title.gif" alt="Bloom VR"></h1>

<p align="center"><b>Bloom in VR. Caleb's Blood guns and the Marine's Doom guns, real in your hands.</b><br>
<sub>RSQ Bloom Reloaded (RSQBM) · 0.1 · QuestZDoom 17.3</sub></p>

Project conceptualized, directed and coordinated by **PresidentKoopa**. All coding done by agentic **Claude**.

<p align="center"><img src="docs/img/armoury.png" alt="Every Bloom VR weapon in its cube look, side and three-quarter" width="100%"></p>

<p align="center"><sub>Every weapon in its cube look (Gun Look's default), side and three-quarter, rendered from the pack's own
<code>meshes/cube</code> by <code>tools/readme_art/</code>. Not a game screenshot.</sub></p>

**[Install](#install)** · **[The guns](#the-guns)** · **[Reloading](#reloading)** · **[Gun Look](#gun-look)** ·
**[With the series](#with-the-series)** · **[Options](#options)** · **[Progress](#progress)** · **[Credits](#credits)**

| | |
|---|---|
| **Download** | [RSQ_Bloom_Reloaded_0.1.pk3](https://github.com/presidentkoopa/RSQ_Bloom_Reloaded/raw/main/pk3/RSQ_Bloom_Reloaded_0.1.pk3) |
| **Plays on** | QuestZDoom 17.3, on doom2.wad. No engine changes, no ACS. |
| **Needs** | Bloom (`BloomFINALVERSION.pk3`), loaded first. |
| **What it is** | A VR weapon pack for Drugod and Rolls3D's Bloom, built to the [RSQ UBQ Series](https://github.com/presidentkoopa/RSQ_UBQSeries) standard. |

<p align="center"><img src="docs/img/divider.png" alt=""></p>

- **Both players' arsenals.** Caleb's Blood weapons and the Marine's Doom weapons, each locked to its player as in Bloom.
  Every shot, projectile, damage figure and fire sound is Bloom's own.
- **Reload like you mean it.** Break the shotguns, feed the Tommy Gun's drum, pump the Shotgun, rack the Pistol's slide.
- **Two looks, one switch.** Cube weapons made from Bloom's own 3D pickup voxels (the default), or full 3D models. Both
  hands always match.
- **A weapon in each hand.** Pick up a second one and the Dual Wield key puts it in your off hand.

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="install"></a><img src="docs/img/h2_install.gif" alt="Install">

```
doom2.wad (IWAD)  ->  BloomFINALVERSION.pk3  ->  RSQ_Bloom_Reloaded_0.1.pk3  ->  RSQ series pk3s
```

- Bloom's weapons become the VR weapons by name, wherever they appear; its Guns Akimbo twins become the same VR gun.
- On the floor the weapons show Bloom's own pickup voxels.

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="the-guns"></a><img src="docs/img/h2_the-guns.gif" alt="The guns">

Numbers and behaviour from Bloom's own code (`tools/lib/guns.py` reads them into the build).

**Caleb**

| Slot | Weapon | Fire | Second trigger | Holds | Reload by hand |
|---|---|---|---|---|---|
| 1 | **Pitchfork** | Blood's own stab where the fork points; hold to stab again | - | - | - |
| 2 | **Flare Gun** | a flare | **the big flare**, the loaded flare and 7 more | 1 | breaks open, one flare, flick it shut |
| 2 | **Colt** | one shot a pull | - | 7 + 1 | the magazine, then rack the slide if it ran dry (it locks back) |
| 3 | **Sawed-Off** | one barrel | **both barrels** | 2 | breaks open, a shell into each barrel, flick it shut |
| 3 | **Single Barrel Shotgun** | one shell | - | 1 | breaks open, one shell, flick it shut |
| 4 | **Tommy Gun** | automatic, open bolt (a real Thompson's) | **the sweeping spray** | 50 | the drum, then cock the bolt if it ran dry |
| 5 | **Napalm Launcher** | napalm | **the napalm bomb**, 12 from the canister | 50 | the fuel canister under it |
| 7 | **Spray Can** | the spray, while held | - | your cans | - |
| 8 | **Tesla Rifle** | tesla bolts | **the charged ball**, 35 from the battery | 100 | the coil housing on top lifts out: the battery |
| 9 | **Life Leech** | winds up, then streams | - | - | - |

**The Marine**

| Slot | Weapon | Fire | Second trigger | Holds | Reload by hand |
|---|---|---|---|---|---|
| 2 | **Pistol** | one shot a pull | - | 15 + 1 | the magazine, then rack the slide if it ran dry (it locks back) |
| 3 | **Shotgun** | 7 pellets, pump after each shot | - | 8 | shells one at a time into the side port with the pump back, then pump it home |
| 3 | **Super Shotgun** | one barrel | **both barrels** | 2 | breaks open, a shell into each barrel, flick it shut |
| 4 | **Chaingun** | automatic, a shot every tic as in Bloom; the barrels spin | - | 100 | the ammo box, then the handle if it ran dry |
| 5 | **Rocket Launcher** | rockets | - | 7 | the drum swings out, rockets in one at a time, flick it shut |
| 6 | **Plasma Rifle** | plasma | - | 50 | the cell, then the handle if it ran dry |
| 6 | **UAC Flamethrower** | a stream of fire | - | 200 | the fuel tank under it |
| 6 | **UAC Frost Gun** | frost plasma | - | 100 | the coolant cells |
| 7 | **UAC Tesla Cannon** | bursts of five | **a charged stream** | 100 | the battery in the stock |
| 7 | **BFG 9000** | the BFG, after its wind-up | - | 200, five shots | the cell block under the barrel |

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="reloading"></a><img src="docs/img/h2_reloading.gif" alt="Reloading">

- **By hand (VR Reloading on, the default).** Press Reload: the magazine, drum, box or cell drops, or the shotgun breaks
  open. Pull your off trigger away from the gun to take a fresh one, bring it to the gun, push it home. After a dry
  reload, take the slide, handle or bolt with your off hand and pull it back.
- **The pump Shotgun.** Pull the pump back, push shells one at a time into the side port, push the pump home. After each
  shot, work the pump with your off hand (Manual Pump on, the default), or the gun pumps itself.
- **By button.** VR Reloading off, or a weapon in each hand: Reload does the whole reload. With two, one press reloads both.
- **By gesture.** Flick a gun down (or point it down and pull its trigger: Reload Gesture) and that gun reloads.

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="gun-look"></a><img src="docs/img/h2_gun-look.gif" alt="Gun Look">

**Gun Look**, at the top of the options, switches every weapon between **Cube** (the default) and **Original**, in both
hands at once. Each look reloads against its own measurements, and a weapon changes look once your off hand is empty and
it is not firing.

- **The cube weapons** are made from Bloom's own pickup voxels, so they have a real far side: each voxel split 512 ways
  with its edges rounded, every colour kept.
- **The Colt**: Bloom's Colt voxel is only 4 voxels thick, so its cube look is our own Colt model in 2 mm cubes, painted
  from Bloom's Colt voxel.
- **The Pitchfork** has no voxel; its model is ours, from its first-person sprite.

`tools/cube_guns.py` makes the cube meshes (`meshes/cube/`), reading the voxels from Bloom's pk3 (`BLOOM_PK3`);
`python3 tools/build.py --pk3` builds both looks into the one pk3.

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="with-the-series"></a><img src="docs/img/h2_with-the-series.gif" alt="With the series">

- **RSQ Wheel**: every weapon has its card, from Bloom's own pickup art.
- **RSQ Grenade**: the quick grenade key throws RSQ Grenade's grenade when it is loaded.
- **The series' buttons**: kick, Dual Wield, Reload, the reload gesture.

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="options"></a><img src="docs/img/h2_options.gif" alt="Options">

Options > Bloom VR Weapons. Every row has its tooltip in the menu.

<!-- GEN:options -->
**Bloom VR Weapons**

| Option | Default | What it does |
|---|---|---|
| Gun Look | Cube | Shows your guns as their own models, or built from cubes like Bloom's own voxels. |
| VR Hands | On | Shows your VR hands on the controllers. |
| Hand Skin Tone | As Drawn | Changes the color of your VR hands. |
| Off-Hand Ammo | On | Shows the loaded rounds of the gun in your off hand on the HUD. |
| **Reloading** | | |
| VR Reloading | On | Reload by hand: drop the magazine, take a new one and push it in. Off, the Reload button reloads the gun for you. |
| Reload Gesture | Flick Down | The move that reloads a gun by gesture: point it down and pull its trigger, or flick it down. |
| Magazine From | Anywhere | Where your off hand can take a fresh magazine: anywhere away from the gun, or low by your belt. |
| Rig Pouch Only | On | With the Tactical Rig loaded, every reload takes its ammo from the rig's pouch only. |
| Shells Per Insert | 4 | How many shells one push loads into the Over and Under. |
| Auto Slide Release | Off | A fresh magazine makes the gun ready to fire. Off, you pull the bolt yourself. |
| Manual Pump | On | Work the Shotgun's pump with your off hand after each shot. Off, it pumps itself. |
| Dual Reload Gesture | On | With a gun in each hand, the reload gesture reloads the gun that makes it. |
| **Combat** | | |
| True Bullets | On | Your shots fly as real bullets with glowing trails. Off gives Bloom's instant shots. |
| Ballistics | Max | Extra hit effects: chips, dust and sparks off what you hit. Stock is Bloom's own. |
| VR Punching | On | A real punch with a free hand or the fists lands a hit. |
| **Weapons** | | |
| Alt-Fires | On | The second trigger fires both barrels, throws the spike bomb and switches the RailBow scope. |
| Recoil | On | Each gun kicks back in your hand when it fires. |
| Two-Hand Grip | QuestZDoom's own setting | Hold a gun with both hands to steady your aim. |
| **Casings** | | |
| Cases From The Port | On | Empty cases fly from each gun's ejection port. |

**Dual Wield**

| Option | Default | What it does |
|---|---|---|
| Dual Wield | On | The Dual button puts your gun's twin in your other hand. |
| Needs A Second Gun | On | You must pick up a second gun before you can carry a pair. |
| **Guns** | | |
| Pitchfork | Off | Lets you hold a Pitchfork in each hand. |
| Sawed-Off | On | Lets you hold a Sawed-Off in each hand. |
| Single Barrel Shotgun | On | Lets you hold a Single Barrel Shotgun in each hand. |
| Tommy-Gun | On | Lets you hold a Tommy-Gun in each hand. |
| Flaregun | On | Lets you hold a Flaregun in each hand. |
| Colt | On | Lets you hold a Colt in each hand. |
| Spray Can | On | Lets you hold a Spray Can in each hand. |
| Napalm Launcher | On | Lets you hold a Napalm Launcher in each hand. |
| Tesla Rifle | On | Lets you hold a Tesla Rifle in each hand. |
| Life Leech | Off | Lets you hold a Life Leech in each hand. |
| Pistol | On | Lets you hold a Pistol in each hand. |
| Shotgun | On | Lets you hold a Shotgun in each hand. |
| Super Shotgun | On | Lets you hold a Super Shotgun in each hand. |
| Chaingun | On | Lets you hold a Chaingun in each hand. |
| FlameThrower | On | Lets you hold a FlameThrower in each hand. |
| FrostGun | On | Lets you hold a FrostGun in each hand. |
| Rocket Launcher | On | Lets you hold a Rocket Launcher in each hand. |
| Plasma Rifle | On | Lets you hold a Plasma Rifle in each hand. |
| Tesla Cannon | On | Lets you hold a Tesla Cannon in each hand. |
| BFG 9000 | On | Lets you hold a BFG 9000 in each hand. |

**Test and Debug**

| Option | Default | What it does |
|---|---|---|
| **Reloading** | | |
| Point Down Angle | 85 (40 to 85) | How far below where you look a gun must point for Point Down, Shoot to reload instead of fire, in degrees. |
| Hip Pouch Depth | 0.35 (0.15 to 0.80) | How far below your eyes the low magazine spot sits, in meters. |
| **Bullets** | | |
| True Bullet Speed | 80.0 (20 to 400) | How fast your bullets fly. 80 is the standard. |
| **Debug** | | |
| Replace Weapons | On | Bloom's weapons become the VR guns. Off keeps its own weapons. |
<!-- /GEN:options -->

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="progress"></a><img src="docs/img/h2_progress.gif" alt="Progress">

**About 80% of the pack's plan, 2026-12-17.**

| | |
|---|---|
| **Done** | Twenty weapons with Bloom's own shots, damage and sounds; reloads by hand, by button and by gesture; the pump Shotgun; the Tommy Gun's open bolt; dual wield; Gun Look; RSQ Wheel cards; tooltips on every option. |
| **Rig** | The rig's robot reloads every hand-reload weapon in both hands and both looks, for both players, racking slides and handles and working the pump; every weapon fires in both looks. |
| **Next** | Bloom's Chainsaw, Fist and Hand Grenades; the Voodoo Doll and the dynamite family; second triggers for the weapons that have none. |

<p align="right"><a href="#install">top &uarr;</a></p>

<p align="center"><img src="docs/img/divider.png" alt=""></p>

<a name="credits"></a><img src="docs/img/h2_credits.gif" alt="Credits">

- **Bloom**: concept by Drugod and Rolls3D; ACS, DECORATE and maps by Drugod; ACS, DECORATE and tweaks by Ozymandias81;
  sprites, new weapons, textures and 3D models by Rolls3D; and everyone in Bloom's CREDITS_BlooM.txt. Blood's art and
  sounds are Monolith's. The pack ships none of Bloom's files and plays its sounds by name.
- **Meshes** (the Original look): Caleb's guns from iAmErmac's ZBloody Hell VR weapons pack; the Colt is Weapons of Saturn
  Reloaded's 1911; the Marine's guns are Vanilla+'s.
- **Cube weapons**: Voxel CubeKit by TefMeister, with our voxel and model samplers.
- **Sounds** Bloom has none for (reloads, draw, dry fire, the pump): RS Combat FX.
- `CREDITS.txt` has the full list.
