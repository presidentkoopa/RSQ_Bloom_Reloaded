// RSQ Bloom Reloaded: the weapons whose own code is more than a gun's (tools/lib/guns.py base=...). Each port is of Blood's
// own code in ZBloody Hell (actors/Weapons/*.txt, acssrc/BloodyHell.acs), cited where it is used. No ACS: the scripts the
// parent runs are ported here.

// The Life Leech (Bloom: Actors/Blood_Weapons.txt LifeLeech Fire). Its cost runs Bloom's LifeLeechCheck, which Bloom ships
// compiled only; this is ZBloody Hell's script 603 (acssrc/BloodyHell.acs), which Bloom's Life Leech came from (to confirm).
//: LifeLeechShot with its spread (the gun's missile path), its light and
// three twinkles each shot, and BloodyHell.acs script 603 for the cost: one Essence, or with none, 4 Spirit Armor if there
// is any and 2 health of yours either way ("In blood you lose hp with or without armor and staff hurts armor").
class RSQBM_LeechBase : RSQBM_Gun abstract
{
	override bool DirectReady() { return true; }	// it never runs dry: with no Essence it feeds on you
	override void DirectSpend()
	{
		if (!Owner) return;
		let ess = Owner.FindInventory('EssencePower');
		if (ess && ess.Amount >= 1) { ess.Amount--; return; }
		let sa = Owner.FindInventory('SpiritArmor');
		if (sa && sa.Amount > 0) sa.Amount = max(0, sa.Amount - 4);
		Owner.DamageMobj(null, null, 2, 'None');
	}
	override void AfterShot(Actor shooter)
	{
		class<Actor> lt = RSQBM_Util.ClsActor('LifeLeechLightSpawner2');
		class<Actor> tw = RSQBM_Util.ClsActor('LifeLeechTwinkle');
		if (lt) shooter.A_SpawnItemEx(lt, 0, 0, 0);
		if (tw) for (int i = 0; i < 3; i++) shooter.A_SpawnItemEx(tw, frandom(-3, 3), frandom(-5, 5), frandom(40, 50));
	}
}

// The Pitchfork (Blood's Pitchfork Fire): no ammunition; its stab is the gun's melee path with Blood's own four short
// A_FireBullets and A_Punch (guns.py). In VR the stab goes where the fork points.
class RSQBM_ForkBase : RSQBM_Gun abstract
{
	override bool DirectReady() { return true; }
	override void DirectSpend() {}
}
