# Crafting reference

What you get: which material does what, and how to choose. For anyone who crafts. Game 1.0.

Back to the [index](../INDEX.md). This is a summary; read tooltips for exact values and rules.

**On this page:** [Choose a tool](#choose-a-tool) | [Essences](#essences) | [Omens](#omens) | [Desecration](#desecration) | [Catalysts](#catalysts) | [Liquid Emotions](#liquid-emotions) | [Reforging](#reforging-bench) | [Examples](#worked-examples)

## Choose a tool

```mermaid
flowchart TD
    A["What do you want?"] --> B["A specific mod for sure"]
    A --> C["A random extra mod"]
    A --> D["Stronger jewellery mods"]
    A --> E["An extra passive on the amulet"]
    B --> B1["Essence"]
    C --> C1["Exalted Orb or desecration"]
    D --> D1["Catalyst"]
    E --> E1["Liquid Emotions"]
```

## Essences

An **Essence** guarantees one mod.

| Kind | Used on | Effect |
|---|---|---|
| Lesser, normal, Greater | Magic item | Becomes rare with the guaranteed mod |
| Perfect and special | Rare item | Removes a random mod and adds the guaranteed one |

Essence of the Breach adds +20% maximum quality to jewellery.

## Omens

An **Omen** sits in your inventory and changes your next action. **Sinistral** means prefix, **Dextral** means suffix.

| Omen family | What it changes |
|---|---|
| Exaltation | Add two mods, only a prefix or suffix, or a matching type |
| Whittling | A Chaos Orb removes the lowest level mod |
| Annulment | Remove two mods, only one side, or only desecrated mods |
| Crystallisation | Limits what a Perfect or Corrupted Essence or an Alloy removes |
| Necromancy | Desecration adds only a prefix or only a suffix |

## Desecration

Adds a hidden mod, revealed at the Well of Souls (Act Two). Rules: a full item loses a mod to make room; only once per item; a desecrated mod cannot be fractured.

| Bone | Target |
|---|---|
| Collarbone | Amulet, ring, belt |
| Rib | Armour |
| Jawbone | Weapon, quiver |
| Cranium | Jewel |

```mermaid
flowchart LR
    A["Rare item"] --> B["Use a bone"]
    B --> C["Unrevealed mod"]
    C --> D["Reveal at the Well of Souls"]
    D --> E["Keep it, or use an Omen to reroll once"]
```

## Catalysts

Add quality that boosts one mod type on rings and amulets. Refined versions work on jewels. A new catalyst type replaces the old quality.

| Catalyst | Boosts |
|---|---|
| Carapace | Defences |
| Sibilant | Caster mods |
| Chayula | Chaos mods |
| Neural | Mana |
| Adaptive | Attributes |
| Skittering | Speed |

## Liquid Emotions

On rare jewels they swap a random mod for a crafted one. On amulets, three of them add a passive **notable** (anoint). A notable you already have gives nothing extra. Test which anoint is best for your build:

```
python tools/poe2.py anoint -n 5
```

## Reforging Bench

Three identical items (such as Essences, Liquid Emotions or Waystones) become one of the next level, up to limits.

**Forgemarks** (Conquerors) add a random fractured mod when reforging. They do not apply to an item that already has one. Greater and Perfect versions roll higher level mods.

## Worked examples

Invented prices.

### Reforge or buy?

A Greater Essence costs 2 Chaos, three normal ones cost 0.5 each. Reforging three gives the Greater one for 1.5 Chaos, saving 0.5. Check the Gold cost of buying them too.

### Which catalyst quality shows a level?

A +3 mod at 20% quality is 3 x 1.20 = 3.6 and still shows +3. At 34% it is 3 x 1.34 = 4.02 and shows +4 (assuming the game rounds down). See [profit crafting](../Profit-Crafting-1.0.md).

## Common mistakes

- Using a second catalyst type by accident.
- Forgetting that a desecrated mod can only be added once.
- Using an Essence without an Omen when a key mod is at risk.

## Checklist

- [ ] Open slot checked (prefix or suffix).
- [ ] Item level high enough for the tier you want.
- [ ] Omen active in inventory when needed.

Related: [Profit crafting](../Profit-Crafting-1.0.md) | [Glossary](../Glossary.md) | `python tools/poe2.py search <term>`
