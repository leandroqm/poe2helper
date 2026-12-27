# Currency Exchange and trade

Back to the [index](INDEX.md). Game 1.0+. All numbers below are invented examples, not real prices.

## Read the order book

The Currency Exchange NPC is Ange in 1.0 (Alva in Early Access). Set `I WANT` and `I HAVE`, then hold `Alt` over the market ratio.

- Available trades: you can trade with these now.
- Competing trades: orders waiting in the queue. The first line is the best rival offer.

To earn the spread you place a waiting buy order, then a waiting sell order. Waiting orders can take a long time or never fill.

## Choose a market

- Spread of 15% or more.
- Real volume on both sides.
- A tiny stock at the best price is weak evidence. Look for the first large wall.
- Many units offered far below the usual price often means someone is dumping. Check that buyers exist before you buy.

Example: you buy at `1 : 10` and sell at `13 : 1`. Profit is 3 per unit, a 30% spread, before the Gold fee.

## Whole ratios

Items trade in whole units. A `1 : 3` or `4 : 1` order can fill one unit at a time. A ratio like `1 : 2.5` only fits lots of 2 items for 5. Orders with whole ratios can also fill before better-looking fractional ones, because a one-unit trader cannot match a fraction (observed behaviour; verify in game).

## Gold

The fee is paid in Gold for each unit you receive. It differs per item and orb, so check the order window.

- Fewer, more valuable items per trade give more profit per Gold.
- Receive a high-value currency instead of many cheap orbs when you can.
- Count both fees: the buy and the sale.

Example: a buy costs 2,000 Gold per item and the sale costs 500 Gold. Ten items cost 25,000 Gold in total. When Gold runs out, flipping stops.

## Large sales

You cannot collect part of an order without cancelling it. For expensive items, open several 1-unit orders.

## Cross-currency

Chaos to item to Divine (or the reverse) can pay when two books disagree. Add both fees and use prices that really fill.

## Calculator and ledger

```
python tools/poe2.py prices divine
python tools/poe2.py candidates
python tools/poe2.py exchange 10 13 --qty 10
```

`exchange` takes the buy and sell price in Chaos per item. `flip` records buys and sales (quantity and total Chaos), so you can see real profit:

```
python tools/poe2.py flip buy 10 100
python tools/poe2.py flip sell 10 130
python tools/poe2.py flip summary
```

poe.ninja prices are averages and can lag.

## Player trade (official trade site)

- Use Instant Buyout: travel to the hideout and buy without waiting for a reply.
- Use Live Search to catch cheap new listings.
- Compare several listings before you price an item. Lower the price if it does not sell in about a day.
- `python tools/poe2.py trade` builds search links.

## Saving currency

Salvage armour with Quality at the Salvage Bench to recover scraps instead of buying them.
