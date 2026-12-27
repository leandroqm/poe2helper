# Bosses and access

What you get: how to reach each pinnacle boss and how to prepare. For endgame players. Game 1.0.

Back to the [index](../INDEX.md). A **pinnacle boss** needs a special key. Quest versions are easier than repeatable ones. Verify in game.

**On this page:** [Keys](#how-to-get-in) | [Arbiter of Ash](#arbiter-of-ash) | [Arbiter of Divinity](#arbiter-of-divinity) | [Prepare](#prepare) | [Examples](#worked-examples)

## How to get in

| Boss or content | How to get in |
|---|---|
| Arbiter of Ash (Burning Monolith, area level 74) | Quest: fragments from the Enigma Chambers in the Precursor Fortress. Repeat: 3 Crisis Fragments, one from each Citadel (Tier 15+) |
| Arbiter of Divinity (Origin Tower, area level 79) | Origin Core, made from Origin Spark and Origin Cradle |
| Kulemak (Abyss) | Kulemak's Invitation, from Abyssal bosses |
| King in the Mists (Ritual) | An Audience with the King, from Ritual |
| Xesht (Breach) | Breachstone at the Realmgate (the Atlas gate for some boss keys) |
| Delirium pinnacle | Simulacrum (300 Simulacrum Splinters), applied to a Delirium fog map with 100% or more Deliriousness |
| Expedition | The Triskelion Reforged, taken to Makoru in the Ruins of Kingsmarch (a Shattered Triskelion is repaired at the Verisium Anvil) |
| Trialmaster (Trial of Chaos) | Keys from the last chamber |
| Zarokh (Trial of the Sekhemas) | End of the fourth floor |
| Atziri's Temple | Energise crystals with Vaal Beacons |
| Sevira (Conquerors) | Three Signets and the quest with Varric, see [faction wars](../Conquerors-Faction-Wars.md#sevira) |

A **Splinter** is a piece of a key: collect enough to make one.

## Arbiter of Ash

```mermaid
flowchart LR
    A["Iron Citadel, Geonor"] --> D["3 Crisis Fragments"]
    B["Copper Citadel, Jamanra"] --> D
    C["Stone Citadel, Doryani"] --> D
    D --> E["Burning Monolith"]
    E --> F["Arbiter of Ash"]
```

The diagram shows the repeatable fight. Citadel bosses: Count Geonor (Iron), Jamanra (Copper), Doryani (Stone). Waystone Drop Chance bonuses give a chance of extra fragments.

## Arbiter of Divinity

```mermaid
flowchart LR
    A["Patriarch Halls (Phyx)"] --> S["Origin Spark"]
    B["Matriarch Halls (Phya)"] --> C["Origin Cradle"]
    S --> K["Origin Core"]
    C --> K
    K --> T["Origin Tower"]
```

Combine the Spark and the Cradle within the Origin Tower.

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

A boss drops a valuable item 1 time in 20 (5%). The chance of not seeing it in 20 runs is about 36%. Do not plan your budget around it.

## Common mistakes

- Using your only key before learning the fight.
- Entering with the wrong resistances.
- Counting a lucky drop as normal income.

## Checklist

- [ ] Key ready.
- [ ] Defences fit the boss damage.
- [ ] Inventory space for loot.

Related: [Waystones and Atlas](Waystones-and-Atlas.md) | [Leveling up your build](../Leveling-Up-Your-Build.md)
