# Path of Exile 2 vault

Guides for any class and build, for new and returning players. Plain Markdown, so GitHub and Obsidian can both open them.

Game version: 1.0.0 to 1.0.1 (league: Conquerors of Wraeclast), gathered in December 2026. Patches change things. "Verify in game" marks facts that are uncertain.

## Map of the guides

```mermaid
flowchart TD
    Start["Start here"] --> Gear["Leveling up your build"]
    Start --> Terms["Glossary"]
    Gear --> Craft["Profit crafting"]
    Gear --> Trade["Currency Exchange and trade"]
    Craft --> CraftRef["Crafting reference"]
    Trade --> Gold["Gold farming"]
    Gear --> Maps["Waystones and Atlas"]
    Maps --> Bosses["Bosses and access"]
    Maps --> League["Conquerors league"]
    League --> Wars["Faction wars"]
    Patches["Mechanics and patches"] -.-> Gear
```

## I want to...

| I want to... | Read | Helpful command |
|---|---|---|
| Stop dying | [Leveling up your build](Leveling-Up-Your-Build.md) | `python tools/poe2.py status` |
| Pick my next upgrade | [Leveling up your build](Leveling-Up-Your-Build.md) | `python tools/poe2.py passives` |
| Understand a word | [Glossary](Glossary.md) | `python tools/poe2.py search <term>` |
| Know what 1.0 changed | [Mechanics and patches](PoE2-1.0-Mechanics-and-Patches.md) | |
| Buy gear | [Currency Exchange and trade](Currency-Exchange-and-Trade.md) | `python tools/poe2.py trade` |
| Earn currency by flipping | [Currency Exchange and trade](Currency-Exchange-and-Trade.md) | `python tools/poe2.py exchange` |
| Craft for profit | [Profit crafting](Profit-Crafting-1.0.md) | `python tools/poe2.py prices` |
| Look up a crafting material | [Crafting reference](reference/Crafting-Reference.md) | `python tools/poe2.py search <term>` |
| Get more Gold | [Gold farming](reference/Gold-Farming.md) | |
| Keep my Waystones coming | [Waystones and Atlas](reference/Waystones-and-Atlas.md) | |
| Reach a pinnacle boss | [Bosses and access](reference/Bosses-and-Access.md) | |
| Start the league content | [Conquerors league](reference/Conquerors-League.md) | |
| Win big battles | [Faction wars](Conquerors-Faction-Wars.md) | |

To search the local database, build it once with `python tools/poe2.py db`.

## Your own notes

Name them `My-<topic>.md`. Git ignores them. The tools may also write `Current-Build-Auto.md` and `Currency-Flips-Auto.md`, which Git ignores too.
