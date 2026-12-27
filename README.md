# poe2helper

Command line helper for Path of Exile 2 (game 1.0+), with rules for AI agents and a small set of game guides. It works for any class, build and league.

## What it does

- Imports a build from your Path of Building 2 login, a pobb.in link, a PoB code or XML.
- Simulates passives, supports, item mods and anoints with PoB 2 running headless.
- Writes notes for the in-game Build Planner.
- Creates official trade search links, including Instant Buyout and Live Search.
- Shows poe.ninja prices and calculates Currency Exchange trades.
- Builds a local searchable game database.
- Includes a [vault](vault/INDEX.md) of guides.

## Requirements

- Python 3.10 or newer.
- LuaJIT and Path of Building 2: only for simulations (and for building the game database).

Decoding, trade links and price commands need Python only. Prices and the database download need an internet connection.

## Quick start

Linux and macOS:

```sh
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python3 tools/poe2.py init
python3 tools/poe2.py import https://pobb.in/EXAMPLE
python3 tools/poe2.py status
```

Windows (PowerShell):

```powershell
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python tools\poe2.py init
python tools\poe2.py import https://pobb.in/EXAMPLE
python tools\poe2.py status
```

Replace `EXAMPLE` with a real link. You can also use the wrappers: `./tools/poe2` (Linux, macOS) or `tools\poe2.cmd` (Windows).

`init` asks a few questions and writes `tools/config.json` and `tools/dicas.json` (Build Planner notes). Git ignores both. Templates: `tools/config.example.json` and `tools/dicas.example.json`.

## Commands

Run `python tools/poe2.py <command> --help` for all options.

| Command | Purpose | Example |
|---|---|---|
| `init` | Setup wizard | `init` |
| `sync` | Download your character with your local PoB login | `sync` |
| `import` | Load a build without a login | `import https://pobb.in/EXAMPLE` |
| `status` | Stats and warnings of the loaded build | `status` |
| `compare` | Difference between builds | `compare a.xml b.xml` |
| `decode` | pobb.in link or code to XML | `decode https://pobb.in/EXAMPLE out.xml` |
| `prices` | poe.ninja prices | `prices divine` |
| `candidates` | Items that may be worth flipping | `candidates` |
| `exchange` | Profit and Gold of a flip | `exchange 10 13 --qty 10` |
| `flip` | Record buys and sales | `flip summary` |
| `trade` | Trade search link | `trade --cat accessory.ring --stat chaos=20 --max 5 --currency divine` |
| `passives` | Rank nearby passives | `passives` |
| `simulate` | Test a passive swap by node ID | `simulate --remove 1111 --add 2222` |
| `spy` | Compare with PoB codes you copy | `spy` |
| `list` | Rank items from a copied trade page | `list --slot Amulet` |
| `mod` | Value of an item mod | `mod "+50 to maximum Life"` |
| `anoint` | Rank anoints | `anoint` |
| `gem` | Test a support gem | `gem "Spark" "Arcane Tempo"` |
| `db` | Download and index game data | `db` |
| `search` | Search the local database | `search decay` |

Numbers and node IDs above are examples. Put `python tools/poe2.py` before each example.

## Use with AI agents

Open the cloned folder in Antigravity, Codex or Cursor. The agent reads [AGENTS.md](AGENTS.md) and the skills:

- [PoB analyzer](.agents/skills/poe2-pob-analyzer/SKILL.md)
- [Trade and Currency Exchange](.agents/skills/poe2-trade-and-alva/SKILL.md)

If your agent does not load them by itself, ask it to read `AGENTS.md`. Then ask in your own language, for example "What is my cheapest upgrade?".

## Privacy and security

- `import` needs no login.
- `sync` is optional. It uses the login token that your own PoB stores, and may refresh it. Close PoB first. It talks to the official API in the same way as PoB, but it is not part of PoB and is not approved by Grinding Gear Games. If you are not sure, use `import`.
- Your settings, builds, database and automatic notes are ignored by Git. Check `git status` before you publish a fork.
- Never share `Settings.xml` or your tokens.
- Commands that use the network contact services such as pobb.in, poe.ninja and the official Path of Exile site.
- The tool does not automate gameplay or trading.

## Limits

- Unofficial fan project. Not affiliated with or endorsed by Grinding Gear Games.
- Windows and macOS are not yet tested by the maintainer. Folder detection there is a best guess; you can type the folders in `init`.
- Simulations need a PoB 2 folder that contains `HeadlessWrapper.lua`. Some installers may not include it. A copy of the PoB 2 source code does.
- `db` downloads about 85 poe2db pages, slowly, to a local folder for your own use. It takes a few minutes.
- PoB does not model every effect, and patches change the game. Verify important decisions in game.

## License

[Apache-2.0](LICENSE)
