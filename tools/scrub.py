#!/usr/bin/env python3
"""Scan tracked files (and site/ with --site) for identifiers that must not publish.

Generic patterns only: GUIDs, Azure resource paths, emails other than example.com, and
Atlassian and SharePoint links.

--site     also scan site/; error if it is missing or has an unreadable directory (use after
           a build).

Files are read as bytes and decoded as UTF-8 with errors="replace", and are always scanned,
except this file, which holds the patterns. A file that cannot be stat'ed or read (permission
denied, say) is an error; a missing file, a dangling symlink, a directory and a fifo are
skipped. Any hit or error exits 1. Hits print file:line and the rule name.
"""
import errno
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GENERIC = {
    "guid": re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    "azure-subscriptions-path": re.compile(r"/subscriptions/", re.I),
    "azure-management-group-path": re.compile(r"managementGroups/", re.I),
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "atlassian-link": re.compile(r"[\w.-]+\.atlassian\.net", re.I),
    "sharepoint-link": re.compile(r"[\w.-]*sharepoint\.com", re.I),
}
SKIP_GENERIC = {"tools/scrub.py"}  # holds the patterns


def fail(msg):
    raise SystemExit(f"scrub: error: {msg}")


def git(repo, *args):
    """Run git in repo with inherited GIT_* variables dropped and replace refs off."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        r = subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args],
                           capture_output=True, env=env)
    except OSError:
        fail(f"git {args[0]} failed")
    if r.returncode:
        fail(f"git {args[0]} failed")
    return r.stdout


def tracked(root):
    out = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return [os.fsdecode(f) for f in out.split(b"\0") if f]


def site_files(root):
    s = root / "site"
    if not s.is_dir():
        fail("--site given but site/ is missing; build first")

    def bad(_):
        fail("cannot read a directory under site/")
    return [os.path.relpath(os.path.join(dp, n), root) for dp, _, names in os.walk(s, onerror=bad) for n in names]


def rules(data):
    """Yield (line number, rule), once per rule per line."""
    text = data.decode("utf-8", errors="replace")
    for n, line in enumerate(text.splitlines(), 1):
        for name, rx in GENERIC.items():
            if rx.search(line):
                yield n, name


def scan(root, files):
    hits = 0
    for rel in files:
        if rel in SKIP_GENERIC:
            continue
        f = root / rel
        try:
            if not stat.S_ISREG(f.stat().st_mode):
                continue  # a directory (submodule), fifo or device
            data = f.read_bytes()
        except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
            continue  # deleted from the worktree, or a dangling symlink
        except OSError as e:
            if e.errno == errno.ELOOP:
                continue  # a symlink loop
            print(f"{rel}: error: unreadable ({e.strerror})")
            hits += 1
            continue
        for n, rule in rules(data):
            print(f"{rel}:{n}: {rule}")
            hits += 1
    return hits


def main(argv=None, root=ROOT):
    argv = sys.argv[1:] if argv is None else argv
    if set(argv) - {"--site"}:
        fail("unknown argument; usage: scrub.py [--site]")
    root = Path(root)
    files = tracked(root) + (site_files(root) if "--site" in argv else [])
    hits = scan(root, files)
    print(f"scrub: {hits} hit(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
