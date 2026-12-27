# Tutorial: from 368 to 835 DPS

[Back to the README](../README.md) · You need: PoB 2 and LuaJIT ([getting started](getting-started.md)) · Time: about ten minutes

You will improve an invented build: a level 60 Sorceress with Spark, with mistakes on purpose. Every output below is real, from PoB 0.27 with the 1.0 tree. A newer PoB can give slightly different numbers.

The method is the same for any build:

```mermaid
flowchart LR
    A["1. Read<br/>status"] --> B["2. Fix<br/>red flags"]
    B --> C["3. Test passives,<br/>gems, anoint, items"]
    C --> D["4. Pick the best<br/>gain for the cost"]
    D --> E["5. Change it<br/>in the game"]
    E --> F["6. Import again<br/>and compare"]
    F --> A
```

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
python tools/poe2.py mod "+50 to maximum Life" "+1 to Level of all Spell Skills" "10% increased Cast Speed" "+30% to Cold Resistance"
```

```text
Mod                                                            DPS     EHP      ES    Phys  Regen
+50 to maximum Life                                          +0.0%   +2.7%   +0.0%   +2.2%     +0
+1 to Level of all Spell Skills                             +11.9%   +0.0%   +0.0%   +0.0%     +0
10% increased Cast Speed                                     +5.6%   +0.0%   +0.0%   +0.0%     +0
+30% to Cold Resistance                                      +0.0%  +10.0%   +0.0%   +0.0%     +0
```

**What we learn:** 30% Cold Resistance gives almost four times the survival of 50 Life. For damage, one spell level equals about two cast speed mods.

## Step 3: choose a ring

On the trade site you would search, press Ctrl+A and Ctrl+C, then run `list`. Here we use a saved page with three invented rings:

```sh
python tools/poe2.py list examples/trade-page-example.txt --slot "Ring 1"
```

```text
Item                        Price             DPS             EHP     ES Mana/s Spirit  Fire/Cold/Ltng/Chaos
Example Whorl            12 chaos      399  +8.5%    2,155 -12.0%   1191    -41     30  22/48/3/0  SellerTwo
Example Coil              5 chaos      368  +0.0%    2,757 +12.6%   1191    -38     30  57/58/33/0  SellerOne
Example Band              8 chaos      368  +0.0%    2,574  +5.2%   1418    -38     30  22/28/28/17  SellerThree
```

The table is sorted by DPS, but the top ring is a trap: +8.5% damage for -12% survival, and Lightning Resistance falls to 3%. **Example Coil** is the cheapest *and* the safest. We take it.

> [!TIP]
> Read the last columns every time. A ring that costs you 30% resistance has to be paid for on another slot.

## Step 4: test a support gem

```sh
python tools/poe2.py gem "Spark" "Unleash"
```

```text
Swap                                                                 DPS       EHP   Mana/s
current                                                              368   +0.0% EHP +0.0%  cost 86/s
Spark: Controlled Destruction -> Unleash                             359   -2.4% EHP +0.0%  cost 126/s
Spark: Rapid Casting I -> Unleash                                    384   +4.3% EHP +0.0%  cost 116/s
Spark: Pierce I -> Unleash                                           416  +13.0% EHP +0.0%  cost 126/s
```

The same gem gives -2.4% or +13%, depending on what it replaces. Replace **Pierce I**. The price is mana: 126 per second instead of 86.

> [!WARNING]
> Pierce helps against packs, but PoB measures one target. Decide with the number *and* with how the skill plays.

## Step 5: spend passive points better

```sh
python tools/poe2.py passives -n 5
```

```text
GAIN DPS (per point):
  5pt  DPS  +54.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Breath of Lightning [61338]
  3pt  DPS  +18.0%  EHP  +2.8%  ES  +0.0%  phys  +0.0%  Elemental Force [3823] | fire% +3, cold% +3, light% +3
  ...
SMALLEST LOSS WHEN REMOVED (with everything that depends on it):
  4pt  DPS   +0.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Evasion and Energy Shield Delay [5188] :: ...
  1pt  DPS   +0.0%  EHP  +0.0%  ES  +0.0%  phys  +0.0%  Efficient Killing [94] | regen -3 :: ...
```

Two lists, one idea: **take points from the second list and spend them on the first.** Five points in Breath of Lightning give +54%. Five points that do almost nothing for these numbers pay for it.

Now test the exact swap. The number in square brackets is the node ID:

```sh
python tools/poe2.py simulate --remove 5188 32664 32681 38668 94 --add 57710 4456 4776 14363 61338
```

```text
... | point balance +0
  Evasion: 19 -> 16 (-15.8%)
  Mana regen/s: 48 -> 45 (-5.4%)
  Combined DPS: 368 -> 567 (+54.0%)
  Dex: 27 -> 37 (+37.0%)
  ! Missing Int: 69/116
```

`point balance +0` means the swap costs no extra point.

**Where do the other IDs come from?** Put the target in `goals` and the tool finds the path, or let it tell you what breaks. If you remove only 5188, it warns:

```text
! Would be disconnected: Chakra of Breathing [32664], Evasion and Energy Shield Delay [32681], Evasion [38668]
```

Those three have to go too. [Configuration](configuration.md#build-planner-notes) explains `goals`.

## Step 6: choose an anoint

```sh
python tools/poe2.py anoint -n 3
```

```text
946 notables tested

DPS:
   +43.7%  (DPS +43.7 EHP +0.0 ES +0.0)  Electric Amplification [Isolation+Fear+Disgust] :: Gain 6% of Elemental Damage as Extra Lightning Damage; Damage Penetrates 18% Lightning Resistance
   +36.0%  (DPS +36.0 EHP +0.0 ES +0.0)  Exposed to the Storm [Envy+Isolation+Despair] :: ...
   +30.0%  (DPS +30.0 EHP +0.0 ES +0.0)  Dimensional Weakspot [Greed+Suffering+Isolation] :: ...
```

The words in brackets are the three emotions to use. Check their price before you decide. The second choice may cost a tenth for most of the gain.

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

The improved build also has gloves with +50 Intelligence, so the attribute alert is gone.

<p align="center"><img src="images/before-after.svg" alt="Change after the tutorial" width="820"></p>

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
