# Examples

Invented data to try the tool without a build of your own. No real player or listing is involved.

| File | What it is | Try it |
|---|---|---|
| `example-build.txt` | A level 60 Sorceress with Spark, saved as a PoB code. It has mistakes on purpose: low resistances, missing Intelligence, wasted points. | `import examples/example-build.txt` |
| `example-build-improved.txt` | The same build after the [tutorial](../docs/tutorial.md). | `compare examples/example-build.txt examples/example-build-improved.txt` |
| `trade-page-example.txt` | Three invented rings, in the format of a copied trade page. | `list examples/trade-page-example.txt --slot "Ring 1"` |
| `game-item-example.txt` | An invented ring, in the format of an item copied in the game. | `item examples/game-item-example.txt` |

Importing an example replaces your current build in the tool. Your game and your PoB are not touched. Import your own link again when you finish.
