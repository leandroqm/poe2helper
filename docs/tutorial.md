# Tutorial: from 368 to 835 DPS

[Back to the README](../README.md) · You need: PoB 2 and LuaJIT ([getting started](getting-started.md)) · Time: about ten minutes

You will improve an invented build: a level 60 Sorceress with Spark, with mistakes on purpose. Every output below is real, from PoB 0.27 with the 1.0 tree. A newer PoB can give slightly different numbers.

The method is the same for any build: read the alerts, test options, pick the best gain for the cost, change it in the game, import again.

Spaces in the outputs are trimmed to fit the page.

## Step 1: read the build

```sh
python tools/poe2.py import examples/example-build.txt
```

```text
Build: Sorceress L60
  Life 1,070 | ES 1,191 | Mana 430 | Spirit 30 | Evasion 19 | EHP 2,448 | ... | Combined DPS 368
Alerts:
  ! Fire res % below the usual 75% cap: 57
  ! Cold res % below the usual 75% cap: 28
  ! Lightning res % below the usual 75% cap: 33
  ! Chaos res at 0% (usual cap 75%)
  ! Missing Int: 69/116
  ! Weakest defence: Chaos (survives 1,666)
```

| You see | It means |
|---|---|
| `ES 1,191` | Energy shield: a second health bar over Life |
| `EHP 2,448` | Effective HP: how much raw damage you survive, with defences included |
| `Combined DPS 368` | Damage per second of the main skill against PoB's configured enemy |
| `Missing Int: 69/116` | The gear and gems need 116 Intelligence and you have 69 |
| `Weakest defence: Chaos` | A Chaos hit above 1,666 kills you |

**Read the alerts first.** The missing Intelligence is the worst one: in the game, a gem or item without its attributes does not work.

## Step 2: what would fix the red flags?

`mod` shows what an extra mod does to *this* build:

```sh
python tools/poe2.py mod "+50 to maximum Life" "+30% to Cold Resistance"
python tools/poe2.py mod "+1 to Level of all Spell Skills" "10% increased Cast Speed"
```

```text
Mod                                   DPS     EHP     ES    Phys  Regen
+50 to maximum Life                 +0.0%   +2.7%  +0.0%   +2.2%     +0
+30% to Cold Resistance             +0.0%  +10.0%  +0.0%   +0.0%     +0

+1 to Level of all Spell Skills    +11.9%   +0.0%  +0.0%   +0.0%     +0
10% increased Cast Speed            +5.6%   +0.0%  +0.0%   +0.0%     +0
```

**What we learn:** 30% Cold Resistance gives almost four times the survival of 50 Life. For damage, one spell level equals about two cast speed mods.

## Step 3: choose a ring

On the trade site you would search, press Ctrl+A and Ctrl+C, then run `list`. Here we use a saved page with three invented rings:

```sh
python tools/poe2.py list examples/trade-page-example.txt --slot "Ring 1"
```

```text
Item            Price      DPS          EHP    ES Mana/s Fire/Cold/Ltng/Chaos
Example Whorl  12 chaos  399 +8.5%  2,155 -12.0%  1191  -41  22/48/3/0
Example Coil    5 chaos  368 +0.0%  2,757 +12.6%  1191  -38  57/58/33/0
Example Band    8 chaos  368 +0.0%  2,574  +5.2%  1418  -38  22/28/28/17
```

The table is sorted by DPS, but the top ring is a trap: +8.5% damage for -12% survival, and Lightning Resistance falls to 3%. **Example Coil** is the cheapest *and* the safest. We take it.

> [!TIP]
> Read the last columns every time. A ring that costs you 30% resistance has to be paid for on another slot.

**And the missing Intelligence?** Same method, other slot. The build has 69 and needs 116, so it must find 47. Search for gloves:

```sh
python tools/poe2.py trade --cat armour.gloves --stat int=47 --max 10 --currency chaos
```

We take a pair with +50 Intelligence. The tool shows almost no gain for it (`mod "+50 to Intelligence"` gives only +11 mana regeneration), because PoB still counts gems that would not work in the game. That is why you read the alerts first.

## Step 4: test a support gem

```sh
python tools/poe2.py gem "Spark" "Unleash"
```

```text
Swap                                       DPS            EHP   Mana/s
current                                    368   +0.0%  +0.0%  cost 86/s
Spark: Controlled Destruction -> Unleash   359   -2.4%  +0.0%  cost 126/s
Spark: Rapid Casting I -> Unleash          384   +4.3%  +0.0%  cost 116/s
Spark: Pierce I -> Unleash                 416  +13.0%  +0.0%  cost 126/s
```

The same gem gives -2.4% or +13%, depending on what it replaces. Replace **Pierce I**. The price is mana: 126 per second instead of 86.

> [!WARNING]
> Check two things before you swap:
> 1. **Mana.** The skill costs 126 per second and this build regenerates 48. In a long fight you need a mana flask or more regeneration.
> 2. **Feel.** Pierce helps against packs, but PoB measures one target. Try it in a map.

## Step 5: spend passive points better

```sh
python tools/poe2.py passives -n 5
```

```text
GAIN DPS (per point):
  5pt  DPS  +54.0%  EHP  +0.0%  Breath of Lightning [61338]
  3pt  DPS  +18.0%  EHP  +2.8%  Elemental Force [3823]
  ...
SMALLEST LOSS WHEN REMOVED (with everything that depends on it):
  4pt  DPS   +0.0%  EHP  +0.0%  Evasion and Energy Shield Delay [5188]
  1pt  DPS   +0.0%  EHP  +0.0%  Efficient Killing [94] | regen -3
  ...
```

Two lists, one idea: **take points from the second list and spend them on the first.** Five points in Breath of Lightning give +54%. Five points that do almost nothing for these numbers pay for it.

Now test the swap. Give up the two starting nodes and name the passive you want. The number in square brackets is the node ID, useful when several passives share a name:

```sh
python tools/poe2.py simulate --drop 5188 94 --to "Breath of Lightning"
```

```text
Also dropped: Chakra of Breathing [32664], Evasion and Energy Shield Delay [32681], Evasion [38668]
Path to Breath of Lightning (5 points): Attribute [57710] > Attribute [4456] >
  Lightning Penetration [4776] > Lightning Penetration [14363] > Breath of Lightning [61338]
... | point balance +0
  Evasion: 19 -> 16 (-15.8%)
  Mana regen/s: 48 -> 45 (-5.4%)
  Combined DPS: 368 -> 567 (+54.0%)
  Dex: 27 -> 37 (+37.0%)
  ! Missing Int: 69/116
```

<p align="center"><img src="images/passive-swap.svg" alt="Passive tree: five points on the right are given up, five points at the top lead to Breath of Lightning" width="880"></p>

- `Also dropped` lists the nodes behind the one you gave up. They would lose their connection.
- `Path to` is the order to take the new points in the game.
- `point balance +0` means the swap costs no extra point.

To see the path as notes in the game, write the target in `goals` ([how](configuration.md#build-planner-notes)).

An AI agent can do this step for you.

## Step 6: choose an anoint

```sh
python tools/poe2.py anoint -n 3
```

```text
946 notables tested

DPS:
   +43.7%  Electric Amplification [Isolation+Fear+Disgust]
   +36.0%  Exposed to the Storm [Envy+Isolation+Despair]
   +30.0%  Dimensional Weakspot [Greed+Suffering+Isolation]
```

The words in brackets are the three emotions to use. Add `--prices` before you decide: it shows what each one costs. When this was written, Electric Amplification cost 118 Chaos, and Honed Blade gave +23.7% for 1.3 Chaos (against Rare and Unique enemies only).

## Step 7: apply and compare

In a real build you now change the game or PoB, export and `import` again. Here the result is ready:

```sh
python tools/poe2.py import examples/example-build-improved.txt
```

```text
Changes since last time:
  + passive Breath of Lightning (Damage Penetrates 15% Lightning Resistance; +10 to Dexterity)
  - gem Pierce I
  + gem Unleash
  ~ Ring 1: Example Loop / Sapphire Ring -> Example Coil / Sapphire Ring
    ...
    EHP: 2,448 -> 2,757
    Max hit cold: 3,015 -> 5,124
    Cold res %: 28 -> 58
    Combined DPS: 368 -> 835
```

The gloves with +50 Intelligence are there too, so that alert is gone.

<p align="center"><img src="images/before-after.svg" alt="Damage from 368 to 835, biggest Cold hit from 3,015 to 5,124, effective HP from 2,448 to 2,757. Resistances are still below 75%" width="880"></p>

**It is not finished.** `status` still shows low resistances. Go back to step 1: that is the loop.

## Which change first?

Single gains do not simply add up. After each change the build is different, so test again. A good order:

| Order | Check | Why |
|:---:|---|---|
| 1 | Attributes and Spirit | Gems and items stop working without them |
| 2 | Fire, Cold and Lightning Resistance to 75% | Biggest survival gain for the price |
| 3 | Free changes: supports and passives | They cost little or nothing |
| 4 | Anoint and runes | Cheap for what they give |
| 5 | Gear | Expensive, so buy last and with a test |

More detail: [Leveling up your build](../vault/Leveling-Up-Your-Build.md).

## Traps to avoid

- **"+0.0%" is not always zero.** PoB may not simulate the effect (some debuffs, ramping damage, effects on kill). `mod` says `no effect: check the wording` when nothing at all changed.
- **Wrong wording gives zero.** Copy the mod exactly as in the game: `+50 to maximum Life`, not `50 life`.
- **DPS depends on the PoB settings.** Enemy type, charges and shocks change the result. Compare numbers only with the same settings.
- **Items that swap mods can hide a problem.** Look at resistances, Spirit and attributes, not only DPS.
- **Do not copy numbers from this page.** +54% is true for this example only.

## Now your own build

1. Export it to pobb.in ([how](getting-started.md#load-your-build)) and run `import` with the link.
2. Read the alerts. Fix attributes and resistances first.
3. Run `passives`, `gem` and `anoint`. Write down the best gain for the cost.
4. Change one thing in the game, import again and compare.
