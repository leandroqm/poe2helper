# How it works

[Back to the README](../README.md)

**On this page:** [The big picture](#the-big-picture) · [One simulation](#what-happens-in-one-simulation) · [Passive points](#the-passive-point-check) · [Login](#what-sync-does-with-your-login) · [Network](#what-goes-over-the-network) · [Files](#project-files) · [Tests](#tests)

## The big picture

| Part | What it does | Where |
|---|---|---|
| The tool | Reads your build, plans the tests, sorts the results | Your computer |
| Path of Building 2 | Does all build math, without a window. It is a copy, without your settings or login | Your computer |
| Search database | Mods, skills, passives and saved pages | Your computer |
| Websites | Build links, prices and pages, only when a command needs them | [Internet](#what-goes-over-the-network) |

The tool does no build math of its own. Path of Building 2 does it, so a result here matches what PoB shows with the same settings. There is one exception: the Growing Peril anoint, which the tool adds because PoB does not read it. poe2helper adds the boring part: trying hundreds of changes and sorting them.

## What happens in one simulation

1. PoB opens your build once, without a window, and gives the base numbers.
2. The tool applies one change, reads the new numbers and undoes the change.
3. It repeats step 2 for every change on the list.
4. It compares each result with the base and sorts them.

It is fast because PoB starts once and stays loaded. `anoint` tests about 950 notables in a few seconds, and checks at the end that the base numbers did not drift.

## The passive point check

People often go back to the campaign for points they already have. The tool counts instead:

```
points you should have = (level - 1) + campaign points
```

Example, level 60: 59 + 24 = **83**. If your tree uses 83, nothing is missing. If it uses 80, three points are unspent or not collected yet.

Two details make manual counts wrong:

- **Weapon Sets share a budget.** With 10 points in Set 1 and 8 in Set 2, only the larger one, 10, counts.
- **PoB adds hidden nodes** for campaign rewards. They are not points and are not counted.

## What sync does with your login

`import` never uses a login. `sync` is for people who want their current character with one command.

1. `sync` reads the login that PoB saved.
2. Is it still valid? Then it downloads your character: gear, gems and passives.
3. Has it expired? Then `sync` asks the official site for a new one and saves it in the same place, as PoB does. PoB must be closed for this, or the two would overwrite each other.

- The token is never printed and is sent only to the official site.
- It identifies itself as Path of Building, because the login belongs to PoB. This is not approved by Grinding Gear Games. If you prefer to avoid that, use `import`.
- Wrote something wrong? Log in again inside PoB and it is repaired.

## What goes over the network

| Command | Contacts | Sends |
|---|---|---|
| `import`, `decode`, `compare`, `spy` with a link | pobb.in | The build ID |
| `prices`, `candidates`, `anoint --prices` | poe.ninja | League name. Answers are kept for 15 minutes |
| `db` | poe2db.tw | Page names, one every 1.5 seconds |
| `sync` (not with `--offline`) | pathofexile.com | Your login token and character name |
| `trade` | Nothing | It only prints a link. `--open` opens your browser |
| All others | Nothing | |

There is no telemetry.

## Safety measures

- Only `https://pobb.in` links are downloaded, with size limits.
- Builds are checked before use: no external entities, no huge files, no strange characters in the terminal.
- Your settings, builds and flips are readable only by you (Linux and macOS). The Build Planner file is readable by other users of the computer.
- These files are written in one step, so a crash does not leave half a file.

## Project files

```text
poe2helper/
├── README.md, AGENTS.md
├── docs/               documentation and images
├── examples/           invented build, trade page and item
├── tools/
│   ├── poe2.py         all commands
│   ├── pob_headless.lua  runs PoB without a window
│   ├── base.py, base_dump.lua, base_pages.txt   local database
│   └── *.example.json  templates for your settings
├── vault/              game guides
├── tests/              automated tests
└── .agents/skills/     methods for AI agents
```

## Tests

```sh
python -m unittest discover -s tests
```

They check the commands, the input checks and that no private data or secret is in the repository. To include the real PoB engine, set `POE2HELPER_TEST_POB` to your PoB folder.

**Contributing:** run the tests, use invented data in examples, and keep the text short and plain. If you publish a fork, you can list your own private words, one per line, in `tests/private_terms.local.txt`. Git ignores that file and the tests fail if one of the words appears anywhere.
