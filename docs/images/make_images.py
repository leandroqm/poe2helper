"""Draws the SVG images used in the documentation. Standard library only.

Run from anywhere: python docs/images/make_images.py
The numbers come from real runs of the tool on examples/example-build.txt (PoB 0.27, tree 1.0),
except the Gold chart, which is arithmetic with the default fees of tools/config.example.json.
"""
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLE = """
  text { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
  .card { fill: #ffffff; stroke: #e3e3e3; }
  .title { fill: #191919; font-size: 17px; font-weight: 600; }
  .label, .value { fill: #191919; font-size: 13px; }
  .value { font-weight: 600; }
  .note { fill: #666666; font-size: 12px; }
  .bar { fill: #257de0; }
  .bar2 { fill: #f47230; }
  .axis { stroke: #cfcfcf; stroke-width: 1; }
  @media (prefers-color-scheme: dark) {
    .card { fill: #191919; stroke: #3a3a3a; }
    .title, .label, .value { fill: #efefef; }
    .note { fill: #a5a5a5; }
    .bar { fill: #338ced; }
    .bar2 { fill: #e76624; }
    .axis { stroke: #4a4a4a; }
  }
"""


def text(x, y, content, css="label", anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{css}" text-anchor="{anchor}"{extra}>{escape(content)}</text>'


def svg(width, height, title, description, body, style=STYLE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
            f'height="{height}" role="img" aria-label="{escape(title + ". " + description, quote=True)}">\n'
            f"<title>{escape(title)}</title>\n<desc>{escape(description)}</desc>\n<style>{style}</style>\n"
            + "\n".join(body) + "\n</svg>\n")


def bar_chart(name, title, subtitle, rows, unit, footer, label_width=310, decimals=0):
    """Horizontal bars, one series, every bar labelled."""
    width, top, step, thick = 820, 84, 34, 16
    height = top + step * len(rows) + 44
    room = width - label_width - 110
    largest = max(value for _, value in rows)
    body = [f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" class="card"/>',
            text(24, 34, title, "title"), text(24, 56, subtitle, "note")]
    for index, (label, value) in enumerate(rows):
        y, length = top + index * step, max(2, room * value / largest)
        body += [text(label_width - 12, y + 13, label, anchor="end"),
                 f'<path class="bar" d="M{label_width} {y} h{length - 4:.1f} q4 0 4 4 v{thick - 8} q0 4 -4 4 '
                 f'h-{length - 4:.1f} z"/>' if length > 8 else
                 f'<rect class="bar" x="{label_width}" y="{y}" width="{length:.1f}" height="{thick}"/>',
                 text(label_width + length + 8, y + 13, unit.format(f"{value:.{decimals}f}"), "value")]
    body += [f'<line class="axis" x1="{label_width}" y1="{top - 8}" x2="{label_width}" y2="{top + step * len(rows) - 8}"/>',
             text(24, height - 18, footer, "note")]
    description = "; ".join(f"{label}: {unit.format(f'{value:.{decimals}f}')}" for label, value in rows)
    (HERE / name).write_text(svg(width, height, title, description, body), encoding="utf-8")


def order_book():
    """What Alt shows on the Currency Exchange, as two facing price ladders."""
    title = "Reading an order book (invented numbers)"
    buyers, sellers = [(10, 40), (9, 260), (8, 90)], [(13, 30), (14, 240), (15, 120)]
    body = ['<rect x="0.5" y="0.5" width="819" height="329" rx="10" class="card"/>', text(24, 34, title, "title"),
            text(24, 56, "Bar length = units waiting at that price. Price in Chaos per item.", "note"),
            text(395, 92, "People who want to buy", "label", "end"), text(425, 92, "People who want to sell")]
    for index, ((bid, bid_size), (ask, ask_size)) in enumerate(zip(buyers, sellers)):
        y = 108 + index * 40
        left, right = bid_size * 0.95, ask_size * 0.95
        body += [f'<rect class="bar" x="{366 - left:.1f}" y="{y}" width="{left:.1f}" height="18" rx="3"/>',
                 text(392, y + 14, str(bid), "value", "end"), text(358 - left, y + 14, str(bid_size), "note", "end"),
                 f'<rect class="bar2" x="454" y="{y}" width="{right:.1f}" height="18" rx="3"/>',
                 text(428, y + 14, str(ask), "value"), text(462 + right, y + 14, str(ask_size), "note")]
    body += ['<line class="axis" x1="410" y1="80" x2="410" y2="226"/>',
             text(24, 258, "Best buyer pays 10, best seller asks 13: the spread is 3 Chaos, or 30%."),
             text(24, 280, "The long bars (260 at 9, 240 at 14) are walls: prices rarely move past them quickly."),
             text(24, 302, "To flip, join the buyers at 10, then join the sellers at 13, and wait for both to fill.")]
    description = "Buyers: 40 at 10, 260 at 9, 90 at 8. Sellers: 30 at 13, 240 at 14, 120 at 15."
    (HERE / "order-book.svg").write_text(svg(820, 330, title, description, body), encoding="utf-8")


def three_steps():
    """The whole idea in one picture, with results from the example build."""
    title = "How poe2helper works, in three steps"
    cards = [("1", "Bring your build", [("Sorceress, level 60", ""), ("Spark DPS", "368"), ("Cold Resistance", "28%")],
              "Paste a pobb.in link"),
             ("2", "It tests changes", [("Passives near you", "all"), ("Amulet anoints", "946"), ("Gems and item mods", "you pick")],
              "Path of Building does the math"),
             ("3", "See what helps most", [("5 passive points", "+54.0%"), ("New anoint", "+43.7%"), ("Swap one support", "+13.0%")],
              "DPS gain, best first")]
    wide, gap = 244, 43
    body = []
    for index, (number, heading, rows, note) in enumerate(cards):
        x = 1 + index * (wide + gap)
        body += [f'<rect x="{x}" y="1" width="{wide}" height="196" rx="12" class="card"/>',
                 f'<circle class="bar" cx="{x + 30}" cy="32" r="13"/>',
                 text(x + 30, 37, number, "number", "middle"), text(x + 52, 38, heading, "title")]
        for row, (label, value) in enumerate(rows):
            y = 80 + row * 30
            body += [text(x + 18, y, label), text(x + wide - 18, y, value, "gain" if index == 2 else "value", "end")]
            if row < 2:
                body.append(f'<line class="axis" x1="{x + 18}" y1="{y + 10}" x2="{x + wide - 18}" y2="{y + 10}"/>')
        body.append(text(x + 18, 178, note, "note"))
        if index < 2:
            a = x + wide + 9
            body.append(f'<path class="arrow" d="M{a} 99 h24 m-8 -7 l8 7 l-8 7"/>')
    body += ['<path class="arrow" d="M697 206 v16 q0 12 -12 12 h-115"/>',
             '<path class="arrow" d="M250 234 h-115 q-12 0 -12 -12 v-14 m-7 8 l7 -8 l7 8"/>',
             text(410, 239, "Make the change in the game, then go again", "label", "middle")]
    style = STYLE + """
  .number { fill: #ffffff; font-size: 14px; font-weight: 700; }
  .gain { fill: #1c7c3c; font-size: 14px; font-weight: 700; }
  .arrow { fill: none; stroke: #8a8a8a; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  @media (prefers-color-scheme: dark) { .gain { fill: #7fd694; } }
"""
    description = "; ".join(f"{n}. {h}: " + ", ".join(f"{a} {b}".strip() for a, b in r) for n, h, r, _ in cards)
    (HERE / "three-steps.svg").write_text(svg(820, 250, title, description, body, style), encoding="utf-8")


def banner():
    lines = [("$ ./tools/poe2 import examples/example-build.txt", "cmd"),
             ("Build: Sorceress L60", "out"), ("  ! Cold res % below the usual 75% cap: 28", "warn"),
             ("  ! Missing Int: 69/116", "warn"), ("$ ./tools/poe2 gem Spark Unleash", "cmd"),
             ("Spark: Pierce I -> Unleash        416  +13.0%", "good"), ("$ ./tools/poe2 anoint", "cmd"),
             ("  +43.7%  Electric Amplification", "good")]
    style = """
  .bg { fill: #14161b; } .win { fill: #0b0d11; stroke: #333945; }
  .name { fill: #f4efe6; font: 700 46px system-ui, sans-serif; }
  .tag { fill: #c9c3b8; font: 17px system-ui, sans-serif; }
  .chip { fill: #e9c27a; font: 600 14px system-ui, sans-serif; }
  .cmd, .out, .warn, .good { font: 13.5px ui-monospace, Consolas, Menlo, monospace; white-space: pre; }
  .cmd { fill: #f4efe6; } .out { fill: #a9b0bd; } .warn { fill: #f0b45c; } .good { fill: #7fd694; }
"""
    body = ['<rect width="1000" height="300" rx="14" class="bg"/>', text(44, 104, "poe2helper", "name"),
            text(46, 144, "Find your next upgrade in", "tag"), text(46, 168, "Path of Exile 2, with real numbers.", "tag"),
            text(46, 214, "Build simulation  ·  Trade links", "chip"),
            text(46, 236, "Prices  ·  Currency Exchange", "chip"), text(46, 258, "Works with your AI agent", "chip"),
            '<rect x="440" y="34" width="524" height="232" rx="10" class="win"/>']
    body += [text(462, 68 + index * 25, line, css, extra=' xml:space="preserve"')
             for index, (line, css) in enumerate(lines)]
    (HERE / "banner.svg").write_text(
        svg(1000, 300, "poe2helper", "Command line helper for Path of Exile 2", body, style), encoding="utf-8")


def stacked(name, title, subtitle, rows, scale, footer, label_width=230):
    """Rows of labelled segments. rows: (label, [(value, css class, text)], result)."""
    top, step = 84, 42
    height = top + step * len(rows) + 36
    body = [f'<rect x="0.5" y="0.5" width="819" height="{height - 1}" rx="10" class="card"/>',
            text(24, 34, title, "title"), text(24, 56, subtitle, "note")]
    for index, (label, parts, result) in enumerate(rows):
        x, y = label_width, top + index * step
        body.append(text(label_width - 12, y + 18, label, anchor="end"))
        for value, css, words in parts:
            length = value * scale
            body += [f'<rect class="{css}" x="{x:.1f}" y="{y}" width="{length - 2:.1f}" height="26" rx="3"/>',
                     text(round(x + length / 2 - 1, 1), y + 18, words, "inside", "middle")]
            x += length
        body.append(text(round(x + 8, 1), y + 18, result, "value"))
    body += [f'<line class="axis" x1="{label_width - 2}" y1="{top - 6}" x2="{label_width - 2}" y2="{top + step * len(rows) - 10}"/>',
             text(24, height - 16, footer, "note")]
    description = "; ".join(f"{label}: {result}" for label, _, result in rows)
    style = STYLE + """
  .inside { fill: #ffffff; font-size: 12px; font-weight: 600; }
  .grey { fill: #6b7280; } .life { fill: #c93a3a; }
"""
    (HERE / name).write_text(svg(820, height, title, description, body, style), encoding="utf-8")


def corner_box():
    """The corner formation on a grid, and which squares count as adjacent."""
    title = "Corner formation: walls protect two sides"
    grid = [["Archers", "Healer", "Melee", "Enemy"], ["Healer", "Buffs", "Melee", "Enemy"],
            ["Melee", "Melee", "Melee", "Enemy"], ["Enemy", "Enemy", "Enemy", "You"]]
    css = {"Archers": "back", "Healer": "help", "Buffs": "help", "Melee": "front", "Enemy": "enemy", "You": "you"}
    body = ['<rect x="0.5" y="0.5" width="819" height="339" rx="10" class="card"/>', text(24, 34, title, "title"),
            text(24, 56, "The thick line is the wall. Enemies only reach the outer melee troops.", "note"),
            '<path class="wall" d="M36 316 V78 H352"/>']
    for row, names in enumerate(grid):
        for column, name in enumerate(names):
            x, y = 44 + column * 78, 86 + row * 58
            body += [f'<rect class="cell {css[name]}" x="{x}" y="{y}" width="72" height="52" rx="5"/>',
                     text(x + 36, y + 31, name, "label", "middle")]
    body += [text(440, 100, "Which troops get an adjacent effect?", "title"),
             text(440, 122, "The four sides count. Diagonals do not.", "note")]
    for row in range(3):
        for column in range(3):
            x, y = 440 + column * 78, 138 + row * 58
            middle, side = row == column == 1, (row + column) % 2 == 1
            body += [f'<rect class="cell {"help" if middle else "yes" if side else "no"}" x="{x}" y="{y}" width="72" height="52" rx="5"/>',
                     text(x + 36, y + 31, "Buffs" if middle else "yes" if side else "no", "label" if middle or side else "note", "middle")]
    style = STYLE + """
  .wall { fill: none; stroke: #555555; stroke-width: 6; stroke-linejoin: round; stroke-linecap: round; }
  .cell { stroke-width: 1.5; }
  .back { fill: #dceafc; stroke: #257de0; } .help, .yes { fill: #dcf3e2; stroke: #2f8f4e; }
  .front { fill: #fde6d8; stroke: #f47230; } .enemy { fill: none; stroke: #b0b0b0; stroke-dasharray: 4 3; }
  .you { fill: #fff3c4; stroke: #b98900; } .no { fill: none; stroke: #cfcfcf; }
  @media (prefers-color-scheme: dark) {
    .wall { stroke: #b8b8b8; } .back { fill: #1b3450; } .help, .yes { fill: #1b3b26; } .front { fill: #4a2716; }
    .you { fill: #443708; } .enemy { stroke: #777777; } .no { stroke: #4a4a4a; }
  }
"""
    description = ("Archers sit in the corner, healers and buff troops beside them, melee troops outside, "
                   "you fight from outside. An effect reaches the squares above, below, left and right.")
    (HERE / "corner-box.svg").write_text(svg(820, 340, title, description, body, style), encoding="utf-8")


def gold_profit(price, spread=0.20, per_item=4000, per_chaos=160):
    """Chaos earned per 1,000 Gold, the same formula as `exchange`."""
    sell = price * (1 + spread)
    return (sell - price) / (per_item + sell * per_chaos) * 1000


def main():
    banner()
    three_steps()
    order_book()
    bar_chart("one-change.svg", "One change at a time: what does it do to DPS?",
              "Example build (Sorceress, Spark, level 60). Each bar is one tested change.",
              [("Passives: Breath of Lightning (5 points)", 54.0), ("Anoint: Electric Amplification", 43.7),
               ("Support: Unleash instead of Pierce I", 13.0), ("Item mod: +1 to Level of all Spell Skills", 11.9),
               ("Item mod: 10% increased Cast Speed", 5.6)], "+{}%",
              "From: passives, anoint, gem and mod. Your build will give different numbers.", decimals=1)
    bar_chart("before-after.svg", "The example build after the tutorial",
              "Change from the original to the improved build.",
              [("Spark DPS (368 to 835)", 127), ("Max cold hit (3,015 to 5,124)", 70), ("Mana (430 to 526)", 22),
               ("Effective HP (2,448 to 2,757)", 13), ("Life (1,070 to 1,115)", 4)], "+{}%",
              "From: import examples/example-build-improved.txt")
    bar_chart("gold-efficiency.svg", "Why expensive items save Gold",
              "Chaos earned per 1,000 Gold when every flip has the same 20% spread.",
              [(f"Item bought for {price} Chaos", gold_profit(price)) for price in (2, 5, 10, 20, 50, 100)], "{} c",
              "Assumes 4,000 Gold per item and 160 per Chaos received. Real fees differ per item.",
              label_width=220, decimals=2)
    bar_chart("resistance.svg", "The last points of resistance are worth the most",
              "Damage you take from an elemental hit of 100.",
              [(f"{res}% resistance" + (" (usual cap)" if res == 75 else ""), 100 - res) for res in (0, 25, 50, 75)], "{}",
              "From 0% to 25% you take a quarter less. From 50% to 75% you take half as much.", label_width=220)
    stacked("es-vs-chaos.svg", "The same character, three kinds of damage",
            "1,000 Life and 1,000 Energy Shield, no resistances (invented example).",
            [("Elemental hit", [(1000, "bar", "shield 1,000"), (1000, "life", "Life 1,000")], "survives 2,000"),
             ("Chaos hit", [(500, "bar", "shield 500"), (1000, "life", "Life 1,000")], "survives 1,500"),
             ("Poison", [(1000, "life", "Life 1,000")], "survives 1,000")], 0.21,
            "Chaos damage removes Energy Shield twice as fast. Poison ignores the shield.", label_width=150)
    stacked("increased-vs-more.svg", "Increased adds up, more multiplies",
            "Invented example: 100 base damage, and you already have 100% increased damage.",
            [("Before", [(100, "grey", "base 100"), (100, "bar", "increased 100")], "200"),
             ("Add 50% increased", [(100, "grey", "base 100"), (150, "bar", "increased 150")], "250 (+25%)"),
             ("Add 50% more", [(100, "grey", "base 100"), (100, "bar", "increased 100"), (100, "bar2", "more 100")], "300 (+50%)")],
            1.6, "The same 50% on the tooltip, twice the gain.", label_width=170)
    corner_box()


if __name__ == "__main__":
    main()
