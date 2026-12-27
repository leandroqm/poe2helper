# Bosses and access

What you get: how to reach each pinnacle boss and how to prepare. For endgame players. Game 1.0.

Back to the [index](../INDEX.md). A **pinnacle boss** needs a special key. Quest versions are easier than repeatable ones. Verify in game.

**On this page:** [Keys](#how-to-get-in) | [Arbiter of Ash](#arbiter-of-ash) | [Arbiter of Divinity](#arbiter-of-divinity) | [Prepare](#prepare) | [Examples](#worked-examples)

## How to get in

| Boss or content | How to get in |
|---|---|
| Arbiter of Ash (Burning Monolith, area level 74) | 3 Crisis Fragments, one from each Citadel (Tier 15+) |
| Arbiter of Divinity (Origin Tower, area level 79) | Origin Core, made from Origin Spark and Origin Cradle |
| Kulemak (Abyss) | Kulemak's Invitation, from Abyssal bosses |
| King in the Mists (Ritual) | An Audience with the King, from Ritual |
| Xesht (Breach) | Breachstone at the Realmgate |
| Delirium pinnacle | Simulacrum on a map with 100% or more Deliriousness |
| Expedition | The Triskelion Reforged (see the quest with Makoru) |
| Trialmaster (Trial of Chaos) | Keys from the last chamber |
| Zarokh (Trial of the Sekhemas) | End of the fourth floor |
| Atziri's Temple | Energise crystals with Vaal Beacons |
| Sevira (Conquerors) | Three Signets and the quest with Varric, see [faction wars](../Conquerors-Faction-Wars.md#sevira) |

A **Splinter** is a piece of a key: collect enough to make one.

## Arbiter of Ash

```mermaid
flowchart LR
    A["Iron Citadel, Count Geonor"] --> D["3 Crisis Fragments"]
    B["Copper Citadel, Jamanra"] --> D
    C["Stone Citadel, Doryani"] --> D
    D --> E["Burning Monolith"]
    E --> F["Arbiter of Ash"]
```

Waystone Drop Chance bonuses give a chance of extra fragments.

## Arbiter of Divinity

```mermaid
flowchart LR
    A["Patriarch Halls"] --> S["Origin Spark"]
    B["Matriarch Halls"] --> C["Origin Cradle"]
    S --> K["Origin Core"]
    C --> K
    K --> T["Origin Tower"]
```

The Halls as sources are inferred from the names (verify).

## Prepare

- Resistances at the cap, checked with `python tools/poe2.py status`.
- Know your lowest max hit and the boss damage type.
- Flasks filled; charms chosen for the boss.
- Enough revives: more Waystone mods mean fewer.
- Try the quest version first to learn the patterns.

Drop tables are not listed here. To look up a name: run `python tools/poe2.py db` once, then `python tools/poe2.py search "Arbiter of Ash"`.

## Worked examples

Invented numbers.

### Run it or sell the key?

A key sells for 3 Divine. A run averages 2.5 Divine in drops and takes 15 minutes. Selling wins: 3 is more than 2.5, with no death risk. Run it if you enjoy it or if drops average more than 3.

### A rare drop

A boss drops a valuable item 1 time in 20 (5%). The chance of not seeing it in 20 runs is 0.95^20 = 36%. Do not plan your budget around it.

## Common mistakes

- Using your only key before learning the fight.
- Entering with the wrong resistances.
- Counting a lucky drop as normal income.

## Checklist

- [ ] Key ready.
- [ ] Defences fit the boss damage.
- [ ] Inventory space for loot.

Related: [Waystones and Atlas](Waystones-and-Atlas.md) | [Leveling up your build](../Leveling-Up-Your-Build.md)
