# Configuration

[Back to the README](../README.md)

Two files hold your settings. `init` creates both, and Git ignores both.

| File | For | Template |
|---|---|---|
| `tools/config.json` | Folders, league, favourites, presets | `tools/config.example.json` |
| `tools/dicas.json` | Notes for the in-game Build Planner ("dicas" is Portuguese for "tips") | `tools/dicas.example.json` |

Both are JSON: use double quotes, and no comma after the last item. Folder paths on Windows need double backslashes, for example `C:\\Games\\PoB`.

## config.json

| Key | Default | What it does |
|---|---|---|
| `league` | `Conquerors of Wraeclast` | League for prices and trade links. Write the exact name |
| `character` | empty | Character for `sync` |
| `main_skill` | empty | Skill to measure. Empty: the one selected in PoB |
| `campaign_points` | `24` | Passive points from the campaign. Used to find unspent points |
| `forbidden_nodes` | `[]` | Node IDs or names you never want. `status` warns if you have one |
| `pob_dir` | empty | PoB 2 folder. Empty: searched in the usual places |
| `pob_settings_path` | empty | Path to PoB's settings file, only for `sync`, only if it is not found |
| `game_builds_dir` | empty | In-game BuildPlanner folder. Empty: no file is written |
| `build_file` | `MyBuild.build` | Name of the Build Planner file |
| `author` | `poe2helper` | Author shown in the planner |
| `pob_config` | `{}` | PoB options for every calculation, by their internal names |
| `exchange` | 4000 and 160 | Gold fee per item bought and per Chaos received |
| `favorite_prices` | five items | What `prices` shows without a word |
| `trade_presets` | one example | Saved searches, see [Trading](trading.md#presets) |

> [!TIP]
> New league? Change `league` and run `db --force`. Nothing else is needed.

## Build Planner notes

`import` and `sync` can write a file for the in-game Build Planner, with your items, gems and tree. `dicas.json` adds your own reminders, so you see them while you play.

```json
{
  "goals": ["Breath of Lightning"],
  "goals_w1": [],
  "goals_w2": [],
  "convert_w1": [],
  "remove": ["94"],
  "passives": {},
  "gems": {"Spark": "Swap Pierce I for Unleash"},
  "slots": {}
}
```

| Key | Effect |
|---|---|
| `goals` | Passives you want next, by name or ID. The tool finds the shortest path |
| `goals_w1`, `goals_w2` | The same for Weapon Set 1 or 2 |
| `remove` | Node IDs to refund. They get a red note |
| `convert_w1` | Node IDs to refund and take again in Weapon Set 1 |
| `passives`, `gems`, `slots` | A text for a passive, a gem or an item slot |

Then run `sync --offline`. With the goal above, the example build shows the path:

```text
Next passives:
  1/5 Attribute: +5 to any Attribute
  2/5 Attribute: +5 to any Attribute
  3/5 Lightning Penetration: Damage Penetrates 6% Lightning Resistance
  4/5 Lightning Penetration: Damage Penetrates 6% Lightning Resistance
  5/5 Breath of Lightning: Damage Penetrates 15% Lightning Resistance; +10 to Dexterity
Build Planner updated: MyBuild.build
```

If you write a wrong slot name, the error lists the valid ones.

## Where things are saved

| Place | Content | In Git? |
|---|---|:---:|
| `builds/` | Current build, history, builds from `spy` | no |
| `base/` | Search database and downloaded pages | no |
| `vault/Current-Build-Auto.md` | Readable summary of your build | no |
| `vault/Currency-Flips-Auto.md`, `vault/currency-flips.csv` | Your flips | no |
| `vault/My-*.md` | Your own notes | no |
| Your system's cache folder, `poe2helper` | Copy of the PoB program, without your settings | no |

To start again, delete `builds/`. To remove everything, delete the project folder and the cache folder.
