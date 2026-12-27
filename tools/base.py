"""Local knowledge base: PoB data plus poe2db pages in SQLite FTS5. Used by `poe2.py db` and `search`.

The pages are downloaded for your own local use and stay in the gitignored base/ folder.
"""
from __future__ import annotations

import collections
import contextlib
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SITE = "https://poe2db.tw/us/"
MAX_PAGE_BYTES = 8 * 1024 * 1024
BLOCK_TAGS = {"p", "div", "tr", "li", "br", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section",
              "ul", "ol", "dt", "dd"}
SKIP_TAGS = {"script", "style", "nav", "footer", "noscript"}


class BaseError(Exception):
    pass


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skipping = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skipping += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skipping = max(0, self.skipping - 1)
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skipping:
            self.parts.append(data)


def page_text(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    lines, previous = [], None
    for line in "".join(parser.parts).splitlines():
        line = re.sub(r"[\x00-\x20\x7f-\x9f]+", " ", line).strip(" |")
        if line and line != previous:
            lines.append(line)
            previous = line
    return "\n".join(lines)


def page_names(list_file: Path) -> list:
    """Page names from the list file; anything that could escape the pages folder is refused."""
    names = []
    for line in list_file.read_text(encoding="utf-8").splitlines():
        for name in line.split("#")[0].split():
            if not re.fullmatch(r"[A-Za-z0-9_'()-]{1,100}", name):
                raise BaseError(f"Invalid page name in {list_file.name}")
            names.append(name)
    return names


class SameSite(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://poe2db.tw/"):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(name: str) -> str:
    request = urllib.request.Request(SITE + urllib.parse.quote(name), headers={"User-Agent": "poe2helper/1.0"})
    with urllib.request.build_opener(SameSite).open(request, timeout=30) as response:
        body = response.read(MAX_PAGE_BYTES + 1)
    if len(body) > MAX_PAGE_BYTES:
        raise OSError("page too large")
    return page_text(body.decode("utf-8", "replace"))


def download(base: Path, list_file: Path, force: bool = False, days: int = 7) -> None:
    """Fetch pages older than `days`, slowly, and stop if the site asks us to."""
    pages = base / "pages"
    pages.mkdir(parents=True, exist_ok=True)
    done = failed = 0
    for name in page_names(list_file):
        path = pages / (name + ".txt")
        if not force and path.exists() and time.time() - path.stat().st_mtime < days * 86400:
            continue
        try:
            text = fetch(name)
            path.write_text(f"Source: {SITE}{name} ({dt.date.today()})\n{text}", encoding="utf-8")
            done += 1
        except urllib.error.HTTPError as error:
            print(f"  {name}: HTTP {error.code}")
            failed += 1
            if error.code in (403, 429):
                print("The site asked us to stop; try again later.")
                break
        except (OSError, TimeoutError) as error:
            print(f"  {name}: {getattr(error, 'reason', error)}")
            failed += 1
        time.sleep(1.5)
    print(f"poe2db: {done} pages downloaded, {failed} failed")


def dump_records(pob: Path, dump_script: Path) -> list:
    """Mods, essences and runes, extracted by running tools/base_dump.lua."""
    luajit = shutil.which("luajit")
    if not luajit:
        raise BaseError("LuaJIT not found; install it and make sure `luajit` is on PATH")
    try:
        run = subprocess.run([luajit, str(dump_script), str(pob)], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=300)
    except subprocess.TimeoutExpired:
        raise BaseError("Extracting PoB data took too long") from None
    if run.returncode:
        last = (run.stderr.strip().splitlines() or ["unknown error"])[-1]
        raise BaseError("Extracting PoB data failed: " + last[-300:])
    rows = []
    for line in run.stdout.splitlines():
        if line.startswith("{"):
            record = json.loads(line)
            rows.append((record["type"], record["title"], record["text"], "PoB"))
    return rows


def skill_records(pob: Path) -> list:
    rows = []
    for path in sorted((pob / "Data/Skills").glob("*.lua")):
        if path.stem in ("SkillAssets", "minion", "spectre"):
            continue
        kind = "support" if path.stem.startswith("sup") else "skill"
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r'\n\tname = "(.*?)",(.*?)\n\tdescription = "(.*?)",', text, re.S):
            if len(match[2]) < 2500:
                rows.append((kind, match[1], match[3].replace("\\n", " "), "PoB"))
    return rows


def unique_records(pob: Path) -> list:
    rows = []
    for path in sorted((pob / "Data/Uniques").glob("*.lua")):
        for block in re.findall(r"\[\[\n(.*?)\]\]", path.read_text(encoding="utf-8", errors="replace"), re.S):
            lines = re.sub(r"\{.*?\}", "", block).strip().splitlines()
            if len(lines) > 1:
                rows.append(("unique", f"{lines[0]} ({lines[1]})", " / ".join(lines[2:]), "PoB"))
    return rows


def passive_records(tree: dict) -> list:
    rows = []
    for node_id, node in tree.items():
        if node["stats"]:
            prefix = node["ascendancy"] + ": " if node["ascendancy"] else ""
            rows.append(("passive", f"{node['name']} [{node_id}]", prefix + "; ".join(node["stats"]), "PoB"))
    return rows


def page_records(base: Path, size: int = 900) -> list:
    """Split each downloaded page into chunks of about `size` characters."""
    rows = []
    for path in sorted((base / "pages").glob("*.txt")):
        first, _, text = path.read_text(encoding="utf-8", errors="replace").partition("\n")
        title, source, chunk = path.stem.replace("_", " "), first.removeprefix("Source: "), ""
        for line in text.splitlines() + [None]:
            if line is None or len(chunk) + len(line) > size:
                if chunk:
                    rows.append(("poe2db", title, chunk.strip(), source))
                chunk = ""
            if line:
                chunk += line + "\n"
    return rows


def index(base: Path, pob: Path | None, tree: dict, dump_script: Path) -> None:
    rows = []
    if pob:
        rows += dump_records(pob, dump_script) + passive_records(tree) + skill_records(pob) + unique_records(pob)
    rows += page_records(base)
    if not rows:
        raise BaseError("Nothing to index: no PoB data and no downloaded pages")
    base.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=base, suffix=".sqlite.tmp")
    os.close(handle)
    try:
        with contextlib.closing(sqlite3.connect(temporary)) as db:
            db.execute("create virtual table entries using fts5"
                       "(type, title, body, source unindexed, tokenize='porter unicode61')")
            db.executemany("insert into entries values(?,?,?,?)", rows)
            db.commit()
        os.replace(temporary, base / "poe2.sqlite")
    except sqlite3.OperationalError as error:
        raise BaseError(f"SQLite failed (FTS5 is required): {error}") from None
    finally:
        Path(temporary).unlink(missing_ok=True)
    counts = collections.Counter(row[0] for row in rows)
    print(f"{len(rows)} entries: " + ", ".join(f"{kind} {count}" for kind, count in counts.most_common()))


def search(base: Path, term: str, kind: str | None = None, limit: int = 8) -> list:
    """(type, title, text, source) matches. All words first, then any word."""
    path = base / "poe2.sqlite"
    if not path.is_file():
        raise BaseError("The knowledge base is empty; run `db` first")
    words = ['"%s"' % word.replace('"', "") for word in term.split()]
    words = [word for word in words if word != '""']
    if not words:
        return []
    sql = ("select type, title, body, source from entries where entries match ?"
           + (" and type like ?" if kind else "") + " order by bm25(entries, 1, 6, 1) limit ?")
    extra = [f"%{kind}%"] if kind else []
    try:
        with contextlib.closing(sqlite3.connect(path)) as db:
            rows = db.execute(sql, [" ".join(words), *extra, limit]).fetchall()
            if not rows and len(words) > 1:
                rows = db.execute(sql, [" OR ".join(words), *extra, limit]).fetchall()
    except sqlite3.DatabaseError as error:
        raise BaseError(f"Cannot read the knowledge base ({error}); run `db` again") from None
    return rows
