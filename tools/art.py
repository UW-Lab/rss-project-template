#!/usr/bin/env python3
"""art -- the project's artifact registry (plots, photos, videos, diagrams, datasets, ...).

Every artifact gets a card, artifacts/registry/<ID>.toml: what it is, who made it,
how to regenerate it (code commit, script, run), where its files live, and where
it is used (paper figure, website, docs). Cards are small text files in git, so
the whole history of the project's media is queryable with `art ls`.

Where files live (the card's `uri`):
  repo:artifacts/files/<ID>/<name>   committed to this repo (files up to repo.max_mb)
  pending:<path>                     too big for git; still on the creator's machine
  lab:<ID>/<name>                    on the lab server (after `art migrate`)
The sha256 stays the same when a file moves, so nothing downstream changes.

Commands:
  art add FILE... --title T --type TYPE [--tags a,b] [--script S] [--run R] [--idea I] [--notes N]
  art ls [--tag T] [--type T] [--since YYYY-MM-DD] [--pending] [--unused]
  art show ID
  art use ID TARGET            record a use, e.g. paper:fig:robot, site:hero, docs:explainer
  art sync-figures             copy artifacts named in paper/figures/*.tex ("% artifact: ID")
                               into paper/figures/assets/ (then commit + push the paper)
  art check                    missing files, hash mismatches, sizes, paper assets without a card
  art status                   one-screen summary for the advisor
  art migrate --to lab [--over MB] [--apply]   move files to the lab server (dry run without --apply)
  art fetch ID                 download a lab: artifact into the local cache

Stdlib only (Python >= 3.11 for tomllib).
"""
import argparse
import datetime as dt
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "artifacts" / "registry"
FILES = ROOT / "artifacts" / "files"
CACHE = ROOT / "artifacts" / "cache"          # gitignored: local copies of lab: files
CONFIG = ROOT / "artifacts" / "storage.toml"
PAPER = ROOT / "paper"
TYPES = ["plot", "photo", "video", "diagram", "render", "dataset", "checkpoint", "other"]
# "% artifact: A0012" or "% artifact: A0012 success.pdf" (which file, for multi-file cards)
ARTIFACT_LINE = re.compile(r"%\s*artifact:\s*(A\d{4,})(?:\s+([\w.-]+\.\w+))?")


# ---------------------------------------------------------------- config, cards

def config():
    cfg = {"repo": {"max_mb": 20, "warn_total_mb": 1000}, "lab": {"root": ""}}
    if CONFIG.exists():
        for k, v in tomllib.loads(CONFIG.read_text()).items():
            cfg.setdefault(k, {}).update(v)
    return cfg


def toml_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_card(card):
    """Fixed field order so diffs stay readable."""
    out = []
    for k in ("id", "title", "type", "created", "by", "tags", "used_in", "idea", "notes"):
        if k in card and card[k] not in ("", None):
            out.append(f"{k} = {toml_value(card[k])}")
    src = {k: v for k, v in card.get("from", {}).items() if v}
    if src:
        out += ["", "[from]"] + [f"{k} = {toml_value(v)}" for k, v in src.items()]
    for f in card.get("files", []):
        out += ["", "[[files]]"] + [f"{k} = {toml_value(f[k])}" for k in ("name", "uri", "sha256", "bytes") if k in f]
    (REG / f"{card['id']}.toml").write_text("\n".join(out) + "\n")


def cards():
    return {p.stem: tomllib.loads(p.read_text()) for p in sorted(REG.glob("A*.toml"))}


def card(aid):
    p = REG / f"{aid}.toml"
    if not p.exists():
        sys.exit(f"art: no artifact {aid}")
    return tomllib.loads(p.read_text())


def next_id():
    nums = [int(p.stem[1:]) for p in REG.glob("A*.toml") if p.stem[1:].isdigit()]
    return f"A{(max(nums) + 1) if nums else 1:04d}"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args, cwd=ROOT):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def code_commit():
    c = ROOT / "code"
    if not (c / ".git").exists():
        return ""
    head = git("rev-parse", "--short", "HEAD", cwd=c)
    dirty = "+dirty" if git("status", "--porcelain", cwd=c) else ""
    return f"code@{head}{dirty}" if head else ""


def resolve(f, fetch=True):
    """Local path for a card's file entry, or None."""
    kind, _, rest = f["uri"].partition(":")
    if kind == "repo":
        return ROOT / rest
    if kind == "pending":
        return Path(rest) if Path(rest).exists() else None
    if kind == "lab":
        local = CACHE / rest
        if not local.exists() and fetch:
            lab_fetch(rest, local)
        return local if local.exists() else None
    return None


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f}{unit}" if unit == "B" else f"{n:.1f}{unit}"
        n /= 1024


# ---------------------------------------------------------------- lab server

def lab_root():
    root = config()["lab"].get("root", "")
    if not root:
        sys.exit("art: the lab server isn't configured yet -- set [lab] root in artifacts/storage.toml "
                 "(e.g. root = \"user@labserver:/data/projects/rss27-paper\")")
    return root.rstrip("/")


def lab_fetch(rest, local):
    local.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsync", "-a", f"{lab_root()}/{rest}", str(local)], check=True)


# ---------------------------------------------------------------- commands

def cmd_add(a):
    max_bytes = config()["repo"]["max_mb"] * 1024 * 1024
    aid = next_id()
    files = []
    for p in map(Path, a.files):
        if not p.is_file():
            sys.exit(f"art: {p} is not a file")
        entry = {"name": p.name, "sha256": sha256(p), "bytes": p.stat().st_size}
        if entry["bytes"] <= max_bytes:
            dst = FILES / aid / p.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
            entry["uri"] = f"repo:{dst.relative_to(ROOT)}"
        else:
            entry["uri"] = f"pending:{p.resolve()}"
            print(f"art: {p.name} is {human(entry['bytes'])} (> {config()['repo']['max_mb']} MB): not committed; "
                  "card records it as pending until the lab server exists (art migrate)")
        files.append(entry)
    c = {"id": aid, "title": a.title, "type": a.type, "created": dt.date.today().isoformat(),
         "by": git("config", "user.name") or os.environ.get("USER", ""),
         "tags": [t.strip() for t in a.tags.split(",") if t.strip()] if a.tags else [],
         "used_in": [], "idea": a.idea or "", "notes": a.notes or "",
         "from": {"code": code_commit(), "script": a.script or "", "run": a.run or ""},
         "files": files}
    write_card(c)
    print(f"{aid}  {a.title}  ->  artifacts/registry/{aid}.toml")
    print("Commit the card (and artifacts/files/ if any) in this repo.")


def cmd_ls(a):
    rows = []
    for aid, c in cards().items():
        if a.tag and a.tag not in c.get("tags", []):
            continue
        if a.type and c.get("type") != a.type:
            continue
        if a.since and str(c.get("created", "")) < a.since:
            continue
        pending = any(f["uri"].startswith("pending:") for f in c.get("files", []))
        if a.pending and not pending:
            continue
        if a.unused and c.get("used_in"):
            continue
        where = "pending" if pending else ",".join(sorted({f["uri"].split(":")[0] for f in c.get("files", [])}))
        rows.append((aid, str(c.get("created", "")), c.get("type", ""), where, ",".join(c.get("used_in", [])) or "-",
                     c.get("title", "")))
    if not rows:
        print("no artifacts match")
        return
    print(f"{'ID':6} {'created':10} {'type':8} {'stored':7} {'used in':22} title")
    for r in rows:
        print(f"{r[0]:6} {r[1]:10} {r[2]:8} {r[3]:7} {r[4][:22]:22} {r[5]}")


def cmd_show(a):
    print((REG / f"{a.id}.toml").read_text() if (REG / f"{a.id}.toml").exists() else f"art: no artifact {a.id}")


def cmd_use(a):
    c = card(a.id)
    if a.target not in c.get("used_in", []):
        c["used_in"] = c.get("used_in", []) + [a.target]
        write_card(c)
    print(f"{a.id} used in: {', '.join(c['used_in'])}")


def paper_refs():
    """(figure file, line, ID, file name or None) for every '% artifact: ID [name]' line in the paper."""
    out = []
    for f in sorted((PAPER / "figures").glob("*.tex")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            m = ARTIFACT_LINE.search(line)
            if m:
                out.append((f, n, m.group(1), m.group(2)))
    return out


def label_of(fig):
    m = re.search(r"\\label\{(fig:[^}]*)\}", fig.read_text(encoding="utf-8"))
    return m.group(1) if m else fig.stem


def cmd_sync_figures(a):
    if not (PAPER / "figures").exists():
        sys.exit("art: paper/ is missing -- run: git submodule update --init paper")
    allc, changed = cards(), 0
    for fig, n, aid, name in paper_refs():
        c = allc.get(aid)
        if not c:
            print(f"!! {fig.relative_to(ROOT)}:{n}: unknown artifact {aid}")
            continue
        entries = [f for f in c.get("files", []) if not name or f["name"] == name]
        if not entries:
            print(f"!! {fig.relative_to(ROOT)}:{n}: {aid} has no file {name}")
            continue
        f = entries[0]
        src = resolve(f)
        dst = PAPER / "figures" / "assets" / f["name"]
        if not src:
            print(f"!! {aid}: {f['uri']} not available on this machine")
            continue
        if not dst.exists() or sha256(dst) != f["sha256"]:
            shutil.copy2(src, dst)
            changed += 1
            print(f"-> paper/figures/assets/{f['name']}  ({aid})")
        target = f"paper:{label_of(fig)}"
        if target not in c.get("used_in", []):
            c["used_in"] = c.get("used_in", []) + [target]
            write_card(c)
    print(f"{changed} file(s) updated." + (" Commit and push in paper/ (Overleaf), then commit the "
                                           "submodule pointer here." if changed else ""))


def cmd_check(a):
    cfg, problems, total = config(), 0, 0
    for aid, c in cards().items():
        for f in c.get("files", []):
            kind = f["uri"].split(":")[0]
            if kind == "repo":
                p = resolve(f)
                if not p or not p.exists():
                    problems += 1
                    print(f"!! {aid}: missing {f['uri']}")
                    continue
                total += p.stat().st_size
                if sha256(p) != f["sha256"]:
                    problems += 1
                    print(f"!! {aid}: {f['name']} changed since registered (hash mismatch) -- add a new artifact")
            elif kind == "pending":
                print(f"   {aid}: {f['name']} pending upload ({human(f.get('bytes', 0))}, on {c.get('by', '?')}'s machine)")
    if total > cfg["repo"]["warn_total_mb"] * 1024 * 1024:
        print(f"!! committed artifacts total {human(total)}: time to set up the lab server and `art migrate`")
    if (PAPER / "figures" / "assets").exists():
        allc, named = cards(), {}
        for fig, n, aid, name in paper_refs():
            c = allc.get(aid)
            for f in (c or {}).get("files", []):
                if not name or f["name"] == name:
                    named[f["name"]] = (aid, f["sha256"])
        for p in sorted((PAPER / "figures" / "assets").iterdir()):
            if p.is_dir() or p.suffix.lower() in (".md", ".txt") or p.name.startswith("."):
                continue
            if p.name not in named:
                problems += 1
                print(f"!! paper/figures/assets/{p.name} has no card: `art add` it and put "
                      "'% artifact: <ID>' in its figure file")
            elif sha256(p) != named[p.name][1]:
                problems += 1
                print(f"!! paper/figures/assets/{p.name} differs from {named[p.name][0]}: run `art sync-figures`")
    print(f"{len(cards())} artifacts, {human(total)} committed, {problems} problem(s)")
    sys.exit(1 if problems else 0)


def cmd_status(a):
    allc = cards()
    week = (dt.date.today() - dt.timedelta(days=7)).isoformat()
    recent = [c for c in allc.values() if str(c.get("created", "")) >= week]
    by_type = {}
    for c in allc.values():
        by_type[c.get("type", "?")] = by_type.get(c.get("type", "?"), 0) + 1
    pend = [c["id"] for c in allc.values() if any(f["uri"].startswith("pending:") for f in c.get("files", []))]
    print(f"project   {ROOT.name}")
    for sub in ("paper", "code"):
        p = ROOT / sub
        if (p / ".git").exists():
            print(f"{sub:9} pinned {git('rev-parse', '--short', 'HEAD', cwd=p)}  "
                  f"last: {git('log', '-1', '--format=%cs %s', cwd=p)}")
        else:
            print(f"{sub:9} (not checked out: git submodule update --init {sub})")
    print(f"artifacts {len(allc)} total  " + "  ".join(f"{k}:{v}" for k, v in sorted(by_type.items())))
    print(f"this week {len(recent)} new" + (": " + ", ".join(f"{c['id']} {c.get('title', '')}" for c in recent[:6])
                                            if recent else ""))
    print(f"in paper  {sum(any(u.startswith('paper:') for u in c.get('used_in', [])) for c in allc.values())}  "
          f"unused {sum(not c.get('used_in') for c in allc.values())}  pending upload {len(pend)}")
    ideas = sorted((ROOT / "ideas").glob("20*.md"))
    if ideas:
        print(f"ideas     {len(ideas)} notes, latest: {ideas[-1].stem}")


def cmd_migrate(a):
    root = lab_root()
    over = a.over * 1024 * 1024
    plan = []
    for aid, c in cards().items():
        for f in c.get("files", []):
            kind = f["uri"].split(":")[0]
            if kind == "pending" or (kind == "repo" and f.get("bytes", 0) >= over):
                plan.append((aid, c, f))
    if not plan:
        print("nothing to migrate")
        return
    for aid, c, f in plan:
        print(f"{'move' if a.apply else 'would move'} {aid}/{f['name']} ({human(f.get('bytes', 0))}) "
              f"{f['uri']} -> lab:{aid}/{f['name']}")
        if not a.apply:
            continue
        src = resolve(f, fetch=False)
        if not src or sha256(src) != f["sha256"]:
            print(f"!! {aid}: source missing or changed; skipped")
            continue
        subprocess.run(["rsync", "-a", "--mkpath", str(src), f"{root}/{aid}/{f['name']}"], check=True)
        if f["uri"].startswith("repo:"):
            subprocess.run(["git", "rm", "-q", "--cached", str(src.relative_to(ROOT))], cwd=ROOT, check=True)
            src.unlink()
        f["uri"] = f"lab:{aid}/{f['name']}"
        write_card(c)
    if a.apply:
        print("Cards updated. Commit the registry changes.")
    else:
        print("Dry run. Re-run with --apply to move the files.")


def cmd_fetch(a):
    for f in card(a.id).get("files", []):
        p = resolve(f)
        print(f"{f['name']}: {p if p else 'not available'}")


def main():
    ap = argparse.ArgumentParser(prog="art", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("files", nargs="+")
    p.add_argument("--title", required=True)
    p.add_argument("--type", required=True, choices=TYPES)
    p.add_argument("--tags")
    p.add_argument("--script", help="script that made it, e.g. code/plots/success_curve.py")
    p.add_argument("--run", help="experiment card, e.g. experiments/2026-12-03-ablation")
    p.add_argument("--idea", help="idea note it supports, e.g. ideas/2026-12-01-frontier.md")
    p.add_argument("--notes")
    p = sub.add_parser("ls")
    p.add_argument("--tag")
    p.add_argument("--type", choices=TYPES)
    p.add_argument("--since")
    p.add_argument("--pending", action="store_true")
    p.add_argument("--unused", action="store_true")
    sub.add_parser("show").add_argument("id")
    p = sub.add_parser("use")
    p.add_argument("id")
    p.add_argument("target")
    sub.add_parser("sync-figures")
    sub.add_parser("check")
    sub.add_parser("status")
    p = sub.add_parser("migrate")
    p.add_argument("--to", choices=["lab"], required=True)
    p.add_argument("--over", type=float, default=0, help="move repo files at least this many MB (default: all)")
    p.add_argument("--apply", action="store_true")
    sub.add_parser("fetch").add_argument("id")
    a = ap.parse_args()
    {"add": cmd_add, "ls": cmd_ls, "show": cmd_show, "use": cmd_use, "sync-figures": cmd_sync_figures,
     "check": cmd_check, "status": cmd_status, "migrate": cmd_migrate, "fetch": cmd_fetch}[a.cmd](a)


if __name__ == "__main__":
    main()
