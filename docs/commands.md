# Command reference

[Back to the README](../README.md)

Write `python tools/poe2.py` before each command, or use the shortcut `./tools/poe2` (Linux, macOS) or `tools\poe2.cmd` (Windows). Add `--help` to any command to see all options. Outputs are real, made with the [example build](../examples/README.md). Long lines are cut with `...`.

| Build | Test | Trade | Knowledge |
|---|---|---|---|
| [init](#init) | [passives](#passives) | [trade](#trade) | [db](#db) |
| [import](#import) | [simulate](#simulate) | [prices](#prices) | [search](#search) |
| [sync](#sync) | [gem](#gem) | [candidates](#candidates) | |
| [status](#status) | [mod](#mod) | [exchange](#exchange) | |
| [compare](#compare) | [anoint](#anoint) | [flip](#flip) | |
| [decode](#decode) | [list](#list) | | |
| [spy](#spy) | | | |

**Which test command do I need?**

```mermaid
flowchart TD
    A{"What would<br/>you change?"}
    A -->|"Passive tree"| B{"Do you know<br/>the exact nodes?"}
    B -->|"No, show me"| P["passives"]
    B -->|"Yes"| S["simulate"]
    A -->|"A support gem"| G["gem"]
    A -->|"Gear"| C{"Do you have<br/>items to compare?"}
    C -->|"Yes, a trade page"| L["list"]
    C -->|"No, only an idea"| M["mod"]
    A -->|"Amulet anoint"| N["anoint"]
```

---

## Build

### init

Creates `tools/config.json` and `tools/dicas.json`. Safe to repeat: it keeps your answers.

```sh
poe2.py init
poe2.py init --yes --league "Conquerors of Wraeclast"   # no questions
```

### import

Loads a build from a pobb.in link, a file (XML or PoB code) or a PoB code. No login.

```sh
poe2.py import https://pobb.in/YOUR-LINK
poe2.py import my-build.xml
```

With PoB and LuaJIT it recalculates the build and lists what changed since the last one. Without them it shows the numbers saved in the file.

| Option | Effect |
|---|---|
| `--no-recalc` | Do not run PoB |
| `--no-game` | Do not write the file for the in-game Build Planner |

### sync

Downloads your character with the login saved in your own PoB, recalculates and compares. Optional: read [what it does](how-it-works.md#what-sync-does-with-your-login).

```sh
poe2.py sync
poe2.py sync --offline   # recalculate the last download or import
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
poe2.py compare examples/example-build.txt examples/example-build-improved.txt
```

`+` added, `-` removed, `~` changed. Each import that changes something is also saved in `builds/history/`, so you can compare with last week.

### decode

Turns a link or a PoB code into readable XML. With a file name it saves the result.

```sh
poe2.py decode https://pobb.in/YOUR-LINK build.xml
```

### spy

Compares your build with others and shows what they have in common that you do not. Run it, then copy PoB codes one after the other. Or give files:

```sh
poe2.py spy                    # watches the clipboard
poe2.py spy one.xml two.txt    # files
poe2.py spy --saved            # the last ones again
```

```text
SUPPORTS (* = you do not use it; 2 build(s))
  Spark: Rapid Casting I 2, Pierce I 2, *Unleash 1, Controlled Destruction 1
```

> [!TIP]
> Copy five or more builds at your level and budget. One top player shows a taste, five show a pattern. Then measure each idea with `gem`, `mod` or `simulate`.

---

## Test

These commands need PoB 2 and LuaJIT. They never change your build. Use `--skill "Name"` to measure another skill.

### passives

Tries every passive near your tree and ranks them **per point**. It also shows which of your points do the least.

```text
Base: DPS 368 | EHP 2,448 | ES 1,191

GAIN DPS (per point):
  5pt  DPS  +54.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Breath of Lightning [61338]
  3pt  DPS  +18.0%  EHP  +2.8%  ES  +0.0%  phys  +0.0%  Elemental Force [3823] | fire% +3, ...

GAIN EHP (per point):
  1pt  DPS   +0.0%  EHP  +2.6%  ES  +4.0%  phys  +2.1%  Energy Shield [34006]
```

- `5pt` is the cost of the whole path. The percentages are for the whole path too.
- `[61338]` is the node ID for `simulate`.
- `--max 8` looks further away (default 5). `-n 5` shows fewer lines.

### simulate

The exact result of a swap, with warnings for nodes that would lose their connection.

```sh
poe2.py simulate --remove 15618 --add 34006
```

```text
Remove: Spell Critical Damage | Add: Energy Shield | point balance +0
  ES: 1,191 -> 1,239 (+4.0%)
  EHP: 2,448 -> 2,511 (+2.6%)
  ...
```

`point balance`: 0 is an even swap, -2 means you need two more points.

### gem

Tries a support in the place of each support you use now.

```sh
poe2.py gem "Spark" "Unleash"
poe2.py gem "Spark" "Unleash" --replace "Pierce I"
```

```text
Spark: Controlled Destruction -> Unleash                             359   -2.4% EHP +0.0%  cost 126/s
Spark: Pierce I -> Unleash                                           416  +13.0% EHP +0.0%  cost 126/s
```

`cost` is mana per second. Compare it with your regeneration.

### mod

The value of one or more item mods. Write them exactly as in the game, each in quotes.

```sh
poe2.py mod "+100 to maximum Energy Shield" "Damage Penetrates 15% Lightning Resistance" "gem:Spark=17"
```

```text
Mod                                                            DPS     EHP      ES    Phys  Regen
+100 to maximum Energy Shield                                +0.0%  +20.2%  +31.7%  +16.7%     +0
Damage Penetrates 15% Lightning Resistance                  +30.0%   +0.0%   +0.0%   +0.0%     +0
Spark level 17                                              +11.9%   +0.0%   +0.0%   +0.0%     +0
```

`gem:Name=level` tests a gem level. `no effect: check the wording` means that PoB did not understand the line or the build does not use it.

> [!TIP]
> Divide gain by price. If +1 spell level gives 11.9% and costs 60 Chaos, and cast speed gives 5.6% for 10 Chaos, buy the cast speed first.

### anoint

Tries every notable that can be anointed, about 950 in a few seconds, and ranks them by DPS, EHP, energy shield, physical hit, stun, mana, recharge and Spirit.

```text
DPS:
   +43.7%  (DPS +43.7 EHP +0.0 ES +0.0)  Electric Amplification [Isolation+Fear+Disgust] :: ...
```

The brackets hold the three emotions of the recipe. `--show-unmeasured` lists notables that PoB cannot measure, so you can read them yourself.

### list

Puts every item of a trade search on your build.

1. Search on the official trade site, in English.
2. Press Ctrl+A, then Ctrl+C on the results page.
3. Run the command with the slot:

```sh
poe2.py list --slot "Ring 1"
poe2.py list examples/trade-page-example.txt --slot "Ring 1"
```

```text
Item                        Price             DPS             EHP     ES Mana/s Spirit  Fire/Cold/Ltng/Chaos
Example Whorl            12 chaos      399  +8.5%    2,155 -12.0%   1191    -41     30  22/48/3/0  SellerTwo
Example Coil              5 chaos      368  +0.0%    2,757 +12.6%   1191    -38     30  57/58/33/0  SellerOne
```

Slots: `Weapon 1`, `Weapon 2`, `Helmet`, `Body Armour`, `Gloves`, `Boots`, `Amulet`, `Ring 1`, `Ring 2`, `Belt`. `Mana/s` is regeneration minus cost: below zero your mana runs out in a long fight.

`--catalyst Sibilant --quality 20` estimates the item after you add catalysts. Only Sibilant is modelled.

---

## Trade

The full guide with strategy is [Trading](trading.md).

### trade

Prints a link to the official trade site. It searches Instant Buyout listings.

```sh
poe2.py trade --cat accessory.ring --stat total_ele_res=80 --stat life=50 --max 20 --currency chaos
poe2.py trade --cat accessory.amulet --anoint "Electric Amplification" --max 1 --currency divine
poe2.py trade --gem Spark --level 19 --sockets 4
poe2.py trade example_amulet --live
```

Short names for `--stat` are in [Trading](trading.md#stat-names). `--open` opens the browser. `--anoint` needs the passive tree from PoB.

### prices

poe.ninja prices. Without a word it shows your favourites.

```text
Item                                       Chaos    Divine   7 days  Volume (div)
Uncut Skill Gem (Level 20)                 78.06     3.330      -1%        8172.0
Perfect Jeweller's Orb                      8.38     0.357     -38%        7522.0
```

A big change in 7 days is a warning: today's price may not last. It takes about 15 seconds, because the tool asks slowly on purpose.

### candidates

Items with volume and a stable price, a good starting point for flips.

```sh
poe2.py candidates --min 5 --max 50 --volume 300 --max-change 20 -n 10
```

It does **not** show the spread. Look at the in-game order book, then use `exchange`. The Gold column shows `?` until you run `db` once.

### exchange

Does a flip pay? Give the price you buy at and the price you sell at, in Chaos per item.

```text
$ poe2.py exchange 10 13 --qty 10
10 unit(s): pay 100c for 10, then sell them for 130c
Profit +30c (+30%) | Gold 60,800 (6,080/unit) | 0.49c per 1k Gold

$ poe2.py exchange 10 11 --qty 10
Profit +10c (+10%) | Gold 57,600 (5,760/unit) | 0.17c per 1k Gold
! Spread below 15%: skip.
```

Without `--qty`, give `--chaos` and `--gold` and it finds how many you can afford. The Gold fee differs per item: read it in the exchange window and pass `--gold-per-item`.

### flip

A small ledger. Amounts are **totals**, not prices per item.

```text
$ poe2.py flip buy 10 100 --item "Example Orb"
Example Orb: profit +0.0c | stock 10 (average cost 10.00c)
$ poe2.py flip sell 10 130 --item "Example Orb"
Example Orb: profit +30.0c | stock 0 (average cost 0.00c)
$ poe2.py flip summary
```

---

## Knowledge

### db

Builds a searchable database on your computer from PoB data and about 85 poe2db pages.

```sh
poe2.py db                # download and index, a few minutes
poe2.py db --index-only   # only PoB data, about one second
```

Downloaded pages are kept for a week. Use `--force` to refresh them after a patch.

### search

```text
$ poe2.py search "lightning penetration" -n 1
[passive] Lightning Penetration [4776]
  Damage Penetrates 6% Lightning Resistance
  (PoB)
```

Use `--type` to filter: `passive`, `"item mod"`, `support`, `skill`, `unique`, `essence`, `rune`, `poe2db`. Search in English.
