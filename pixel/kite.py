# /// script
# requires-python = ">=3.10"
# ///
"""Hang visitors' kites.

Reads open issues as JSON on stdin: [{"number", "title", "author": {"login"}}].
An issue counts only if its title is exactly "kite: red", "blue", "gold" or "green".
Nothing else from the issue is used, so nothing a visitor types can reach the page.
Writes data/kites.json and prints one line per issue handled: number, colour.
To take a kite down, delete its line from data/kites.json.
"""
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data/kites.json"
TITLE = re.compile(r"\s*kite:\s*(red|blue|gold|green)\s*", re.I)
USER = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}")
KEEP = 10


def hang(kites, issues):
    done = []
    for it in sorted(issues, key=lambda i: i["number"]):
        m, user = TITLE.fullmatch(it["title"]), it["author"]["login"]
        if not m or not USER.fullmatch(user):
            continue
        colour = m.group(1).lower()
        kites = [k for k in kites if k["user"].lower() != user.lower()] + [{"user": user, "kite": colour}]
        done.append((int(it["number"]), colour))
    return kites[-KEEP:], done


if __name__ == "__main__":
    kites, done = hang(json.loads(DATA.read_text()), json.load(sys.stdin))
    if done:
        DATA.write_text("[\n" + ",\n".join("  " + json.dumps(k) for k in kites) + "\n]\n" if kites else "[]\n")
    for n, colour in done:
        print(n, colour)
