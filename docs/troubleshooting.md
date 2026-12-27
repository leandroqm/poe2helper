# Troubleshooting

[Back to the README](../README.md)

Find your message, then read across. For more detail on an unexpected error, set `POE2_DEBUG=1` and run the command again.

**Not sure where the problem is?** Run this in the `poe2helper` folder:

```sh
python tools/poe2.py doctor
```

It names each missing part and the fix. If it ends with `Ready`, the problem is in your build, item or link. If it does not start at all, the problem is Python or the folder.

## Installation

| Message | Cause | Fix |
|---|---|---|
| `python: command not found` | Python missing, or another name | Try `python3`, or `py` on Windows |
| `SyntaxError` at start | Python older than 3.10 | Install a newer Python |
| `LuaJIT not found` | Missing or not on PATH | Install it, open a new terminal, test `luajit -v` |
| `Path of Building 2 not found` | PoB missing or in an unusual folder | Run `init` and type the folder |
| `pob_dir ... is not a Path of Building 2 install` | Wrong folder | It must contain `HeadlessWrapper.lua` and `Modules` |

### PoB is installed but not found

The tool needs `HeadlessWrapper.lua`, a file for running PoB without a window. Some installers leave it out. The PoB 2 source code has it. Download it next to the `poe2helper` folder, not inside:

```sh
cd ..
git clone https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2.git
cd poe2helper
python tools/poe2.py init
```

When `init` asks for the PoB folder, write the full path of the `src` folder in that copy, for example `C:\Games\PathOfBuilding-PoE2\src`. This way is not yet tested by the maintainer. Your normal PoB stays as it is.

## Builds

| Message | Cause | Fix |
|---|---|---|
| `Only https://pobb.in/<id> links are accepted` | Another website | Import the build in PoB and export it to pobb.in |
| `pobb.in returned HTTP 404` | Wrong or deleted link | Copy the link again |
| `Not a pobb.in link, XML file or PoB code` | Cut code or wrong file name | Save the whole code in a file and import the file |
| `Not a Path of Building 2 build` | The build is for Path of Exile 1 | Use a PoE 2 build |
| `this build uses an older passive tree` | Made before the last tree change | Open it in PoB, convert the tree, export again |
| `No build yet` | Nothing loaded | Run `import` first |
| `This is not an item copied from the game` | Something else is in the clipboard, or the game is not in English | Point at the item, press Ctrl+C, run `item` again |
| `N passives are called ...` | Several passives share that name | Use the ID that `passives` shows in brackets |
| `Imported without recalculation` | PoB or LuaJIT missing | Fine for reading. Install both for simulations |

## Strange numbers

| You see | Why | What to do |
|---|---|---|
| DPS is 0 or very low | Wrong main skill, or PoB does not support it | `--skill "Name"`, or set the main skill in PoB |
| DPS differs from PoB | Different settings or PoB version | Compare enemy type, charges and conditions |
| `no effect: check the wording` | PoB did not understand the mod | Copy the text from an item in the game |
| Every gain is +0.0% | The effect is not simulated | Read the tooltip and test in the game |
| `Point count does not add up` | Special points, or a new patch | Adjust `campaign_points` |

## Prices, trade and clipboard

| Message | Cause | Fix |
|---|---|---|
| `No items found` in `list` | Only part of the page was copied, or not in English | English site, Ctrl+A, Ctrl+C |
| `Cannot read the clipboard` | Helper program missing on Linux | Install `wl-clipboard` or `xclip`, or pass a file |
| `poe.ninja asked us to slow down` | Too many requests | Wait a few minutes |
| No prices at all | League name is wrong | Check the spelling in `config.json` |
| `?` in the Gold column | Fees are not downloaded yet | Run `db` once |
| `Unknown stat` | Unknown short name | The message lists the valid names |

## sync

| Message | Fix |
|---|---|
| `No character name` | Run `init` and write the exact name |
| `No saved PoB login found` | Log in once inside PoB. Or use `import` |
| `Close Path of Building first` | Close PoB, then try again |
| `Login renewal failed` | Log in again inside PoB |
| `Rate limited by the game API` | Wait a few minutes |

## Questions

**Can I get banned?** No one but Grinding Gear Games can answer that for sure. The tool does not touch the game, send input or read its memory. `import` uses only public links. `sync` uses PoB's login outside PoB, which is not approved, so skip it if you are worried.

**Does it work for my class?** Yes, if PoB supports your skill.

**Does it work with Path of Exile 1?** No.

**Does it change my game?** The only file it can write there is the Build Planner file, and only if `game_builds_dir` is set. `init` sets it when it finds the folder. To turn it off, run `init --game-dir ""`.

**Still stuck?** Open an [issue](https://github.com/leandroqm/poe2helper/issues) with the command, the message and your system. Remove names and paths first. Never post `Settings.xml` or `config.json`.
