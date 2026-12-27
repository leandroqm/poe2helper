# Getting started

[Back to the README](../README.md)

**On this page:** [What you need](#what-you-need) · [Install](#install) · [First setup](#first-setup) · [Load your build](#load-your-build) · [Check that it works](#check-that-it-works) · [Update](#update)

## What you need

Start small. Add the second half when you want simulations.

```mermaid
flowchart TD
    A{"What do you want?"}
    A -->|"Prices, trade links,<br/>flips, compare builds"| B["Python 3.10+"]
    A -->|"Test passives, gems,<br/>mods, items, anoints"| C["Python 3.10+<br/>LuaJIT<br/>Path of Building 2"]
    A -->|"Let an AI agent<br/>do the work"| D["The same, plus Antigravity,<br/>Codex or Cursor"]
```

| Program | Why | Check it |
|---|---|---|
| Python 3.10+ | Runs the tool. No extra packages. | `python --version` |
| Git | Downloads and updates the tool. | `git --version` |
| LuaJIT | Runs Path of Building without a window. | `luajit -v` |
| Path of Building 2 | Does the build math. | You can open it |

## Install

### Windows

> [!NOTE]
> Not yet tested by the maintainer. If something differs, please open an issue.

1. Install [Python](https://www.python.org/downloads/). Tick **Add python.exe to PATH** in the installer.
2. Install [Git](https://git-scm.com/downloads).
3. Open PowerShell and run:

```powershell
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python tools\poe2.py --help
```

For simulations, install [Path of Building 2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases) and LuaJIT. `luajit` must answer in a new PowerShell window, so its folder has to be on PATH.

The tool also needs a file called `HeadlessWrapper.lua` in the PoB folder. If your installation does not have it, see [PoB is installed but not found](troubleshooting.md#pob-is-installed-but-not-found).

### Linux

```sh
# Arch:            sudo pacman -S python git luajit
# Debian, Ubuntu:  sudo apt install python3 git luajit
# Fedora:          sudo dnf install python3 git luajit
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python3 tools/poe2.py --help
```

Path of Building 2 can be the RustyPathOfBuilding2 build, which is found by itself, or any PoB 2 folder that contains `HeadlessWrapper.lua`. To read the clipboard, install `wl-clipboard` (Wayland) or `xclip` (X11).

### macOS

> [!NOTE]
> Not yet tested by the maintainer.

With [Homebrew](https://brew.sh):

```sh
brew install python git luajit
git clone https://github.com/leandroqm/poe2helper.git
cd poe2helper
python3 tools/poe2.py --help
```

## First setup

```sh
python tools/poe2.py init
```

It asks five questions. Press Enter to accept the value in brackets.

| Question | What to answer |
|---|---|
| League | The exact league name, for example `Conquerors of Wraeclast` |
| Character name | Only for `sync`. Leave blank if you use links |
| Main skill | Leave blank to use the skill selected in PoB |
| Path of Building 2 folder | Usually found by itself. Blank if you do not have PoB |
| Game BuildPlanner folder | Where notes for the in-game planner go. Blank to skip |

You can run `init` again at any time. It keeps your answers. All settings are in [Configuration](configuration.md).

> [!TIP]
> `init` is optional for prices, trade links and `import`. Without it the tool uses the default league.

## Load your build

```mermaid
flowchart LR
    Q{"Where is<br/>your build?"}
    Q -->|"In PoB"| A["Import/Export tab,<br/>export to pobb.in"]
    Q -->|"On a website"| B["Copy the<br/>pobb.in link"]
    Q -->|"Only in the game"| C["Import the character<br/>in PoB first"]
    A --> I["import LINK"]
    B --> I
    C --> A
    C -.->|"optional"| S["sync"]
```

**With a link (recommended, no login):**

```sh
python tools/poe2.py import https://pobb.in/YOUR-LINK
```

You can also give a file with an XML or a PoB code. Codes are long, so a file is easier than the command line.

**With your PoB login (optional):**

1. Log in and import your character once inside PoB, then close PoB.
2. Set your character name with `init`.
3. Run `python tools/poe2.py sync`.

After that, `sync` downloads your current gear and passives each time. Read [what sync does](how-it-works.md#what-sync-does-with-your-login) first.

## Check that it works

```sh
python tools/poe2.py import examples/example-build.txt
python tools/poe2.py mod "+50 to maximum Life"
```

If the second command prints a table, simulations work. If you see an error, look it up in [Troubleshooting](troubleshooting.md).

**Next:** follow the [tutorial](tutorial.md). It takes about ten minutes.

## Update

```sh
git pull
```

Your settings, builds and notes stay. After a PoB update nothing is needed: the tool notices the new version and refreshes its copy.
