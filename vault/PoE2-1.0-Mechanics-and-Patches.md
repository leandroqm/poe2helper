# Game 1.0 mechanics and patches

What you get: the changes that make old advice wrong, with what to do about each. For players coming from Early Access or PoE 1. Versions 1.0.0 to 1.0.1.

Back to the [index](INDEX.md). This is a summary in our own words and it is not complete. Read the official patch notes for your version.

**On this page:** [Early Access](#do-not-assume-early-access) | [Increased and more](#increased-and-more) | [1.0.0](#100) | [Hotfixes](#100b-and-100c-hotfixes) | [1.0.1](#101-and-its-hotfixes) | [Checklist](#checklist-after-a-patch)

## Do not assume Early Access

Version 1.0 changed many Early Access 0.x rules. Old guides can be wrong about weapon mods, passive nodes, gems and currency. Why it matters: you can spend currency on an item that no longer does what the guide says.

```mermaid
flowchart LR
    A["You find a guide"] --> B{"Which version is it for?"}
    B -->|"1.0 or later"| C["Check the item or gem in PoB"]
    B -->|"0.x or unknown"| D["Treat every number as suspect"]
    D --> C
    C --> E["Verify in game before spending a lot"]
```

## Increased and more

**Increased** bonuses add together. A **more** bonus multiplies the result by itself. Some 1.0 caster weapons roll "more", so this matters.

Worked example (invented numbers). Base damage 100, and you already have 100% increased, so 200.

| Add | Calculation | Result | Gain |
|---|---|---|---|
| 50% increased | 100 x (1 + 1.00 + 0.50) | 250 | +25% |
| 50% more | 100 x (1 + 1.00) x 1.50 | 300 | +50% |

Second example: two "more" bonuses of 20% and 30% give 1.20 x 1.30 = 1.56, so +56%, not +50%.

## 1.0.0

### Caster weapons

- The maximum "+ to level of all Spell Skills" went down.

| Weapon | Early Access maximum | 1.0 maximum |
|---|---|---|
| Focus | +2 (suffix) | +1 (now a prefix) |
| Wand | +4 | +3 |
| Staff | highest ceiling | still the highest ceiling |

- Damage prefixes on staves, wands and foci can now be "more" Spell or Chaos damage, not only "increased". Compare old and new weapons in PoB.

> [!TIP]
> Test a new weapon against your old one: `python tools/poe2.py list --slot "Weapon 1"` after copying a trade results page.

### Chaos damage over time

**Decay** is a new Chaos debuff, applied by skills such as Essence Drain, Contagion and Profane Ritual. It does nothing alone. Some skills remove it to deal more damage.

```mermaid
sequenceDiagram
    participant You
    participant Enemy
    You->>Enemy: Apply Decay with a Chaos skill
    Note over Enemy: Decay builds up and does nothing yet
    You->>Enemy: Use a skill that consumes Decay
    Enemy-->>You: Extra damage while Decay is left
```

How: build up first, then consume. A skill that consumes much faster than you apply will run out, so watch its uptime.

### Campaign, classes and tree

- The campaign has Acts 5 and 6, with no interludes.
- New classes include Duelist and Shadow (verify the full list in game).
- The passive tree was reworked. Many generic critical, bleed and poison nodes were removed. Flask scaling was improved, and there can be up to 6 Charm slots (verify).

### Endgame

- The Atlas tree uses 75 points, earned mainly from Fortress maps. League pinnacle bosses give 3 points, except Expedition (verify).

## 1.0.0b and 1.0.0c (hotfixes)

- Gold cost to recruit and upgrade Conquerors troops was halved.
- Endgame Conquerors missions gained a guaranteed Gold chest for the map owner.
- Veteran (+50% Army Power) and Elite (+100%) troops appear at recruitment posts.
- Upgrade materials were renamed Sanguar Resin, Thread and Oil.
- Commanders can get Verisium Alloys with Expedition Tablets.
- Conquerors battles in endgame maps can be retried after death.

## 1.0.1 and its hotfixes

- Decay damage on a boss now counts as lost life for boss behaviour. Expect later phases sooner.
- Some jewellery mod values and weights changed (Chaos damage on rings, Spell damage on amulets, Cast Speed). Old items update their ranges only when you use a Divine Orb (verify).
- Sevira has more life, unlimited revives and pinnacle loot. Commanders spend fewer troops. Warlords appear only in Tier 15 and higher.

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
