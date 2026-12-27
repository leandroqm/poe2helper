# Profit crafting

What you get: how to decide if a craft is worth it, and a few methods from cheap to expensive. For players with some spare currency. Game 1.0+.

Back to the [index](INDEX.md). Methods, not promises: expect to lose on some attempts. **All prices and success rates are invented examples.**

**On this page:** [Before you craft](#before-you-craft) | [Expected value](#expected-value) | [Jewel slams](#1-slam-3-mod-jewels-low-risk) | [Essences](#2-essences-on-high-item-level-bases) | [Forgemarks](#3-league-forgemarks-at-the-reforging-bench) | [Gems](#4-levelled-gems) | [+4 amulet](#5-amulet-with-4-to-all-spell-skills-high-budget) | [Checklist](#checklist)

## Before you craft

Why: crafting is gambling with known odds at best. The profit comes from the average over many tries, so you must survive the bad ones.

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
- Still, five failures in a row happen with about 17% chance (0.7 multiplied 5 times). Keep money for them.

## 2. Essences on high item level bases

An **Essence** guarantees a chosen mod, so you remove part of the luck.

1. Buy a **magic** base, item level 81 or 82, with one strong mod. Lesser, normal and Greater Essences work on magic items.
2. Use a Greater Essence. The item becomes rare with a guaranteed mod.
3. Fill open slots with Exalted Orbs or [desecration](reference/Crafting-Reference.md#desecration).
4. Add quality and a useful rune, then list as Instant Buyout.

Use Sinistral (prefix) or Dextral (suffix) Omens only on items already worth their price.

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

1. Get an amulet of item level 75 or higher (the minimum for +3 Spell Skills; other mods may need more).
2. Get +3 Spell Skills (suffix) and Spirit (prefix) on it, with one of them fractured.
3. Use a Crystallisation Omen and then Essence of the Breach:

| Fractured mod | Omen | The item also needs |
|---|---|---|
| +3 Spell Skills (suffix) | Dextral Crystallisation (removes a suffix) | A disposable suffix to remove and a free prefix slot |
| Spirit (prefix) | Sinistral Crystallisation (removes a prefix) | A disposable prefix to remove |

4. Add Sibilant Catalysts to 34% quality or more.
5. Fill the other slots and sell it uncorrupted.

Why the Omens: the Essence removes one mod before adding its own. A **Crystallisation Omen** limits that removal to prefixes or suffixes, so it cannot hit your unprotected key mod. Sinistral means prefix, Dextral means suffix. Activate the Omen (right click it in your inventory) before you use the Essence.

Buying an amulet with +3 Spell Skills or high Spirit already fractured removes one gamble. It is not confirmed that Essence of the Breach, whose own mod is also fractured, can be applied to such an item. Check this in game before you pay for the base. Do not add another catalyst type later: it replaces the quality and you lose the +4.

### Worked example: when not to craft

One attempt costs 20 Divine. Success (25%) sells for 60. Failure sells for 5.

- Expected sale: 0.25 x 60 + 0.75 x 5 = 15 + 3.75 = 18.75.
- Expected profit: 18.75 - 20 = -1.25 Divine. On average you lose.
- Chance of no success in 3 attempts: about 42% (0.75 x 0.75 x 0.75).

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
