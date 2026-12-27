<p align="center"><img src="docs/images/banner.svg" alt="poe2helper: find your next upgrade in Path of Exile 2, with real numbers" width="100%"></p>

<p align="center">
  <a href="docs/getting-started.md"><b>Get started</b></a> ·
  <a href="docs/tutorial.md"><b>Tutorial</b></a> ·
  <a href="docs/commands.md"><b>Commands</b></a> ·
  <a href="docs/trading.md"><b>Trading</b></a> ·
  <a href="docs/ai-agents.md"><b>AI agents</b></a> ·
  <a href="vault/INDEX.md"><b>Game guides</b></a> ·
  <a href="docs/troubleshooting.md"><b>Help</b></a>
</p>

# poe2helper

**Which upgrade should I buy next?** poe2helper answers with numbers instead of guesses. It loads your Path of Exile 2 build, runs Path of Building 2 without a window, tests changes one by one and ranks them. It also builds trade links, checks prices and does the Currency Exchange math.

It works for any class, build and league. Use it in a terminal, or open the folder in an AI agent and ask in your own language.

## How it works

<p align="center"><img src="docs/images/item-check.svg" alt="A copied ring: 8.5% more damage and 52 more Life, but Fire Resistance falls from 57% to 22%" width="880"></p>

1. **Bring your build** with a pobb.in link.
2. **Ask a question**: this item, this passive, this gem, any anoint. Path of Building does the math.
3. **Make the change** in the game that gives the most, then ask again.

The numbers are from the [example build](examples/README.md) in this repository. The math runs on your computer, with no account.

## Try it in two minutes

You need [Python 3.10+](https://www.python.org/downloads/). Get the files with [Git](https://git-scm.com/downloads), or with **Code > Download ZIP** at the top of this page.

```sh
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python tools/poe2.py import examples/example-build.txt
python tools/poe2.py exchange 10 13 --qty 10
```

The first command shows an invented character and its problems: low resistances and missing Intelligence. The second tells you if a trade is worth it: `Profit +30c (+30%)`.

Now load your own build. Export it from Path of Building 2 to [pobb.in](https://pobb.in) ([how](docs/getting-started.md#load-your-build)) and import the link:

```sh
python tools/poe2.py import https://pobb.in/YOUR-LINK
```

> [!NOTE]
> On Linux and macOS the command is often `python3`. To *test* changes you also need Path of Building 2 and LuaJIT: see [Getting started](docs/getting-started.md). `python tools/poe2.py doctor` tells you what is missing.

## What do you want to do?

Put `python tools/poe2.py` before each command.

**Improve a build**

| I want to... | Command | Needs PoB 2 and LuaJIT |
|---|---|:---:|
| Load a build | `import https://pobb.in/...` | no* |
| See its weak points | `status` | no* |
| Find the best passives near me | `passives` | yes |
| Test a passive swap by name | `simulate --to "Breath of Lightning"` | yes |
| Try another support gem | `gem "Spark" "Unleash"` | yes |
| Know what an item mod is worth | `mod "+30% to Cold Resistance"` | yes |
| Check an item I found in the game (Ctrl+C on it) | `item` | yes |
| Pick the best item from a trade search | `list --slot "Ring 1"` | yes |
| Choose an anoint, with its price | `anoint --prices` | yes |
| See what changed between two builds | `compare old.xml new.xml` | no |
| Learn from other builds | `spy` | no |

**Trade**

| I want to... | Command |
|---|---|
| Get a trade search link | `trade --cat accessory.ring --stat life=50` |
| Check prices | `prices divine` |
| Find items to flip | `candidates` |
| Check if a flip pays | `exchange 10 13 --qty 10` |
| Track my flips | `flip buy 10 100` |

**Look things up**

| I want to... | Command |
|---|---|
| Build the local database (a few minutes, once) | `db` |
| Look up a mod, skill or passive | `search "lightning penetration"` |
| Check my installation | `doctor` |

\* Without PoB you see the numbers saved in the build. With PoB they are recalculated.

The [command reference](docs/commands.md) explains all 22 commands.

## See the result

**The strongest upgrade is often not the best buy.** The tool tests every anoint on your build and adds the price:

<p align="center"><img src="docs/images/anoint-map.svg" alt="Anoints by price and damage gain: Honed Blade gives 23.7% for about 1 Chaos, Electric Amplification 43.7% for about 115 Chaos" width="880"></p>

**Points in the wrong place cost damage.** It finds what you can give up, and what to take instead:

<p align="center"><img src="docs/images/passive-swap.svg" alt="Passive tree: five points on the right are given up, five points at the top lead to Breath of Lightning" width="880"></p>

The example build has mistakes on purpose. The [tutorial](docs/tutorial.md) repairs it step by step:

<p align="center"><img src="docs/images/before-after.svg" alt="Damage from 368 to 835, biggest Cold hit from 3,015 to 5,124, effective HP from 2,448 to 2,757. Resistances are still below 75%" width="880"></p>

## Five tips before you start

1. **Fix the red flags first.** Missing attributes and low resistances cost more than any damage mod gives. `status` lists them.
2. **Compare gain per point or per Chaos**, not the biggest number. A 5-point path with +15% gives 3% per point. A single point with +5% is better.
3. **Test on your own build.** The same mod can be worth 12% for one build and 0% for another.
4. **Zero can mean "not simulated".** PoB does not know every effect. Read the [traps](docs/tutorial.md#traps-to-avoid).
5. **Let an AI agent drive.** Ask "what is my cheapest upgrade?" and it runs the right commands. See [prompts that work](docs/ai-agents.md#prompts-that-work).

## Documentation

| Page | What is inside |
|---|---|
| [Getting started](docs/getting-started.md) | Installation per system, first setup, checking that it works |
| [Tutorial](docs/tutorial.md) | Improve the example build from 368 to 835 DPS |
| [Command reference](docs/commands.md) | All 22 commands, with examples and how to read the output |
| [Trading](docs/trading.md) | Trade links, order books, flips and Gold |
| [Configuration](docs/configuration.md) | Every setting, presets and Build Planner notes |
| [AI agents](docs/ai-agents.md) | Examples for Claude Code, Antigravity, Herdr, Hermes and Nod, and prompts that work |
| [How it works](docs/how-it-works.md) | Design, privacy, passive point math |
| [Troubleshooting](docs/troubleshooting.md) | Every common error, its cause and its fix |
| [Game guides](vault/INDEX.md) | Mechanics, crafting, Atlas, bosses, league, glossary |

## Privacy and safety

- **Your data stays local.** Settings, builds and notes are ignored by Git, so they are not published by accident.
- **No login needed.** `import` works with a link. `sync` is optional: it uses the login saved by your own PoB and talks to the official API in the same way as PoB. It is not part of PoB and is not approved by Grinding Gear Games. If you are not sure, use `import`.
- **No automation.** It never clicks, types or trades for you.

## Limits

- Windows and macOS are not yet tested by the maintainer. Reports are welcome.
- Simulations are as good as PoB. New or unusual effects may be missing.
- poe.ninja prices are averages. The in-game exchange decides.

## License

[Apache-2.0](LICENSE). Unofficial fan project, not affiliated with or endorsed by Grinding Gear Games. Path of Building is a separate project of the [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2).
