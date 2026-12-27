# Command reference

[Back to the README](../README.md)

Run the commands in the `poe2helper` folder. On Linux and macOS use `python3` if `python` is not found. Shortcuts: `./tools/poe2` (Linux, macOS) or `tools\poe2.cmd` (Windows). Add `--help` to any command to see all options. Outputs are real, made with the [example build](../examples/README.md). Long lines are cut with `...`.

| Build | Test | Trade | Knowledge |
|---|---|---|---|
| [init](#init) | [passives](#passives) | [trade](#trade) | [db](#db) |
| [import](#import) | [simulate](#simulate) | [prices](#prices) | [search](#search) |
| [sync](#sync) | [gem](#gem) | [candidates](#candidates) | |
| [status](#status) | [mod](#mod) | [exchange](#exchange) | |
| [compare](#compare) | [anoint](#anoint) | [flip](#flip) | |
| [decode](#decode) | [list](#list) | | |
| [spy](#spy) | [item](#item) | | |
| [doctor](#doctor) | | | |

**On this page:** [Ready recipes](#ready-recipes) · [Build](#build) · [Test](#test) · [Trade](#trade) · [Knowledge](#knowledge)

**Which test command do I need?**

| I want to change... | And I have... | Command |
|---|---|---|
| Passive tree | no idea yet | `passives` |
| Passive tree | a passive in mind | `simulate --to "Name"` |
| A support gem | the name of a support | `gem` |
| Gear | an item in the game | `item` |
| Gear | a trade results page | `list` |
| Gear | only an idea, such as "more Life" | `mod` |
| Amulet anoint | a budget | `anoint --prices` |

## Ready recipes

**First look at a build**

```sh
python tools/poe2.py import https://pobb.in/YOUR-LINK
python tools/poe2.py passives -n 5
python tools/poe2.py anoint -n 5 --prices
```

**Is this drop better than mine?** Point at the item in the game, press Ctrl+C, then:

```sh
python tools/poe2.py item
```

**Buy one item without regret**

```sh
python tools/poe2.py mod "+60 to maximum Life" "+30% to Cold Resistance"
python tools/poe2.py trade --cat accessory.ring --stat total_ele_res=80 --max 20 --currency chaos --open
python tools/poe2.py list --slot "Ring 1"
```

First you learn what a mod is worth, then you search, then you copy the results page and rank every item on it.

**Find and check a flip**

```sh
python tools/poe2.py candidates --min 5 --max 30 --volume 300 --max-change 20 -n 10
python tools/poe2.py exchange 10 13 --chaos 100 --gold 60000
python tools/poe2.py flip buy 10 100 --item "Example Orb"
```

Between the first two, read the real prices in the in-game order book.

**After a game patch**

```sh
python tools/poe2.py db --force
python tools/poe2.py import https://pobb.in/YOUR-LINK
```

---

## Build

### init

Creates `tools/config.json` and `tools/dicas.json`. Safe to repeat: it keeps your answers.

```sh
python tools/poe2.py init
python tools/poe2.py init --yes --league "Conquerors of Wraeclast"   # no questions
```

Other options: `--character`, `--main-skill`, `--pob-dir`, `--game-dir`. Use `--game-dir ""` if you do not want the Build Planner file.

### doctor

Checks the installation and says how to fix what is missing. Run it first when something does not work.

```text
[OK]       Python 3.14.10
[OK]       Settings, league: Conquerors of Wraeclast
[MISSING]  LuaJIT, for simulations
           -> brew install luajit
[OK]       Path of Building 2, version 0.27.0
[optional] Search database, for search
           -> run: db (a few minutes)
```

`MISSING` blocks the simulations. `optional` only matters if you want that feature. With PoB and LuaJIT it also runs a real test on the example build. It does not change your build or settings, and never shows your login.

### import

Loads a build from a pobb.in link, a file (XML or PoB code) or a PoB code. No login.

```sh
python tools/poe2.py import https://pobb.in/YOUR-LINK
python tools/poe2.py import my-build.xml
```

With PoB and LuaJIT it recalculates the build and lists what changed since the last one. Without them it shows the numbers saved in the file.

| Option | Effect |
|---|---|
| `--no-recalc` | Do not run PoB |
| `--no-game` | Do not write the file for the in-game Build Planner |

### sync

Downloads your character with the login saved in your own PoB, recalculates and compares. Optional: read [what it does](how-it-works.md#what-sync-does-with-your-login).

```sh
python tools/poe2.py sync
python tools/poe2.py sync --offline   # recalculate the last download or import, no login
python tools/poe2.py sync --no-game   # do not write the Build Planner file
```

> [!TIP]
> Use `sync --offline` after you edit the notes in `dicas.json`. It updates the Build Planner file without a download.

### status

Stats, alerts and next planned passives of the current build. Instant, because it reads the last result.

```text
Build: Sorceress L60
  Life 1,070 | ES 1,191 | Mana 430 | Spirit 30 | Evasion 19 | EHP 2,448 | Max hit phys 2,261 | ...
Alerts:
  ! Cold res % below the usual 75% cap: 28
  ! Missing Int: 69/116
  ! Weakest defence: Chaos (survives 1,666)
```

| Alert | What to do |
|---|---|
| `below the usual 75% cap` | Look for resistance on rings, boots, gloves or belt |
| `Missing Str/Dex/Int` | Add the attribute on gear or on an Attribute passive |
| `Spirit is over-reserved` | Turn off a persistent skill or get more Spirit |
| `passive point(s) unspent` | You have points left, or campaign rewards are missing. Check in the game |
| `Point count does not add up` | Check `campaign_points` in the [configuration](configuration.md) |

### compare

Differences between two builds. The second one is optional: the default is your current build.

```sh
python tools/poe2.py compare examples/example-build.txt examples/example-build-improved.txt
```

`+` added, `-` removed, `~` changed. With PoB installed, each `import` or `sync` that changes something is also saved in `builds/history/`, so you can compare with last week.

### decode

Turns a link or a PoB code into readable XML. With a file name it saves the result.

```sh
python tools/poe2.py decode https://pobb.in/YOUR-LINK build.xml
```

### spy

Compares your build with others and shows what they have in common that you do not. Run it, then copy PoB codes (not links) one after the other. Press Ctrl+C to finish. Or give files and links:

```sh
python tools/poe2.py spy                    # watches the clipboard
python tools/poe2.py spy one.xml https://pobb.in/YOUR-LINK
python tools/poe2.py spy --saved            # the last ones again
```

Passives appear only if PoB is installed.

```text
SUPPORTS (* = you do not use it; 2 build(s))
  Spark: Rapid Casting I 2, Pierce I 2, *Unleash 1, Controlled Destruction 1
```

> [!TIP]
> Copy five or more builds at your level and budget. One top player shows a taste, five show a pattern. Then measure each idea with `gem`, `mod` or `simulate`.

---

## Test

These commands need PoB 2 and LuaJIT. They never change your build. Use `--skill "Name"` to measure another skill, for example when your main skill in PoB is a buff.

### passives

Tries every passive near your tree and ranks them **per point**. It also shows which of your points do the least.

```text
Base: DPS 368 | EHP 2,448 | ES 1,191

GAIN DPS (per point):
  5pt  DPS  +54.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Breath of Lightning [61338]
  3pt  DPS  +18.0%  EHP  +2.8%  ES  +0.0%  phys  +0.0%  Elemental Force [3823] | fire% +3, ...

GAIN EHP (per point):
  1pt  DPS   +0.0%  EHP  +2.6%  ES  +4.0%  phys  +2.1%  Energy Shield [34006]

SMALLEST LOSS WHEN REMOVED (with everything that depends on it):
  1pt  DPS   +0.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Spell Critical Damage [15618]
```

- `5pt` is the cost of the whole path. The percentages are for the whole path too.
- `[61338]` is the node ID. `simulate` takes the name or the ID.
- `--max 8` looks further away (default 5). `-n 5` shows fewer lines.

### simulate

The exact result of a swap. Say what you want and what you give up:

```sh
python tools/poe2.py simulate --to "Breath of Lightning"
python tools/poe2.py simulate --drop 5188 94 --to "Breath of Lightning"
```

```text
Also dropped: Chakra of Breathing [32664], Evasion and Energy Shield Delay [32681], Evasion [38668]
Path to Breath of Lightning (5 points): Attribute [57710] > Attribute [4456] > ...
Remove: ... | Add: ... | point balance +0
  Combined DPS: 368 -> 567 (+54.0%)
  ...
```

| Option | Effect |
|---|---|
| `--to` | Takes a passive and finds the shortest path to it |
| `--drop` | Gives up a passive **and everything behind it** |
| `--add`, `--remove` | Exactly these node IDs, nothing else. Warns if something would lose its connection |

`--to` and `--drop` accept a name or an ID, and several at once. Many small passives share a name. `--to` then uses the nearest one, and `--drop` asks for the ID, which `passives` shows in brackets. The shortest path is not always the strongest: compare a second route with `--add`.

`point balance`: 0 is an even swap, -2 means you need two more points.

### gem

Tries a support in the place of each support you use now.

```sh
python tools/poe2.py gem "Spark" "Unleash"
python tools/poe2.py gem "Spark" "Unleash" --replace "Pierce I"
```

```text
Spark: Controlled Destruction -> Unleash                             359   -2.4% EHP +0.0%  cost 126/s
Spark: Pierce I -> Unleash                                           416  +13.0% EHP +0.0%  cost 126/s
```

`cost` is mana per second. Compare it with your regeneration.

### mod

The value of one or more item mods. Write them exactly as in the game, each in quotes.

```sh
python tools/poe2.py mod "+100 to maximum Energy Shield" "Damage Penetrates 15% Lightning Resistance" "gem:Spark=17"
```

```text
Mod                                                            DPS     EHP      ES    Phys  Regen
+100 to maximum Energy Shield                                +0.0%  +20.2%  +31.7%  +16.7%     +0
Damage Penetrates 15% Lightning Resistance                  +30.0%   +0.0%   +0.0%   +0.0%     +0
Spark level 17                                              +11.9%   +0.0%   +0.0%   +0.0%     +0
```

`gem:Name=level` tests a gem level. Join mods with `;` to test them together, like a whole item: `mod "+60 to maximum Life; +30% to Cold Resistance"` gives EHP +13.5% here.

 `no effect: check the wording` means that PoB did not understand the line or the build does not use it.

> [!TIP]
> Divide gain by price. If +1 spell level gives 11.9% and costs 60 Chaos, and cast speed gives 5.6% for 10 Chaos, buy the cast speed first.

### anoint

Tries every notable that can be anointed, about 950 in a few seconds, and ranks them by DPS, EHP, energy shield, physical hit, stun, mana, recharge and Spirit.

```text
DPS:
   +43.7%  (DPS +43.7 EHP +0.0 ES +0.0)  Electric Amplification [Isolation+Fear+Disgust] :: ...
```

The numbers in parentheses are percentages too. The brackets hold the three Liquid Emotions of the recipe, in order. `--show-unmeasured` lists notables that PoB cannot measure, so you can read them yourself.

**What is it worth?** `--prices` adds the cost of the three emotions, from poe.ninja, and a short list where every line beats everything cheaper:

```text
BEST DPS FOR THE PRICE (each line beats everything cheaper):
       0.1c    +9.5%  Stormkeeper
       0.3c   +19.1%  Heavy Ammunition
       1.3c   +23.7%  Honed Blade
     106.5c   +30.0%  Storm Surge
     109.7c   +36.0%  Exposed to the Storm
     117.9c   +43.7%  Electric Amplification
```

<p align="center"><img src="images/anoint-map.svg" alt="Anoints by price and damage gain: Honed Blade gives 23.7% for about 1 Chaos, Electric Amplification 43.7% for about 115 Chaos" width="880"></p>

Prices change every day, so your list will differ. `?c` means that one emotion has no price.

### item

Is the item you found better than the one you wear?

1. In the game (English client), point at the item and press Ctrl+C.
2. Run the command:

```sh
python tools/poe2.py item
python tools/poe2.py item examples/game-item-example.txt   # try it with an invented ring
```

```text
Example Knot / Sapphire Ring

Ring 1, instead of Example Loop / Sapphire Ring: UPGRADE, but fix the problems below
  DPS: 368 -> 399 (+8.5%)
  EHP: 2,448 -> 2,442 (-0.2%)
  Life: 1,070 -> 1,122 (+4.9%)
  ...
  ! Fire resistance 57% -> 22%
  ! Lightning resistance 33% -> 30%
  + Cold resistance 28% -> 56%
  + Intelligence is 14 short, was 47
```

- `!` is something the item breaks, `+` something it repairs.
- The slot comes from the item. Rings are tested in both slots. For a second weapon use `--slot "Weapon 2"`.
- A two-handed weapon is tested without your off-hand item.
- The verdict looks at DPS and EHP only. A change below 1% counts as the same.
- Your item is compared as it is now, with its runes and anoint. A new item without them looks weaker than it can become.

### list

Puts every item of a trade search on your build.

1. Search on the official trade site in English (`www.pathofexile.com`, not `br.` or another language).
2. Scroll down until you see all the items you want. Press Ctrl+A, then Ctrl+C.
3. Run the command with the slot:

```sh
python tools/poe2.py list --slot "Ring 1"
python tools/poe2.py list examples/trade-page-example.txt --slot "Ring 1"
```

```text
Item                        Price             DPS             EHP     ES Mana/s Spirit  Fire/Cold/Ltng/Chaos
Example Whorl            12 chaos      399  +8.5%    2,155 -12.0%   1191    -41     30  22/48/3/0  SellerTwo  !res
Example Coil              5 chaos      368  +0.0%    2,757 +12.6%   1191    -38     30  57/58/33/0  SellerOne
```

Slots: `Weapon 1`, `Weapon 2`, `Helmet`, `Body Armour`, `Gloves`, `Boots`, `Amulet`, `Ring 1`, `Ring 2`, `Belt`. `Mana/s` is regeneration minus cost: below zero your mana runs out in a long fight.

`!res`, `!attr` and `!spirit` mark items that leave you shorter of resistance, attributes or Spirit than now. `--sort ehp` (or `es`, `life`) changes the order from DPS.

`--catalyst Sibilant --quality 20` estimates the item after you add catalysts. Only Sibilant is modelled. The default quality is 40, which needs a special craft, so write 20 for a normal item.

---

## Trade

The full guide with strategy is [Trading](trading.md).

### trade

Prints a link to the official trade site. It searches Instant Buyout listings.

```sh
python tools/poe2.py trade --cat accessory.ring --stat total_ele_res=80 --stat life=50 --max 20 --currency chaos
python tools/poe2.py trade --cat accessory.amulet --anoint "Electric Amplification" --max 1 --currency divine
python tools/poe2.py trade --gem Spark --level 19 --sockets 4
python tools/poe2.py trade example_amulet --live   # a preset, exists after init
```

Short names for `--stat` are in [Trading](trading.md#stat-names). `--open` opens the browser. `--anoint` needs the passive tree from PoB.

### prices

poe.ninja prices. Without a word it shows your favourites.

```text
Item                                       Chaos    Divine   7 days  Volume (div)
Uncut Skill Gem (Level 20)                 78.06     3.330      -1%        8172.0
Perfect Jeweller's Orb                      8.38     0.357     -38%        7522.0
```

A big change in 7 days is a warning: today's price may not last. The first request takes about 15 seconds, because the tool asks slowly on purpose. Prices are then kept for 15 minutes. `--refresh` downloads them again.

### candidates

Items with volume and a stable price, a good starting point for flips.

```sh
python tools/poe2.py candidates --min 5 --max 50 --volume 300 --max-change 20 -n 10
```

It does **not** show the spread. Look at the in-game order book, then use `exchange`. The Gold column shows `?` until you run `db` once.

### exchange

Does a flip pay? Give the price you buy at and the price you sell at, in Chaos per item.

```text
$ python tools/poe2.py exchange 10 13 --qty 10
10 unit(s): pay 100c for 10, then sell them for 130c
Profit +30c (+30%) | Gold 60,800 (6,080/unit) | 0.49c per 1k Gold

$ python tools/poe2.py exchange 10 11 --qty 10
10 unit(s): pay 100c for 10, then sell them for 110c
Profit +10c (+10%) | Gold 57,600 (5,760/unit) | 0.17c per 1k Gold
! Spread below 15%: skip.
```

Without `--qty`, give `--chaos`, `--gold` or both and it finds how many you can afford. The Gold fee differs per item: read it in the exchange window and pass `--gold-per-item`. Or run `db` once and give the name: `exchange 10 13 --item "Perfect Regal Orb"`.

### flip

A small ledger. Amounts are **totals**, not prices per item.

```text
$ python tools/poe2.py flip buy 10 100 --item "Example Orb"
Example Orb: profit +0.0c | stock 10 (average cost 10.00c)
$ python tools/poe2.py flip sell 10 130 --item "Example Orb"
Example Orb: profit +30.0c | stock 0 (average cost 0.00c)
$ python tools/poe2.py flip summary
```

---

## Knowledge

### db

Builds a searchable database on your computer from PoB data and about 85 poe2db pages. Without PoB and LuaJIT you get only the poe2db pages.

```sh
python tools/poe2.py db                # download and index, a few minutes
python tools/poe2.py db --index-only   # no download, about one second
```

Downloaded pages are kept for a week. Use `--force` to refresh them after a patch.

### search

```text
$ python tools/poe2.py search "lightning penetration" -n 1
[passive] Lightning Penetration [4776]
  Damage Penetrates 6% Lightning Resistance
  (PoB)
```

Search in English. `--type` filters, and a part of the name is enough:

| Type | Finds |
|---|---|
| `passive`, `skill`, `support`, `unique` | Tree nodes, gems and unique items |
| `mod` | All mods. Or one group: `"item mod"`, `"desecrated mod"`, `"jewel mod"`, `"corrupted mod"`, `"charm mod"`, `"flask mod"` |
| `essence`, `rune`, `"liquid emotion"` | Crafting materials |
| `poe2db` | Downloaded pages |
