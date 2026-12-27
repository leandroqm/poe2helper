# How it works

[Back to the README](../README.md)

**On this page:** [The big picture](#the-big-picture) · [One simulation](#what-happens-in-one-simulation) · [Passive points](#the-passive-point-check) · [Login](#what-sync-does-with-your-login) · [Network](#what-goes-over-the-network) · [Files](#project-files) · [Tests](#tests)

## The big picture

```mermaid
flowchart LR
    CUR["Your current build<br/>builds/current.xml"]
    DB["Search database<br/>base/poe2.sqlite"]
    CLI["tools/poe2.py"]
    LUA["Runner<br/>pob_headless.lua"]
    COPY["Copy of PoB, without<br/>your settings or login"]
    subgraph NET["Internet, only when needed"]
        POBB["pobb.in"]
        NINJA["poe.ninja"]
        P2DB["poe2db.tw"]
        GGG["Official character API"]
    end
    CUR <--> CLI
    DB <--> CLI
    CLI --> LUA --> COPY
    CLI -->|"import"| POBB
    CLI -->|"prices"| NINJA
    CLI -->|"db"| P2DB
    CLI -.->|"sync, optional"| GGG
```

The tool does no build math of its own. Path of Building 2 does it, so a result here matches what PoB shows with the same settings. poe2helper adds the boring part: trying hundreds of changes and sorting them.

## What happens in one simulation

```mermaid
sequenceDiagram
    participant C as poe2.py
    participant L as LuaJIT
    participant P as PoB copy
    C->>L: build + list of changes
    L->>P: load the build, no window
    P-->>L: base numbers
    loop each change
        L->>P: apply the change, recalculate
        P-->>L: new numbers
        L->>P: undo
    end
    L-->>C: results
    C->>C: compare with the base and rank
```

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

```mermaid
sequenceDiagram
    participant S as sync
    participant F as PoB settings file
    participant G as Official site
    S->>F: read the login saved by PoB
    alt login expired
        S->>S: stop if PoB is open
        S->>G: ask for a new login token
        G-->>S: new token
        S->>F: save it, as PoB does
    end
    S->>G: download your character
    G-->>S: gear, gems, passives
```

- The token is never printed and is sent only to the official site.
- It identifies itself as Path of Building, because the login belongs to PoB. This is not approved by Grinding Gear Games. If you prefer to avoid that, use `import`.
- Wrote something wrong? Log in again inside PoB and it is repaired.

## What goes over the network

| Command | Contacts | Sends |
|---|---|---|
| `import`, `decode`, `compare` with a link | pobb.in | The build ID |
| `prices`, `candidates` | poe.ninja | League name |
| `db` | poe2db.tw | Page names, one every 1.5 seconds |
| `sync` | pathofexile.com | Your login token and character name |
| `trade` | Nothing | It only prints a link. `--open` opens your browser |
| All others | Nothing | |

There is no telemetry.

## Safety measures

- Only `https://pobb.in` links are downloaded, with size limits.
- Builds are checked before use: no external entities, no huge files, no strange characters in the terminal.
- Files with your data are readable only by you (Linux and macOS).
- Files are written in one step, so a crash does not leave half a file.

## Project files

```text
poe2helper/
├── README.md, AGENTS.md
├── docs/               documentation and images
├── examples/           invented build and trade page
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
