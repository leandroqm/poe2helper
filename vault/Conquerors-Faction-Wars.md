# Conquerors: faction wars

What you get: how to fight army battles cheaply, use Commanders and reach Sevira. For players in the league endgame. Game 1.0.0 to 1.0.1, Conquerors of Wraeclast.

Back to the [index](INDEX.md). Much of this comes from community guides and short tests. Treat it as advice and verify in game. Basics are in the [league reference](reference/Conquerors-League.md).

Words used below: **Supplies** pay for stronghold buildings, such as the Cathedral and the Draiocht Grove of the Ezomyte. **Spoils of War** hold the items your Commanders bring back. **Signets** are the three keys to the final boss.

**On this page:** [A battle](#how-a-battle-goes) | [Lean army](#keep-the-army-lean) | [Formation](#formation-corner-box) | [Ezomyte example](#ezomyte-example) | [Commanders](#commanders) | [Sevira](#sevira) | [Checklist](#checklist)

## How a battle goes

You recruit troops with Gold, place them on a grid and kill the enemy commander. Troops you lose cost Gold to replace, so winning with few losses is the real goal.

If your army dies, use the reattempt button (added in 1.0.1). It returns you to the start of the battle with all your troops.

## Keep the army lean

One community guide reports that enemy army power grows with the power you bring. This is not confirmed elsewhere. It is still sensible to:

- Bring enough power to win with good synergy, not your whole army.
- If enemies become too strong, run some lower tier Waystones with a smaller army and see if they drop.
- Track your losses and Gold spent.

## Formation: corner box

Why a corner: two sides of your block have no enemies, so fewer troops take hits and support effects reach more of your army.

**Adjacent** means front, back, left and right. Diagonals do not count (community source).

<p align="center"><img src="../docs/images/corner-box.svg" alt="Corner formation with archers in the corner, healers and buff troops beside them and melee troops outside; effects reach the four sides, not diagonals" width="880"></p>

- Do not spread troops in a thin line.
- Put troops with ranged damage reduction outside, when you have them.
- Check that each buff troop actually touches the troops it should help.

## Ezomyte example

| Unit | Role | Note |
|---|---|---|
| Seraph of Blind Devotion (Cathedral) | Adjacent allies get Endurance, reported as 50% more life | Some guides say allies are also reborn. Not confirmed; check the tooltip |
| Spriggans (Draiocht Grove) | Support the block | The upgrade improves them |
| Adventurers | Same Endurance as the Seraph | May be redundant beside Seraphs |
| Thaumaturgists | Area damage | The Thaumaturgic Wing upgrade makes them stronger |

A reasonable build order: a stable front line and healers, then the Cathedral, then troop upgrades. Do not spend Supplies on side buildings while saving for a key building.

### Worked example: army size

Army Power per unit, from a December 2026 snapshot (verify): Seraph 40, soldier 4, Thaumaturgist 8, Spriggan 6.

| Troops | Count | Power |
|---|---|---|
| Seraphs | 20 | 800 |
| Soldiers | 100 | 400 |
| Thaumaturgists | 40 | 320 |
| Spriggans | 40 | 240 |
| Total | 200 | 1,760 |

If you own 70 Seraphs, bringing all of them adds 50 x 40 = 2,000 power and Gold at risk. Keep them in reserve until you need them.

### Worked example: cost of losses

Invented costs: a Seraph costs 400 Gold, a soldier 25.

- Formation A loses 2 Seraphs and 40 soldiers: 800 + 1,000 = 1,800 Gold per battle.
- Formation B loses 0 Seraphs and 20 soldiers: 500 Gold per battle.

Over 10 battles, B saves 13,000 Gold.

## Commanders

Up to three **Commanders** clear Atlas maps for you in real time, reportedly also while you are offline.

- Travel starts from the last map they did, so give each one a nearby region.
- They lose troops on every map, more with many modifiers. Send cheap troops; keep your best for your own battles.
- Collect their items from the Spoils of War. Gold from their maps does not reach you (verify).
- Expedition Tablets can give Verisium Alloys.
- Unknown: failure chance, time per map, and Commander bonuses.

> [!TIP]
> Test them yourself: give each the same troops and similar Waystones, then record losses and loot.

## Sevira

The league's final boss. Route:

1. Bring her three Signets.
2. Win the battle on the way to her sanctuary (area level 80).
3. Call Varric.
4. Place the rings on the guardians.
5. Fight Sevira.
6. Take the Sanguar Vault Key.
7. Open the vault before you leave.
8. Talk to Althea and pick a reward.

Fight notes (reported):

| Moment | What happens | Do this |
|---|---|---|
| Whole fight | Physical damage; several skills apply Corrupted Blood (1.0.1); a heavy bite cannot be blocked; no pausing | Bring physical defence and an answer to Corrupted Blood; dodge the bite |
| Low life | She flees and bats fill the arena | Follow by the clear end |
| Next phase | A sea of blood appears | Stay out of it |

She has 50% more life since 1.0.1 and you have unlimited revives.

Althea lets you choose one Perfect Forgemark material: Sovereign Iron (weapons and quivers), Undying Hide (armour and belts) or Eternal Gold (amulets and rings). Compare current prices with `python tools/poe2.py prices` before you choose.

## Common mistakes

- Sending the whole army to a normal map.
- Placing a buff troop diagonally and thinking it works.
- Giving Commanders your best troops.
- Leaving the vault unopened.

## Checklist

- [ ] Army sized to the battle.
- [ ] Buff troops adjacent to the front line.
- [ ] Losses written down.
- [ ] Commanders given cheap troops and nearby maps.

Related: [Conquerors league](reference/Conquerors-League.md) | [Gold farming](reference/Gold-Farming.md) | [Bosses and access](reference/Bosses-and-Access.md)
