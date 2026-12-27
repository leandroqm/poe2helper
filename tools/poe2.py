#!/usr/bin/env python3
"""poe2helper: local Path of Exile 2 tools. Standard library only, no LLM calls.

Run `python tools/poe2.py --help` for the command list.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import collections
import contextlib
import copy
import csv
import datetime as dt
import gzip
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
import xml.parsers.expat
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape, unescape

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CONFIG_FILE = TOOLS / "config.json"
NOTES_FILE = TOOLS / "dicas.json"
BUILDS = ROOT / "builds"
CURRENT = BUILDS / "current.xml"
SOURCE_JSON = BUILDS / "source.json"  # character downloaded by `sync`
SOURCE_XML = BUILDS / "source.xml"    # build loaded by `import`
VAULT = ROOT / "vault"
BASE = ROOT / "base"
FLIPS = VAULT / "currency-flips.csv"

USER_AGENT = "poe2helper/1.0"
OAUTH_URL = "https://www.pathofexile.com/oauth/token"
CHARACTER_URL = "https://api.pathofexile.com/character/poe2/"
NINJA_URL = "https://poe.ninja/poe2/api/economy/exchange/current/overview"
TRADE_URL = "https://www.pathofexile.com/trade2/search/poe2/"
POB_PROJECT = "https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2"

MB = 1024 * 1024
MAX_CODE_BYTES = 2 * MB
MAX_XML_BYTES = 10 * MB
MAX_HTTP_BYTES = 20 * MB

DEFAULTS = {
    "character": "",
    "league": "Conquerors of Wraeclast",
    "main_skill": "",
    "campaign_points": 24,
    "forbidden_nodes": [],
    "pob_dir": "",
    "pob_settings_path": "",
    "game_builds_dir": "",
    "build_file": "MyBuild.build",
    "author": "poe2helper",
    "pob_config": {},
    "exchange": {"gold_per_item": 4000, "gold_per_chaos": 160},
    "favorite_prices": ["divine", "chaos", "exalted", "perfect-jewellers-orb", "uncut-skill-gem-20"],
    "trade_presets": {
        "example_amulet": {"cat": "accessory.amulet", "stat": ["spell_skills=3", "spirit=40"], "clean": True}
    },
}
NOTES_DEFAULTS = {"goals": [], "goals_w1": [], "goals_w2": [], "convert_w1": [], "remove": [],
                  "passives": {}, "gems": {}, "slots": {}}

# PoB stat name -> label. The flag says whether a zero value is still worth showing.
STATS = (
    ("Life", "Life", True), ("EnergyShield", "ES", False), ("Mana", "Mana", True),
    ("Spirit", "Spirit", False), ("Armour", "Armour", False), ("Evasion", "Evasion", False),
    ("TotalEHP", "EHP", True), ("PhysicalMaximumHitTaken", "Max hit phys", False),
    ("FireMaximumHitTaken", "Max hit fire", False), ("ColdMaximumHitTaken", "Max hit cold", False),
    ("LightningMaximumHitTaken", "Max hit lightning", False), ("ChaosMaximumHitTaken", "Max hit chaos", False),
    ("FireResist", "Fire res %", True), ("ColdResist", "Cold res %", True),
    ("LightningResist", "Lightning res %", True), ("ChaosResist", "Chaos res %", True),
    ("ManaRegenRecovery", "Mana regen/s", False), ("CombinedDPS", "Combined DPS", False),
    ("TotalDotDPS", "DoT DPS", False),
)

# Short names for trade stats. IDs come from the official trade2 stat list.
EXPLICIT_IDS = {
    "spell_skills": "124131830", "chaos_skills": "4226189338", "melee_skills": "9187492",
    "projectile_skills": "1202301673", "minion_skills": "2162097452", "more_spell": "2886964002",
    "spirit": "3981240776", "es_pct": "2482852589", "es": "3489782002", "life": "3299347043",
    "life_pct": "983749596", "mana": "1050105434", "armour": "809229260", "armour_pct": "2866361420",
    "evasion": "2144192055", "evasion_pct": "2106365538", "attack_speed": "681332047",
    "cast_speed": "2891184298", "crit_chance": "587431675", "crit_bonus": "3556824919",
    "phys_pct": "1509134228", "ele_pct": "3141070085", "ele_attack_pct": "387439868",
    "spell_dmg": "2974417149", "chaos_dmg": "736967255", "decay": "3659499601", "fire": "3372524247",
    "cold": "4220027924", "lightning": "1671376347", "chaos": "2923486259", "all_res": "2901986750",
    "ms": "2250533757", "rarity": "3917489142", "str": "4080418644", "dex": "3261801346", "int": "328541901",
}
PSEUDO_IDS = {
    "total_res": "pseudo.pseudo_total_resistance", "total_ele_res": "pseudo.pseudo_total_elemental_resistance",
    "total_life": "pseudo.pseudo_total_life", "total_mana": "pseudo.pseudo_total_mana",
    "total_es": "pseudo.pseudo_total_energy_shield",
}
ANOINT_STAT = "enchant.stat_2954116742"

MARKET_TYPES = ("Currency", "Fragments", "Abyss", "UncutGems", "LineageSupportGems", "Essences", "SoulCores",
                "Idols", "Runes", "Ritual", "Expedition", "Delirium", "Breach", "Verisium", "Forgemarks")

PRICE_SECONDS = 15 * 60


class Fail(Exception):
    """An expected problem, reported to the user as a single line."""


# ---------- small helpers ----------
def clean(text) -> str:
    """Strip control characters (including ANSI escapes) from text that came from outside."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]+", " ", str(text))


def fmt(value) -> str:
    return f"{value:,.0f}"


def write_atomic(path, text: str, mode: int = 0o600) -> None:
    """Write through a temporary file in the same folder, so readers never see half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def read_text(path, limit: int = MAX_XML_BYTES, errors: str = "strict") -> str:
    path = Path(path)
    try:
        if path.stat().st_size > limit:
            raise Fail(f"{path.name} is larger than {limit // MB} MB")
        return path.read_text(encoding="utf-8-sig", errors=errors)
    except UnicodeDecodeError:
        raise Fail(f"{path.name} is not UTF-8 text") from None
    except OSError as error:
        raise Fail(f"Cannot read {path}: {error.strerror}") from None


def read_json_object(path) -> dict:
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as error:
        raise Fail(f"{Path(path).name} is not valid JSON (line {error.lineno}: {error.msg})") from None
    if not isinstance(data, dict):
        raise Fail(f"{Path(path).name} must contain a JSON object")
    return data


# ---------- configuration ----------
def check_types(data: dict, defaults: dict, filename: str) -> None:
    for key, default in defaults.items():
        value = data[key]
        if isinstance(default, int):
            valid = isinstance(value, int) and not isinstance(value, bool)
        else:
            valid = isinstance(value, type(default))
        if not valid:
            raise Fail(f"{filename}: '{key}' must be of type {type(default).__name__}")


def load_config() -> dict:
    """Defaults overlaid with tools/config.json. A missing file is fine."""
    config = copy.deepcopy(DEFAULTS)
    config["trade_presets"] = {}
    if CONFIG_FILE.exists():
        config.update(read_json_object(CONFIG_FILE))
    config["exchange"] = {**DEFAULTS["exchange"], **config["exchange"]} \
        if isinstance(config["exchange"], dict) else config["exchange"]
    check_types(config, DEFAULTS, CONFIG_FILE.name)
    check_filename(config["build_file"])
    return config


def load_notes() -> dict:
    notes = copy.deepcopy(NOTES_DEFAULTS)
    if NOTES_FILE.exists():
        notes.update(read_json_object(NOTES_FILE))
    check_types(notes, NOTES_DEFAULTS, NOTES_FILE.name)
    return notes


def check_filename(name: str) -> None:
    if not name or name in (".", "..") or re.search(r'[\\/:*?"<>|\x00-\x1f]', name):
        raise Fail(f"build_file must be a plain file name, not '{clean(name)}'")


def expand(path: str) -> Path:
    return Path(os.path.expandvars(path)).expanduser()


# ---------- platform locations ----------
def env_dir(name: str, fallback: Path) -> Path:
    return Path(os.environ[name]) if os.environ.get(name) else fallback


def cache_dir() -> Path:
    home = Path.home()
    if sys.platform == "win32":
        return env_dir("LOCALAPPDATA", home / "AppData/Local") / "poe2helper"
    if sys.platform == "darwin":
        return home / "Library/Caches/poe2helper"
    return env_dir("XDG_CACHE_HOME", home / ".cache") / "poe2helper"


def pob_candidates() -> list[Path]:
    home = Path.home()
    names = ("Path of Building Community (PoE2)", "Path of Building (PoE2)", "RustyPathOfBuilding2")
    if sys.platform == "win32":
        local = env_dir("LOCALAPPDATA", home / "AppData/Local")
        roots = [env_dir("APPDATA", home / "AppData/Roaming"), local, local / "Programs",
                 env_dir("PROGRAMDATA", Path("C:/ProgramData"))]
        return [root / name for root in roots for name in names]
    if sys.platform == "darwin":
        return [home / "Library/Application Support" / name for name in names]
    data = env_dir("XDG_DATA_HOME", home / ".local/share")
    flatpak = sorted((home / ".var/app").glob("*/data/RustyPathOfBuilding2"))
    return [data / "RustyPathOfBuilding2", *flatpak]


def game_builds_candidates() -> list[Path]:
    home = Path.home()
    inside_game = Path("My Games/Path of Exile 2/BuildPlanner")
    if sys.platform == "win32":
        return [home / "Documents" / inside_game, home / "OneDrive/Documents" / inside_game]
    if sys.platform == "darwin":
        return [home / "Library/Application Support/Path of Exile 2/BuildPlanner", home / "Documents" / inside_game]
    proton = Path("steamapps/compatdata/2694490/pfx/drive_c/users/steamuser/Documents") / inside_game
    steam_roots = (".local/share/Steam", ".steam/steam", ".var/app/com.valvesoftware.Steam/.local/share/Steam")
    return [home / root / proton for root in steam_roots]


def is_pob_dir(path: Path) -> bool:
    return (path / "HeadlessWrapper.lua").is_file() and (path / "Modules").is_dir()


def find_pob_dir(config: dict) -> Path | None:
    if config["pob_dir"]:
        path = expand(config["pob_dir"])
        return path if is_pob_dir(path) else None
    return next((path for path in pob_candidates() if is_pob_dir(path)), None)


def require_pob_dir(config: dict) -> Path:
    path = find_pob_dir(config)
    if path:
        return path
    if config["pob_dir"]:
        raise Fail(f"pob_dir '{clean(config['pob_dir'])}' is not a Path of Building 2 install; "
                   "fix it in tools/config.json")
    raise Fail(f"Path of Building 2 not found; install it ({POB_PROJECT}) or set pob_dir with `init`")


def require_luajit() -> str:
    found = shutil.which("luajit")
    if not found:
        raise Fail("LuaJIT not found; install it and make sure `luajit` is on PATH")
    return found


# ---------- network ----------
class SameHostRedirects(urllib.request.HTTPRedirectHandler):
    """Follow redirects only within the same HTTPS host, so credentials never travel elsewhere."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urlsplit(newurl)
        if target.scheme != "https" or target.netloc != urllib.parse.urlsplit(req.full_url).netloc:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def http(url: str, data: bytes | None = None, headers: dict | None = None,
         limit: int = MAX_HTTP_BYTES, agent: str = USER_AGENT) -> tuple[int, bytes]:
    """HTTPS request with a size limit. Returns (status, body); HTTP errors have an empty body."""
    host = urllib.parse.urlsplit(url).netloc
    if not url.startswith("https://"):
        raise Fail(f"Refusing a non-HTTPS request to {host}")
    request = urllib.request.Request(url, data=data, headers={"User-Agent": agent, **(headers or {})})
    try:
        with urllib.request.build_opener(SameHostRedirects).open(request, timeout=30) as response:
            body = response.read(limit + 1)
            status = response.status
    except urllib.error.HTTPError as error:
        return error.code, b""
    except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
        raise Fail(f"Cannot reach {host}: {clean(getattr(error, 'reason', error))}") from None
    if len(body) > limit:
        raise Fail(f"Response from {host} is too large")
    return status, body


# ---------- reading builds ----------
def check_xml(text: str) -> str:
    """Accept only well-formed PoB2 XML without a DTD (so no entity expansion is possible)."""
    if len(text) > MAX_XML_BYTES:
        raise Fail("Build XML is too large")
    data = text.encode("utf-8")

    def reject_dtd(*_):
        raise Fail("Build XML with a DOCTYPE is not accepted")

    parser = xml.parsers.expat.ParserCreate()
    parser.StartDoctypeDeclHandler = reject_dtd
    try:
        parser.Parse(data, True)
        root = ET.fromstring(data)
    except (xml.parsers.expat.ExpatError, ET.ParseError, ValueError, LookupError):
        raise Fail("Build is not valid XML") from None
    if root.tag != "PathOfBuilding2":
        raise Fail("Not a Path of Building 2 build (root element is not PathOfBuilding2)")
    return text


def decode_code(code: str) -> str:
    """PoB export code (URL-safe base64 of zlib data) to XML, with a bound on the output."""
    code = "".join(code.split())
    if not code or len(code) > MAX_CODE_BYTES or not re.fullmatch(r"[A-Za-z0-9_\-+/]+=*", code):
        raise Fail("Not a pobb.in link, XML file or PoB code")
    code = code.replace("+", "-").replace("/", "_").rstrip("=")
    try:
        packed = base64.urlsafe_b64decode(code + "=" * (-len(code) % 4))
        unpacker = zlib.decompressobj()
        data = unpacker.decompress(packed, MAX_XML_BYTES + 1)
        if len(data) > MAX_XML_BYTES:
            raise Fail("Build is too large after decompression")
        if not unpacker.eof:
            raise Fail("PoB code is truncated")
        return data.decode("utf-8")
    except (binascii.Error, zlib.error, ValueError):
        raise Fail("Not a pobb.in link, XML file or PoB code") from None


def pobb_id(text: str) -> str | None:
    match = re.fullmatch(r"(?:https://)?pobb\.in/([A-Za-z0-9_-]{1,64})/?", text.strip())
    return match[1] if match else None


def parse_build_text(text: str) -> str:
    """XML or PoB code to checked XML. Never touches files or the network."""
    text = text.strip().lstrip("\ufeff")
    return check_xml(text if text.startswith("<") else decode_code(text))


def read_build(source: str) -> str:
    """A pobb.in link, a local XML/code file or a PoB code to checked XML."""
    build_id = pobb_id(source)
    if build_id:
        status, body = http(f"https://pobb.in/{build_id}/raw", limit=MAX_CODE_BYTES)
        if status != 200:
            raise Fail(f"pobb.in returned HTTP {status}")
        return parse_build_text(body.decode("utf-8", "replace"))
    if re.match(r"\s*[A-Za-z][A-Za-z0-9+.-]*://", source):
        raise Fail("Only https://pobb.in/<id> links are accepted")
    # Long codes are not valid file names, so ask the OS carefully.
    with contextlib.suppress(OSError, ValueError):
        if Path(source).expanduser().is_file():
            return parse_build_text(read_text(Path(source).expanduser()))
    return parse_build_text(source)


def number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


class Build:
    """The parts of a PoB build that the commands look at."""

    def __init__(self, xml_text: str):
        root = ET.fromstring(check_xml(xml_text).encode("utf-8"))
        info = root.find("Build")
        info = info if info is not None else ET.Element("Build")
        self.level = int(number(info.get("level")) or 1)
        self.class_name = clean(info.get("className") or "?")
        self.ascendancy = clean(info.get("ascendClassName") or "")
        self.stats = {}
        for stat in root.iter("PlayerStat"):
            value = number(stat.get("value"))
            if value is not None:
                self.stats[stat.get("stat")] = value
        spec = self._active_spec(root)
        self.nodes = self._node_ids(spec)
        self.set1 = self._node_ids(spec.find("WeaponSet1"))
        self.set2 = self._node_ids(spec.find("WeaponSet2"))
        self._read_gems(root)
        self._read_items(root, spec)

    @staticmethod
    def _active_spec(root):
        tree = root.find("Tree")
        specs = tree.findall("Spec") if tree is not None else []
        if not specs:
            return ET.Element("Spec")
        index = int(number(tree.get("activeSpec")) or 1) - 1
        return specs[index] if 0 <= index < len(specs) else specs[0]

    @staticmethod
    def _node_ids(element) -> set:
        return set(filter(None, (element.get("nodes") or "").split(","))) if element is not None else set()

    def _read_gems(self, root):
        self.gems, self.links = {}, {}
        for gem in root.iter("Gem"):
            self.gems[clean(gem.get("nameSpec"))] = (gem.get("level"), gem.get("quality"), gem.get("gemId"))
        for skill in root.iter("Skill"):
            names = [clean(gem.get("nameSpec")) for gem in skill.iter("Gem")]
            if names:
                self.links[names[0]] = names[1:]

    def _read_items(self, root, spec):
        texts = {}
        for item in root.iter("Item"):
            lines = (item.text or "").strip().splitlines()
            texts[item.get("id")] = [clean(line.strip()) for line in lines if not line.startswith("Unique ID")]
        items = root.find("Items")
        sets = items.findall("ItemSet") if items is not None else []
        active = [s for s in sets if s.get("id") == items.get("activeItemSet")] or sets
        slots = active[0].findall("Slot") if active else (items.findall("Slot") if items is not None else [])
        self.items = {clean(s.get("name")): texts[s.get("itemId")] for s in slots if s.get("itemId") in texts}
        for socket in spec.iter("Socket"):
            if socket.get("itemId") in texts:
                self.items[f"Jewel {clean(socket.get('nodeId'))}"] = texts[socket.get("itemId")]

    def dps(self) -> float:
        return max(self.stats.get("CombinedDPS", 0), self.stats.get("TotalDotDPS", 0))

    def points_used(self, tree: dict) -> int:
        known = {i for i in self.nodes if i in tree}
        main = {i for i in known - self.set1 - self.set2
                if not (tree[i]["ascendancy"] or tree[i]["start"] or tree[i]["quest"])}
        return len(main) + max(len(self.set1), len(self.set2))


def current_build() -> Build:
    if not CURRENT.exists():
        raise Fail("No build yet; run `import <pobb.in link | code | file>` or `sync` first")
    return Build(read_text(CURRENT))


def item_title(lines: list) -> str:
    return " / ".join(lines[1:3]) if len(lines) > 2 else " ".join(lines)


# ---------- passive tree ----------
def version_key(path: Path) -> list:
    return [int(part) if part.isdigit() else 0 for part in path.parent.name.split("_")]


def latest_tree_file(folder: Path | None, name: str) -> Path | None:
    if not folder:
        return None
    files = sorted(folder.glob(f"TreeData/[0-9]*_*/{name}"), key=version_key)
    return files[-1] if files else None


def parse_tree(text: str) -> dict:
    """Read node names, stats and links from PoB's tree.lua without running it."""
    start = text.find("\n\tnodes={")
    if start < 0:
        raise Fail("Unrecognised tree.lua format")
    nodes = {}
    for match in re.finditer(r"\n\t\t\[(\d+)\]=\{(.*?)\n\t\t\}", text[start:], re.S):
        body = match[2] + "\n"

        def field(key):
            found = re.search(rf'\n\t\t\t{key}="?(.*?)"?,?\n', body)
            return found[1] if found else ""

        stats = re.search(r"\n\t\t\tstats=\{(.*?)\n\t\t\t\}", body, re.S)
        nodes[match[1]] = {
            "name": field("name"), "string_id": field("stringId"), "ascendancy": field("ascendancyName"),
            "start": "\n\t\t\tclassesStart=" in body, "image": field("isOnlyImage") == "true",
            "quest": field("isQuestReward") == "true", "links": set(re.findall(r"\n\t{5}id=(\d+)", body)),
            "stats": [s.replace("\\n", " / ") for s in re.findall(r'\]="(.*?)"', stats[1])] if stats else [],
        }
    for node_id, node in nodes.items():
        for other in list(node["links"]):
            if other in nodes:
                nodes[other]["links"].add(node_id)
    return nodes


def load_tree(config: dict) -> dict:
    """The newest tree from the PoB install, or from the cached copy of it."""
    path = latest_tree_file(find_pob_dir(config), "tree.lua") or latest_tree_file(cache_dir() / "pob", "tree.lua")
    if not path:
        raise Fail(f"Passive tree data not found; install Path of Building 2 ({POB_PROJECT}) or set pob_dir")
    return parse_tree(read_text(path, limit=50 * MB, errors="replace"))


def try_load_tree(config: dict) -> dict:
    try:
        return load_tree(config)
    except Fail as error:
        print(f"Note: {error}")
        return {}


def node_name(tree: dict, node_id: str) -> str:
    return tree[node_id]["name"] if node_id in tree else f"node {clean(node_id)}"


def node_text(tree: dict, node_id: str) -> str:
    return "; ".join(tree[node_id]["stats"]) if node_id in tree else ""


def path_to(build: Build, tree: dict, notes: dict, target: str, weapon_set: int = 0) -> list | None:
    """Shortest list of node ids to allocate to reach target (an id or a name)."""
    def matches(node_id):
        return target in (node_id, tree[node_id]["name"])

    if any(matches(i) for i in build.nodes if i in tree):
        return []
    if not any(matches(i) for i in tree):
        raise Fail(f"dicas.json: passive '{clean(target)}' is not in the tree")
    leaving = set(notes["remove"]) | (set(notes["convert_w1"]) if weapon_set != 1 else set())
    own = build.set1 if weapon_set == 1 else build.set2 if weapon_set == 2 else set()
    avoid = build.set2 if weapon_set == 1 else build.set1 if weapon_set == 2 else build.set1 | build.set2
    start = {i for i in build.nodes if i in tree and (i not in build.set1 | build.set2 or i in own)
             and i not in leaving and not tree[i]["ascendancy"]}
    previous = {i: None for i in start}
    queue = collections.deque(sorted(start))
    while queue:
        current = queue.popleft()
        if matches(current):
            path = []
            while current not in start:
                path.append(current)
                current = previous[current]
            return path[::-1]
        for other in sorted(tree[current]["links"]):
            node = tree.get(other)
            if other in previous or other in avoid or not node:
                continue
            if node["ascendancy"] or node["image"] or node["start"] or "Mastery" in node["name"]:
                continue
            previous[other] = current
            queue.append(other)
    return None


def upcoming_nodes(build: Build, tree: dict, notes: dict) -> list:
    """(goal, step, total, node id, weapon set) for every node still needed by the goals."""
    steps, seen = [], set()
    for key, weapon_set in (("goals_w2", 2), ("goals_w1", 1), ("goals", 0)):
        for goal in notes[key]:
            path = path_to(build, tree, notes, goal, weapon_set)
            if path is None:
                print(f"Warning: no path to {clean(goal)}")
                continue
            for index, node_id in enumerate(path, 1):
                if node_id not in seen:
                    seen.add(node_id)
                    steps.append((goal, index, len(path), node_id, weapon_set))
    return steps


def disconnected(build: Build, tree: dict, add: list, remove: list) -> set:
    """Nodes that would lose their link to the start. Shared nodes may not rely on weapon set nodes."""
    alive = ({i for i in build.nodes if i in tree and not tree[i]["quest"]} | set(add)) - set(remove)
    alive &= set(tree)
    shared = alive - build.set1 - build.set2
    broken = set()
    for target, allowed in ((shared, shared), (build.set1 & alive, shared | build.set1 & alive),
                            (build.set2 & alive, shared | build.set2 & alive)):
        queue = [i for i in allowed if tree[i]["start"]
                 or (tree[i]["ascendancy"] and tree[i]["name"] == tree[i]["ascendancy"])]
        reached = set(queue)
        while queue:
            for other in tree[queue.pop()]["links"]:
                if other in allowed and other not in reached:
                    reached.add(other)
                    queue.append(other)
        broken |= target - reached
    return broken


# ---------- diff, alerts, reports ----------
def diff_builds(old: Build, new: Build, tree: dict) -> list:
    def describe(node_id):
        text = node_text(tree, node_id)[:90]
        return f"{node_name(tree, node_id)} ({text})" if text else node_name(tree, node_id)

    lines = []
    if old.level != new.level:
        lines.append(f"Level: {old.level} -> {new.level}")
    lines += [f"+ passive {describe(i)}" for i in sorted(new.nodes - old.nodes)]
    lines += [f"- passive {describe(i)}" for i in sorted(old.nodes - new.nodes)]
    if (old.set1, old.set2) != (new.set1, new.set2):
        lines.append("Weapon set passives changed")
    lines += diff_gems(old, new) + diff_items(old, new)
    for key, label, _ in STATS:
        before, after = old.stats.get(key, 0), new.stats.get(key, 0)
        if abs(before - after) >= 1:
            lines.append(f"  {label}: {fmt(before)} -> {fmt(after)}")
    return lines


def diff_gems(old: Build, new: Build) -> list:
    lines = []
    for name in sorted(set(old.gems) | set(new.gems)):
        before, after = old.gems.get(name), new.gems.get(name)
        if not before or not after:
            lines.append(f"{'+' if after else '-'} gem {name}")
        elif before[:2] != after[:2]:
            lines.append(f"~ gem {name}: L{before[0]}/Q{before[1]} -> L{after[0]}/Q{after[1]}")
    for name in sorted(set(old.links) & set(new.links)):
        if set(old.links[name]) != set(new.links[name]):
            lines.append(f"~ supports of {name}: {', '.join(new.links[name])}")
    return lines


def diff_items(old: Build, new: Build) -> list:
    lines = []
    for slot in sorted(set(old.items) | set(new.items)):
        before, after = old.items.get(slot), new.items.get(slot)
        if before == after:
            continue
        left = item_title(before) if before else "empty"
        right = item_title(after) if after else "empty"
        suffix = " (mods changed)" if before and after and left == right else ""
        lines.append(f"~ {slot}: {left} -> {right}{suffix}")
    return lines


def alerts(build: Build, tree: dict, config: dict) -> list:
    stats, found = build.stats, []
    for key, label, _ in STATS:
        if key.endswith("Resist") and key != "ChaosResist" and key in stats and stats[key] < 75:
            found.append(f"{label} below the usual 75% cap: {fmt(stats[key])}")
    if "ChaosResist" in stats and stats["ChaosResist"] < 75:
        found.append(f"Chaos res at {fmt(stats['ChaosResist'])}% (usual cap 75%)")
    for name in ("Str", "Dex", "Int"):
        have, need = stats.get(name, 0), stats.get("Req" + name, 0)
        if have < need:
            found.append(f"Missing {name}: {fmt(have)}/{fmt(need)}")
    if stats.get("SpiritUnreserved", 0) < 0:
        found.append("Spirit is over-reserved")
    hits = {k: v for k, v in stats.items() if k.endswith("MaximumHitTaken") and v > 0}
    if hits:
        weakest = min(hits, key=hits.get)
        found.append(f"Weakest defence: {weakest.replace('MaximumHitTaken', '')} (survives {fmt(hits[weakest])})")
    return found + tree_alerts(build, tree, config)


def tree_alerts(build: Build, tree: dict, config: dict) -> list:
    if not tree or not build.nodes:
        return []
    found = []
    forbidden = {str(x) for x in config["forbidden_nodes"]}
    for node_id in sorted(build.nodes):
        if node_id in tree and forbidden & {node_id, tree[node_id]["name"]}:
            found.append(f"FORBIDDEN node allocated: {tree[node_id]['name']}")
    free = build.level - 1 + config["campaign_points"] - build.points_used(tree)
    if free > 0:
        found.append(f"{free} passive point(s) unspent (assumes {config['campaign_points']} campaign points)")
    if free < 0:
        found.append(f"Point count does not add up ({free}); check campaign_points")
    return found


def stat_pairs(build: Build) -> list:
    return [(label, build.stats.get(key, 0)) for key, label, always in STATS
            if key in build.stats and (always or build.stats[key])]


def heading(build: Build, config: dict) -> str:
    who = config["character"] if SOURCE_JSON.exists() and config["character"] else "Build"
    kind = build.ascendancy if build.ascendancy not in ("", "None") else build.class_name
    return f"{clean(who)}: {kind} L{build.level}"


def show(build: Build, tree: dict, config: dict, steps: list) -> None:
    print(heading(build, config))
    pairs = stat_pairs(build)
    print("  " + (" | ".join(f"{label} {fmt(value)}" for label, value in pairs) or "no stats in this XML"))
    found = alerts(build, tree, config)
    print("Alerts:" if found else "Alerts: none")
    for line in found:
        print("  ! " + line)
    if steps:
        print("Next passives:")
        for _, index, total, node_id, weapon_set in steps:
            prefix = f"[WS{weapon_set}] " if weapon_set else ""
            print(f"  {prefix}{index}/{total} {node_name(tree, node_id)} [{node_id}]: {node_text(tree, node_id)}")


def write_vault_note(build: Build, tree: dict, config: dict, steps: list) -> None:
    lines = ["---", "tags: [poe2, build, auto]", f"updated: {dt.date.today()}", "---", "",
             "# Current build (generated by poe2helper)", "",
             "> Generated file, do not edit. See [[INDEX]].", "", heading(build, config), "", "## Stats (PoB)"]
    lines += [f"- {label}: {fmt(value)}" for label, value in stat_pairs(build)]
    lines += ["", "## Alerts"] + [f"- {a}" for a in alerts(build, tree, config)]
    lines += ["", "## Next passives"]
    lines += [f"- {'[WS' + str(ws) + '] ' if ws else ''}{clean(goal)} {k}/{n}: {node_name(tree, i)} "
              f"({node_text(tree, i)})" for goal, k, n, i, ws in steps] or ["- none"]
    lines += ["", "## Gems"]
    for name, supports in build.links.items():
        level, quality = build.gems.get(name, ("?", "?", None))[:2]
        lines.append(f"- {name} L{level}/Q{quality}: {', '.join(supports) or 'no supports'}")
    lines += ["", "## Items"] + [f"- {slot}: {item_title(item)}" for slot, item in build.items.items()]
    write_atomic(VAULT / "Current-Build-Auto.md", "\n".join(clean(line) for line in lines) + "\n")


# ---------- in-game Build Planner notes ----------
def add_note(entries: list, entry_id: str, text: str, colour: str = "gold", weapon_set: int | None = None) -> bool:
    for index, entry in enumerate(entries):
        if (entry if isinstance(entry, str) else entry.get("id")) != entry_id:
            continue
        entry = {"id": entry} if isinstance(entry, str) else entry
        if weapon_set is not None:
            entry["weapon_set"] = weapon_set
        previous = entry.get("additional_text")
        entry["additional_text"] = f"<{colour}>{{{text}}}" + ("\n" + previous if previous else "")
        entries[index] = entry
        return True
    return False


def require_node(tree: dict, node_id: str) -> None:
    if node_id not in tree:
        raise Fail(f"dicas.json: passive '{clean(node_id)}' is not in the tree")


def note_respec(planner: dict, build: Build, tree: dict, notes: dict) -> None:
    removal = notes["remove"]
    for index, node_id in enumerate(removal, 1):
        require_node(tree, node_id)
        if node_id in build.nodes:
            label = f"REMOVE {index}/{len(removal)}: {tree[node_id]['name']}"
            add_note(planner["passives"], tree[node_id]["string_id"], label, "red")
            print(f"  {label}: {node_text(tree, node_id)}")
    convert = notes["convert_w1"]
    for index, node_id in enumerate(convert, 1):
        require_node(tree, node_id)
        if node_id in build.nodes and node_id not in build.set1:
            text = f"MOVE TO SET I ({index}/{len(convert)}): refund and reallocate in Weapon Set I"
            add_note(planner["passives"], tree[node_id]["string_id"], text, "gold", weapon_set=1)
            print(f"  SET I ({index}/{len(convert)}) {tree[node_id]['name']}: {node_text(tree, node_id)}")


def note_goals(planner: dict, tree: dict, steps: list) -> None:
    for goal, index, total, node_id, weapon_set in steps:
        label = f"WEAPON SET {'II' if weapon_set == 2 else 'I'}" if weapon_set else "NEXT"
        target = tree[goal]["name"] if goal in tree else goal
        entry = {"id": tree[node_id]["string_id"],
                 "additional_text": f"<green>{{{label} {index}/{total}: towards {target}}}"}
        if weapon_set:
            entry["weapon_set"] = weapon_set
        planner["passives"].append(entry)


def note_texts(planner: dict, build: Build, tree: dict, notes: dict) -> None:
    for name, text in notes["passives"].items():
        allocated = [i for i in build.nodes if i in tree and name in (i, tree[i]["name"])]
        if not allocated:
            if not any(name in (i, node["name"]) for i, node in tree.items()):
                raise Fail(f"dicas.json: passive '{clean(name)}' is not in the tree")
            print(f"Warning: note ignored, {clean(name)} is not allocated")
        for node_id in allocated:
            add_note(planner["passives"], tree[node_id]["string_id"], text)
    for name, text in notes["gems"].items():
        if name not in build.gems or not add_note(planner.get("skills", []), build.gems[name][2], text):
            raise Fail(f"dicas.json: gem '{clean(name)}' is not in the build")
    for slot, text in notes["slots"].items():
        matching = [x for x in planner.get("inventory_slots", []) if x.get("inventory_id") == slot]
        if not matching:
            options = sorted({x.get("inventory_id", "") for x in planner.get("inventory_slots", [])})
            raise Fail(f"dicas.json: unknown slot '{clean(slot)}'; options: {clean(', '.join(options))}")
        matching[0]["additional_text"] = f"<gold>{{{text}}}\n" + matching[0].get("additional_text", "")


def apply_notes(planner: dict, build: Build, tree: dict, notes: dict) -> list:
    planner.setdefault("passives", [])
    steps = upcoming_nodes(build, tree, notes)
    note_respec(planner, build, tree, notes)
    note_goals(planner, tree, steps)
    note_texts(planner, build, tree, notes)
    return steps


# ---------- headless Path of Building ----------
def pob_version(pob: Path) -> str:
    for name, pattern in (("changelog.txt", r"VERSION\[([\d.]+)\]"), ("manifest.xml", r'<Version[^>]*number="([\d.]+)"')):
        with contextlib.suppress(OSError):
            found = re.search(pattern, (pob / name).read_text(encoding="utf-8", errors="replace"))
            if found:
                return found[1]
    return "0"


def copy_program(pob: Path, target: Path) -> None:
    """Copy only program files: never userdata, Settings.xml, saved builds or API responses."""
    skip = shutil.ignore_patterns("userdata", "Settings.xml", "*.zst", "*.png", "*.jpg", "*.webp")
    target.mkdir(parents=True)
    for folder in ("Classes", "Data", "Modules", "TreeData", "lua", "Assets"):
        if (pob / folder).is_dir():
            shutil.copytree(pob / folder, target / folder, ignore=skip)
    for path in [*pob.glob("*.lua"), pob / "manifest.xml", pob / "changelog.txt"]:
        if path.is_file():
            shutil.copy(path, target / path.name)
    for script in target.glob("*.lua"):  # plain LuaJIT rejects a leading "#@" line
        source = script.read_text(encoding="utf-8", errors="surrogateescape")
        if source.startswith("#"):
            script.write_text("--" + source, encoding="utf-8", errors="surrogateescape")


def engine(config: dict) -> Path:
    """A cached copy of the PoB program, rebuilt whenever PoB updates."""
    pob = require_pob_dir(config)
    stamp = next((p.stat() for p in (pob / "manifest.xml", pob / "HeadlessWrapper.lua") if p.is_file()))
    key = f"{pob}|{pob_version(pob)}|{stamp.st_mtime_ns}|{stamp.st_size}"
    cache = cache_dir()
    target, marker = cache / "pob", cache / "pob.version"
    if target.is_dir() and marker.is_file() and marker.read_text(encoding="utf-8") == key:
        return target
    cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    staging = Path(tempfile.mkdtemp(dir=cache, prefix="pob-new-"))
    try:
        copy_program(pob, staging / "pob")
        shutil.rmtree(target, ignore_errors=True)
        os.replace(staging / "pob", target)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    write_atomic(marker, key)
    return target


def build_source() -> Path:
    for path in (SOURCE_JSON, SOURCE_XML, CURRENT):
        if path.exists():
            return path
    raise Fail("No build yet; run `import <pobb.in link | code | file>` or `sync` first")


def run_pob(config: dict, options: dict, skill: str | None = None, timeout: int = 600,
            folder: Path | None = None, source: Path | None = None) -> dict:
    """Run tools/pob_headless.lua on the current build and return its results."""
    luajit = require_luajit()
    folder = folder or engine(config)
    source = source or build_source()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        options = {"skill": skill or config["main_skill"], "config": config["pob_config"],
                   "result": str(tmp / "result.json"), **options}
        (tmp / "options.json").write_text(json.dumps(options), encoding="utf-8")
        environment = {k: v for k, v in os.environ.items() if k != "CI"}
        command = [luajit, str(TOOLS / "pob_headless.lua"), str(source), str(tmp / "options.json")]
        try:
            run = subprocess.run(command, cwd=folder, env=environment, capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise Fail(f"Path of Building did not finish within {timeout} s") from None
        if run.returncode or "HEADLESS_OK" not in run.stdout:
            lines = [line for line in (run.stdout + "\n" + run.stderr).splitlines() if line.strip()]
            reason = next((line for line in lines if "poe2helper:" in line), lines[-1] if lines else "no output")
            raise Fail("Headless PoB failed: " + clean(reason)[-400:])
        for line in run.stdout.splitlines():
            if line.startswith("WARNING"):
                print(clean(line))
        return json.loads((tmp / "result.json").read_text(encoding="utf-8", errors="replace"))


def recalculate(config: dict) -> tuple[str, dict | None]:
    """Recalculate the source build. Returns (PoB XML, Build Planner data or None)."""
    with tempfile.TemporaryDirectory() as tmp:
        xml_out, planner_out = Path(tmp) / "build.xml", Path(tmp) / "planner.build"
        description = "Generated by poe2helper on " + dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        run_pob(config, {"mode": "build", "xml_out": str(xml_out), "build_out": str(planner_out),
                         "name": Path(config["build_file"]).stem, "author": config["author"],
                         "description": description})
        planner = None
        if planner_out.is_file():
            planner = json.loads(planner_out.read_text(encoding="utf-8", errors="replace"))
        return xml_out.read_text(encoding="utf-8", errors="replace"), planner


def refresh(config: dict, previous: Build | None, to_game: bool) -> None:
    """Recalculate, report changes, then update current.xml, the vault note and the game file."""
    xml_text, planner = recalculate(config)
    tree, build = load_tree(config), Build(xml_text)
    changes = diff_builds(previous, build, tree) if previous else ["first build"]
    if previous:
        print("Changes since last time:" if changes else "No changes in the build.")
        for line in changes:
            print("  " + line)
    notes = load_notes()
    if planner is None:
        print("Warning: this PoB version did not export a Build Planner file")
        steps = upcoming_nodes(build, tree, notes)
    else:
        steps = apply_notes(planner, build, tree, notes)
    if changes:
        stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        write_atomic(BUILDS / "history" / f"{stamp}.xml", xml_text)
    write_atomic(CURRENT, xml_text)
    write_vault_note(build, tree, config, steps)
    show(build, tree, config, steps)
    if to_game and planner is not None:
        write_game_file(config, planner)


def write_game_file(config: dict, planner: dict) -> None:
    folder = expand(config["game_builds_dir"]) if config["game_builds_dir"] else None
    if not folder or not folder.is_dir():
        print("Build Planner not written: set game_builds_dir (run `init`) to an existing folder.")
        return
    write_atomic(folder / config["build_file"], json.dumps(planner, ensure_ascii=False, indent=1), mode=0o644)
    print(f"Build Planner updated: {config['build_file']}")


# ---------- sync (optional, uses the login saved by the user's own PoB) ----------
def find_settings(config: dict) -> Path:
    if config["pob_settings_path"]:
        path = expand(config["pob_settings_path"])
        if not path.is_file():
            raise Fail("pob_settings_path does not point to a file; fix it in tools/config.json")
        return path
    pob = find_pob_dir(config)
    candidates = [*sorted(pob.glob("userdata/*/Settings.xml")), pob / "Settings.xml"] if pob else []
    candidates.append(Path.home() / "Documents/Path of Building (PoE2)/Settings.xml")
    for path in candidates:
        if path.is_file() and get_setting(read_text(path), "lastToken"):
            return path
    raise Fail("No saved PoB login found; log in once inside PoB, or use `import` instead of `sync`")


def get_setting(text: str, key: str) -> str:
    match = re.search(rf'\b{key}="([^"]*)"', text)
    return unescape(match[1], {"&quot;": '"', "&apos;": "'"}) if match else ""


def set_setting(text: str, key: str, value: str) -> str:
    quoted = escape(value, {'"': "&quot;"})
    return re.sub(rf'\b{key}="[^"]*"', lambda _: f'{key}="{quoted}"', text, count=1)


def check_token(token: str) -> str:
    """Refuse odd characters, which HTTP libraries could echo back in an error message."""
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9._~+/=-]{8,8192}", token):
        raise Fail("The saved PoB login looks invalid; log in again inside PoB")
    return token


def pob_is_running() -> bool:
    if sys.platform == "win32":
        command = ["tasklist", "/FO", "CSV", "/NH"]
    else:
        command = ["pgrep", "-i", "path.?of.?build|rusty-path-of|PathOfBuilding"]
    try:
        run = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        raise Fail("Cannot check whether PoB is running, so the login was not refreshed") from None
    if sys.platform == "win32":
        return bool(re.search(r"path ?of ?building|rusty-path-of", run.stdout, re.I))
    return run.returncode == 0


def refresh_login(settings: Path, text: str, agent: str) -> str:
    """Renew the OAuth token the same way PoB does and save it back to PoB's settings."""
    if pob_is_running():
        raise Fail("Close Path of Building first: it would overwrite the renewed login")
    keys = ("lastToken", "lastRefreshToken", "tokenExpiry")
    if not all(get_setting(text, key) for key in keys):
        raise Fail("The saved PoB login is incomplete; log in again inside PoB")
    if not os.access(settings, os.W_OK) or not os.access(settings.parent, os.W_OK):
        raise Fail("PoB settings are not writable; login not refreshed")
    check_xml_settings(text)
    body = urllib.parse.urlencode({"client_id": "pob", "grant_type": "refresh_token",
                                   "refresh_token": get_setting(text, "lastRefreshToken")})
    status, reply = http(OAUTH_URL, body.encode(), agent=agent, limit=MB)
    if status != 200:
        raise Fail(f"Login renewal failed (HTTP {status}); if it keeps failing, log in again inside PoB")
    try:
        data = json.loads(reply)
        token, renewal = check_token(data["access_token"]), check_token(data["refresh_token"])
        expiry = str(int(time.time()) + int(data["expires_in"]))
    except (ValueError, KeyError, TypeError):
        raise Fail("Unexpected reply while renewing the login") from None
    for key, value in zip(keys, (token, renewal, expiry)):
        text = set_setting(text, key, value)
    mode = settings.stat().st_mode & 0o777
    write_atomic(settings, text, mode=mode)
    return token


def check_xml_settings(text: str) -> None:
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise Fail("Unexpected PoB settings format; login not refreshed")
    try:
        ET.fromstring(text.encode("utf-8"))
    except ET.ParseError:
        raise Fail("PoB settings are not valid XML; login not refreshed") from None


def download_character(config: dict) -> None:
    if not config["character"]:
        raise Fail("No character name; run `init` or set 'character' in tools/config.json")
    pob = find_pob_dir(config)
    agent = "Path of Building/" + (pob_version(pob) if pob else "0")
    settings = find_settings(config)
    text = read_text(settings)
    token, expiry = get_setting(text, "lastToken"), get_setting(text, "tokenExpiry")
    if not token or not expiry.isdigit():
        raise Fail("PoB has no saved login; log in once inside PoB")
    if int(expiry) < time.time() + 60:
        token = refresh_login(settings, text, agent)
    url = CHARACTER_URL + urllib.parse.quote(config["character"], safe="")
    status, body = http(url, headers={"Authorization": "Bearer " + check_token(token)}, agent=agent,
                        limit=MAX_XML_BYTES)
    if status == 429:
        raise Fail("Rate limited by the game API; wait a few minutes")
    if status != 200:
        raise Fail(f"Character download failed (HTTP {status})")
    try:
        data = json.loads(body)
        data["character"]["passives"]
    except (ValueError, KeyError, TypeError):
        raise Fail("Unexpected reply from the character API") from None
    write_atomic(SOURCE_JSON, json.dumps(data))
    SOURCE_XML.unlink(missing_ok=True)


def previous_build() -> Build | None:
    return current_build() if CURRENT.exists() else None


def cmd_sync(args):
    config = load_config()
    require_luajit()
    require_pob_dir(config)
    if not args.offline:
        download_character(config)
    previous = previous_build()
    refresh(config, previous, to_game=not args.no_game)


def cmd_import(args):
    config = load_config()
    xml_text = read_build(args.build)
    previous = previous_build()
    write_atomic(SOURCE_XML, xml_text)
    SOURCE_JSON.unlink(missing_ok=True)
    write_atomic(CURRENT, xml_text)
    if not args.no_recalc and find_pob_dir(config) and shutil.which("luajit"):
        try:
            refresh(config, previous, to_game=not args.no_game)
            return
        except Fail as error:
            print(f"Warning: {error}")
    print("Imported without recalculation; stats are the ones stored in the build.")
    build = Build(xml_text)
    show(build, try_load_tree(config), config, [])


def cmd_status(_args):
    config = load_config()
    build, tree = current_build(), try_load_tree(config)
    show(build, tree, config, upcoming_nodes(build, tree, load_notes()) if tree else [])


def cmd_compare(args):
    config = load_config()
    first = Build(read_build(args.first))
    second = Build(read_build(args.second)) if args.second else current_build()
    print("\n".join(diff_builds(first, second, try_load_tree(config))) or "No differences.")


def cmd_decode(args):
    xml_text = read_build(args.build)
    if args.output:
        write_atomic(args.output, xml_text)
        print(f"Saved to {args.output}")
    else:
        print(xml_text)


# ---------- market ----------
_last_request = [0.0]


def throttle(interval: float = 1.0) -> None:
    wait = _last_request[0] + interval - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_request[0] = time.monotonic()


def parse_market(data: dict) -> dict:
    """{id: (name, value in divines, chaos per divine, 7 day change %, volume in divines)}"""
    names = {i["id"]: i["name"] for i in data.get("items", []) + data["core"]["items"]}
    rate = float(data["core"]["rates"]["chaos"])
    rows = {}
    for line in data["lines"]:
        rows[str(line["id"])] = (
            clean(names.get(line["id"], line["id"])), float(line.get("primaryValue") or 0), rate,
            float((line.get("sparkline") or {}).get("totalChange") or 0),
            float(line.get("volumePrimaryValue") or 0))
    return rows


def market(league: str, refresh: bool = False) -> tuple[dict, list]:
    """Prices from poe.ninja, kept for 15 minutes. Returns (rows, categories that failed)."""
    saved = cache_dir() / "prices.json"
    if not refresh:
        with contextlib.suppress(OSError, ValueError, KeyError, TypeError, Fail):
            data = json.loads(read_text(saved, limit=MAX_HTTP_BYTES))
            age = time.time() - data["time"]
            if data["league"] == league and 0 <= age < PRICE_SECONDS:
                print(f"Prices from {age / 60:.0f} min ago (--refresh for new ones)", file=sys.stderr, flush=True)
                return {key: tuple(row) for key, row in data["rows"].items()}, []
    rows, failed = download_market(league)
    if not failed:
        with contextlib.suppress(OSError):
            saved.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            write_atomic(saved, json.dumps({"league": league, "time": time.time(), "rows": rows}))
    return rows, failed


def download_market(league: str) -> tuple[dict, list]:
    """One request per second, to be polite."""
    print("Fetching prices from poe.ninja (about 15 s)...", file=sys.stderr, flush=True)
    rows, failed = {}, []
    for kind in MARKET_TYPES:
        throttle()
        status, body = http(NINJA_URL + "?" + urllib.parse.urlencode({"league": league, "type": kind}))
        if status == 429:
            raise Fail("poe.ninja asked us to slow down; try again later")
        try:
            if status != 200:
                raise ValueError(status)
            rows.update(parse_market(json.loads(body)))
        except (ValueError, KeyError, TypeError, AttributeError):
            failed.append(kind)
    if not rows:
        raise Fail(f"No prices for league '{clean(league)}'; check 'league' in tools/config.json")
    return rows, failed


def cmd_prices(args):
    config = load_config()
    rows, failed = market(config["league"], args.refresh)
    query = args.query.lower() if args.query else None
    if query:
        chosen = [row for key, row in rows.items() if query in key.lower() or query in row[0].lower()]
    else:
        chosen = [rows[key] for key in config["favorite_prices"] if key in rows]
    print(f"{'Item':38}{'Chaos':>10}{'Divine':>10}{'7 days':>9}{'Volume (div)':>14}")
    for name, divines, rate, change, volume in sorted(chosen, key=lambda r: -r[1])[:25]:
        print(f"{name[:37]:38}{divines * rate:>10.2f}{divines:>10.3f}{change:>+8.0f}%{volume:>14.1f}")
    if not chosen:
        print("Nothing found.")
    if failed:
        print("No data for:", ", ".join(failed))
    print("Source: poe.ninja averages; check the in-game exchange book before trading.")


def gold_fees() -> dict:
    """Gold fee per item, if `db` has downloaded the currency exchange page."""
    path = BASE / "pages/Currency_Exchange.txt"
    if not path.is_file():
        return {}
    return {m[1].strip(): int(m[2]) for m in re.finditer(r"^(\D+?)(\d+)$", read_text(path, errors="replace"), re.M)}


def cmd_candidates(args):
    """Liquid and stable items in a price range where a 1 Chaos step is already a good margin."""
    config = load_config()
    rows, failed = market(config["league"], args.refresh)
    fees, per_chaos = gold_fees(), config["exchange"]["gold_per_chaos"]
    found = []
    for name, divines, rate, change, volume in rows.values():
        chaos = divines * rate
        if args.min <= chaos <= args.max and volume >= args.volume and abs(change) <= args.max_change:
            found.append((volume, name, chaos, change, rate))
    print(f"{'Item':40}{'Chaos':>7}{'7 days':>8}{'Vol (div)':>11}{'Units':>10}{'Gold/unit':>11}")
    for volume, name, chaos, change, rate in sorted(found, reverse=True)[:args.limit]:
        fee = fmt(fees[name] + chaos * per_chaos) if name in fees else "?"
        print(f"{name[:39]:40}{chaos:>7.2f}{change:>+7.0f}%{volume:>11.0f}{volume * rate / chaos:>10.0f}{fee:>11}")
    if failed:
        print("No data for:", ", ".join(failed))
    print("Gold/unit = buy plus sell fee (estimate). No spread here: read the exchange book before trading.")


def exchange_math(buy: float, sell: float, quantity: int | None, gold: float | None, chaos: float | None,
                  gold_per_item: int, gold_per_chaos: int) -> dict:
    """Quantity, profit and Gold for buying at `buy` and selling at `sell` Chaos each."""
    unit_gold = gold_per_item + sell * gold_per_chaos
    if quantity is None:
        limits = []
        if gold is not None and unit_gold > 0:
            limits.append(int(gold // unit_gold))
        if chaos is not None:
            limits.append(int(chaos // buy))
        quantity = min(limits) if limits else 1
    return {"quantity": quantity, "cost": quantity * buy, "revenue": quantity * sell,
            "profit": quantity * (sell - buy), "spread": 100 * (sell - buy) / buy,
            "unit_gold": unit_gold, "gold": quantity * unit_gold,
            "per_1k_gold": 1000 * (sell - buy) / unit_gold if unit_gold else 0}


def item_fee(name: str) -> int:
    """Gold fee of one item by name (any case)."""
    fees = gold_fees()
    if not fees:
        raise Fail("Gold fees are not downloaded; run: db (or use --gold-per-item)")
    found = [fee for item, fee in fees.items() if item.lower() == name.lower()]
    if not found:
        near = [item for item in fees if name.lower() in item.lower()][:5]
        raise Fail(f"No Gold fee for '{clean(name)}'" + (f"; did you mean {', '.join(near)}?" if near else ""))
    return found[0]


def cmd_exchange(args):
    config = load_config()["exchange"]
    if not (math.isfinite(args.buy) and math.isfinite(args.sell) and args.buy > 0 and args.sell > 0):
        raise Fail("Buy and sell prices must be positive numbers")
    per_item = config["gold_per_item"] if args.gold_per_item is None else args.gold_per_item
    if args.item and args.gold_per_item is None:
        per_item = item_fee(args.item)
        print(f"Gold fee of {clean(args.item)}: {fmt(per_item)} each")
    r = exchange_math(args.buy, args.sell, args.qty, args.gold, args.chaos, per_item, config["gold_per_chaos"])
    print(f"{r['quantity']} unit(s): pay {r['cost']:g}c for {r['quantity']}, then sell them for {r['revenue']:g}c")
    print(f"Profit {r['profit']:+g}c ({r['spread']:+.0f}%) | Gold {fmt(r['gold'])} ({fmt(r['unit_gold'])}/unit) "
          f"| {r['per_1k_gold']:.2f}c per 1k Gold")
    if r["spread"] < 15:
        print("! Spread below 15%: skip.")
    if args.buy % 1 or args.sell % 1:
        print("! Fractional ratio: prefer whole numbers (1 : N).")
    if args.gold is not None and r["gold"] > args.gold:
        print(f"! Not enough Gold: {fmt(r['gold'] - args.gold)} short")
    if r["quantity"] == 0:
        print("! Budget does not cover one unit.")


def flip_summary(rows: list) -> list:
    """Average cost accounting over (action, item, quantity, total chaos) rows."""
    book = {}
    for row in rows:
        entry = book.setdefault(row["item"], {"qty": 0, "cost": 0.0, "profit": 0.0, "unmatched": 0})
        try:
            quantity, chaos = int(row["qty"]), float(row["chaos_total"])
        except (TypeError, ValueError):
            raise Fail(f"{FLIPS.name} has a broken line") from None
        if row["action"] == "buy":
            entry["qty"] += quantity
            entry["cost"] += chaos
            continue
        matched = min(quantity, entry["qty"])
        average = entry["cost"] / entry["qty"] if entry["qty"] else 0
        entry["profit"] += chaos * matched / quantity - average * matched if quantity else 0
        entry["qty"] -= matched
        entry["cost"] -= average * matched
        entry["unmatched"] += quantity - matched
    lines = []
    for item, e in book.items():
        average = e["cost"] / e["qty"] if e["qty"] else 0
        line = f"{clean(item)}: profit {e['profit']:+.1f}c | stock {e['qty']} (average cost {average:.2f}c)"
        if e["unmatched"]:
            line += f" | {e['unmatched']} sold without a recorded buy (not in profit)"
        lines.append(line)
    return lines


def read_flips() -> list:
    if not FLIPS.is_file():
        return []
    return list(csv.DictReader(io.StringIO(read_text(FLIPS))))


def record_flip(action: str, item: str, quantity: int, chaos: float) -> None:
    rows = read_flips()
    rows.append({"date": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "action": action,
                 "item": clean(item).strip(), "qty": quantity, "chaos_total": chaos})
    output = io.StringIO()
    writer = csv.DictWriter(output, ["date", "action", "item", "qty", "chaos_total"], extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    write_atomic(FLIPS, output.getvalue())


def cmd_flip(args):
    if args.action != "summary":
        valid = args.qty and args.qty > 0 and args.chaos is not None and math.isfinite(args.chaos) and args.chaos >= 0
        if not valid:
            raise Fail("Usage: flip buy|sell QUANTITY CHAOS_TOTAL [--item NAME]")
        record_flip(args.action, args.item, args.qty, args.chaos)
    rows = read_flips()
    if not rows:
        raise Fail("No flips recorded yet")
    lines = flip_summary(rows)
    print("\n".join(lines))
    note = ("# Currency flips (generated by poe2helper)\n\nSee [[Currency-Exchange-and-Trade]].\n\n"
            + "\n".join("- " + line for line in lines) + "\n")
    write_atomic(VAULT / "Currency-Flips-Auto.md", note)


# ---------- trade site ----------
def stat_filter(spec: str) -> dict:
    name, _, value = spec.partition("=")
    if name in EXPLICIT_IDS:
        stat_id = "explicit.stat_" + EXPLICIT_IDS[name]
    elif name in PSEUDO_IDS:
        stat_id = PSEUDO_IDS[name]
    elif re.fullmatch(r"[a-z]+\.(stat_\d+(\|\d+)?|pseudo_\w+)", name):
        stat_id = name
    else:
        raise Fail(f"Unknown stat '{clean(name)}'. Options: {', '.join([*EXPLICIT_IDS, *PSEUDO_IDS])}")
    minimum = {}
    if value:
        parsed = number(value)
        if parsed is None:
            raise Fail(f"Stat value must be a number: {clean(spec)}")
        minimum = {"min": int(parsed) if parsed.is_integer() else parsed}
    return {"id": stat_id, "value": minimum, "disabled": False}


def anoint_filters(config: dict, names: list) -> list:
    path = latest_tree_file(require_pob_dir(config), "tree.json")
    if not path:
        raise Fail("tree.json not found in the PoB install")
    nodes = json.loads(read_text(path, limit=50 * MB))["nodes"]
    by_name = {n["name"].lower(): i for i, n in nodes.items() if n.get("recipe")}
    filters = []
    for name in names:
        if name.lower() not in by_name:
            raise Fail(f"Anoint '{clean(name)}' not found")
        filters.append({"id": f"{ANOINT_STAT}|{by_name[name.lower()]}", "disabled": False})
    return filters


def trade_options(args, config: dict) -> dict:
    """Command line options merged over the chosen preset."""
    preset = {}
    if args.preset:
        presets = config["trade_presets"]
        if args.preset not in presets or not isinstance(presets[args.preset], dict):
            raise Fail(f"Unknown preset. Available: {clean(', '.join(presets)) or 'none (see tools/config.json)'}")
        preset = presets[args.preset]
    return {
        "category": args.cat or preset.get("cat"),
        "max_price": args.max if args.max is not None else preset.get("max"),
        "currency": args.currency if args.currency is not None else preset.get("currency", ""),
        "stats": args.stat or preset.get("stat", []),
        "any": args.any or preset.get("any", []),
        "clean": args.clean or preset.get("clean", False),
    }


def trade_query(args, options: dict, extra_stats: list) -> dict:
    stats = [stat_filter(s) for s in options["stats"]] + extra_stats
    alternatives = [stat_filter(s) for s in options["any"]]
    if not (options["category"] or stats or alternatives or args.gem or args.base):
        raise Fail("Give a preset, --cat, --stat, --any, --anoint, --base or --gem")
    query = {"status": {"option": "securable"}, "stats": [{"type": "and", "filters": stats}], "filters": {}}
    if alternatives:
        query["stats"].append({"type": "count", "value": {"min": 1}, "filters": alternatives})
    filters = query["filters"]

    def group(name):
        return filters.setdefault(name, {"disabled": False, "filters": {}})["filters"]

    if options["category"]:
        group("type_filters")["category"] = {"option": options["category"]}
    if options["max_price"] is not None:
        price = {"max": options["max_price"]}
        if options["currency"]:
            price["option"] = options["currency"]
        group("trade_filters")["price"] = price
    if options["clean"]:
        group("misc_filters")["corrupted"] = {"option": "false"}
    if args.es:
        group("equipment_filters")["es"] = {"min": args.es}
    if args.base:
        query["type"] = args.base
    if args.rarity:
        group("type_filters")["rarity"] = {"option": args.rarity}
    if args.gem:
        query["type"] = args.gem
        group("type_filters")["quality"] = {"min": 20}
        group("misc_filters").update({"gem_level": {"min": args.level}, "gem_sockets": {"min": args.sockets}})
    return query


def trade_url(league: str, query: dict, live: bool = False) -> str:
    packed = gzip.compress(json.dumps(query, separators=(",", ":")).encode(), mtime=0)
    encoded = base64.urlsafe_b64encode(packed).decode().rstrip("=")
    return TRADE_URL + urllib.parse.quote(league, safe="") + "/" + encoded + ("/live" if live else "")


def cmd_trade(args):
    config = load_config()
    extra = anoint_filters(config, args.anoint) if args.anoint else []
    url = trade_url(config["league"], trade_query(args, trade_options(args, config), extra), args.live)
    print(url)
    if args.open:
        webbrowser.open(url)


# ---------- experiments on the current build ----------
def change(value: float, base: float) -> float:
    return 100 * (value / base - 1) if base else 0.0


def passive_line(entry: dict, base: dict, tree: dict) -> str:
    out, node_id = entry["out"], str(entry["id"])

    def percent(key):
        return change(out.get(key, 0), base.get(key, 0))

    def dps(stats):
        return max(stats.get("CombinedDPS", 0), stats.get("TotalDotDPS", 0))

    extras = [f"{label} {out.get(key, 0) - base.get(key, 0):+.0f}" for key, label in
              (("ChaosResist", "chaos%"), ("FireResist", "fire%"), ("ColdResist", "cold%"),
               ("LightningResist", "light%"), ("ManaRegenRecovery", "regen"), ("Spirit", "spirit"))
              if abs(out.get(key, 0) - base.get(key, 0)) >= 1]
    weapon = f" WS{entry['mode']}" if entry.get("mode") else ""
    return (f"{len(entry['nodes'])}pt  DPS {change(dps(out), dps(base)):+6.1f}%  EHP {percent('TotalEHP'):+5.1f}%  "
            f"ES {percent('EnergyShield'):+5.1f}%  phys {percent('PhysicalMaximumHitTaken'):+5.1f}%  "
            f"{node_name(tree, node_id)} [{node_id}]{weapon}" + (" | " + ", ".join(extras) if extras else ""))


def cmd_passives(args):
    """Rank nearby passives by gain per point, and allocated ones by how little removing them costs."""
    config = load_config()
    build = current_build()
    tree = load_tree(config)
    result = run_pob(config, {"mode": "passives", "max_distance": args.max}, skill=args.skill)
    base = result["base"]

    def dps(stats):
        return max(stats.get("CombinedDPS", 0), stats.get("TotalDotDPS", 0))

    def gain(key):
        read = dps if key == "dps" else lambda stats: stats.get(key, 0)
        return lambda e: change(read(e["out"]), read(base)) / len(e["nodes"])

    added = [e for e in result["add"]  # drop paths that run through weapon set nodes
             if not disconnected(build, tree, [str(i) for i in e["nodes"]], [])]
    print(f"Base: DPS {fmt(dps(base))} | EHP {fmt(base.get('TotalEHP', 0))} | ES {fmt(base.get('EnergyShield', 0))}")
    for title, key in (("GAIN DPS", "dps"), ("GAIN EHP", "TotalEHP"), ("GAIN ES", "EnergyShield")):
        print(f"\n{title} (per point):")
        for entry in sorted(added, key=gain(key), reverse=True)[:args.limit]:
            print("  " + passive_line(entry, base, tree))
    print("\nSMALLEST LOSS WHEN REMOVED (with everything that depends on it):")
    loss = lambda e: sum(abs(gain(k)(e)) for k in ("dps", "TotalEHP", "EnergyShield"))
    for entry in sorted(result["remove"], key=loss)[:args.limit * 2]:
        print("  " + passive_line(entry, base, tree) + " :: " + node_text(tree, str(entry["id"]))[:110])
    print("\nPoB does not simulate everything (curses, debuffs, ramping); treat this as triage.")
    print('Test a swap: simulate --drop ID --to "Name or ID"')


def pick_node(tree: dict, wanted: str, candidates: set, problem: str) -> str:
    """The one candidate with this id or name (any case)."""
    found = sorted(i for i in candidates if wanted == i or tree[i]["name"].lower() == wanted.lower())
    if not found:
        raise Fail(f"'{clean(wanted)}' {problem}")
    if len(found) > 1:
        raise Fail(f"{len(found)} passives are called '{clean(wanted)}'; use an ID: {', '.join(found[:12])}")
    return found[0]


def plan_swap(build: Build, tree: dict, add: list, remove: list, to: list, drop: list) -> tuple[list, list]:
    """Complete --drop (a node and everything behind it) and --to (the shortest path to a node)."""
    add, remove = list(dict.fromkeys(add)), list(dict.fromkeys(remove))
    taken = {i for i in build.nodes if i in tree}
    for wanted in drop:
        node_id = pick_node(tree, wanted, taken, "is not a passive you have")
        if node_id not in remove:
            remove.append(node_id)
    if drop:
        behind = sorted(disconnected(build, tree, add, remove) - disconnected(build, tree, [], []) - set(add))
        remove += behind
        if behind:
            print("Also dropped:", ", ".join(f"{node_name(tree, i)} [{i}]" for i in behind))
    planned = copy.copy(build)
    for wanted in to:
        named = sorted(i for i in tree if wanted == i or tree[i]["name"].lower() == wanted.lower())
        if not named:
            raise Fail(f"Passive '{clean(wanted)}' is not in the tree")
        planned.nodes = (build.nodes | set(add)) - set(remove)
        free = [i for i in named if i not in planned.nodes]
        if not free:
            print(f"{clean(wanted)}: you already have it")
            continue
        paths = [path for i in free if (path := path_to(planned, tree, NOTES_DEFAULTS, i))]
        if not paths:
            raise Fail(f"No path to '{clean(wanted)}'")
        path = min(paths, key=len)
        if len(free) > 1:
            print(f"{len(free)} free passives are called {node_name(tree, path[-1])}; using the nearest")
        print(f"Path to {node_name(tree, path[-1])} ({len(path)} point{'s' if len(path) > 1 else ''}):",
              " > ".join(f"{node_name(tree, i)} [{i}]" for i in path))
        for node_id in path:  # a dropped node on the way is simply kept
            (remove.remove if node_id in remove else add.append)(node_id)
    return add, remove


def cmd_simulate(args):
    """Exact result of swapping passive nodes."""
    config = load_config()
    build = current_build()
    tree = load_tree(config)
    add, remove = args.add or [], args.remove or []
    if not (add or remove or args.to or args.drop):
        raise Fail("Give --to and/or --drop with names, or --add and/or --remove with node IDs")
    for node_id in add + remove:
        if node_id not in tree:
            raise Fail(f"Node {clean(node_id)} does not exist")
    wrong = [i for i in remove if i not in build.nodes] + [i for i in add if i in build.nodes]
    if wrong:
        raise Fail(f"Already allocated (--add) or not allocated (--remove): {', '.join(wrong)}")
    add, remove = plan_swap(build, tree, add, remove, args.to or [], args.drop or [])
    broken = disconnected(build, tree, add, remove)
    if broken:
        print("! Would be disconnected:", ", ".join(f"{node_name(tree, i)} [{i}]" for i in sorted(broken)))
    trade = {"name": "swap", "add": [int(i) for i in add], "remove": [int(i) for i in remove]}
    result = run_pob(config, {"mode": "simulate", "trades": [trade]}, skill=args.skill)
    after, before = result["trades"][0]["out"], result["base"]
    print("Remove:", ", ".join(node_name(tree, i) for i in remove) or "-",
          "| Add:", ", ".join(node_name(tree, i) for i in add) or "-",
          f"| point balance {len(remove) - len(add):+d}")
    keys = [(k, label) for k, label, _ in STATS] + [("Str", "Str"), ("Dex", "Dex"), ("Int", "Int")]
    changed = False
    for key, label in keys:
        old, new = before.get(key, 0), after.get(key, 0)
        if abs(new - old) >= 1:
            changed = True
            print(f"  {label}: {fmt(old)} -> {fmt(new)}" + (f" ({change(new, old):+.1f}%)" if old else ""))
    if not changed:
        print("  No measurable change.")
    for name in ("Str", "Dex", "Int"):
        if after.get(name, 0) < after.get("Req" + name, 0):
            print(f"  ! Missing {name}: {fmt(after.get(name, 0))}/{fmt(after['Req' + name])}")


def rows_from_pob(config: dict, options: dict, skill: str | None, folder: Path | None = None,
                  timeout: int = 300) -> list:
    result = run_pob(config, options, skill=skill, folder=folder, timeout=timeout)
    rows = result.get("rows") or []
    if len(rows) < 2:
        raise Fail("Path of Building returned no measurements")
    for row in result.get("errors") or []:
        print("Warning:", re.sub(r"\S*pob_headless\.lua:\d+: ", "", clean(row)))
    return rows


# Where an item goes, by the "Item Class" line of the game.
ITEM_SLOTS = {
    "Rings": ("Ring 1", "Ring 2"), "Amulets": ("Amulet",), "Belts": ("Belt",), "Helmets": ("Helmet",),
    "Body Armours": ("Body Armour",), "Gloves": ("Gloves",), "Boots": ("Boots",),
    "Shields": ("Weapon 2",), "Bucklers": ("Weapon 2",), "Foci": ("Weapon 2",), "Quivers": ("Weapon 2",),
}
WEAPON_CLASSES = ("Wands", "Sceptres", "Staves", "Quarterstaves", "Warstaves", "Bows", "Crossbows", "Spears", "Flails",
                  "Claws", "Daggers", "One Hand Maces", "One Hand Swords", "One Hand Axes",
                  "Two Hand Maces", "Two Hand Swords", "Two Hand Axes", "Talismans")
TWO_HANDED = ("Staves", "Quarterstaves", "Warstaves", "Crossbows", "Two Hand Maces", "Two Hand Swords",
              "Two Hand Axes", "Talismans")


def read_game_item(text: str) -> dict:
    """An item copied in the game with Ctrl+C. PoB reads the text itself; here we only need the basics."""
    text = text.replace("\r", "").strip()
    lines = [line.strip() for line in text.split("\n")]
    kind = next((line[12:] for line in lines[:2] if line.startswith("Item Class: ")), None)
    rarity = next((i for i, line in enumerate(lines[:3]) if line.startswith("Rarity: ")), None)
    if kind is None or rarity is None or "--------" not in lines or len(text) > 20000:
        raise Fail("This is not an item copied from the game: point at the item and press Ctrl+C (English client)")
    if "Unidentified" in lines:
        raise Fail("The item is unidentified; identify it first")
    level = re.search(r"^(?:Requires: )?Level:? (\d+)", text, re.M)
    title = " / ".join(line for line in lines[rarity + 1:lines.index("--------")] if line)
    return {"class": kind, "title": clean(title), "text": text, "level": int(level[1]) if level else 0,
            "anointed": "Allocates " in text}


def item_problems(before: dict, after: dict) -> tuple[list, list]:
    """What the item breaks and what it repairs."""
    worse, better = [], []
    for key, label in (("fire", "Fire"), ("cold", "Cold"), ("light", "Lightning")):
        if after[key] < min(75, before[key]):
            worse.append(f"{label} resistance {before[key]:g}% -> {after[key]:g}%")
        elif before[key] < 75 and after[key] > before[key]:
            better.append(f"{label} resistance {before[key]:g}% -> {after[key]:g}%")
    if after["chaos"] < min(0, before["chaos"]):
        worse.append(f"Chaos resistance {before['chaos']:g}% -> {after['chaos']:g}%")
    for key, label in (("str", "Strength"), ("dex", "Dexterity"), ("int", "Intelligence")):
        old, new = (max(0, row["req_" + key] - row[key]) for row in (before, after))
        if new > old:
            worse.append(f"{label} is {new:g} short ({after[key]:g}/{after['req_' + key]:g})")
        elif new < old:
            better.append(f"{label} is {new:g} short, was {old:g}" if new else f"{label} is enough now")
    if after["spirit_free"] < min(0, before["spirit_free"]):
        worse.append(f"Spirit is {-after['spirit_free']:g} short")
    return worse, better


def short_problems(before: dict, after: dict) -> str:
    text = " ".join(item_problems(before, after)[0])
    return "".join(f"  {mark}" for word, mark in (("resistance", "!res"), ("Strength|Dexterity|Intelligence", "!attr"),
                                                  ("Spirit", "!spirit")) if re.search(word, text))


def item_verdict(dps: float, ehp: float, worse: list) -> str:
    up, down = max(dps, ehp) >= 1, min(dps, ehp) <= -1
    if up and down:
        return f"TRADE-OFF: {dps:+.1f}% DPS for {ehp:+.1f}% EHP"
    if up:
        return "UPGRADE, but fix the problems below" if worse else "UPGRADE"
    if down:
        return "WORSE than what you wear"
    return "ABOUT THE SAME in DPS and EHP"


def cmd_item(args):
    """Is an item copied from the game better than the one you wear?"""
    config = load_config()
    build = current_build()
    item = read_game_item(read_text(args.file, errors="replace") if args.file else read_clipboard())
    slots = (args.slot,) if args.slot else ITEM_SLOTS.get(item["class"])
    if not slots and item["class"] in WEAPON_CLASSES:
        slots = ("Weapon 1",)
    if not slots:
        raise Fail(f"Item class '{clean(item['class'])}' cannot be compared; try --slot")
    off_hand = item_title(build.items.get("Weapon 2") or [])
    two_handed = item["class"] in TWO_HANDED or item["class"] == "Bows" and "Quiver" not in off_hand
    options = {"mode": "items", "items": [
        {"name": slot, "slots": {slot: item["text"]}, "empty": ["Weapon 2"] if two_handed else []} for slot in slots]}
    rows = rows_from_pob(config, options, args.skill)
    base, tested = rows[0], rows[1:-1]
    if not tested:
        raise Fail("Path of Building could not read this item")
    print(item["title"])
    for row in tested:
        print_item_result(row, base, build)
    if item["level"] > build.level:
        print(f"\n! Needs level {item['level']}, you are {build.level}.")
    if item["class"] == "Amulets" and not item["anointed"] and "Allocates " in str(build.items.get("Amulet")):
        print("\n! Your amulet is anointed and this one is not, so the anoint counts against it.")
    if two_handed and off_hand:
        print("\n! Two-handed: tested without your off-hand item.")
    print("\nPoB does not simulate every mod: read the item too.")


def print_item_result(row: dict, base: dict, build: Build) -> None:
    worn = build.items.get(row["name"])
    dps, ehp = change(row["dps"], base["dps"]), change(row["ehp"], base["ehp"])
    worse, better = item_problems(base, row)
    print(f"\n{row['name']}, instead of {clean(item_title(worn)) if worn else 'nothing'}: {item_verdict(dps, ehp, worse)}")
    for key, label in (("dps", "DPS"), ("ehp", "EHP"), ("life", "Life"), ("es", "ES"), ("mana", "Mana"),
                       ("phys", "Max hit phys"), ("regen", "Mana regen/s"), ("spirit", "Spirit")):
        if key in ("dps", "ehp") or abs(row[key] - base[key]) >= 1:
            percent = f" ({change(row[key], base[key]):+.1f}%)" if base[key] else ""
            print(f"  {label}: {fmt(base[key])} -> {fmt(row[key])}{percent}")
    for mark, found in (("!", worse), ("+", better)):
        for line in found:
            print(f"  {mark} {line}")


def cmd_mod(args):
    """Value of each item mod line (or gem level, "gem:Name=20") on the current build."""
    config = load_config()
    current_build()
    rows = rows_from_pob(config, {"mode": "mods", "mods": args.lines}, args.skill)
    base = rows[0]
    print(f"{'Mod':58}{'DPS':>8}{'EHP':>8}{'ES':>8}{'Phys':>8}{'Regen':>7}")
    for row in rows[1:-1]:
        cells = "".join(f"{change(row[k], base[k]):>+7.1f}%" for k in ("dps", "ehp", "es", "phys"))
        unchanged = all(row[k] == base[k] for k in ("dps", "ehp", "es", "phys", "regen", "life", "spirit"))
        note = "   (no effect: check the wording)" if unchanged else ""
        print(f"{clean(row['name'])[:57]:58}{cells}{row['regen'] - base['regen']:>+7.0f}{note}")


def cmd_anoint(args):
    """Try every anointable notable on the current build and rank them."""
    config = load_config()
    build = current_build()
    require_luajit()
    folder = engine(config)
    path = latest_tree_file(folder, "tree.json")
    if not path:
        raise Fail("tree.json not found in the PoB install")
    nodes = json.loads(read_text(path, limit=50 * MB))["nodes"]
    notables = {n["name"]: n for i, n in nodes.items()
                if n.get("recipe") and not n.get("ascendancyName") and i not in build.nodes}
    names = list(notables)
    costs = anoint_costs(market(config["league"], args.refresh)[0], notables) if args.prices else {}
    workers = max(1, min(4, (os.cpu_count() or 2) // 2))

    def measure(part):
        rows = rows_from_pob(config, {"mode": "mods", "mods": ["Allocates " + n for n in part]},
                             args.skill, folder=folder, timeout=900)
        if len(rows) != len(part) + 2:
            raise Fail("Path of Building skipped some anoints")
        first, last = rows[0], rows[-1]
        if any(abs(first[k] - last[k]) > 1e-6 * max(1, abs(first[k])) for k in first if k != "name"):
            raise Fail("The base build drifted during the test; results discarded")
        return rows

    with ThreadPoolExecutor(workers) as pool:
        groups = list(pool.map(measure, [names[i::workers] for i in range(workers) if names[i::workers]]))
    print_anoints(groups[0][0], [row for rows in groups for row in rows[1:-1]], notables, args, costs)


def anoint_costs(rows: dict, notables: dict) -> dict:
    """{notable: Chaos for its three emotions}, without the notables that have an unknown price."""
    emotion = re.compile(r"(?:(?:Diluted|Concentrated|Potent) )?Liquid (\w+)")
    prices = {m[1]: row[1] * row[2] for row in rows.values() if (m := emotion.fullmatch(row[0])) and row[1] > 0}
    return {name: sum(prices[e] for e in node["recipe"]) for name, node in notables.items()
            if all(e in prices for e in node["recipe"])}


def print_value(base: dict, rows: list, costs: dict, limit: int) -> None:
    """The cheapest way to each level of gain: every line is better than all cheaper ones."""
    for title, key in (("DPS", "dps"), ("EHP", "ehp")):
        best, steps = 0.0, []
        for row in sorted(rows, key=lambda r: (costs.get(r["name"], math.inf), -r[key])):
            gain = change(row[key], base[key])
            if row["name"] in costs and gain >= best + 0.5:
                best = gain
                steps.append((gain, costs[row["name"]], row["name"]))
        if steps:
            print(f"\nBEST {title} FOR THE PRICE (each line beats everything cheaper):")
        for gain, cost, name in steps[-limit:]:
            print(f"  {cost:>8.1f}c  {gain:+6.1f}%  {clean(name)}")


def print_anoints(base: dict, rows: list, notables: dict, args, costs: dict) -> None:
    def describe(row):
        return notables[row["name"].removeprefix("Allocates ")]

    print(f"{len(rows)} notables tested")
    if args.prices:
        print_value(base, [{**row, "name": describe(row)["name"]} for row in rows], costs, args.limit)
    for title, key in (("DPS", "dps"), ("EHP", "ehp"), ("ES", "es"), ("PHYSICAL MAX HIT", "phys"),
                       ("STUN THRESHOLD", "stun"), ("MANA REGEN", "regen"), ("ES RECHARGE", "recharge"),
                       ("SPIRIT", "spirit")):
        best = [r for r in sorted(rows, key=lambda r: -change(r[key], base[key]))[:args.limit]
                if change(r[key], base[key]) >= 0.05]
        if best:
            print(f"\n{title}:")
        for row in best:
            node = describe(row)
            cost = f"{costs[node['name']]:>7.1f}c" if node["name"] in costs else "      ?c"
            print(f"  {change(row[key], base[key]):+6.1f}%{cost if args.prices else ''}  (DPS {change(row['dps'], base['dps']):+.1f} "
                  f"EHP {change(row['ehp'], base['ehp']):+.1f} ES {change(row['es'], base['es']):+.1f})  "
                  f"{clean(node['name'])} [{'+'.join(node['recipe'])}] :: {clean('; '.join(node['stats']))[:170]}")
    if args.show_unmeasured:
        print("\nNO MEASURED EFFECT (judge by the text):")
        keys = ("dps", "ehp", "es", "phys", "stun", "regen", "recharge", "spirit")
        for row in rows:
            if all(abs(change(row[k], base[k])) < 0.05 for k in keys):
                node = describe(row)
                print(f"  {clean(node['name'])} :: {clean('; '.join(node['stats']))}")


def cmd_gem(args):
    """Try a support gem in place of each current support of a skill."""
    config = load_config()
    build = current_build()
    replaced = args.replace or build.links.get(args.skill_name)
    if not replaced:
        raise Fail(f"Skill '{clean(args.skill_name)}' is not in the build or has no supports")
    swaps = [{"group": args.skill_name, "remove": old, "add": args.support} for old in replaced]
    rows = rows_from_pob(config, {"mode": "gems", "gems": swaps}, args.skill or args.skill_name)
    base = rows[0]
    print(f"{'Swap':60}{'DPS':>12}{'EHP':>10}{'Mana/s':>9}")
    for row in rows[:-1]:
        print(f"{clean(row['name'])[:59]:60}{fmt(row['dps']):>12}{change(row['dps'], base['dps']):>+7.1f}% "
              f"EHP {change(row['ehp'], base['ehp']):+.1f}%  cost {row['cost']:.0f}/s")


# ---------- clipboard ----------
CLIPBOARD_COMMANDS = (
    ("wl-paste", "-n", "-t", "text"),
    ("xclip", "-selection", "clipboard", "-o"),
    ("xsel", "--clipboard", "--output"),
    ("pbpaste",),
    ("powershell", "-NoProfile", "-NonInteractive", "-Command",
     "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"),
)


def read_clipboard() -> str:
    """Text from the clipboard using whichever tool this system has, then tkinter."""
    for command in CLIPBOARD_COMMANDS:
        program = shutil.which(command[0])
        if not program:
            continue
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            run = subprocess.run([program, *command[1:]], capture_output=True, timeout=10)
            if run.returncode == 0:
                return run.stdout[:MAX_CODE_BYTES + 1].decode("utf-8", "replace")
    try:
        import tkinter
        window = tkinter.Tk()
        window.withdraw()
        try:
            return window.clipboard_get()[:MAX_CODE_BYTES + 1]
        finally:
            window.destroy()
    except Exception:
        raise Fail("Cannot read the clipboard; install wl-clipboard or xclip, or pass a file") from None


# ---------- spy: what other builds use that yours does not ----------
def mod_shapes(build: Build) -> set:
    """Item mod lines with numbers blanked, so different rolls compare equal."""
    shapes = set()
    for lines in build.items.values():
        start = next((i for i, line in enumerate(lines) if line.startswith("Implicits:")), None)
        if start is None:
            continue
        for line in lines[start + 1:]:
            text = re.sub(r"\{[^}]*\}", "", line).strip()
            if text and text not in ("Corrupted", "Sanctified", "Mirrored"):
                shapes.add(re.sub(r"[-+]?\(?\d+(\.\d+)?(-\d+(\.\d+)?\))?", "#", text))
    return shapes


def add_build(builds: list, text: str) -> None:
    """Keep a copied build if it parses and is new. Never reads files or URLs from the clipboard."""
    try:
        xml_text = parse_build_text(text)
    except Fail:
        return
    if xml_text in builds:
        return
    builds.append(xml_text)
    build = Build(xml_text)
    print(f"{len(builds)}. L{build.level} | DPS {fmt(build.dps())} | EHP {fmt(build.stats.get('TotalEHP', 0))} "
          f"| ES {fmt(build.stats.get('EnergyShield', 0))}", flush=True)


def watch_clipboard(builds: list) -> None:
    print("Copy PoB codes one at a time. Press Ctrl+C here to compare.")
    seen = None
    try:
        while True:
            text = read_clipboard()
            if text != seen:
                seen = text
                if len(text) > 200:
                    add_build(builds, text)
            time.sleep(1)
    except KeyboardInterrupt:
        print()


def collect_builds(args, folder: Path) -> list:
    builds = []
    if args.files:
        for name in args.files:
            builds_before = len(builds)
            text = read_build(name)
            add_build(builds, text)
            if len(builds) == builds_before:
                print(f"Skipped duplicate: {clean(name)[:60]}")
    elif args.saved:
        for path in sorted(folder.glob("*.xml")):
            add_build(builds, read_text(path))
    else:
        watch_clipboard(builds)
    if not builds:
        raise Fail("No builds read")
    return builds


def cmd_spy(args):
    config = load_config()
    mine = current_build()
    folder = BUILDS / "top"
    texts = collect_builds(args, folder)
    if not args.saved:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        for index, text in enumerate(texts, 1):
            write_atomic(folder / f"{stamp}-{index:02}.xml", text)
    report_spy(mine, [Build(text) for text in texts], try_load_tree(config))


def report_spy(mine: Build, others: list, tree: dict) -> None:
    total = len(others)
    print(f"\nSUPPORTS (* = you do not use it; {total} build(s))")
    for skill, supports in mine.links.items():
        counts = collections.Counter(s for b in others for s in set(b.links.get(skill, [])))
        if counts:
            row = ", ".join(f"{'' if s in supports else '*'}{s} {c}" for s, c in counts.most_common(8))
            print(f"  {skill}: {row}")
    print("\nITEM MODS YOU DO NOT HAVE (in at least half)")
    have = mod_shapes(mine)
    for shape, count in collections.Counter(s for b in others for s in mod_shapes(b)).most_common():
        if count >= total / 2 and shape not in have:
            print(f"  {count}/{total} {shape}")
    print("\nPASSIVES YOU DO NOT HAVE (in at least half)")
    for node_id, count in collections.Counter(i for b in others for i in b.nodes).most_common():
        if count >= total / 2 and node_id not in mine.nodes and node_id in tree:
            if tree[node_id]["stats"] and tree[node_id]["name"] != "Attribute":
                print(f"  {count}/{total} {node_name(tree, node_id)} [{node_id}]: {node_text(tree, node_id)}")
    print("\nMeasure each one with: mod, gem or simulate.")


# ---------- list: simulate items copied from the trade site ----------
CATALYSTS = {"Sibilant": (r"Level of all Spell|Spell Damage|Cast Speed", "{tags:caster,gem}")}


def parse_trade_list(text: str, catalyst: str | None = None, quality: int = 40) -> list:
    """Items from a copied (English) trade results page, as PoB item text."""
    items = []
    for block in re.split(r"\n(?=~b/o|~price)", text.replace("\r", "")):
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if lines and lines[0].startswith("~"):
            listed = next((i for i, line in enumerate(lines) if " listed " in line), None)
            if items:
                items[-1]["price"] = clean(re.sub(r"^~\S+ ", "", lines[0]))
                if listed is not None:
                    items[-1]["seller"] = clean(lines[listed].split(" listed ")[0])
                    lines = lines[listed + 1:]
        item = parse_trade_item([line for line in lines if line != "socket"], catalyst, quality)
        if item:
            items.append(item)
    return items


def parse_trade_item(lines: list, catalyst: str | None, catalyst_quality: int) -> dict | None:
    level = next((i for i, line in enumerate(lines) if line.startswith("Item Level:")), None)
    if level is None:
        return None
    header = level
    while header and ":" in lines[header - 1]:
        header -= 1
    if header < 3:
        return None
    name, base = lines[header - 3], lines[header - 2]
    found = (re.search(r"\+(\d+)%", line) for line in lines[header:level] if line.startswith("Quality:"))
    quality = next((m[1] for m in found if m), "0")
    requires = next((i for i, line in enumerate(lines) if line.startswith("Requires")), level)
    mods = [line for line in lines[requires + 1:]
            if line not in ("Corrupted", "Sanctified", "Mirrored")
            and "total Resistance" not in line and not line.startswith("Grants Skill")]
    extra = [f"Quality: {quality}"]
    if catalyst:
        extra = [f"Catalyst: {catalyst}", f"CatalystQuality: {catalyst_quality}"]
        if catalyst in CATALYSTS:
            pattern, tags = CATALYSTS[catalyst]
            mods = [tags + m if re.search(pattern, m) else m for m in mods]
    text = "\n".join(["Rarity: RARE", name, base, *extra, "Implicits: 0", *mods])
    return {"name": clean(name), "price": "?", "seller": "", "text": text}


def cmd_list(args):
    config = load_config()
    current_build()
    text = read_text(args.file, errors="replace") if args.file else read_clipboard()
    if args.catalyst and args.catalyst not in CATALYSTS:
        print(f"Note: tag scaling is only modelled for {', '.join(CATALYSTS)}; verify in PoB.")
    if text.lstrip().startswith("Item Class:"):
        raise Fail("This is one item copied in the game; use: item")
    items = parse_trade_list(text, args.catalyst, args.quality)
    if not items:
        raise Fail("No items found: copy the whole trade results page (Ctrl+A, Ctrl+C)")
    options = {"mode": "items",
               "items": [{"name": str(i), "slots": {args.slot: item["text"]}} for i, item in enumerate(items)]}
    rows = rows_from_pob(config, options, args.skill)
    base = rows[0]
    found = [(row, items[int(row["name"])]) for row in rows[1:-1]]
    if args.sort == "dps":  # about the same DPS: the sturdier one first
        found.sort(key=lambda pair: (-round(change(pair[0]["dps"], base["dps"])), -pair[0]["ehp"]))
    else:
        found.sort(key=lambda pair: (-pair[0][args.sort], -pair[0]["dps"]))
    print(f"Current: DPS {fmt(base['dps'])} | EHP {fmt(base['ehp'])} | ES {fmt(base['es'])} "
          f"| free Spirit {base['spirit_free']:g} | {len(found)} items read")
    print(f"{'Item':22}{'Price':>11}{'DPS':>16}{'EHP':>16}{'ES':>7}{'Mana/s':>7}{'Spirit':>7}  Fire/Cold/Ltng/Chaos")
    for row, item in found[:args.limit]:
        print(f"{item['name'][:21]:22}{item['price'][:10]:>11}{fmt(row['dps']):>9}{change(row['dps'], base['dps']):>+6.1f}%"
              f"{fmt(row['ehp']):>9}{change(row['ehp'], base['ehp']):>+6.1f}%{row['es']:>7.0f}"
              f"{row['regen'] - row['cost']:>+7.0f}{row['spirit_free']:>7.0f}  "
              f"{row['fire']:g}/{row['cold']:g}/{row['light']:g}/{row['chaos']:g}  {item['seller']}{short_problems(base, row)}")
    if any(short_problems(base, row) for row, _ in found[:args.limit]):
        print("!res, !attr, !spirit: this item leaves you short of resistance, attributes or Spirit.")


# ---------- local knowledge base ----------
def cmd_db(args):
    import base
    config = load_config()
    pob = find_pob_dir(config)
    if pob:
        require_luajit()
    else:
        print("Path of Building not found: only downloaded pages will be indexed.")
    try:
        if not args.index_only:
            base.download(BASE, TOOLS / "base_pages.txt", args.force)
        base.index(BASE, pob, try_load_tree(config) if pob else {}, TOOLS / "base_dump.lua")
    except base.BaseError as error:
        raise Fail(str(error)) from None


def cmd_search(args):
    import base
    try:
        results = base.search(BASE, " ".join(args.term), args.type, args.limit)
    except base.BaseError as error:
        raise Fail(str(error)) from None
    for kind, title, text, source in results:
        print(f"[{clean(kind)}] {clean(title)}")
        for line in text[:900].splitlines():
            print("  " + clean(line))
        print(f"  ({clean(source)})\n")
    if not results:
        print("Nothing found. Use English terms, as written in the game.")


# ---------- setup wizard ----------
def ask(label: str, default: str, interactive: bool) -> str:
    if not interactive:
        return default
    try:
        answer = input(f"{label} [{default}]: ").strip()
    except EOFError:
        return default
    return answer or default


def cmd_init(args):
    """Create tools/config.json and tools/dicas.json, keeping what is already there."""
    config = copy.deepcopy(DEFAULTS)
    if CONFIG_FILE.exists():
        config.update(read_json_object(CONFIG_FILE))
    interactive = not args.yes
    if not config["pob_dir"]:
        found = next((p for p in pob_candidates() if is_pob_dir(p)), None)
        config["pob_dir"] = str(found) if found else ""
    if not config["game_builds_dir"]:
        found = next((p for p in game_builds_candidates() if p.is_dir()), None)
        config["game_builds_dir"] = str(found) if found else ""
    for key, label, given in (
            ("league", "League", args.league),
            ("character", "Character name (only for `sync`, may be blank)", args.character),
            ("main_skill", "Main skill (blank = as saved in the build)", args.main_skill),
            ("pob_dir", "Path of Building 2 folder (blank if not installed)", args.pob_dir),
            ("game_builds_dir", "Game BuildPlanner folder (blank to skip)", args.game_dir)):
        config[key] = given if given is not None else ask(label, config[key], interactive)
    check_types(config, DEFAULTS, CONFIG_FILE.name)
    write_atomic(CONFIG_FILE, json.dumps(config, indent=2) + "\n")
    print(f"Wrote {CONFIG_FILE.name}")
    if not NOTES_FILE.exists():
        write_atomic(NOTES_FILE, json.dumps(NOTES_DEFAULTS, indent=2) + "\n")
        print(f"Wrote {NOTES_FILE.name}")
    if config["pob_dir"] and not is_pob_dir(expand(config["pob_dir"])):
        print("Warning: that folder does not look like a Path of Building 2 install.")
    if not shutil.which("luajit"):
        print("Note: LuaJIT not found; PoB simulations and `db` need it.")
    print("Next: `import <pobb.in link>` (no login needed) or `sync`.")


def install_hint(program: str) -> str:
    """One line on how to get a program on this system."""
    if sys.platform == "win32":
        return {"luajit": "with Scoop: scoop install luajit. Then open a new window"}.get(program, "")
    if sys.platform == "darwin":
        return f"brew install {program}"
    return f"install the package {program} (Arch: pacman -S, Debian and Ubuntu: apt install, Fedora: dnf install)"


def doctor_checks(config: dict):
    """Yields (state, what, how to fix it). States: OK, MISSING (blocks something), optional."""
    yield "OK", f"Python {sys.version.split()[0]}", ""
    if CONFIG_FILE.exists():
        yield "OK", f"Settings, league: {clean(config['league'])}", ""
    else:
        yield "optional", f"No settings yet, using league {clean(config['league'])}", "run: init"
    luajit, pob = shutil.which("luajit"), find_pob_dir(config)
    yield ("OK", "LuaJIT", "") if luajit else ("MISSING", "LuaJIT, for simulations", install_hint("luajit"))
    if pob:
        yield "OK", f"Path of Building 2, version {clean(pob_version(pob))}", ""
    elif config["pob_dir"]:
        yield "MISSING", "Path of Building 2: the folder in your settings has no HeadlessWrapper.lua and Modules", \
              "see docs/troubleshooting.md"
    else:
        yield "MISSING", "Path of Building 2, for simulations", f"install it from {POB_PROJECT}, then run: init"
    if luajit and pob:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                example = Path(tmp) / "example.xml"
                example.write_text(read_build(str(ROOT / "examples/example-build.txt")), encoding="utf-8")
                plain = {**config, "main_skill": "", "pob_config": {}}
                rows = run_pob(plain, {"mode": "mods", "mods": ["+50 to maximum Life"]}, source=example)["rows"]
            if rows[1]["life"] <= rows[0]["life"]:
                raise Fail("the result makes no sense")
            yield "OK", "Test simulation with the example build", ""
        except (Fail, OSError, KeyError, IndexError) as error:
            yield "MISSING", f"Test simulation failed: {clean(error)}", "see docs/troubleshooting.md"
    if sys.platform.startswith("linux") and not any(shutil.which(c[0]) for c in CLIPBOARD_COMMANDS[:3]):
        yield "optional", "Clipboard reader, for item, list and spy", \
              install_hint("wl-clipboard" if os.environ.get("WAYLAND_DISPLAY") else "xclip")
    if (BASE / "poe2.sqlite").is_file():
        yield "OK", "Search database", ""
    else:
        yield "optional", "Search database, for search", "run: db (a few minutes)"
    if config["game_builds_dir"] and expand(config["game_builds_dir"]).is_dir():
        yield "OK", "In-game Build Planner folder", ""
    else:
        yield "optional", "In-game Build Planner folder not set", "run: init"
    if CURRENT.exists():
        build = current_build()
        yield "OK", f"Your build: {clean(build.class_name)} L{build.level}", ""
    else:
        yield "optional", "No build loaded", "run: import https://pobb.in/YOUR-LINK"


def cmd_doctor(_args):
    """Check the installation and say how to fix what is missing."""
    missing = 0
    for state, what, fix in doctor_checks(load_config()):
        missing += state == "MISSING"
        print(f"[{state}]".ljust(11) + what + (f"\n{'':11}-> {fix}" if fix else ""), flush=True)
    if missing:
        print("\nPrices, trade links, flips and import work. Fix the MISSING lines to simulate changes.")
    else:
        print("\nReady: everything needed for simulations works.")


# ---------- command line ----------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="poe2", description="Local Path of Exile 2 helper")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def command(name, handler, help_text):
        sub = commands.add_parser(name, help=help_text, description=help_text)
        sub.set_defaults(handler=handler)
        return sub

    p = command("init", cmd_init, "create the local config files")
    p.add_argument("--yes", action="store_true", help="accept detected values without asking")
    for flag in ("--league", "--character", "--main-skill", "--pob-dir", "--game-dir"):
        p.add_argument(flag)
    command("doctor", cmd_doctor, "check the installation and say what to fix")
    p = command("sync", cmd_sync, "download your character (uses your PoB login), recalculate, compare")
    p.add_argument("--offline", action="store_true", help="reuse the last download or import")
    p.add_argument("--no-game", action="store_true", help="do not write the Build Planner file")
    p = command("import", cmd_import, "use a pobb.in link, PoB code or XML file as the current build")
    p.add_argument("build")
    p.add_argument("--no-recalc", action="store_true", help="do not run PoB")
    p.add_argument("--no-game", action="store_true", help="do not write the Build Planner file")
    command("status", cmd_status, "stats and alerts of the current build")
    p = command("compare", cmd_compare, "differences between two builds (second defaults to current)")
    p.add_argument("first")
    p.add_argument("second", nargs="?")
    p = command("decode", cmd_decode, "pobb.in link or PoB code to XML")
    p.add_argument("build")
    p.add_argument("output", nargs="?")
    p = command("prices", cmd_prices, "poe.ninja prices (favourites by default)")
    p.add_argument("query", nargs="?")
    p.add_argument("--refresh", action="store_true", help="download again, even if younger than 15 minutes")
    p = command("candidates", cmd_candidates, "liquid, stable items to check for currency flips")
    p.add_argument("--min", type=float, default=1.5)
    p.add_argument("--max", type=float, default=30)
    p.add_argument("--volume", type=float, default=100)
    p.add_argument("--max-change", type=float, default=40, help="largest 7 day change in percent")
    p.add_argument("--refresh", action="store_true", help="download again, even if younger than 15 minutes")
    p.add_argument("-n", "--limit", type=int, default=30)
    p = command("exchange", cmd_exchange, "profit and Gold of a currency exchange flip (prices in Chaos)")
    p.add_argument("buy", type=float)
    p.add_argument("sell", type=float)
    p.add_argument("--qty", type=int)
    p.add_argument("--gold", type=float, help="Gold available")
    p.add_argument("--chaos", type=float, help="Chaos available")
    p.add_argument("--item", help="name of the item, to look up its Gold fee (needs db)")
    p.add_argument("--gold-per-item", type=int, help="Gold fee of the item bought")
    p = command("flip", cmd_flip, "record buys and sells and show the profit")
    p.add_argument("action", choices=["buy", "sell", "summary"])
    p.add_argument("qty", type=int, nargs="?")
    p.add_argument("chaos", type=float, nargs="?", help="total Chaos paid or received")
    p.add_argument("--item", default="item")
    add_trade_parser(command("trade", cmd_trade, "build a trade site search link"))
    add_simulation_parsers(command)
    p = command("db", cmd_db, "download and index the local knowledge base")
    p.add_argument("--index-only", action="store_true")
    p.add_argument("--force", action="store_true", help="download pages again")
    p = command("search", cmd_search, "search the knowledge base (English terms)")
    p.add_argument("term", nargs="+")
    p.add_argument("--type")
    p.add_argument("-n", "--limit", type=int, default=8)
    return parser


def add_trade_parser(p) -> None:
    p.add_argument("preset", nargs="?")
    p.add_argument("--cat", help="category, e.g. accessory.ring")
    p.add_argument("--stat", action="append", help="name=min, repeatable")
    p.add_argument("--any", action="append", help="at least one of these, repeatable")
    p.add_argument("--es", type=int, help="minimum total ES of the item")
    p.add_argument("--max", type=float, help="maximum price")
    p.add_argument("--currency", help="price currency, e.g. chaos or divine")
    p.add_argument("--clean", action="store_true", help="not corrupted")
    p.add_argument("--live", action="store_true", help="live search link")
    p.add_argument("--open", action="store_true", help="open in the browser")
    p.add_argument("--anoint", action="append", help="allocated notable, repeatable")
    p.add_argument("--base", help="item base, e.g. 'Twisted Amulet'")
    p.add_argument("--rarity", choices=["normal", "magic", "rare", "unique"])
    p.add_argument("--gem", help="skill gem name")
    p.add_argument("--level", type=int, default=21, help="minimum gem level")
    p.add_argument("--sockets", type=int, default=5, help="minimum gem sockets")


def add_simulation_parsers(command) -> None:
    p = command("passives", cmd_passives, "rank passives by testing them in PoB")
    p.add_argument("--max", type=int, default=5, help="largest path length")
    p.add_argument("--skill")
    p.add_argument("-n", "--limit", type=int, default=12)
    p = command("simulate", cmd_simulate, "test a swap of passives")
    p.add_argument("--to", nargs="+", metavar="NAME", help="take these passives (name or ID) with the path to them")
    p.add_argument("--drop", nargs="+", metavar="NAME", help="give up these (name or ID) and all behind them")
    p.add_argument("--remove", nargs="+", metavar="ID", help="remove exactly these node IDs")
    p.add_argument("--add", nargs="+", metavar="ID", help="add exactly these node IDs")
    p.add_argument("--skill")
    p = command("spy", cmd_spy, "compare your build with other PoB codes (clipboard or files)")
    p.add_argument("files", nargs="*")
    p.add_argument("--saved", action="store_true", help="reuse the builds in builds/top")
    p = command("list", cmd_list, "simulate every item of a copied trade results page")
    p.add_argument("file", nargs="?")
    p.add_argument("--slot", required=True, help="Amulet, Gloves, Ring 1, Weapon 1...")
    p.add_argument("--sort", choices=["dps", "ehp", "es", "life"], default="dps")
    p.add_argument("--catalyst", help="e.g. Sibilant")
    p.add_argument("--quality", type=int, default=40, help="catalyst quality")
    p.add_argument("--skill", help="skill whose DPS is measured")
    p.add_argument("-n", "--limit", type=int, default=20)
    p = command("item", cmd_item, "is an item copied from the game (Ctrl+C) better than yours?")
    p.add_argument("file", nargs="?", help="file with the item text (default: clipboard)")
    p.add_argument("--slot", help="only this slot, e.g. 'Ring 2' or 'Weapon 2'")
    p.add_argument("--skill", help="skill whose DPS is measured")
    p = command("mod", cmd_mod, "value of item mod lines on the current build")
    p.add_argument("lines", nargs="+")
    p.add_argument("--skill", help="skill whose DPS is measured")
    p = command("anoint", cmd_anoint, "try every anoint on the current build")
    p.add_argument("-n", "--limit", type=int, default=10)
    p.add_argument("--skill", help="skill whose DPS is measured")
    p.add_argument("--prices", action="store_true", help="show what the emotions cost (poe.ninja)")
    p.add_argument("--refresh", action="store_true", help="with --prices: download prices again")
    p.add_argument("--show-unmeasured", action="store_true", help="list notables PoB cannot measure")
    p = command("gem", cmd_gem, "try a support in place of each current support of a skill")
    p.add_argument("skill_name")
    p.add_argument("support")
    p.add_argument("--replace", nargs="+", help="only replace these supports")
    p.add_argument("--skill", help="skill whose DPS is measured")


def main(argv: list | None = None) -> int:
    with contextlib.suppress(AttributeError, ValueError):
        sys.stdout.reconfigure(errors="replace")
    args = build_parser().parse_args(argv)
    try:
        args.handler(args)
    except Fail as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    except Exception as error:  # last resort: one line, unless debugging
        if os.environ.get("POE2_DEBUG"):
            raise
        print(f"Error: {type(error).__name__}: {clean(error)[:300]} (set POE2_DEBUG=1 for details)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
