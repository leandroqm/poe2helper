# Conquerors: faction wars

What you get: how to fight army battles cheaply, use Commanders and reach Sevira. For players in the league endgame. Game 1.0.0 to 1.0.1, Conquerors of Wraeclast.

Back to the [index](INDEX.md). Much of this comes from community guides and short tests. Treat it as advice and verify in game. Basics are in the [league reference](reference/Conquerors-League.md).

**On this page:** [A battle](#how-a-battle-goes) | [Lean army](#keep-the-army-lean) | [Formation](#formation-corner-box) | [Ezomyte example](#ezomyte-example) | [Commanders](#commanders) | [Sevira](#sevira) | [Checklist](#checklist)

## How a battle goes

You recruit troops with Gold, place them on a grid and kill the enemy commander. Troops you lose cost Gold to replace, so winning with few losses is the real goal.

```mermaid
flowchart TD
    A["Recruit troops with Gold"] --> B["Place them on the grid"]
    B --> C["Fight, you help from outside the block"]
    C --> D{"Army dying?"}
    D -->|"Yes"| E["Reattempt, change the formation"]
    E --> B
    D -->|"No"| F["Kill the enemy commander"]
    F --> G["Collect rewards, check losses"]
```

If your army dies, use the reattempt button (added in 1.0.1). It returns you to the start of the battle with all your troops.

## Keep the army lean

One community guide reports that enemy army power grows with the power you bring. This is not confirmed elsewhere. It is still sensible to:

- Bring enough power to win with good synergy, not your whole army.
- If enemies become too strong, run some lower tier Waystones with a smaller army and see if they drop.
- Track your losses and Gold spent.

## Formation: corner box

Why a corner: two sides of your block have no enemies, so fewer troops take hits and support effects reach more of your army.

**Adjacent** means front, back, left and right. Diagonals do not count (community source).

```mermaid
flowchart LR
    Enemy["Enemy army"] --> Front["Outer layer: tough melee troops"]
    Front --> Support["Next to them: buff troops and healers"]
    Support --> Core["Inside the corner: casters and archers"]
    You["Your character"] -.->|"kills dangerous units"| Enemy
```

- Do not spread troops in a thin line.
- Put troops with ranged damage reduction outside, when you have them.
- Check that each buff troop actually touches the troops it should help.

## Ezomyte example

| Unit | Role | Note |
|---|---|---|
| Seraph of Blind Devotion (Cathedral) | Adjacent allies get Endurance, reported as 50% more life | Some guides say allies are also reborn. Not confirmed; check the tooltip |
| Spriggans (Draiocht Grove) | Support the block | The upgrade improves them |
| Adventurers | Same Endurance as the Seraph | May be redundant beside Seraphs |
| Thaumaturgists | Area damage | The Thaumaturgic Wing upgrade makes them stronger |

A reasonable build order: a stable front line and healers, then the Cathedral, then troop upgrades. Do not spend Supplies on side buildings while saving for a key building.

### Worked example: army size

Army Power per unit, from a December 2026 snapshot (verify): Seraph 40, soldier 4, Thaumaturgist 8, Spriggan 6.

| Troops | Count | Power |
|---|---|---|
| Seraphs | 20 | 800 |
| Soldiers | 100 | 400 |
| Thaumaturgists | 40 | 320 |
| Spriggans | 40 | 240 |
| Total | 200 | 1,760 |

If you own 70 Seraphs, bringing all of them adds 50 x 40 = 2,000 power and Gold at risk. Keep them in reserve until you need them.

### Worked example: cost of losses

Invented costs: a Seraph costs 400 Gold, a soldier 25.

- Formation A loses 2 Seraphs and 40 soldiers: 800 + 1,000 = 1,800 Gold per battle.
- Formation B loses 0 Seraphs and 20 soldiers: 500 Gold per battle.

Over 10 battles, B saves 13,000 Gold.

## Commanders

Up to three **Commanders** clear Atlas maps for you in real time, reportedly also while you are offline.

```mermaid
sequenceDiagram
    participant You
    participant Commander
    participant Atlas
    You->>Commander: Give troops and a Waystone
    Commander->>Atlas: Travel from the last map they did
    Atlas-->>Commander: Loot and troop losses
    Commander-->>You: Items in Spoils of War
```

- Travel starts from the last map they did, so give each one a nearby region.
- They lose troops on every map, more with many modifiers. Send cheap troops; keep your best for your own battles.
- Collect their items from the Spoils of War. Gold from their maps does not reach you (verify).
- Expedition Tablets can give Verisium Alloys.
- Unknown: failure chance, time per map, and Commander bonuses.

> [!TIP]
> Test them yourself: give each the same troops and similar Waystones, then record losses and loot.

## Sevira

The league's final boss. Route:

```mermaid
flowchart TD
    A["Bring her three Signets"] --> B["Win the battle on the way to her sanctuary, area level 80"]
    B --> C["Call Varric"]
    C --> D["Place the rings on the guardians"]
    D --> E["Fight Sevira"]
    E --> F["Take the Sanguar Vault Key"]
    F --> G["Open the vault before you leave"]
    G --> H["Talk to Althea and pick a reward"]
```

Fight notes (reported):

| Moment | What happens | Do this |
|---|---|---|
| Whole fight | Her damage is physical; a heavy bite cannot be blocked | Stack physical defence and dodge the bite |
| Low life | She flees and bats fill the arena | Follow by the clear end |
| Next phase | A sea of blood appears | Stay out of it |

The reward offers a choice of upgrade materials. Compare current prices with `python tools/poe2.py prices` before you choose.

## Common mistakes

- Sending the whole army to a normal map.
- Placing a buff troop diagonally and thinking it works.
- Giving Commanders your best troops.
- Leaving the vault unopened.

## Checklist

- [ ] Army sized to the battle.
- [ ] Buff troops adjacent to the front line.
- [ ] Losses written down.
- [ ] Commanders given cheap troops and nearby maps.

Related: [Conquerors league](reference/Conquerors-League.md) | [Gold farming](reference/Gold-Farming.md) | [Bosses and access](reference/Bosses-and-Access.md)
