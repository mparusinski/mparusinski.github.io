#!/usr/bin/env python3
"""Check that modified Pelican content files bump their modified date.

For each content file passed on the command line (pre-commit passes the
staged files), the staged diff against HEAD is inspected:

- new or deleted files are ignored;
- if any line other than the ``Modified:`` (Markdown) / ``:modified:``
  (reStructuredText) metadata line changed, that date line must have
  changed in the same commit, with a valid date not older than the
  previous value.

Usage: check_modified.py FILE [FILE ...]

Prints ``file: message`` for every violation and exits 1 if any are
found, 0 otherwise. Designed to run as a pre-commit hook.
"""

import re
import subprocess
import sys
from datetime import datetime

MD_MODIFIED = re.compile(r"^[-+]\s*Modified\s*:\s*(.*?)\s*$", re.IGNORECASE)
RST_MODIFIED = re.compile(r"^[-+]\s*:modified:\s*(.*?)\s*$", re.IGNORECASE)

DATE_FORMATS = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d")


def repo_root():
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout.strip()


def git(root, *args):
    return subprocess.run(
        ["git", "-C", root, *args], check=False, capture_output=True, text=True
    )


def parse_date(value):
    """Parse a Pelican metadata date into a date, or None if invalid."""
    value = value.strip()
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        pass
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def staged_diff(root, path):
    """Diff of the staged changes for path; falls back to diff vs HEAD."""
    for args in (["diff", "--cached", "--", path], ["diff", "HEAD", "--", path]):
        res = git(root, *args)
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout
    return ""


def check_file(root, path):
    """Return a list of violation messages for one content file."""
    if git(root, "cat-file", "-e", f"HEAD:{path}").returncode != 0:
        return []  # new file: nothing to bump yet
    deleted = git(
        root, "diff", "--cached", "--name-only", "--diff-filter=D", "--", path
    )
    if deleted.stdout.strip():
        return []  # deleted file
    diff = staged_diff(root, path)
    if not diff:
        return []  # not modified in this commit

    old_values = []
    new_values = []
    content_changed = False
    for line in diff.splitlines():
        if line.startswith(("+++", "---")) or not line.startswith(("+", "-")):
            continue
        m = MD_MODIFIED.match(line) or RST_MODIFIED.match(line)
        if m:
            (new_values if line.startswith("+") else old_values).append(m.group(1))
        else:
            content_changed = True

    violations = []
    if content_changed and not new_values:
        violations.append(
            "content changed but the Modified:/:modified: date was not "
            "updated (bump it to today's date)"
        )
    elif new_values:
        new = parse_date(new_values[-1])
        if new is None:
            violations.append(f"Modified date {new_values[-1]!r} is not a valid date")
        elif old_values:
            old = parse_date(old_values[-1])
            if old is not None and new < old:
                violations.append(
                    f"Modified date {new} is older than the previous {old}"
                )
    return violations


def main(argv):
    if not argv:
        return 0
    root = repo_root()
    failed = False
    for path in argv:
        for message in check_file(root, path):
            print(f"{path}: {message}")
            failed = True
    if failed:
        print("\nModified content files must bump their Modified/:modified: date.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
