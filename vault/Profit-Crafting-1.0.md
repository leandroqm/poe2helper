# Profit crafting

What you get: how to decide if a craft is worth it, and a few methods from cheap to expensive. For players with some spare currency. Game 1.0+.

Back to the [index](INDEX.md). Methods, not promises: expect to lose on some attempts. **All prices and success rates are invented examples.**

**On this page:** [Before you craft](#before-you-craft) | [Expected value](#expected-value) | [Jewel slams](#1-slam-3-mod-jewels-low-risk) | [Essences](#2-essences-on-high-item-level-bases) | [Forgemarks](#3-league-forgemarks-at-the-reforging-bench) | [Gems](#4-levelled-gems) | [+4 amulet](#5-amulet-with-4-to-all-spell-skills-high-budget) | [Checklist](#checklist)

## Before you craft

Why: crafting is gambling with known odds at best. The profit comes from the average over many tries, so you must survive the bad ones.

```mermaid
flowchart TD
    A["Idea"] --> B["Price the finished item on the trade site"]
    B --> C["Add up all materials for one attempt"]
    C --> D{"Average result above cost?"}
    D -->|"No"| X["Do not craft, buy or skip"]
    D -->|"Yes"| E{"Can you pay 5 or more failures?"}
    E -->|"No"| F["Pick a cheaper method"]
    E -->|"Yes"| G["Craft a few, record results"]
```

Rules:

1. Price the finished item before you buy the base.
2. Count every material and average the failed attempts.
3. Check the **item level** (it limits mod tiers). High tiers usually need 81 or 82.
4. Do not use Perfect currency on a cheap base.
5. Read item and material tooltips (hold `Alt`) before you click.

## Expected value

**Expected value** is the average result if you could repeat a craft many times:

```
expected sale = success chance x price if good + failure chance x price if bad
expected profit = expected sale - cost of one attempt
```

## 1. Slam 3-mod jewels (low risk)

A **slam** adds one random mod with an Exalted Orb. Buy a rare jewel with 2 or 3 useful mods and one open slot, then slam it. A good fourth mod raises the price. A bad one usually leaves a jewel you can resell for a little less, which is why the risk is small.

### Worked example

Jewel costs 10 Exalted, orb 1 Exalted, so 11 per attempt. Good result (30%) sells for 60. Bad result (70%) sells for 7.

- Expected sale: 0.30 x 60 + 0.70 x 7 = 18 + 4.9 = 22.9.
- Expected profit: 22.9 - 11 = +11.9 Exalted per attempt.
- Break-even success rate: (11 - 7) / (60 - 7) = 7.5%.
- Still, five failures in a row happen with 0.7^5 = 17% chance. Keep money for them.

## 2. Essences on high item level bases

An **Essence** guarantees a chosen mod, so you remove part of the luck.

```mermaid
flowchart LR
    A["Base, item level 81 or 82, one strong mod"] --> B["Greater Essence adds a guaranteed mod"]
    B --> C["Exalted Orbs or desecration on open slots"]
    C --> D["Quality and a useful rune"]
    D --> E["List as Instant Buyout"]
```

Use Sinistral or Dextral Omens (prefix or suffix only) only on items already worth it.

## 3. League Forgemarks at the Reforging Bench

A **fractured** mod cannot be removed. On Conquerors items, Forgemarks can add one. Use them on good rare bases with 2 or 3 strong mods, and test on cheap items first. Details are in the [crafting reference](reference/Crafting-Reference.md). Verify the exact rules in game.

## 4. Levelled gems

Buy high level Uncut Skill Gems, make popular skills, add sockets and quality, and maybe corrupt for a chance at +1 level. Corruption can also make the gem worse.

### Worked example

One finished gem costs 8 Chaos. It sells for 11. After corruption: 25% sell for 30, 25% for 11 and 50% for 7 (invented), with a Vaal Orb costing 1.

- Sell without corrupting: 11 - 8 = +3 Chaos, sure if it sells.
- Corrupt: 0.25 x 30 + 0.25 x 11 + 0.50 x 7 = 7.5 + 2.75 + 3.5 = 13.75. Profit 13.75 - 9 = +4.75.

Corrupting pays more on average, but half of the gems lose money (7 - 9 = -2).

## 5. Amulet with +4 to all Spell Skills (high budget)

> [!WARNING]
> Verify every step in game before you spend. This depends on 1.0 rules that can change.

Idea: +3 to level of all Spell Skills is a caster **suffix**. Essence of the Breach adds a fractured **prefix** with +20% maximum quality, so the limit becomes 40%. Sibilant **Catalysts** add quality that boosts caster mods.

The arithmetic: 3 x 1.33 = 3.99 shows as +3 (assuming the game rounds down). 3 x 1.34 = 4.02 shows as +4. So you need at least 34%. The item stays uncorrupted and can be anointed.

```mermaid
flowchart TD
    A["Amulet, item level 79 or higher"] --> B["Get +3 Spell Skills and Spirit on it, one of them fractured"]
    B --> C{"Which one is fractured?"}
    C -->|"Spell Skills"| D["Dextral Crystallisation, needs a free prefix slot"]
    C -->|"Spirit"| E["Sinistral Crystallisation, needs a disposable prefix"]
    D --> F["Essence of the Breach"]
    E --> F
    F --> G["Sibilant Catalysts to 34% or more"]
    G --> H["Fill other slots, sell uncorrupted"]
```

Why the Omens: the Essence removes one mod before adding its own. A **Crystallisation Omen** limits that removal to prefixes or suffixes, so it cannot hit your unprotected key mod. Sinistral means prefix, Dextral means suffix.

The safest start is an amulet bought with +3 Spell Skills or high Spirit already fractured. Do not add another catalyst type later: it replaces the quality and you lose the +4.

### Worked example: when not to craft

One attempt costs 20 Divine. Success (25%) sells for 60. Failure sells for 5.

- Expected sale: 0.25 x 60 + 0.75 x 5 = 15 + 3.75 = 18.75.
- Expected profit: 18.75 - 20 = -1.25 Divine. On average you lose.
- Chance of no success in 3 attempts: 0.75^3 = 42%.

Break-even here needs (20 - 5) / (60 - 5) = 27% success.

## Tips

- Write down cost and sale of every attempt. Memory keeps the wins and forgets the losses.
- Check finished prices with a search: `python tools/poe2.py trade --cat accessory.amulet --stat spell_skills=3 --stat spirit=40 --clean`.
- Test if a mod really helps your own build: `python tools/poe2.py mod "+1 to Level of all Spell Skills"`.

## Common mistakes

- Pricing from a single high listing.
- Starting a craft you can afford only once.
- Ignoring item level.
- Forgetting the Gold fee when you buy materials at the exchange.

## Checklist

- [ ] Finished item priced with several listings.
- [ ] Expected profit is positive with honest odds.
- [ ] Money for several failures.
- [ ] Tooltips read, Omens active when needed.

Related: [Crafting reference](reference/Crafting-Reference.md) | [Currency Exchange and trade](Currency-Exchange-and-Trade.md) | [Glossary](Glossary.md)
