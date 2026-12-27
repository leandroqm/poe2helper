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

## See it work

The repository includes an [example build](examples/README.md) with mistakes on purpose. The [tutorial](docs/tutorial.md) fixes it with the tool, step by step. The result:

<p align="center"><img src="docs/images/before-after.svg" alt="Example build after the tutorial: DPS up 127 percent, max cold hit up 70 percent, effective HP up 13 percent" width="820"></p>

How do you know where to start? You test one change at a time and compare:

<p align="center"><img src="docs/images/one-change.svg" alt="DPS gain of single changes: passives 54 percent, anoint 43.7, support 13, spell level 11.9, cast speed 5.6" width="820"></p>

## Try it in two minutes

You need [Python 3.10+](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). These commands need nothing else, not even a build of your own:

```sh
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python tools/poe2.py import examples/example-build.txt
python tools/poe2.py exchange 10 13 --qty 10
python tools/poe2.py prices divine
```

> [!NOTE]
> On Linux and macOS the command is often `python3`. Shortcuts: `./tools/poe2` on Linux and macOS, `tools\poe2.cmd` on Windows.

To load your own build, export it from Path of Building 2 to [pobb.in](https://pobb.in) and import the link:

```sh
python tools/poe2.py import https://pobb.in/YOUR-LINK
```

Simulations also need Path of Building 2 and LuaJIT. [Getting started](docs/getting-started.md) explains both for Windows, Linux and macOS.

## What do you want to do?

| I want to... | Command | Needs PoB 2 and LuaJIT |
|---|---|:---:|
| Load a build from a link | `import https://pobb.in/...` | no* |
| See weak points of my build | `status` | no* |
| Find the best passives near me | `passives` | yes |
| Test an exact passive swap | `simulate --remove ID --add ID` | yes |
| Try another support gem | `gem "Spark" "Unleash"` | yes |
| Know what an item mod is worth | `mod "+30% to Cold Resistance"` | yes |
| Pick the best item from a trade search | `list --slot "Ring 1"` | yes |
| Choose an anoint | `anoint` | yes |
| See what changed between two builds | `compare old.xml new.xml` | no |
| Learn from builds I copy | `spy` | no |
| Get a trade search link | `trade --cat accessory.ring --stat life=50` | no |
| Check prices | `prices divine` | no |
| Find items to flip | `candidates` | no |
| Check if a flip pays | `exchange 10 13 --qty 10` | no |
| Track my flips | `flip buy 10 100` | no |
| Look up a mod, skill or passive | `db`, then `search "lightning penetration"` | for `db` |

\* Without PoB you see the numbers saved in the build. With PoB they are recalculated.

Put `python tools/poe2.py` before each command. The [command reference](docs/commands.md) shows the real output of every one and how to read it.

## How it fits together

```mermaid
flowchart LR
    subgraph IN["Your build"]
        A["pobb.in link"]
        B["PoB code or XML"]
        C["sync (optional login)"]
    end
    subgraph TOOL["poe2helper, on your computer"]
        D["Current build"]
        E["Path of Building 2<br/>without a window"]
        F["Ranked results"]
    end
    subgraph OUT["What you get"]
        G["Next upgrade"]
        H["Trade link"]
        I["Notes in the in-game<br/>Build Planner"]
    end
    A --> D
    B --> D
    C --> D
    D --> E --> F
    F --> G --> H
    F --> I
```

Everything runs on your computer. There is no account and no server of ours. More in [How it works](docs/how-it-works.md).

## Five tips before you start

1. **Fix the red flags first.** Missing attributes and low resistances cost more than any damage mod gives. `status` lists them.
2. **Compare gain per point or per Chaos**, not the biggest number. A 5-point passive with +54% beats a 1-point passive with +5%, but only if you have 5 points.
3. **Test on your own build.** The same mod can be worth 12% for one build and 0% for another.
4. **Zero can mean "not simulated".** PoB does not know every effect. Read the [traps](docs/tutorial.md#traps-to-avoid).
5. **Let an AI agent drive.** Ask "what is my cheapest upgrade?" and it runs the right commands. See [prompts that work](docs/ai-agents.md#prompts-that-work).

## Documentation

| Page | What is inside |
|---|---|
| [Getting started](docs/getting-started.md) | Installation per system, first setup, checking that it works |
| [Tutorial](docs/tutorial.md) | Improve the example build from 368 to 835 DPS |
| [Command reference](docs/commands.md) | All 20 commands with real output |
| [Trading](docs/trading.md) | Trade links, order books, flips and Gold |
| [Configuration](docs/configuration.md) | Every setting, presets and Build Planner notes |
| [AI agents](docs/ai-agents.md) | Setup and prompts that work |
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
