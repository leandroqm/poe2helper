"""Draws the SVG images used in the documentation. Standard library only.

Run from anywhere: python docs/images/make_images.py
Numbers come from real runs of the tool on examples/example-build.txt (PoB 0.27, tree 1.0).
data.json holds the anoint results with poe.ninja prices of one day, and the part of the passive tree we draw.
"""
import json
import math
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
WIDTH = 880
# One dark look for all images, so they read the same on a light and a dark page.
STYLE = """
  text { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; font-size: 14px; fill: #e9e4d8; }
  .bg { fill: #14161b; } .panel { fill: #0b0d11; stroke: #333945; }
  .h { font-size: 20px; font-weight: 700; } .big { font-size: 30px; font-weight: 700; }
  .b { font-weight: 700; } .s { font-size: 13px; } .dim { fill: #a7a294; }
  .gold { fill: #e9c27a; } .good { fill: #7fd694; } .bad { fill: #ff8a7a; } .mod { fill: #9d9dff; }
  .rare { fill: #ffff77; font-size: 18px; font-weight: 600; } .mono { font-family: ui-monospace, Consolas, Menlo, monospace; }
  .line { stroke: #333945; stroke-width: 1; fill: none; }
"""


def text(x, y, content, css="", anchor="start"):
    return f'<text x="{x:g}" y="{y:g}" class="{css}" text-anchor="{anchor}">{escape(content)}</text>'


def line(x1, y1, x2, y2, extra='class="line"'):
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" {extra}/>'


def box(x, y, w, h, extra='class="panel"', radius=8):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" {extra}/>'


def dot(x, y, r, extra):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" {extra}/>'


def save(name, height, title, description, body, width=WIDTH):
    (HERE / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{escape(title + ". " + description, quote=True)}">\n<title>{escape(title)}</title>\n'
        f'<style>{STYLE}</style>\n<rect width="{width}" height="{height}" rx="14" class="bg"/>\n'
        + "\n".join(body) + "\n</svg>\n", encoding="utf-8")


def resistance_track(x, y, w, label, old, new):
    """A 0 to 75% track: hollow mark = before, full mark = after."""
    at = lambda value: x + w * value / 75
    colour = "#7fd694" if new > old else "#ff8a7a" if new < old else "#a7a294"
    return [text(x - 14, y + 5, label, "", "end"), line(x, y, x + w, y, 'stroke="#333945" stroke-width="6" stroke-linecap="round"'),
            line(at(old), y, at(new), y, f'stroke="{colour}" stroke-width="6"'),
            dot(at(old), y, 6, 'fill="#14161b" stroke="#a7a294" stroke-width="2"'), dot(at(new), y, 7, f'fill="{colour}"'),
            text(x + w + 16, y + 5, f"{old}% → {new}%" if new != old else f"{old}%", "b " + ("good" if new > old else "bad" if new < old else "dim"))]


def item_check():
    body = [text(32, 44, "Is this ring better than mine?", "h"),
            text(32, 68, "Copy the item in the game with Ctrl+C, run one command, read the answer.", "dim"),
            box(32, 92, 280, 278, 'fill="#0b0d11" stroke="#8a7a3c"'), text(172, 126, "Example Knot", "rare", "middle"),
            text(172, 148, "Sapphire Ring", "rare", "middle"), line(52, 164, 292, 164, 'stroke="#8a7a3c"'),
            text(172, 188, "Requires: Level 45", "s dim", "middle"), text(172, 214, "+28% to Cold Resistance", "mod", "middle"),
            line(52, 228, 292, 228, 'stroke="#8a7a3c"')]
    body += [text(172, 252 + i * 25, mod, "mod", "middle") for i, mod in enumerate(
        ("+52 to maximum Life", "+31 to Intelligence", "+27% to Lightning Resistance", "15% increased Cast Speed"))]
    body += ['<path d="M326 222 h22 m-8 -8 l8 8 l-8 8" fill="none" stroke="#e9c27a" stroke-width="2.5" stroke-linecap="round"/>',
             box(364, 92, 484, 278), text(388, 126, "Upgrade, but Fire Resistance needs a fix", "gold b"),
             text(388, 170, "+8.5%", "big good"), text(388, 192, "damage (368 → 399)", "s dim"),
             text(548, 170, "+52", "big good"), text(548, 192, "Life", "s dim"),
             text(668, 170, "−0.2%", "big"), text(668, 192, "effective HP", "s dim"), line(388, 210, 824, 210)]
    for i, row in enumerate((("Fire", 57, 22), ("Cold", 28, 56), ("Lightning", 33, 30))):
        body += resistance_track(470, 236 + i * 30, 236, *row)
    body += [text(470, 322, "0%", "s dim", "middle"), text(706, 322, "75% cap", "s dim", "middle"),
             text(388, 352, "Intelligence: still 14 short. It was 47 short before.", "good s")]
    save("item-check.svg", 394, "Is this ring better than mine?", "A copied ring gives 8.5% more damage and 52 Life. "
         "Fire Resistance falls from 57% to 22%, Cold rises from 28% to 56%, Lightning falls from 33% to 30%.", body)


def anoint_map():
    left, right, top, bottom = 84, 846, 104, 420
    low, high = math.log10(0.1), math.log10(400)
    px = lambda cost: left + (right - left) * (math.log10(cost) - low) / (high - low)
    py = lambda gain: bottom - (bottom - top) * gain / 50
    body = [text(32, 44, "A 1 Chaos anoint gives more than half of the best one", "h"),
            text(32, 68, "Each dot is one anoint on the example build. Higher is stronger, left is cheaper. Prices of 27 December 2026.", "dim")]
    for gain in range(0, 51, 10):
        body += [line(left, py(gain), right, py(gain)), text(left - 12, py(gain) + 5, f"+{gain}%" if gain else "0", "s dim", "end")]
    body += [text(px(cost), bottom + 24, f"{cost:g}c", "s dim", "middle") for cost in (0.1, 1, 10, 100)]
    body.append(text((left + right) / 2, bottom + 48, "Price of the three emotions, in Chaos (each step is 10 times more)", "s dim", "middle"))
    best, frontier = 0, []
    for name, gain, cost in sorted(DATA["anoints"], key=lambda row: (row[2], -row[1])):
        if gain >= best + 0.5:
            best = gain
            frontier.append((name, gain, cost))
    path = f"M{px(frontier[0][2]):.1f} {bottom}"
    for name, gain, cost in frontier:
        path += f" H{px(cost):.1f} V{py(gain):.1f}"
    body.append(f'<path d="{path} H{right}" fill="none" stroke="#e9c27a" stroke-width="1.5" opacity=".6"/>')
    names = [row[0] for row in frontier]
    body += [dot(px(cost), py(gain), 4.5, 'fill="#8c93a3" stroke="#14161b" stroke-width="1.5"')
             for name, gain, cost in DATA["anoints"] if name not in names]
    body += [dot(px(cost), py(gain), 6.5, 'fill="#e9c27a" stroke="#14161b" stroke-width="2"') for _, gain, cost in frontier]
    points = {name: (px(cost), py(gain), gain, cost) for name, gain, cost in frontier}
    for name, anchor, dx, note in (("Honed Blade", "start", 0, " (only against Rare and Unique enemies)"),
                                   ("Electric Amplification", "end", 8, "")):
        x, y, gain, cost = points[name]
        body += [text(x + dx, y - 32, name, "gold b", anchor), text(x + dx, y - 14, f"+{gain}% for about {cost:.0f} Chaos" + note, "s", anchor)]
    save("anoint-map.svg", 488, "Anoints of the example build by price and damage", "Honed Blade gives 23.7% for about 1 "
         "Chaos. Electric Amplification gives 43.7% for about 115 Chaos.", body)


def passive_swap():
    nodes, scale = DATA["nodes"], 0.078
    left, top = min(n[0] for n in nodes), min(n[1] for n in nodes)
    at = [(215 + (n[0] - left) * scale, 92 + (n[1] - top) * scale) for n in nodes]
    out, new = set(DATA["give_up"]), set(DATA["take"])
    body = [text(32, 44, "Same number of points, 54% more damage", "h"),
            text(32, 68, "The real passive tree of the example build. Five points move to a better place.", "dim")]
    keep = lambda i: nodes[i][3] and i not in out
    for a, b in DATA["edges"]:
        ends = {a, b}
        if ends <= new | {i for i in ends if keep(i)}:
            css = 'stroke="#7fd694" stroke-width="3"' if ends & new else 'stroke="#c9a55f" stroke-width="2.5"'
        elif all(nodes[i][3] for i in ends):
            css = 'stroke="#ff8a7a" stroke-width="2.5"'
        else:
            css = 'stroke="#2a2f39" stroke-width="1"'
        body.append(line(*(round(v, 1) for v in at[a] + at[b]), css))
    for i, (_, _, big, mine) in enumerate(nodes):
        size = 5.5 if big else 3.2
        if i in new:
            body.append(dot(*at[i], size + 1.5, 'fill="#7fd694"'))
        elif i in out:
            body.append(dot(*at[i], size + 1.5, 'fill="#14161b" stroke="#ff8a7a" stroke-width="2.5"'))
        else:
            body.append(dot(*at[i], size, f'fill="{"#e9c27a" if mine else "#39404d"}"'))
    tx, ty = at[DATA["take"][-1]]
    gx, gy = at[DATA["give_up"][1]]
    ex, ey = at[DATA["give_up"][-1]]
    halo = 'fill="#14161b" opacity=".88"'
    body += [box(tx - 238, ty - 22, 206, 44, halo), text(tx - 38, ty - 5, "Take: Breath of Lightning", "good b", "end"),
             text(tx - 38, ty + 14, "5 points, +54% damage", "s", "end"),
             box(gx - 82, gy - 68, 172, 44, halo), text(gx + 4, gy - 51, "Give up: 4 points here", "bad b", "middle"),
             text(gx + 4, gy - 32, "no damage or EHP lost", "s", "middle"),
             box(ex + 10, ey - 15, 132, 28, halo), text(ex + 16, ey + 5, "and 1 point here", "bad b")]
    height = 92 + (max(n[1] for n in nodes) - top) * scale + 56
    body += [dot(40, height - 24, 5.5, 'fill="#e9c27a"'), text(52, height - 19, "points you keep", "s"),
             dot(180, height - 24, 5.5, 'fill="#ff8a7a"'), text(192, height - 19, "points you give up", "s"),
             dot(338, height - 24, 5.5, 'fill="#7fd694"'), text(350, height - 19, "points you take", "s")]
    save("passive-swap.svg", round(height), "A passive swap on the real tree", "Five points that add no damage are given up "
         "on the right. Five points at the top lead to Breath of Lightning and give 54% more damage.", body)


def before_after():
    body = [text(32, 44, "The example build, before and after the tutorial", "h"),
            text(32, 68, "One ring, gloves, one support gem, five passive points, one anoint.", "dim")]
    tiles = (("Spark damage per second", "368", "835", "2.3 times"), ("Biggest Cold hit survived", "3,015", "5,124", "1.7 times"),
             ("Effective HP", "2,448", "2,757", "+13%"))
    for i, (label, old, new, gain) in enumerate(tiles):
        x = 32 + i * 276
        body += [box(x, 92, 264, 112), text(x + 20, 120, label, "s dim"), text(x + 20, 162, old, "big dim"),
                 text(x + 32 + 17 * len(old), 160, "→", "h dim"), text(x + 62 + 17 * len(old), 162, new, "big"), text(x + 20, 188, gain, "good b")]
    body.append(text(32, 242, "Resistances", "gold b"))
    for i, row in enumerate((("Fire", 57, 57), ("Cold", 28, 58), ("Lightning", 33, 33))):
        body += resistance_track(200, 240 + i * 30, 420, *row)
    body += [text(200, 330, "0%", "s dim", "middle"), text(620, 330, "75% cap", "s dim", "middle")]
    save("before-after.svg", 354, "The example build before and after the tutorial", "Damage 368 to 835, biggest Cold hit "
         "3,015 to 5,124, effective HP 2,448 to 2,757. Resistances are still below the 75% cap.", body)


def order_book():
    body = [text(32, 44, "The empty gap is your profit", "h"),
            text(32, 68, "Order book with invented numbers. Bar height = units waiting at that price.", "dim")]
    base, spots = 330, {8: 110, 9: 190, 10: 270, 13: 510, 14: 590, 15: 670}
    units = {8: 90, 9: 260, 10: 40, 13: 30, 14: 240, 15: 120}
    body.append(box(312, 118, 156, base - 118, 'fill="#e9c27a" opacity=".12"', 4))
    for price, x in spots.items():
        size, buyer = units[price] * 0.62, price < 12
        colour = "#5b9dff" if buyer else "#f0915a"
        body += [box(x - 28, base - size, 56, size, f'fill="{colour}"', 4), text(x, base - size - 8, str(units[price]), "s dim", "middle"),
                 text(x, base + 24, f"{price}c", "b", "middle")]
    body += [line(66, base, 714, base), text(190, base + 48, "Players who want to buy", "s dim", "middle"),
             text(590, base + 48, "Players who want to sell", "s dim", "middle"),
             text(390, 150, "3 Chaos", "big gold", "middle"), text(390, 172, "per item (30%)", "s", "middle"),
             text(270, 228, "1. Buy here", "gold b", "middle"), text(270, 246, "wait at 10c", "s", "middle"),
             '<path d="M270 252 v20 m-5 -7 l5 7 l5 -7" fill="none" stroke="#e9c27a" stroke-width="2"/>',
             text(510, 228, "2. Sell here", "gold b", "middle"), text(510, 246, "wait at 13c", "s", "middle"),
             '<path d="M510 252 v24 m-5 -7 l5 7 l5 -7" fill="none" stroke="#e9c27a" stroke-width="2"/>',
             text(730, 190, "A wall:", "b"), text(730, 210, "240 units at 14c.", "s"), text(730, 228, "The price rarely", "s"),
             text(730, 246, "passes it quickly.", "s")]
    save("order-book.svg", 400, "Order book of the Currency Exchange", "Buyers wait at 8, 9 and 10 Chaos, sellers at 13, 14 "
         "and 15. Buy at 10, sell at 13, and the gap of 3 Chaos is the profit.", body)


def resistance():
    left, right, top, bottom = 90, 840, 100, 360
    px = lambda res: left + (right - left) * res / 80
    py = lambda life: bottom - (bottom - top) * life / 4500
    curve = " L".join(f"{px(r):.1f} {py(1000 / (1 - r / 100)):.1f}" for r in range(0, 76))
    body = [text(32, 44, "Resistance pays most near the cap", "h"),
            text(32, 68, "The biggest elemental hit that 1,000 Life survives.", "dim")]
    for life in range(0, 4001, 1000):
        body += [line(left, py(life), right, py(life)), text(left - 12, py(life) + 5, f"{life:,}", "s dim", "end")]
    body += [f'<path d="M{curve} L{px(75):.1f} {bottom} L{left} {bottom} Z" fill="#e9c27a" opacity=".12"/>',
             f'<path d="M{curve}" fill="none" stroke="#e9c27a" stroke-width="3"/>']
    for res in (0, 25, 50, 75):
        life = 1000 / (1 - res / 100)
        body += [dot(px(res), py(life), 6.5, 'fill="#e9c27a" stroke="#14161b" stroke-width="2"'),
                 text(px(res) - (0 if res else -6), py(life) - 16, f"{life:,.0f}", "b", "middle" if res else "start"),
                 text(px(res), bottom + 24, f"{res}%" + (" (usual cap)" if res == 75 else ""), "s dim", "middle")]
    body += [text(px(25), py(2600), "from 0% to 25%:", "s dim", "middle"), text(px(25), py(2600) + 20, "+333", "b", "middle"),
             text(px(59), py(3500), "from 50% to 75%:", "s dim", "middle"), text(px(59), py(3500) + 20, "+2,000", "b good", "middle")]
    save("resistance.svg", 408, "Biggest hit survived with 1,000 Life, by resistance",
         "1,000 at 0%, 1,333 at 25%, 2,000 at 50% and 4,000 at 75%.", body)


def es_vs_chaos():
    body = [text(32, 44, "Chaos eats your Energy Shield twice as fast", "h"),
            text(32, 68, "One character: 1,000 Life, 1,000 Energy Shield, no resistances. How much damage until death?", "dim")]
    for i, (label, shield, note) in enumerate((("Elemental", 1000, ""), ("Chaos", 500, "half of the shield is wasted"),
                                               ("Poison", 0, "the shield does nothing"))):
        y = 96 + i * 52
        body.append(text(130, y + 23, label, "b", "end"))
        if shield:
            body += [box(148, y, shield * 0.24 - 3, 34, 'fill="#3f7fd0"', 4), text(162, y + 22, f"Shield {shield:,}", "s b")]
        x = 148 + shield * 0.24
        body += [box(x, y, 240, 34, 'fill="#b53a34"', 4), text(x + 14, y + 22, "Life 1,000", "s b"),
                 text(x + 254, y + 23, f"{shield + 1000:,}", "h"), text(x + 312, y + 22, note, "s dim")]
    save("es-vs-chaos.svg", 268, "Energy Shield against three kinds of damage",
         "Survives 2,000 elemental damage, 1,500 Chaos damage and 1,000 Poison damage.", body)


def corner_box():
    grid = ["AHME", "HBME", "MMME", "EEE@"]
    kinds = {"A": ("Archers", "#3f7fd0"), "H": ("Healer", "#3c8f58"), "B": ("Buffs", "#3c8f58"), "M": ("Melee", "#b5622c")}
    body = [text(32, 44, "Let two walls protect your army", "h"),
            text(32, 68, "Seen from above. Enemies can only reach your melee troops.", "dim"),
            '<path d="M40 372 V96 H350" fill="none" stroke="#8c93a3" stroke-width="9" stroke-linejoin="round"/>']
    for r, row in enumerate(grid):
        for c, kind in enumerate(row):
            x, y = 88 + c * 70, 142 + r * 66
            if kind in kinds:
                body += [dot(x, y, 30, f'fill="{kinds[kind][1]}"'), text(x, y + 5, kinds[kind][0], "s b", "middle")]
            elif kind == "E":
                body += [f'<path d="M{x - 11} {y + 9} L{x} {y - 11} L{x + 11} {y + 9} Z" fill="#ff8a7a" opacity=".75"/>']
            else:
                body += [dot(x, y, 27, 'fill="#e9c27a"'), f'<text x="{x}" y="{y + 5}" text-anchor="middle" style="fill:#14161b;font-weight:700">You</text>']
    body += ['<path d="M378 128 L387 111 L396 128 Z" fill="#ff8a7a" opacity=".75"/>', text(404, 126, "enemy", "s"),
             text(520, 126, "Who gets the bonus of a buff troop?", "b gold"), text(520, 148, "Only its four sides. Not the corners.", "s dim")]
    for r in range(3):
        for c in range(3):
            x, y = 580 + c * 74, 196 + r * 66
            if r == c == 1:
                body += [dot(x, y, 27, 'fill="#3c8f58"'), text(x, y + 5, "Buffs", "s b", "middle")]
            elif (r + c) % 2:
                near, far = (0.4, 0.68)  # leave both circles free
                dx, dy = x - 654, y - 262
                body += [line(654 + dx * near, 262 + dy * near, 654 + dx * far, 262 + dy * far, 'stroke="#7fd694" stroke-width="3"'),
                         dot(x, y, 22, 'fill="#14161b" stroke="#7fd694" stroke-width="2.5"'), text(x, y + 5, "yes", "good b", "middle")]
            else:
                body += [dot(x, y, 22, 'fill="none" stroke="#39404d" stroke-width="1.5"'), text(x, y + 5, "no", "s dim", "middle")]
    save("corner-box.svg", 396, "Corner formation", "Archers in the corner, healers and buff troops beside them, melee "
         "troops outside. A buff reaches the troops above, below, left and right, not the diagonals.", body)


def agent_chat():
    body = [text(32, 44, "You ask, it measures, you decide", "h"),
            text(32, 68, "A shortened conversation. The numbers are real results for the example build.", "dim")]

    def bubble(x, y, w, rows, mine=False):
        height = 22 + 22 * len(rows)
        parts = [box(x, y, w, height, 'fill="#2c3547"' if mine else 'class="panel"', 12)]
        return parts + [text(x + (18 if words == words.lstrip() else 38), y + 27 + i * 22, words.strip(), css) for i, (words, css) in enumerate(rows)], y + height

    y = 92
    for x, w, rows, mine, gap in (
            (396, 452, [("I have 10 Chaos. What gives me the most damage?", "")], True, 14),
            (32, 370, [("ran: anoint --prices · passives · simulate", "s dim mono")], False, 8),
            (32, 640, [("1. Free: move 5 passive points to Breath of Lightning.", ""), ("    +54% damage, nothing important lost", "good b"),
                       ("2. For about 1 Chaos: anoint Honed Blade.", ""), ("    +23.7% damage, against Rare and Unique enemies only", "good b"),
                       ("First fix your Intelligence: it is 47 short.", "gold")], False, 14),
            (396, 452, [("Is this ring better than mine? (pasted item)", "")], True, 14),
            (32, 120, [("ran: item", "s dim mono")], False, 8),
            (32, 640, [("+8.5% damage and +52 Life, but Fire Resistance falls", ""), ("from 57% to 22%. Wear it only if you can win that back.", "")], False, 0)):
        parts, end = bubble(x, y, w, rows, mine)
        body += parts
        y = end + gap
    save("agent-chat.svg", y + 28, "A conversation with an AI agent that uses poe2helper", "You ask for the best damage for 10 "
         "Chaos. The agent runs the tool and answers with two measured options. Then it checks a pasted ring.", body)


def banner():
    lines = [("$ ./tools/poe2 import examples/example-build.txt", ""), ("Build: Sorceress L60", "dim"),
             ("  ! Cold res % below the usual 75% cap: 28", "gold"), ("  ! Missing Int: 69/116", "gold"),
             ("$ ./tools/poe2 gem Spark Unleash", ""), ("Spark: Pierce I -> Unleash        416  +13.0%", "good"),
             ("$ ./tools/poe2 anoint", ""), ("  +43.7%  Electric Amplification", "good")]
    body = ['<g style="font-size:46px;font-weight:700"><text x="44" y="104" style="font-size:46px">poe2helper</text></g>',
            text(46, 144, "Find your next upgrade in"), text(46, 168, "Path of Exile 2, with real numbers."),
            text(46, 214, "Build simulation  ·  Trade links", "gold b"), text(46, 236, "Prices  ·  Currency Exchange", "gold b"),
            text(46, 258, "Works with your AI agent", "gold b"), box(440, 34, 524, 232)]
    body += [f'<text x="462" y="{68 + i * 25}" class="mono {css}" xml:space="preserve" style="font-size:13.5px;white-space:pre">'
             f'{escape(words)}</text>' for i, (words, css) in enumerate(lines)]
    save("banner.svg", 300, "poe2helper", "Command line helper for Path of Exile 2", body, 1000)


if __name__ == "__main__":
    for draw in (banner, item_check, anoint_map, passive_swap, before_after, order_book, resistance, es_vs_chaos,
                 corner_box, agent_chat):
        draw()
