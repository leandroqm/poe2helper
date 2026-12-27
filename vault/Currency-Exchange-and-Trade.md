# Currency Exchange and trade

What you get: how to read the order book, when a flip is worth it, and how to buy gear safely. For beginners and for players who want to earn currency. Game 1.0+.

Back to the [index](INDEX.md). **All prices below are invented examples.**

**On this page:** [How an order works](#how-an-order-works) | [Read the book](#read-the-order-book) | [Choose a market](#choose-a-market) | [Whole ratios](#whole-ratios) | [Gold](#gold) | [Worked examples](#worked-examples) | [Player trade](#player-trade-official-trade-site) | [Checklist](#checklist)

## How an order works

The Currency Exchange is a market for orbs and materials, run by an NPC (Ange in 1.0, Alva in Early Access). You say what you want and what you give. Your order can fill at once, or wait in a queue.

A **flip** buys an item with a waiting order and sells it with another. You earn the **spread** (the gap between the two prices) because you wait and others do not.

<p align="center"><img src="../docs/images/order-book.svg" alt="Order book: buyers wait at 8, 9 and 10 Chaos, sellers at 13, 14 and 15. The gap of 3 Chaos is the profit" width="880"></p>

1. Place a buy order, for example 1 item for 10 Chaos. You pay a Gold fee and the order waits.
2. Another player sells to you and you get the item.
3. Place a sell order, for example 13 Chaos for 1 item.
4. Another player buys and you get 13 Chaos.

Waiting orders can take a long time, fill in part, or never fill.

## Read the order book

Set `I WANT` and `I HAVE`, then hold `Alt` over the market ratio.

| Table | Who is there | Use it to |
|---|---|---|
| Available trades | Orders you can take now | Buy or sell at once |
| Competing trades | Orders waiting like yours | See the price you must beat |

A ratio `a : b` means you receive `a` for `b`. `1 : 10` with `I WANT` item means one item for 10 Chaos. `13 : 1` with `I WANT` Chaos means 13 Chaos for one item.

## Choose a market

Why: a big spread that nobody trades is not a profit.

1. Is the spread 15% or more?
2. Is there real volume on both sides?
3. Is the price normal? If someone dumps a huge stock below the usual price, wait until you see buyers.
4. Is the profit still good after Gold?

Four times yes: test with a small order. Otherwise skip the item.

| Signal | Meaning |
|---|---|
| A tiny stock at the best price | Weak evidence. Look for the first large **wall** (much stock at one price). |
| Far below the wall, small amount | Possible bargain to take at once |
| Very many units far below usual | Someone may be dumping. Check that buyers exist. |
| Spread of 1 to 3% | Fees and time will eat it |

Start a shortlist with `python tools/poe2.py candidates`, then check the book in game. poe.ninja prices are averages and can lag. `candidates` shows no spread.

## Whole ratios

Items trade in whole units. A `1 : 3` or `4 : 1` order can fill one unit at a time. A ratio like `1 : 2.5` only works in lots (2 items for 5 Chaos).

Why it helps: someone who trades a single unit can match a whole price but not a half one. So whole ratios may fill before better-looking fractional ones (observed behaviour, verify in game).

## Gold

The fee is paid in **Gold** for each unit you **receive**. It differs per item, so check the order window. Gold, not currency, is often what stops you.

Typical fees seen in a December 2026 snapshot (verify in game):

| You receive | Gold per unit |
|---|---|
| Exalted Orb | 120 |
| Chaos Orb | 160 |
| Divine Orb | 800 |

- Fewer, more valuable items per trade give more profit per Gold.
- Receive a high value currency instead of many cheap orbs when you can.
- Count both fees: the buy and the sale.

| Item price | Profit with 100,000 Gold | |
|---:|---:|---|
| 2 Chaos | 9 Chaos | many cheap items: Gold runs out first |
| 10 Chaos | 34 Chaos | |
| 50 Chaos | 74 Chaos | |
| 100 Chaos | 86 Chaos | few expensive items: best use of Gold |

Example: every item gives the same 20% spread, with 4,000 Gold per item and 160 per Chaos received.

## Worked examples

The tool calculates with prices in Chaos per item. It adds your item fee (`--gold-per-item`) to 160 Gold per Chaos received on the sale. Set your own default in `tools/config.json`.

### Example 1: a good flip

```
python tools/poe2.py exchange 10 13 --qty 10 --gold-per-item 4000
```

- Cost: 10 x 10 = 100 Chaos. Sale: 10 x 13 = 130 Chaos.
- Profit: 30 Chaos, which is 30%.
- Gold per unit: 4,000 (buy) + 13 x 160 (sale) = 6,080. For 10 units: 60,800.
- Profit per 1,000 Gold: 30 / 60.8 = 0.49 Chaos.

### Example 2: same Gold fee, different price

| Flip | Buy | Sell | Spread | Gold per unit | Profit per 1,000 Gold |
|---|---|---|---|---|---|
| Cheap item | 2 | 3 | 50% | 4,000 + 480 = 4,480 | 1 / 4.48 = 0.22 |
| Pricier item | 40 | 50 | 25% | 4,000 + 8,000 = 12,000 | 10 / 12 = 0.83 |

The cheap item has the better percentage but earns less per Gold. If Gold is your limit, take the pricier one.

### Example 3: a flip that goes wrong

You buy 10 items at 10 Chaos (100 Chaos). You list at 13. Only 6 sell. The price falls and you dump the other 4 at 8.

- Income: 6 x 13 + 4 x 8 = 78 + 32 = 110 Chaos.
- Profit: 10 Chaos, not 30.

If you had to dump at 7 instead, you would need 5 sales at 13 just to break even: 5 x 13 + 5 x 7 = 100.

### Example 4: which currency to receive

You are paid 200 Chaos worth. Assume 1 Divine = 20 Chaos (invented).

- In Chaos: 200 x 160 = 32,000 Gold.
- In Divine: 10 x 800 = 8,000 Gold.

## Large sales and cross-currency

You cannot collect part of an order without cancelling it. For expensive items, open several 1-unit orders.

Chaos to item to Divine (or the reverse) can pay when two books disagree. Add both fees and both spreads, and use prices that really fill.

## Ledger

```
python tools/poe2.py flip buy 10 100
python tools/poe2.py flip sell 6 78
python tools/poe2.py flip summary
```

`flip` takes the quantity and the total Chaos. Use `--item "Example Orb"` to keep items apart. The profit uses the average cost of your stock.

## Player trade (official trade site)

For gear, use the trade site.

- **Instant Buyout:** travel to the hideout and buy without waiting for a reply.
- **Live Search:** shows new listings as they appear.
- Compare several listings. One cheap listing is not the price.
- When selling, lower the price if it does not sell in about a day.

```
python tools/poe2.py trade --cat accessory.ring --stat life=80 --stat total_res=40 --max 50 --currency chaos --live
python tools/poe2.py trade --gem "Spark" --level 19 --sockets 5
python tools/poe2.py prices divine
```

A rare item has at most 3 suffixes, so do not ask for 4 suffix mods at once.

## Tips

> [!TIP]
> Make one small test cycle before a large one. It shows how fast a market really fills.

- Salvage armour with Quality at the Salvage Bench to recover scraps instead of buying them.
- Keep some currency free so a bargain does not find you empty.

## Common mistakes

- Using the percentage spread and ignoring Gold.
- Buying into a dump because the price looks cheap.
- Counting a listed item as sold.
- Cancelling an order without seeing that part of it filled.
- Flipping with money you need for gear.

## Checklist

- [ ] Spread at least 15% and both sides have volume.
- [ ] Ratios are whole numbers.
- [ ] Enough Gold for buy and sale.
- [ ] Ran `exchange` with real numbers.
- [ ] Know the price at which you will sell at a loss and leave.

Related: [Gold farming](reference/Gold-Farming.md) | [Profit crafting](Profit-Crafting-1.0.md) | [Glossary](Glossary.md)
