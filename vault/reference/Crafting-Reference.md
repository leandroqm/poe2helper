# Crafting reference

What you get: which material does what, and how to choose. For anyone who crafts. Game 1.0.

Back to the [index](../INDEX.md). This is a summary; read tooltips for exact values and rules.

**On this page:** [Choose a tool](#choose-a-tool) | [Essences](#essences) | [Omens](#omens) | [Desecration](#desecration) | [Catalysts](#catalysts) | [Liquid Emotions](#liquid-emotions) | [Reforging](#reforging-bench) | [Examples](#worked-examples)

## Choose a tool

| I want to... | Use |
|---|---|
| Add a specific mod | Essence |
| Add a random mod | Exalted Orb or desecration |
| Limit what a craft adds or removes | Omen |
| Strengthen jewellery mods | Catalyst |
| Add a passive to an amulet | Liquid Emotions |
| Combine three items, or add a fractured mod | Reforging Bench |

## Essences

An **Essence** guarantees one mod.

| Kind | Used on | Effect |
|---|---|---|
| Lesser, normal, Greater | Magic item | Becomes rare with the guaranteed mod |
| Perfect and special | Rare item | Removes a random mod and adds the guaranteed one |

Essence of the Breach adds +20% maximum quality to jewellery.

## Omens

An **Omen** changes your next action while it is active in your inventory. Right click it to activate it. **Sinistral** means prefix, **Dextral** means suffix.

| Omen family | What it changes |
|---|---|
| Exaltation | Add two mods, add only a prefix or suffix, or use up catalyst quality to favour that mod type |
| Whittling | A Chaos Orb removes the lowest level mod |
| Annulment | Remove two mods, only one side, or only desecrated mods |
| Crystallisation | Limits the removal by a Perfect or Corrupted Essence, or an Alloy, to a prefix or a suffix |
| Necromancy | Desecration adds only a prefix or only a suffix |

## Desecration

Adds a hidden mod, revealed at the Well of Souls (Act Two). Rules: a full item loses a mod to make room; only once per item; a desecrated mod cannot be fractured.

| Bone | Target |
|---|---|
| Collarbone | Amulet, ring, belt |
| Rib | Armour |
| Jawbone | Weapon, quiver |
| Cranium | Jewel |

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

On rare jewels they swap a random mod for a crafted one. On amulets, three of them add a passive **notable** (anoint, also called instilling). The list shows which three; the window and order to use in game are not confirmed here (verify). A notable you already have gives nothing extra. Test which anoint is best for your build:

```
python tools/poe2.py anoint -n 5
```

## Reforging Bench

Three identical Runes, Liquid Emotions or Waystones become one of the next level, up to limits.

> [!WARNING]
> Essences are different. Three identical Essences give a random Essence, not a sure upgrade. This comes mostly from guides older than 1.0, so verify in game.

**Forgemarks** (Conquerors) add a random fractured mod when reforging. They do not apply to an item that already has one. Greater and Perfect versions roll higher level mods.

## Worked examples

Invented prices.

### Reforge or buy?

A higher Liquid Emotion costs 2 Chaos and three of the level below cost 0.5 each. Reforging the three gets it for 1.5 Chaos, saving 0.5. Check the Gold cost of buying them too.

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
