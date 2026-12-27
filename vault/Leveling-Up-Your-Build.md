# Leveling up your build

What you get: an order for upgrades that works for any class, and how to read the numbers without being fooled. For new and returning players. Game 1.0.

**On this page:** [Upgrade order](#the-upgrade-order) | [Resistances and attributes](#1-resistances-and-attributes) | [Defences](#2-defences) | [Damage](#3-damage) | [Gear slots](#what-each-gear-slot-is-good-for) | [Reading PoB numbers](#reading-pob-numbers) | [Worked examples](#worked-examples) | [Traps](#common-mistakes) | [Checklist](#checklist)

## The upgrade order

Why an order: damage is fun to buy, but a dead character does no damage. Fix what stops you playing first, then what kills you, then speed.

| Order | Question | If not, do this |
|---|---|---|
| 1 | Can you equip everything and run your skills? | Fix attributes, Spirit and mana |
| 2 | Are elemental resistances at the cap? | Get resistances on gear or passives |
| 3 | Do you survive big hits and damage over time? | Add Life or Energy Shield and one main defence |
| 4 | Are maps and bosses fast enough? | Add damage |
| 5 | All good? | Add comfort: movement speed, quality of life |

## 1. Resistances and attributes

**Resistance** reduces damage of one type. The default maximum is 75%. Your elemental resistances are lowered as you progress through the game, so gear that was enough in an early act is not enough later (check your character panel).

Why first: going from 30% to 75% Fire Resistance means you take 25 instead of 70 damage from every 100. No damage upgrade does that for survival.

<p align="center"><img src="../docs/images/resistance.svg" alt="Biggest hit that 1,000 Life survives: 1,000 at 0% resistance, 1,333 at 25%, 2,000 at 50%, 4,000 at 75%" width="880"></p>

| Your resistance | Damage taken from a hit of 100 | Hit size you survive, compared with 0% |
|---:|---:|---:|
| 0% | 100 | 1.0 times |
| 25% | 75 | 1.3 times |
| 50% | 50 | 2.0 times |
| 65% | 35 | 2.9 times |
| 75% (usual cap) | 25 | 4.0 times |

Each extra point protects more than the last. Going from 50% to 75% halves the damage you take.

How:

- Look for resistances on rings, amulet, belt, boots, gloves and helmet. Charms and flasks help in specific cases.
- Chaos resistance is often the last one. It matters more if you use Energy Shield, because Chaos damage removes twice as much of it.
- When you change gear, check that you did not lose a resistance or an attribute.

**Attributes** are requirements. Without enough Intelligence, Strength or Dexterity you cannot use some gear and gems. Support gems have their own requirements. Each point also gives a small bonus: Strength gives Life, Dexterity gives Accuracy, Intelligence gives mana.

## 2. Defences

Pick a main pool and one main way to reduce or avoid hits, then improve them.

| Defence | What it does | Weak against |
|---|---|---|
| Life | Bigger health pool | Nothing special; needs recovery |
| Energy Shield | Extra layer, recharges after 4 seconds without damage | Chaos (double), Bleed and Poison (go straight to Life) |
| Armour | Reduces hits, mostly physical | Very large hits |
| Evasion | Chance to avoid a hit (95% at most by default) | Damage that is not a hit |
| Block | Stops the damage of a blocked hit | Boss skills with a red glow cannot be blocked; a blocked hit can still stun you |
| Deflect | Chance to prevent 40% of a hit's damage | Damage that is not a hit |

While you are Heavily Stunned (a long stun), you cannot Block, Deflect or Evade.

> [!TIP]
> Also dodge. Many large boss attacks can be avoided with a Dodge Roll, and that costs nothing.

## 3. Damage

Upgrade in this order of check:

1. Is the skill's main gem at a good level? Do you have enough support sockets?
2. Weapon or focus: often the largest single jump.
3. Supports: test them with `gem`.
4. Passives and anoint: test with `passives` and `anoint`.
5. Other gear mods: test with `mod` and `list`.

Know the difference between **increased** (added together) and **more** (multiplied on its own). See [mechanics](PoE2-1.0-Mechanics-and-Patches.md#increased-and-more).

## What each gear slot is good for

A general guide for trade searches. What a slot can roll depends on the base and item level, so check the item.

| Slot | Look for first | Good extras |
|---|---|---|
| Weapon, focus, quiver | Damage, skill gem levels, speed | Critical hit |
| Body armour | Your main defence, Spirit | Resistances |
| Boots | Movement speed, Life or Energy Shield | Resistances |
| Rings and belt | Resistances, attributes, Life | Chaos resistance |
| Amulet | Spirit, skill levels, anoint | Attributes, resistances |
| Helmet and gloves | Life or Energy Shield, resistances | Attributes |

> [!TIP]
> Keep the weapon for damage. Use the other slots to fill resistances and attributes. Then a new weapon does not break your resistance cap.

## Reading PoB numbers

```
python tools/poe2.py import <pobb.in-link>
python tools/poe2.py status
python tools/poe2.py passives -n 5
python tools/poe2.py gem "Spark" "Unleash"
python tools/poe2.py mod "+80 to maximum Life" "+30% to Cold Resistance"
python tools/poe2.py anoint -n 5
```

| Number | Read it as | Be careful because |
|---|---|---|
| DPS | A comparison between two options | It assumes charges, curses and enemy type |
| EHP | A rough survival score | It mixes damage types; one weak type can hide |
| Max hit | What kills you in one blow | Check each type, and look at the lowest |
| Mana regen and cost | Can you keep casting? | A support can raise the cost a lot |
| Zero change | No effect, or not modelled | PoB does not model everything |

## Worked examples

All numbers are invented examples.

### Example 1: which ring first?

Your Cold Resistance is 28% (cap 75%, so 47% is missing). You take 72 of every 100 cold damage.

- Ring A: +30% Cold Resistance. New resistance 58%. You take 42 of 100.
- Ring B: +10% damage.

With Ring A, cold hits hurt 42 / 72 = 58% as much as before, which is 42% less. Buy Ring A first.

### Example 2: value for money

| Upgrade | Price | Damage gain | Gain per Divine |
|---|---|---|---|
| New weapon | 10 Divine | +25% | 2.5% |
| Better gem level | 2 Divine | +8% | 4.0% |
| Amulet | 6 Divine | +9% | 1.5% |

The gem is the best value: 8 / 2 = 4% per Divine. The weapon is still the biggest jump. Buy the gem now and save for the weapon. Damage multipliers combine: +8% then +25% is 1.08 x 1.25 = 1.35, about +35% together if they do not overlap.

### Example 3: Energy Shield, Chaos and Poison

<p align="center"><img src="../docs/images/es-vs-chaos.svg" alt="With 1,000 Life and 1,000 Energy Shield you survive 2,000 elemental damage, 1,500 Chaos damage and 1,000 Poison damage" width="880"></p>

You have 1,000 Energy Shield and 1,000 Life, and no Chaos Resistance. A Chaos attack removes ES at double speed. The shield absorbs only 500 damage of that attack, then Life takes the rest. So you survive about 1,500 Chaos damage, not 2,000. Poison skips the shield, so only your 1,000 Life counts.

## Tips

- Change one thing at a time, then run `status` again.
- Keep the old item until you have tested the new one in a few maps.
- `compare` shows what changed between your build and another: `python tools/poe2.py compare first.xml second.xml`.

## Common mistakes

- Copying a build without its gear budget. A guide may assume expensive items.
- Comparing PoB links with different settings.
- Selling a resistance item and forgetting the hole it leaves.
- Buying damage while still dying.
- Trusting a node by its name instead of its text.
- Ignoring Spirit or mana when adding a skill or support.

## Checklist

- [ ] All gear and gems can be equipped.
- [ ] Fire, Cold and Lightning Resistance at the cap.
- [ ] Chaos Resistance checked.
- [ ] Lowest max hit known.
- [ ] Main skill supports tested.
- [ ] Next upgrade chosen by gain per cost.

Related: [Glossary](Glossary.md) | [Currency Exchange and trade](Currency-Exchange-and-Trade.md) | [Profit crafting](Profit-Crafting-1.0.md)
