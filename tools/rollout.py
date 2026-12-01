#!/usr/bin/env python3
"""rollout -- push template updates to every student project (advisor tool).

For each project repo in the org (rss27-*, not *-code), this:
  1. clones it with its paper (Overleaf) and code submodules,
  2. runs this checkout's tools/update-from-template.sh (the latest version) in it,
  3. runs the paper's rsscheck before and after, and keeps the update only if it
     adds no new FAIL,
  4. with --apply: commits the paper update and pushes it to the student's Overleaf
     project (a normal commit; on a race it fetches, rebases and retries, never forces),
     then opens a pull request on the project repo for the rest (art CLI, agent rules,
     and the new paper commit).
Without --apply it is a dry run: it shows what would change and pushes nothing.

You need: gh (logged in, org admin), git with your Overleaf git token stored
(each student shares their Overleaf project with you), python >= 3.11, and docker or
latexmk for rsscheck (skip with --no-check).

Usage:
  tools/rollout.py                       # dry run over all rss27-* projects
  tools/rollout.py --apply               # do it
  tools/rollout.py --only rss27-foo --apply
  tools/rollout.py --repo-url /path/or/url/of/project   # one project by URL (testing)
"""
import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPDATE = HERE / "update-from-template.sh"
GIT_ENV = {}   # set in main(): git credentials for github.com via gh


def run(cmd, cwd=None, check=False, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0", **GIT_ENV, **(env or {})})
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r


def projects(org, prefix):
    r = run(["gh", "repo", "list", org, "--limit", "1000", "--json", "name,url,isTemplate"], check=True)
    import json
    return [(p["name"], p["url"]) for p in json.loads(r.stdout)
            if p["name"].startswith(prefix) and not p["name"].endswith("-code") and not p["isTemplate"]]


def fails(paper):
    """Set of (check, location) FAIL rows from rsscheck, or None if it couldn't run."""
    r = run([sys.executable, "tools/rsscheck.py", "--offline"], cwd=paper)
    rows = re.findall(r"^FAIL\s+(\S+)\s+(\S*)", r.stdout, re.M)
    if not rows and "FAIL," not in r.stdout:
        return None
    return {(c, w if ":" in w or "/" in w or "." in w else "") for c, w in rows}


def push_with_retry(repo, branch="HEAD"):
    for _ in range(3):
        if run(["git", "push", "-q", "origin", branch], cwd=repo).returncode == 0:
            return True
        run(["git", "pull", "-q", "--rebase"], cwd=repo)
    return False


def rollout_one(name, url, args, work):
    d = work / name
    if run(["git", "clone", "-q", "--recurse-submodules", url, str(d)], env=args.git_env).returncode:
        return "clone failed (no access to the repo?)"
    paper = d / "paper"
    if not (paper / "00_main.tex").exists():
        return "paper/ not available (Overleaf project not shared with you, or no stored token)"
    for sub in ("paper", "code"):   # submodules check out detached; work on their branch
        if (d / sub / ".git").exists():
            br = run(["git", "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"], cwd=d / sub).stdout.strip()
            run(["git", "checkout", "-q", br.split("/", 1)[-1] if br else "main"], cwd=d / sub)
            run(["git", "pull", "-q"], cwd=d / sub)
    before = None if args.no_check else fails(paper)
    r = run(["bash", str(UPDATE)], cwd=d, env=args.tpl_env)
    if r.returncode:
        return f"update script failed: {(r.stderr or r.stdout).strip()[-200:]}"
    status = run(["git", "status", "--porcelain"], cwd=paper).stdout.split("\n")
    changed = [l[3:] for l in status if l.strip() and not l.endswith("setup/TEMPLATE_VERSION")]
    if not changed:
        run(["git", "checkout", "-q", "--", "setup/TEMPLATE_VERSION"], cwd=paper)
        return "already current"
    if not args.no_check:
        after = fails(paper)
        if after is None:
            return "rsscheck could not run after the update (no docker/latexmk?) -- nothing pushed"
        new = sorted(after - (before or set()))
        if new:
            return "update adds FAILs, nothing pushed: " + ", ".join(f"{c} {w}".strip() for c, w in new[:3])
    summary = ", ".join(changed[:5]) + (" ..." if len(changed) > 5 else "")
    if not args.apply:
        return f"would update: {summary}"
    version = (paper / "setup" / "TEMPLATE_VERSION").read_text().strip()
    run(["git", "add", "-A"], cwd=paper, check=True)
    run(["git", "commit", "-qm", f"Update machinery from {version} (rollout)"], cwd=paper, check=True)
    if not push_with_retry(paper):
        return "paper push to Overleaf failed (retried 3x) -- re-run later"
    branch = f"template-update-{dt.date.today():%Y%m%d}"
    run(["git", "checkout", "-q", "-b", branch], cwd=d, check=True)
    run(["git", "add", "-A"], cwd=d, check=True)
    run(["git", "commit", "-qm", f"Update from templates ({version})"], cwd=d, check=True)
    if run(["git", "push", "-q", "-u", "origin", branch], cwd=d).returncode:
        return f"paper updated; project branch push failed ({branch})"
    if "github.com" in url:
        pr = run(["gh", "pr", "create", "--head", branch, "--title", f"Update from templates ({version})",
                  "--body", "Automated template rollout. The paper (Overleaf) is already updated; this PR "
                            "updates the shared tools and the paper submodule pointer.\n\nChanged in paper: "
                            + summary], cwd=d)
        return f"updated paper; PR {pr.stdout.strip() or '(not created: ' + pr.stderr.strip()[-120:] + ')'}"
    return f"updated paper; pushed branch {branch}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--org", default="UW-Lab")
    ap.add_argument("--prefix", default="rss27-")
    ap.add_argument("--only", nargs="*", help="project repo names to include")
    ap.add_argument("--repo-url", nargs="*", help="project repo URLs/paths instead of listing the org")
    ap.add_argument("--apply", action="store_true", help="commit and push (default: dry run)")
    ap.add_argument("--no-check", action="store_true", help="skip the before/after rsscheck")
    ap.add_argument("--keep", action="store_true", help="keep the working clones")
    args = ap.parse_args()
    # Test hooks: template locations and git options are passed through from the environment.
    global GIT_ENV
    args.tpl_env = {k: os.environ[k] for k in ("PAPER_TEMPLATE", "PROJECT_TEMPLATE", "TEMPLATE_ORG") if k in os.environ}
    # The repos are private to the org: git uses the gh login for github.com.
    args.git_env = {"GIT_CONFIG_COUNT": "2",
                    "GIT_CONFIG_KEY_0": "credential.https://github.com.helper", "GIT_CONFIG_VALUE_0": "",
                    "GIT_CONFIG_KEY_1": "credential.https://github.com.helper",
                    "GIT_CONFIG_VALUE_1": "!gh auth git-credential"} if shutil.which("gh") else {}

    GIT_ENV = args.git_env
    if args.repo_url:
        targets = [(Path(u.rstrip("/")).stem, u) for u in args.repo_url]
    else:
        targets = projects(args.org, args.prefix)
    if args.only:
        targets = [t for t in targets if t[0] in args.only]
    if not targets:
        print("no projects found")
        return
    work = Path(tempfile.mkdtemp(prefix="rollout-"))
    print(f"{'DRY RUN -- ' if not args.apply else ''}{len(targets)} project(s); working in {work}\n")
    width = max(len(n) for n, _ in targets)
    try:
        for name, url in targets:
            try:
                result = rollout_one(name, url, args, work)
            except Exception as ex:
                result = f"error: {ex}"
            print(f"{name:{width}}  {result}", flush=True)
    finally:
        if not args.keep:
            shutil.rmtree(work, ignore_errors=True)
    if not args.apply:
        print("\nDry run: nothing was pushed. Re-run with --apply.")


if __name__ == "__main__":
    main()
