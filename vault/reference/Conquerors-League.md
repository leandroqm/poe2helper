# Conquerors of Wraeclast league

What you get: the league loop in one page. For players new to it. Game 1.0.

Back to the [index](../INDEX.md). Strategy is in [faction wars](../Conquerors-Faction-Wars.md).

## The loop

In this league you lead an army as well as your character. Troops cost **Gold**, and winning gives rewards and castles.

```mermaid
flowchart TD
    A["Recruit troops from Varric"] --> B["Win missions and endgame battles"]
    B --> C["Grow your stronghold"]
    C --> D["Take castles"]
    D --> E["Treasury rooms, rarity, new Atlas start points"]
    D --> F["Lords and warlords"]
    F --> G["Sevira"]
    C --> A
```

## Basics

- Recruit troops from Varric with Gold, place them in missions and beat the enemy commander.
- Endgame: build a stronghold as Ezomyte, Maraketh or Karui. Karui buildings use Jade.
- Up to three Commanders clear the Atlas with troops and Waystones; they can also use Towers or Tablets.
- After the endgame story, you can take many castles.
- Mark of Silas weakens a castle garrison.

## Castles

Counts from a December 2026 snapshot (verify):

| Faction | Castles | Total castle Power |
|---|---|---|
| Ezomyte | 33 | 91,000 |
| Maraketh | 40 | 70,000 |
| Karui | 26 | 220,000 |

Karui castles are fewer and much stronger on average.

## Reforge materials

| Material | Effect |
|---|---|
| Forgemark | A random fractured mod (locked) from the normal pool |
| Bloodmark | An exclusive Bloodforged mod, only one per item |
| Sanguar Resin, Thread or Oil | Raise a Forgemark mod by one tier |

## Sovereign of Silas

Take The Last Bastion, defeat the lords and warlords, then face [Sevira](../Conquerors-Faction-Wars.md#sevira).

## Worked examples

### Average castle size

From the table above: 91,000 / 33 = about 2,760 for Ezomyte, 70,000 / 40 = 1,750 for Maraketh, and 220,000 / 26 = about 8,460 for Karui. Real castles vary, so check each one.

### Can you attack?

Invented numbers: your army is 1,800 power and a castle shows 2,800. A head-on fight is risky. Use Mark of Silas to weaken the garrison, or pick a smaller castle first.

## Tips and checklist

- Start with nearby, small castles.
- [ ] Gold saved for replacements.
- [ ] Reward materials priced before use: `python tools/poe2.py prices`.

Related: [Faction wars](../Conquerors-Faction-Wars.md) | [Gold farming](Gold-Farming.md) | [Glossary](../Glossary.md)
