# Game 1.0 mechanics and patches

What you get: the changes that make old advice wrong, with what to do about each. For players coming from Early Access or PoE 1. Versions 1.0.0 to 1.0.1.

Back to the [index](INDEX.md). This is a summary in our own words and it is not complete. Read the official patch notes for your version.

**On this page:** [Early Access](#do-not-assume-early-access) | [Increased and more](#increased-and-more) | [1.0.0](#100) | [Hotfixes](#100b-and-100c-hotfixes) | [1.0.1](#101-and-its-hotfixes) | [Checklist](#checklist-after-a-patch)

## Do not assume Early Access

Version 1.0 changed many Early Access 0.x rules. Old guides can be wrong about weapon mods, passive nodes, gems and currency. Why it matters: you can spend currency on an item that no longer does what the guide says.

Check which version a guide is for. Treat numbers from 0.x or unknown versions as suspect, test the item or gem in PoB, and verify in game before you spend a lot.

## Increased and more

**Increased** bonuses add together. A **more** bonus multiplies the result by itself. Some 1.0 caster weapons roll "more", so this matters.

<p align="center"><img src="../docs/images/increased-vs-more.svg" alt="Starting at 200 damage, 50 percent increased gives 250 and 50 percent more gives 300" width="820"></p>

Worked example (invented numbers). Base damage 100, and you already have 100% increased, so 200.

| Add | Calculation | Result | Gain |
|---|---|---|---|
| 50% increased | 100 x (1 + 1.00 + 0.50) | 250 | +25% |
| 50% more | 100 x (1 + 1.00) x 1.50 | 300 | +50% |

Second example: two "more" bonuses of 20% and 30% give 1.20 x 1.30 = 1.56, so +56%, not +50%.

## 1.0.0

### Caster weapons

- The maximum "+ to level of all Spell Skills" went down. On foci, wands and staves this mod is now a **prefix**, so it competes with damage prefixes.

| Weapon | Early Access maximum | 1.0 maximum |
|---|---|---|
| Focus | +2 | +1 |
| Wand | +4 | +3 (+4 for one damage type, such as Chaos) |
| Staff | +6 | +4 (+5 for one damage type) |

- Damage prefixes on staves, wands and foci can now be "more" Spell or Chaos damage, not only "increased". Compare old and new weapons in PoB.

> [!TIP]
> Test a new weapon against your old one: `python tools/poe2.py list --slot "Weapon 1"` after copying a trade results page.

### Chaos damage over time

**Decay** is a new Chaos debuff, applied by skills such as Essence Drain, Contagion and Profane Ritual. It does nothing alone. Some skills remove it to deal more damage.

How: build up first, then consume. A skill that consumes much faster than you apply will run out, so watch its uptime.

### Campaign, classes and tree

- The campaign has Acts 5 and 6, with no interludes.
- New classes include Duelist and Shadow (verify the full list in game).
- The passive tree was reworked. Many generic critical, bleed and poison nodes were removed. Flask scaling was improved, and there can be up to 6 Charm slots (verify).

### Endgame

- The main Atlas tree uses 75 points, from maps in the Precursor Fortress, Arbiters and some modified areas. League mechanics have their own trees. Breach, Delirium and Ritual pinnacle bosses give 3 points to theirs; the number for Expedition bosses is not confirmed.

## 1.0.0b and 1.0.0c (hotfixes)

- Gold cost to recruit and upgrade Conquerors troops was halved.
- Endgame Conquerors missions gained a guaranteed Gold chest for the map owner.
- Veteran (+50% Army Power) and Elite (+100%) troops appear at recruitment posts.
- Upgrade materials were renamed Sanguar Resin, Thread and Oil.
- Commanders can get Verisium Alloys with Expedition Tablets.
- Conquerors battles in endgame maps can be retried after your character dies.

## 1.0.1 and its hotfixes

- Decay on a boss now counts as missing life when the boss chooses its behaviour and skills. Expect later phases sooner.
- Some jewellery mod values and weights changed (Chaos damage on rings, Spell damage on amulets, Cast Speed). Old items update their ranges only when you use a Divine Orb (verify).
- A button to reattempt a Conquerors battle appears when your army is dead (1.0.1).
- Sevira has 50% more life, several skills apply Corrupted Blood, you have unlimited revives, you cannot pause the fight and she has pinnacle loot. Commanders spend fewer troops. Warlords appear only in Tier 15 and higher.

## Path of Building 2

PoB 2 v0.28.0 has the 1.0.1 tree and fixes a duration penalty that was applied twice for Swift Affliction. Shown DPS can change after a PoB update even when your build did not.

## Common mistakes

- Using a 0.x build guide without checking.
- Adding "increased" and "more" together.
- Blaming your build when a PoB update changed the calculation.

## Checklist after a patch

- [ ] Read the notes for your skill, ascendancy and main items.
- [ ] Update PoB and run `python tools/poe2.py import <link>` or `sync` again.
- [ ] Refresh the local database: `python tools/poe2.py db --force`.
- [ ] Recheck prices before buying.

Related: [Leveling up your build](Leveling-Up-Your-Build.md) | [Crafting reference](reference/Crafting-Reference.md) | [Waystones and Atlas](reference/Waystones-and-Atlas.md) | [Glossary](Glossary.md)
