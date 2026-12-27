# Trading

[Back to the README](../README.md) · Strategy and game rules: [Currency Exchange guide](../vault/Currency-Exchange-and-Trade.md)

**On this page:** [Trade links](#trade-links) · [Stat names](#stat-names) · [Presets](#presets) · [The order book](#the-order-book) · [Does a flip pay?](#does-a-flip-pay) · [Gold](#gold-is-the-real-limit) · [A full example](#a-full-example)

There are two markets, and they need different tools:

| | Trade site | Currency Exchange |
|---|---|---|
| For | Gear, uniques, gems | Currency and other stackable items |
| You pay | The price | The price plus a Gold fee |
| Tool | `trade`, `list` | `prices`, `candidates`, `exchange`, `flip` |

## Trade links

Build a search from small pieces:

```sh
python tools/poe2.py trade --cat accessory.ring --stat life=50 --stat total_ele_res=80 --max 20 --currency chaos
```

| Piece | Meaning |
|---|---|
| `--cat accessory.ring` | Rings only |
| `--stat life=50` | At least 50 maximum Life |
| `--stat total_ele_res=80` | Fire, Cold and Lightning Resistance together at least 80 |
| `--max 20 --currency chaos` | At most 20 Chaos |

Add more when you need it:

| You want | Add |
|---|---|
| At least one of several mods | `--any fire=30 --any cold=30 --any lightning=30` |
| An item you can still anoint or craft | `--clean` (not corrupted) |
| The link opened in your browser | `--open` |
| New listings as they appear | `--live` |
| A ready anoint (needs PoB) | `--anoint "Name of the notable"` |
| One base or rarity | `--base "Twisted Amulet" --rarity rare` |
| Energy shield armour | `--es 200` |
| A gem | `--gem Spark --level 19 --sockets 4` |

> [!NOTE]
> A `--gem` search also asks for at least 20% quality. The defaults are level 21 and 5 sockets, so lower them for a cheaper gem.

Useful categories: `accessory.ring`, `accessory.amulet`, `accessory.belt`, `armour.helmet`, `armour.chest`, `armour.gloves`, `armour.boots`, `weapon.wand`, `weapon.staff`, `weapon.bow`, `jewel`.

### How to search well

1. **Ask for two or three mods, not six.** Each filter hides good items.
2. **Use totals.** `total_ele_res=80` finds every mix of resistances. Three single filters find almost nothing.
3. **Start cheap.** Search at half your budget and go up until something good appears.
4. **Test before you buy.** Copy the page and run `list --slot "Ring 1"`.

## Stat names

| Group | Names |
|---|---|
| Totals: all mods of the item added up | `total_res` `total_ele_res` `total_life` `total_mana` `total_es` |
| Defence | `life` `life_pct` `es` `es_pct` `armour` `armour_pct` `evasion` `evasion_pct` `mana` |
| Resistance | `fire` `cold` `lightning` `chaos` `all_res` |
| Skill levels | `spell_skills` `chaos_skills` `melee_skills` `projectile_skills` `minion_skills` |
| Damage | `spell_dmg` (increased) `more_spell` (more) `phys_pct` `ele_pct` `ele_attack_pct` `chaos_dmg` `decay` |
| Speed and critical | `cast_speed` `attack_speed` `crit_chance` `crit_bonus` |
| Other | `spirit` `ms` (movement speed) `rarity` `str` `dex` `int` |

`_pct` means "increased %", the plain name means the flat value.

Without a number, any value matches: `--stat spirit`. If a stat has no short name, use its official ID: `--stat explicit.stat_124131830=2`.

## Presets

Save a search you use often in `tools/config.json`:

```json
"trade_presets": {
  "ring_res": {"cat": "accessory.ring", "stat": ["life=50", "total_ele_res=80"], "max": 20, "currency": "chaos"}
}
```

```sh
python tools/poe2.py trade ring_res
python tools/poe2.py trade ring_res --live
```

If you add `--stat` or `--any` to a preset, your list *replaces* the one in the preset.

## The order book

In the Currency Exchange, hold `Alt` over the market ratio. You see two groups: people who want to buy and people who want to sell.

<p align="center"><img src="images/order-book.svg" alt="Order book: buyers wait at 8, 9 and 10 Chaos, sellers at 13, 14 and 15. The gap of 3 Chaos is the profit" width="880"></p>

**Buying now** means paying the seller's 13. **Flipping** means waiting on both sides: buy at 10, sell at 13. You earn the gap, the *spread*, for your patience.

How orders fill, what a ratio means and what "walls" tell you: see the [Currency Exchange guide](../vault/Currency-Exchange-and-Trade.md).

## Does a flip pay?

Check these in order. One "no" is enough to skip it.

| Check | Where you see it |
|---|---|
| The spread is 15% or more | In-game order book |
| Many units wait on **both** sides | In-game order book |
| The price is stable over 7 days | `prices` |
| The profit per 1,000 Gold is good | `exchange BUY SELL` |

Then start with a few units and record them with `flip`.

Why 15%? Prices move while you wait, some orders never fill, and you pay Gold twice. A small spread disappears.

## Gold is the real limit

You earn Chaos, but you spend Gold on every trade. So compare **Chaos per 1,000 Gold**, not only profit:

| Item price | Profit with 100,000 Gold | |
|---:|---:|---|
| 2 Chaos | 9 Chaos | many cheap items: Gold runs out first |
| 10 Chaos | 34 Chaos | |
| 50 Chaos | 74 Chaos | |
| 100 Chaos | 86 Chaos | few expensive items: best use of Gold |

Example: every item gives the same 20% spread, with 4,000 Gold per item and 160 per Chaos received.

With the same 20% spread, a 100 Chaos item earns about nine times more per Gold than a 2 Chaos item. The other side: expensive items sell slower and tie up your money.

> [!IMPORTANT]
> The table uses example fees. Read the real fee in the exchange window and pass it: `exchange 10 13 --gold-per-item 2500`. After `db` you can give the name instead: `--item "Perfect Regal Orb"`.

## A full example

You have 200 Chaos and 100,000 Gold. The numbers are invented.

1. `candidates --min 5 --max 30` shows an item near 14 Chaos with good volume.
2. The in-game book says: best buyer 12.5, best seller 16.
3. Check it:

```text
$ python tools/poe2.py exchange 12.5 16 --chaos 200 --gold 100000
15 unit(s): pay 187.5c for 15, then sell them for 240c
Profit +52.5c (+28%) | Gold 98,400 (6,560/unit) | 0.53c per 1k Gold
! Fractional ratio: prefer whole numbers (1 : N).
```

4. The 28% is good, but two things are not. It uses almost all your Gold, and 12.5 is not a whole ratio, so only pairs can fill.
5. Improve it: buy at 13 and sell at 16, 7 units first.
6. Record it with totals: `flip buy 7 91 --item "Example Orb"`, later `flip sell 7 112 --item "Example Orb"`.

> [!WARNING]
> Never put all your currency in one item. One patch note or one large seller can halve a price while your order waits.
