# Gold farming

What you get: where Gold comes from, where it goes, and how to plan it. For anyone whose trades or troops are limited by Gold. Game 1.0.

Back to the [index](../INDEX.md). Verify values in game.

## Why it matters

Gold pays Currency Exchange fees, vendor gambling, respecs and Conquerors troops. It cannot be replaced by orbs, so it often limits what you can do.

```mermaid
flowchart LR
    Maps["Maps and castles"] --> Gold["Your Gold"]
    Vendor["Selling to vendors"] --> Gold
    Gold --> Fees["Exchange fees"]
    Gold --> Troops["Conquerors troops"]
    Gold --> Gamble["Gamble and respec"]
```

## Ways to get more

| Source | Notes |
|---|---|
| Selling unwanted rares, rings, amulets, high tier Waystones | Items with more mods sell for more Gold |
| Castaway (unique map) | Converts dropped items into Gold and greatly raises Gold found |
| Greed Shrines | Turn drops into Gold |
| "Increased Gold found" map, Tablet or Atlas options | The Water Mastery option has requirements (verify) |
| Gear that adds Gold from kills | Some Essences and corrupted gloves |
| Conquering castles | Treasury rooms hold Gold |

## Omen of Bartering

It makes the vendor value your next sale wrongly. The text does not say if the value goes up or down. Some players sell an item, and buy it back from the Buyback tab if the result is low.

> [!WARNING]
> Test with something cheap first and check that Buyback works as you expect.

## Worked examples

Invented numbers.

### Planning a flip session

A buy at 10 and sale at 13 Chaos costs 6,080 Gold per item (4,000 to buy and 13 x 160 to sell). With 90,000 Gold you can finish 14 items (85,120 Gold). At 3 Chaos profit each, that is 42 Chaos before Gold runs out. See [exchange](../Currency-Exchange-and-Trade.md).

```
python tools/poe2.py exchange 10 13 --gold 90000
```

### Which farming method?

| Method | Gold per run | Minutes | Gold per hour |
|---|---|---|---|
| Fast maps, sell rares | 20,000 | 5 | 240,000 |
| Slow juiced map | 45,000 | 15 | 180,000 |

Per hour is what counts: the fast method wins here, although each run gives less.

## Tips and common mistakes

- Sell in batches when your inventory is full, not item by item.
- Do not use the exchange for tiny orders that cost more Gold than they earn.
- Do not recruit a full army just because you can.

## Checklist

- [ ] Know your Gold before opening orders.
- [ ] Keep a reserve for troops.
- [ ] Measure one farming method for 30 minutes before trusting it.

Related: [Currency Exchange and trade](../Currency-Exchange-and-Trade.md) | [Faction wars](../Conquerors-Faction-Wars.md)
