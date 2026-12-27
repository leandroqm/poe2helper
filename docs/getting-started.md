# Getting started

[Back to the README](../README.md)

**On this page:** [What you need](#what-you-need) · [Install](#install) · [First setup](#first-setup) · [Load your build](#load-your-build) · [Check that it works](#check-that-it-works) · [Update](#update)

## What you need

Start small. Add the second half when you want simulations.

| I want... | I need |
|---|---|
| Prices, trade links, flips, comparing builds | Python |
| To test passives, gems, mods, items and anoints | Python, LuaJIT and Path of Building 2 |
| An AI agent to do the work | The same, plus an AI coding app such as Antigravity, Codex or Cursor |

| Program | Why | Check it |
|---|---|---|
| Python 3.10+ | Runs the tool. No extra packages. | `python --version` |
| Git (optional) | Downloads and updates the tool. The ZIP file works too. | `git --version` |
| LuaJIT | Runs Path of Building without a window. | `luajit -v` |
| Path of Building 2 | Does the build math. | You can open it |

## Install

> [!TIP]
> **New to the terminal?** It is a window where you type a command and press Enter. `cd poe2helper` means "go into this folder". Do it again each time you open a new window. `Ctrl+C` stops a running command.

### Windows

> [!NOTE]
> Not yet tested by the maintainer. If something differs, please open an issue.

**Part 1: the tool**

1. Install [Python](https://www.python.org/downloads/). Tick **Add python.exe to PATH** on the first screen.
2. Get the files. The easy way: on the [project page](https://github.com/leandroqm/poe2helper) click **Code > Download ZIP** and unzip it. With [Git](https://git-scm.com/downloads): `git clone https://github.com/leandroqm/poe2helper.git`.
3. Open the folder in File Explorer, click the address bar, type `powershell` and press Enter.
4. Run:

```powershell
tools\poe2.cmd --help
```

You see a list of commands. In the guides, `python tools/poe2.py` and `tools\poe2.cmd` do the same.

**Part 2: simulations (optional)**

1. Install [Path of Building 2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases).
2. Install LuaJIT. Its website has only source code. If you use [Scoop](https://scoop.sh), run `scoop install luajit`.
3. Open a **new** window and run `luajit -v`. You should see a version number.

If you got `luajit.exe` in another way, Windows must know its folder: press the Windows key, type "environment variables", open **Edit environment variables for your account**, select **Path**, click **Edit**, then **New**, and paste the folder.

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
| Game BuildPlanner folder | Where notes for the in-game planner go. If a folder was found, Enter accepts it. To skip it, run `init --game-dir ""` |

You can run `init` again at any time. It keeps your answers. All settings are in [Configuration](configuration.md).

> [!TIP]
> `init` is optional for prices, trade links and `import`. Without it the tool uses the default league.

## Load your build

**With a link (recommended, no login in this tool):**

1. In Path of Building 2, open the **Import/Export Build** tab.
2. Is your character not there yet? Log in under **Character Import**, choose the character and import the passive tree, then the items and skills.
3. Under **Build Sharing**, click **Generate**, choose **pobb.in**, click **Share** and copy the link.
4. Run:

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

If you used the ZIP, download it again and unzip it over the old folder.

Your settings, builds and notes stay. After a PoB update nothing is needed: the tool notices the new version and refreshes its copy.
