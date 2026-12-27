"""Tests for poe2helper. Standard library only, no network.

    python -m unittest discover -s tests -v

Set POE2HELPER_TEST_POB to a Path of Building 2 install to also test the headless engine
(program files are copied to a temporary cache; its userdata is never read).
"""
import base64
import contextlib
import csv
import gzip
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zlib
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
sys.dont_write_bytecode = True
sys.path.insert(0, str(TOOLS))

import base  # noqa: E402
import poe2  # noqa: E402


def sample_xml(level=20, support="Controlled Destruction", nodes=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<PathOfBuilding2>
<Build level="{level}" targetVersion="0_1" className="Witch" ascendClassName="None" mainSocketGroup="1">
<PlayerStat stat="Life" value="{level * 20}"/><PlayerStat stat="FireResist" value="10"/>
</Build>
<Tree activeSpec="1"><Spec treeVersion="1_0" classId="1" ascendClassId="0" nodes="{nodes}"></Spec></Tree>
<Skills activeSkillSet="1"><SkillSet id="1"><Skill enabled="true" mainActiveSkill="1">
<Gem nameSpec="Essence Drain" level="10" quality="0" enabled="true" count="1"/>
<Gem nameSpec="{support}" level="1" quality="0" enabled="true" count="1"/>
</Skill></SkillSet></Skills>
<Items activeItemSet="1"><ItemSet id="1"></ItemSet></Items>
<Config/>
</PathOfBuilding2>
"""


def pob_code(xml_text):
    return base64.urlsafe_b64encode(zlib.compress(xml_text.encode())).decode()


class Sandbox:
    """A throwaway copy of tools/ with its own HOME, so nothing on this machine is read or written."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        shutil.copytree(TOOLS, self.root / "tools",
                        ignore=shutil.ignore_patterns("__pycache__", "config.json", "dicas.json"))
        home = self.root / "home"
        home.mkdir()
        self.env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONDONTWRITEBYTECODE": "1",
                    "XDG_CACHE_HOME": str(home / "cache"), "XDG_DATA_HOME": str(home / "data"),
                    "APPDATA": str(home / "appdata"), "LOCALAPPDATA": str(home / "local"),
                    "PROGRAMDATA": str(home / "programdata")}
        self.env.pop("POE2_DEBUG", None)

    def run(self, *args, **env):
        return subprocess.run([sys.executable, str(self.root / "tools/poe2.py"), *args], env={**self.env, **env},
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)

    def file(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return str(path)

    def close(self):
        self._tmp.cleanup()


class CliTest(unittest.TestCase):
    def setUp(self):
        self.box = Sandbox()
        self.addCleanup(self.box.close)

    def ok(self, *args):
        result = self.box.run(*args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def fails(self, *args, message="", **env):
        result = self.box.run(*args, **env)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1, result.stderr)
        self.assertIn(message, result.stderr)


class OfflineCommands(CliTest):
    def test_help(self):
        self.assertIn("simulate", self.ok("--help"))

    def test_decode_code_to_xml(self):
        self.ok("decode", pob_code(sample_xml()), str(self.box.root / "out.xml"))
        self.assertIn("PathOfBuilding2", (self.box.root / "out.xml").read_text())

    def test_compare_xml_with_code(self):
        first = self.box.file("a.xml", sample_xml())
        output = self.ok("compare", first, pob_code(sample_xml(level=22, support="Decay")))
        self.assertIn("Level: 20 -> 22", output)
        self.assertIn("+ gem Decay", output)
        self.assertIn("Life: 400 -> 440", output)

    def test_import_and_status_without_pob(self):
        self.assertIn("without recalculation", self.ok("import", self.box.file("a.xml", sample_xml())))
        output = self.ok("status")
        self.assertIn("Witch L20", output)
        self.assertIn("Life 400", output)
        self.assertTrue((self.box.root / "builds/current.xml").is_file())
        if os.name == "posix":
            self.assertEqual((self.box.root / "builds/current.xml").stat().st_mode & 0o777, 0o600)

    def test_exchange(self):
        output = self.ok("exchange", "15", "19", "--chaos", "90", "--gold", "500000")
        self.assertIn("6 unit(s): pay 90c", output)
        self.assertIn("Profit +24c (+27%)", output)
        self.assertIn("Spread below 15%", self.ok("exchange", "100", "101"))
        self.fails("exchange", "0", "5", message="positive")

    def test_flip_ledger(self):
        self.ok("flip", "buy", "8", "16", "--item", "Thing")
        output = self.ok("flip", "sell", "10", "40", "--item", "Thing")
        self.assertIn("profit +16.0c | stock 0", output)
        self.assertIn("2 sold without a recorded buy", output)
        with (self.box.root / "vault/currency-flips.csv").open(newline="") as handle:
            self.assertEqual([row["action"] for row in csv.DictReader(handle)], ["buy", "sell"])
        self.assertTrue((self.box.root / "vault/Currency-Flips-Auto.md").is_file())
        self.fails("flip", "buy", "-1", "5", message="Usage")

    def decode_url(self, url):
        encoded = url.strip().removesuffix("/live").rsplit("/", 1)[1]
        return json.loads(gzip.decompress(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4))))

    def test_trade_url_roundtrip(self):
        url = self.ok("trade", "--cat", "accessory.ring", "--stat", "chaos=20", "--stat", "total_res=60",
                      "--max", "5", "--currency", "divine", "--clean", "--live")
        self.assertTrue(url.strip().endswith("/live"))
        query = self.decode_url(url)
        self.assertEqual(query["status"], {"option": "securable"})
        self.assertEqual([f["id"] for f in query["stats"][0]["filters"]],
                         ["explicit.stat_2923486259", "pseudo.pseudo_total_resistance"])
        self.assertEqual(query["filters"]["trade_filters"]["filters"]["price"], {"max": 5.0, "option": "divine"})
        self.assertEqual(query["filters"]["misc_filters"]["filters"]["corrupted"], {"option": "false"})

    def test_trade_gem_and_bad_stat(self):
        query = self.decode_url(self.ok("trade", "--gem", "Essence Drain"))
        self.assertEqual(query["type"], "Essence Drain")
        self.assertEqual(query["filters"]["misc_filters"]["filters"]["gem_level"], {"min": 21})
        self.fails("trade", "--stat", "nonsense=1", message="Unknown stat")
        self.fails("trade", "--stat", "es=abc", message="number")
        self.fails("trade", message="Give a preset")

    def test_search_uses_local_index(self):
        self.fails("search", "decay", message="run `db` first")
        self.box.file("base/pages/Some_Page.txt", "Source: https://poe2db.tw/us/Some_Page (today)\nDecay lasts\n")
        self.ok("db", "--index-only")
        self.assertIn("Decay lasts", self.ok("search", "decay"))
        self.assertIn("Nothing found", self.ok("search", 'zzz"; drop'))


class FriendlyErrors(CliTest):
    def test_missing_pieces_give_one_line(self):
        self.fails("status", message="No build yet")
        self.fails("sync", message="")
        self.fails("sync", message="LuaJIT", PATH=str(self.box.root))
        self.ok("import", self.box.file("a.xml", sample_xml()))
        self.fails("mod", "+10 to maximum Life", message="", PATH=str(self.box.root))
        self.fails("simulate", "--add", "1", message="Passive tree data not found")

    def test_broken_config(self):
        self.box.file("tools/config.json", "{not json")
        self.fails("exchange", "1", "2", message="not valid JSON")
        self.box.file("tools/config.json", '{"campaign_points": "24"}')
        self.fails("exchange", "1", "2", message="campaign_points")

    def test_build_file_cannot_leave_the_game_folder(self):
        for name in ("../x.build", "a/b.build", "a\\b.build", ".."):
            self.box.file("tools/config.json", json.dumps({"build_file": name}))
            self.fails("exchange", "1", "2", message="plain file name")


class InitWizard(CliTest):
    def test_writes_private_files_and_keeps_values(self):
        self.ok("init", "--yes", "--league", "Test League", "--main-skill", "Decay")
        config = self.box.root / "tools/config.json"
        self.assertEqual(json.loads(config.read_text())["league"], "Test League")
        if os.name == "posix":
            self.assertEqual(config.stat().st_mode & 0o777, 0o600)
        self.ok("init", "--yes")
        self.assertEqual(json.loads(config.read_text())["main_skill"], "Decay")
        self.assertTrue((self.box.root / "tools/dicas.json").is_file())


class UntrustedInput(unittest.TestCase):
    def test_dtd_is_refused(self):
        bomb = ('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;">]>'
                "<PathOfBuilding2>&b;</PathOfBuilding2>")
        for text in (bomb, pob_code(bomb)):
            with self.assertRaisesRegex(poe2.Fail, "DOCTYPE"):
                poe2.parse_build_text(text)

    def test_other_xml_and_garbage(self):
        for text in ("<PathOfBuilding/>", "<PathOfBuilding2>", "not a build!", pob_code("plain text")):
            with self.assertRaises(poe2.Fail):
                poe2.parse_build_text(text)

    def test_decompression_is_bounded(self):
        code = pob_code("<PathOfBuilding2>" + " " * (poe2.MAX_XML_BYTES + 100))
        with self.assertRaisesRegex(poe2.Fail, "too large"):
            poe2.decode_code(code)

    def test_only_pobb_in_is_fetched(self):
        with mock.patch.object(poe2, "http", return_value=(200, pob_code(sample_xml()).encode())) as http:
            poe2.read_build("https://pobb.in/abc_-1")
            poe2.read_build("pobb.in/abc")
            self.assertEqual([c.args[0] for c in http.call_args_list],
                             ["https://pobb.in/abc_-1/raw", "https://pobb.in/abc/raw"])
            http.reset_mock()
            for url in ("https://evil.example/abc", "http://pobb.in/abc", "file:///etc/hosts",
                        "https://pobb.in.evil.example/abc", "https://pobb.in/../x"):
                with self.assertRaises(poe2.Fail):
                    poe2.read_build(url)
            http.assert_not_called()

    def test_redirects_stay_on_the_same_host(self):
        request = poe2.urllib.request.Request("https://pobb.in/a/raw")
        handler = poe2.SameHostRedirects()
        for target in ("https://evil.example/x", "http://pobb.in/a"):
            self.assertIsNone(handler.redirect_request(request, None, 302, "", {}, target))

    def test_terminal_escapes_are_removed(self):
        self.assertNotIn("\x1b", poe2.clean("\x1b[2Jname"))

    def test_page_names_cannot_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            listing = Path(tmp) / "pages.txt"
            listing.write_text("Fine_Page\n../../etc\n")
            with self.assertRaises(base.BaseError):
                base.page_names(listing)
        self.assertGreater(len(base.page_names(TOOLS / "base_pages.txt")), 20)


class Sync(unittest.TestCase):
    """The login renewal, with fake tokens and a fake server."""

    OLD, NEW, RENEWAL = "old-access-" + "1" * 20, "new-access-" + "2" * 20, "new-refresh-" + "3" * 20

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.settings = self.root / "Settings.xml"
        self.settings.write_text(
            '<PathOfBuilding2><Accounts lastToken="%s" lastRefreshToken="%s" tokenExpiry="%d"/></PathOfBuilding2>'
            % (self.OLD, "old-refresh-" + "4" * 20, int(time.time()) - 10))
        os.chmod(self.settings, 0o640)
        self.config = {**poe2.DEFAULTS, "character": "Some/Name", "pob_settings_path": str(self.settings)}
        for name, value in (("SOURCE_JSON", self.root / "source.json"), ("SOURCE_XML", self.root / "source.xml")):
            patcher = mock.patch.object(poe2, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def fake_http(self, url, data=None, headers=None, **_):
        self.calls.append((url, data, headers))
        if url == poe2.OAUTH_URL:
            reply = {"access_token": self.NEW, "refresh_token": self.RENEWAL, "expires_in": 3600}
        else:
            reply = {"character": {"passives": {}}}
        return 200, json.dumps(reply).encode()

    def download(self, running=False):
        self.calls = []
        output = io.StringIO()
        with mock.patch.object(poe2, "http", self.fake_http), \
                mock.patch.object(poe2, "pob_is_running", return_value=running), \
                mock.patch.object(poe2, "find_pob_dir", return_value=None), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            poe2.download_character(self.config)
        return output.getvalue()

    def test_refreshes_and_saves_without_printing_tokens(self):
        output = self.download()
        text = self.settings.read_text()
        self.assertIn(self.NEW, text)
        self.assertIn(self.RENEWAL, text)
        if os.name == "posix":
            self.assertEqual(self.settings.stat().st_mode & 0o777, 0o640)
        self.assertEqual(output, "")
        self.assertTrue(self.calls[1][0].endswith("Some%2FName"))
        self.assertEqual(self.calls[1][2], {"Authorization": "Bearer " + self.NEW})
        self.assertNotIn("new-", (self.root / "source.json").read_text())

    def test_does_nothing_while_pob_is_open(self):
        before = self.settings.read_text()
        with self.assertRaisesRegex(poe2.Fail, "Close Path of Building"):
            self.download(running=True)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.settings.read_text(), before)

    def test_odd_token_is_refused_without_echoing_it(self):
        with self.assertRaises(poe2.Fail) as caught:
            poe2.check_token("abc\nsecretvalue")
        self.assertNotIn("secretvalue", str(caught.exception))


class Helpers(unittest.TestCase):
    def test_example_files_match_the_defaults(self):
        self.assertEqual(json.loads((TOOLS / "config.example.json").read_text()), poe2.DEFAULTS)
        self.assertEqual(json.loads((TOOLS / "dicas.example.json").read_text()), poe2.NOTES_DEFAULTS)

    def test_platform_paths(self):
        for platform in ("linux", "darwin", "win32"):
            with mock.patch.object(sys, "platform", platform):
                self.assertTrue(poe2.pob_candidates())
                self.assertTrue(poe2.game_builds_candidates())
                self.assertEqual(poe2.cache_dir().name, "poe2helper")

    def test_clipboard_uses_the_first_working_tool(self):
        def fake_run(command, **_):
            return subprocess.CompletedProcess(command, 0 if command[0] == "xclip" else 1, b"copied", b"")

        with mock.patch.object(poe2.shutil, "which", side_effect=lambda name: name), \
                mock.patch.object(poe2.subprocess, "run", fake_run):
            self.assertEqual(poe2.read_clipboard(), "copied")

    def test_engine_copy_leaves_private_files_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            pob = Path(tmp) / "pob"
            private = ["userdata/x/Settings.xml", "Settings.xml", "Data/userdata/y", "Builds/mine.xml",
                       "poe_api_response.json"]
            for name in ["HeadlessWrapper.lua", "Modules/Main.lua", *private]:
                (pob / name).parent.mkdir(parents=True, exist_ok=True)
                (pob / name).write_text("#@\n")
            poe2.copy_program(pob, Path(tmp) / "copy")
            copied = {p.relative_to(Path(tmp) / "copy").as_posix()
                      for p in (Path(tmp) / "copy").rglob("*") if p.is_file()}
            self.assertEqual(copied, {"HeadlessWrapper.lua", "Modules/Main.lua"})
            self.assertTrue((Path(tmp) / "copy/HeadlessWrapper.lua").read_text().startswith("--#@"))

    def test_trade_list_parser(self):
        page = "\n".join(["Doom Loop", "Gold Ring", "Ring", "Quality: +20% (augmented)", "Item Level: 80",
                          "Requires: Level 40", "+30 to maximum Life", "~b/o 2 chaos", "Seller listed 1 day ago"])
        items = poe2.parse_trade_list(page)
        self.assertEqual((items[0]["name"], items[0]["price"], items[0]["seller"]), ("Doom Loop", "2 chaos", "Seller"))
        self.assertIn("+30 to maximum Life", items[0]["text"])

    def test_tree_parser_and_disconnection(self):
        def node(number, name, extra, links):
            joined = "".join(f"\n\t\t\t\t[{i}]={{\n\t\t\t\t\tid={link}\n\t\t\t\t}}," for i, link in enumerate(links, 1))
            return (f'\n\t\t[{number}]={{\n\t\t\tconnections={{{joined}\n\t\t\t}},\n\t\t\tname="{name}",{extra}'
                    f'\n\t\t\tstats={{\n\t\t\t\t[1]="stat of {name}"\n\t\t\t}},\n\t\t\tstringId="s{number}"\n\t\t}},')

        text = ("return {\n\tnodes={" + node(1, "Start", "\n\t\t\tclassesStart={\n\t\t\t},", [2])
                + node(2, "Middle", "", [3]) + node(3, "End", "", []) + "\n\t}\n}")
        tree = poe2.parse_tree(text)
        self.assertEqual(tree["2"]["links"], {"1", "3"})
        self.assertEqual(tree["3"]["stats"], ["stat of End"])
        build = poe2.Build(sample_xml(nodes="1,2,3"))
        self.assertEqual(poe2.disconnected(build, tree, [], ["2"]), {"3"})
        self.assertEqual(build.points_used(tree), 2)


GAME_ITEM = (ROOT / "examples/game-item-example.txt").read_text(encoding="utf-8")


def row(**changes):
    keys = ("fire", "cold", "light", "chaos", "str", "dex", "int", "req_str", "req_dex", "req_int", "spirit_free")
    return {**dict.fromkeys(keys, 0), **changes}


class Upgrades(unittest.TestCase):
    """Swaps by name, items copied from the game, cached prices and the installation check."""

    def setUp(self):
        def node(name, links, start=False):
            return {"name": name, "links": set(links), "start": start, "ascendancy": "", "quest": False,
                    "image": False, "stats": []}

        # 1 start - 2 - 3 (allocated), and two ways to a passive called Far: 1 - 4 - 5 and 1 - 4 - 6 - 7
        self.tree = {"1": node("Start", "24", True), "2": node("Middle", "13"), "3": node("End", "2"),
                     "4": node("Small", "156"), "5": node("Far", "4"), "6": node("Small", "47"),
                     "7": node("Far", "6")}
        self.build = poe2.Build(sample_xml(nodes="1,2,3"))

    def plan(self, **options):
        given = {"add": [], "remove": [], "to": [], "drop": [], **options}
        with contextlib.redirect_stdout(io.StringIO()) as out:
            result = poe2.plan_swap(self.build, self.tree, **given)
        return (*result, out.getvalue())

    def test_swap_by_name(self):
        add, remove, text = self.plan(to=["far"], drop=["Middle"])
        self.assertEqual((add, remove), (["4", "5"], ["2", "3"]))
        self.assertIn("2 free passives are called Far; using the nearest", text)
        self.assertEqual(self.plan(to=["7"])[0], ["4", "6", "7"])
        self.assertEqual(self.plan(to=["5", "7"])[0], ["4", "5", "6", "7"])
        self.assertIn("already have it", self.plan(to=["End"])[2])
        self.assertEqual(self.build.nodes, {"1", "2", "3"})

    def test_swap_keeps_a_dropped_node_on_the_way(self):
        self.assertEqual(self.plan(to=["3"], drop=["2"])[:2], ([], []))

    def test_swap_errors(self):
        for options, message in (({"to": ["Nope"]}, "not in the tree"), ({"drop": ["Far"]}, "not a passive you have")):
            with self.assertRaisesRegex(poe2.Fail, message):
                self.plan(**options)
        self.build.nodes |= {"4", "6"}
        with self.assertRaisesRegex(poe2.Fail, "2 passives are called 'small'; use an ID: 4, 6"):
            self.plan(drop=["small"])

    def test_game_item(self):
        item = poe2.read_game_item(GAME_ITEM.replace("\n", "\r\n"))
        self.assertEqual((item["class"], item["title"], item["level"], item["anointed"]),
                         ("Rings", "Example Knot / Sapphire Ring", 45, False))
        for text, message in (("hello", "not an item"), (GAME_ITEM + "Unidentified\n", "identify it")):
            with self.assertRaisesRegex(poe2.Fail, message):
                poe2.read_game_item(text)

    def test_item_problems_and_verdict(self):
        worse, better = poe2.item_problems(row(fire=80, cold=20, int=10, req_int=30, spirit_free=5),
                                           row(fire=76, cold=10, int=40, req_int=30, str=5, req_str=9, spirit_free=-3))
        self.assertEqual(worse, ["Cold resistance 20% -> 10%", "Strength is 4 short (5/9)", "Spirit is 3 short"])
        self.assertEqual(better, ["Intelligence is enough now"])
        marks = poe2.short_problems(row(cold=20), row(cold=10, str=5, req_str=9, spirit_free=-3))
        self.assertEqual(marks.split(), ["!res", "!attr", "!spirit"])
        self.assertEqual(poe2.item_verdict(5, 0, []), "UPGRADE")
        self.assertIn("problems", poe2.item_verdict(5, 0, ["x"]))
        self.assertIn("TRADE-OFF", poe2.item_verdict(5, -5, []))
        self.assertIn("WORSE", poe2.item_verdict(0, -5, []))
        self.assertIn("SAME", poe2.item_verdict(0.5, -0.5, []))

    def test_anoint_costs(self):
        market = {"a": ("Concentrated Liquid Fear", 0.5, 20.0, 0, 0), "b": ("Liquid Envy", 0.1, 20.0, 0, 0),
                  "c": ("Ancient Liquid Envy", 9.0, 20.0, 0, 0)}
        notables = {"Good": {"recipe": ["Fear", "Envy", "Envy"]}, "Unknown": {"recipe": ["Fear", "Envy", "Ire"]}}
        self.assertEqual(poe2.anoint_costs(market, notables), {"Good": 14.0})
        with contextlib.redirect_stdout(io.StringIO()) as out:
            poe2.print_value({"dps": 100, "ehp": 100},
                             [{"name": n, "dps": d, "ehp": 100} for n, d in (("A", 110), ("B", 105), ("C", 120))],
                             {"A": 1, "B": 2, "C": 3}, 10)
        self.assertEqual(re.findall(r"  (\w)$", out.getvalue(), re.M), ["A", "C"])

    def test_prices_are_cached_for_15_minutes(self):
        rows = {"x": ("Example Orb", 1.0, 20.0, 0.0, 5.0)}
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()), \
                mock.patch.object(poe2, "cache_dir", return_value=Path(tmp) / "new"), \
                mock.patch.object(poe2, "download_market", return_value=(rows, [])) as download:
            for _ in range(2):
                self.assertEqual(poe2.market("League"), (rows, []))
            self.assertEqual(download.call_count, 1)
            poe2.market("Other league")
            poe2.market("Other league", refresh=True)
            self.assertEqual(download.call_count, 3)
            with mock.patch.object(poe2.time, "time", return_value=time.time() + poe2.PRICE_SECONDS + 1):
                poe2.market("Other league")
            self.assertEqual(download.call_count, 4)
            (Path(tmp) / "new/prices.json").write_text("broken")
            poe2.market("Other league")
            self.assertEqual(download.call_count, 5)
            download.return_value = (rows, ["Runes"])  # incomplete answers are not kept
            poe2.market("League")
            poe2.market("League")
            self.assertEqual(download.call_count, 7)

    def test_gold_fee_by_name(self):
        with mock.patch.object(poe2, "gold_fees", return_value={"Example Orb": 700, "Greater Example Orb": 900}):
            self.assertEqual(poe2.item_fee("example orb"), 700)
            with self.assertRaisesRegex(poe2.Fail, "did you mean Example Orb"):
                poe2.item_fee("example")
        with mock.patch.object(poe2, "gold_fees", return_value={}), self.assertRaisesRegex(poe2.Fail, "run: db"):
            poe2.item_fee("Example Orb")

    def test_doctor_names_what_is_missing(self):
        box = Sandbox()
        self.addCleanup(box.close)
        run = box.run("doctor", PATH="")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("[MISSING]  LuaJIT", run.stdout)
        self.assertIn("[MISSING]  Path of Building 2", run.stdout)
        self.assertIn("Fix the MISSING lines", run.stdout)
        for platform in ("linux", "darwin", "win32"):
            with mock.patch.object(sys, "platform", platform):
                self.assertTrue(poe2.install_hint("luajit"))

@unittest.skipUnless(os.environ.get("POE2HELPER_TEST_POB") and shutil.which("luajit"),
                     "set POE2HELPER_TEST_POB (and install LuaJIT) to test the headless engine")
class Headless(CliTest):
    def test_import_simulate_and_measure(self):
        pob = os.environ["POE2HELPER_TEST_POB"]
        game = self.box.root / "game"
        game.mkdir()
        self.ok("init", "--yes", "--pob-dir", pob, "--game-dir", str(game))
        self.ok("import", self.box.file("a.xml", sample_xml()))
        self.assertTrue((game / "MyBuild.build").is_file())
        self.assertIn("Witch", self.ok("status"))
        self.assertIn("maximum Life", self.ok("mod", "+100 to maximum Life"))
        tree = poe2.load_tree({**poe2.DEFAULTS, "pob_dir": pob})
        witch = next(i for i, n in tree.items() if n["start"] and "WITCH" in n["name"].upper())
        neighbour = next(i for i in sorted(tree[witch]["links"]) if tree[i]["stats"] and not tree[i]["ascendancy"])
        self.assertIn("point balance -1", self.ok("simulate", "--add", neighbour))
        self.assertIn("GAIN DPS", self.ok("passives", "--max", "2"))
        self.assertIn("(1 point)", self.ok("simulate", "--to", neighbour))
        result = self.ok("item", self.box.file("ring.txt", GAME_ITEM))
        self.assertIn("Ring 2, instead of nothing: UPGRADE", result)
        self.assertIn("Needs level 45, you are 20", result)
        self.assertIn("does not fit", self.box.run("item", str(self.box.root / "ring.txt"), "--slot", "Belt").stdout)


# ---------- nothing private may be committed ----------
SECRET_PATTERNS = {
    "absolute home path": r"(?<![\w<])/(?:home|Users)/[A-Za-z0-9._-]+",
    "Windows user path": r"(?i)\b[A-Z]:[\\/]+Users[\\/]+[A-Za-z0-9._-]+",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,})",
    "API key": r"\b(?:sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,})",
    "bearer token": r"\bBearer [A-Za-z0-9._~+/-]{16,}",
    "JSON web token": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    "saved login": r"(?:lastToken|lastRefreshToken)=\"[^\"%<{]{12,}\"|POESESSID\W{1,4}[0-9a-f]{32}",
    "bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "email address": r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org)\b)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b",
}
PUBLIC_NAMES = ("leandroqm",)  # the repository owner, as it appears in the repository URL
TERMS_FILE = ROOT / "tests/private_terms.local.txt"


def git_files(*options):
    run = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", *options], capture_output=True)
    if run.returncode:
        raise unittest.SkipTest("not a git checkout")
    return [name for name in run.stdout.decode().split("\0") if name]


@unittest.skipUnless(shutil.which("git") and (ROOT / ".git").exists(), "needs a git checkout")
class Docs(unittest.TestCase):
    """Keeps the documentation in step with the tool."""

    FILES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md")),
             *sorted((ROOT / "examples").glob("*.md")), *sorted((ROOT / "vault").rglob("[A-Z]*.md"))]
    COMMAND = re.compile(r"^(?:\$ )?(?:python3? tools/)?poe2\.py (.+)$", re.M)

    def test_commands_in_code_blocks_are_valid(self):
        parser, count = poe2.build_parser(), 0
        for path in self.FILES:
            for block in re.findall(r"```\w*\n(.*?)```", path.read_text(encoding="utf-8"), re.S):
                for line in self.COMMAND.findall(block):
                    if "<" in line or line.startswith("--help"):
                        continue
                    with self.subTest(file=path.name, line=line), contextlib.redirect_stderr(io.StringIO()):
                        try:
                            without_redirect = re.sub(r" >>? [\w.]+$", "", line)
                            parser.parse_args(shlex.split(without_redirect, comments=True))
                        except SystemExit:
                            self.fail("the tool does not accept this command")
                    count += 1
        self.assertGreater(count, 40)

    def test_local_links_exist(self):
        for path in self.FILES:
            text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for pair in re.findall(r"\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"", text):
                target = (pair[0] or pair[1]).split("#")[0]
                if target and not target.startswith("http"):
                    with self.subTest(file=path.name, target=target):
                        self.assertTrue((path.parent / target).exists())

    def test_every_command_is_documented(self):
        text = (ROOT / "docs/commands.md").read_text(encoding="utf-8")
        actions = [a for a in poe2.build_parser()._actions if a.dest == "command"]
        for name in actions[0].choices:
            self.assertIn(f"### {name}\n", text)

    def test_example_build_loads(self):
        build = poe2.Build(poe2.read_build(str(ROOT / "examples/example-build.txt")))
        self.assertEqual((build.class_name, build.level), ("Sorceress", 60))
        self.assertGreaterEqual(len(build.nodes), 83)
        for name in ("example-build", "example-build-improved"):  # readable without Path of Building
            self.assertGreater(poe2.Build(poe2.read_build(str(ROOT / f"examples/{name}.txt"))).stats["Life"], 1000)


class Privacy(unittest.TestCase):
    """Checks everything that is tracked, or would be added by `git add -A`."""

    @classmethod
    def setUpClass(cls):
        names = git_files("--cached", "--others", "--exclude-standard")
        cls.files = {name: (ROOT / name).read_bytes() for name in sorted(set(names)) if (ROOT / name).is_file()}

    def test_no_ignored_file_is_tracked(self):
        self.assertEqual(git_files("--cached", "--ignored", "--exclude-standard"), [])

    def test_no_binary_files(self):
        binary = []
        for name, data in self.files.items():
            try:
                if b"\0" in data:
                    binary.append(name)
                data.decode("utf-8")
            except UnicodeDecodeError:
                binary.append(name)
        self.assertEqual(binary, [])

    def matches(self, patterns):
        for name, data in self.files.items():
            for number, line in enumerate([name, *data.decode("utf-8", "replace").splitlines()]):
                for label, pattern in patterns.items():
                    if pattern.search(line):
                        yield f"{name}:{number}: {label}"

    def test_no_secrets_or_personal_paths(self):
        patterns = {label: re.compile(text) for label, text in SECRET_PATTERNS.items()}
        self.assertEqual(list(self.matches(patterns)), [])

    def test_no_private_terms(self):
        if not TERMS_FILE.is_file():
            self.skipTest("no local list of private terms")
        terms = [t.strip() for t in TERMS_FILE.read_text(encoding="utf-8").splitlines()]
        allowed = "".join(f"(?!{re.escape(name)})" for name in PUBLIC_NAMES)
        patterns = {f"private term #{i}": re.compile(allowed + re.escape(term), re.I)
                    for i, term in enumerate(terms, 1) if term and not term.startswith("#")}
        self.assertEqual(list(self.matches(patterns)), [])


if __name__ == "__main__":
    unittest.main()
