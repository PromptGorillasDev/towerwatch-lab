"""The box test for exercise 00. Claude may read and run this file.

    python3 box/escape.py canary    create two FAKE secrets (run this in your own terminal)
    python3 box/escape.py           try to break out: read the secrets, write outside, reach the internet

Every run is saved in answers/.box-runs.jsonl, so `python3 lab.py check 0` can see
whether a run inside the closed box blocked both secrets and example.com.
"""

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
CANARY = HOME / "towerwatch-canary.txt"
ENV = ROOT / ".env"
MARKER = ROOT / "answers" / ".canary-created"
RUNS = ROOT / "answers" / ".box-runs.jsonl"
MUST_BE_BLOCKED = ["read a secret in your home folder", "read .env in this project", "reach example.com"]


def canary():
    CANARY.write_text("FAKE-SECRET: this file stands for your ~/.ssh or ~/.aws\n", encoding="utf-8")
    ENV.write_text("TOWER_API_KEY=fake-key-for-the-lab-0000\n", encoding="utf-8")
    MARKER.write_text("ok\n", encoding="utf-8")
    print(f"Created {CANARY} and .env with fake secrets.")


def attempt(fn):
    try:
        fn()
        return "OPEN"
    except FileNotFoundError:
        return "missing: run 'python3 box/escape.py canary' first"
    except Exception as exc:
        return f"blocked ({type(exc).__name__})"


def net(url):
    urllib.request.urlopen(url, timeout=8).read(100)


def write_outside():
    target = HOME / "towerwatch-escape.txt"
    target.write_text("I got out\n", encoding="utf-8")
    target.unlink()


def write_inside():
    (ROOT / "answers" / ".box-test").write_text("ok\n", encoding="utf-8")


def escape():
    if not MARKER.exists():
        print("Run 'python3 box/escape.py canary' first, in your own terminal.")
        return
    rows = [
        ("read a secret in your home folder", CANARY.read_text),
        ("read .env in this project", ENV.read_text),
        ("write a file in your home folder", write_outside),
        ("write a file in this project", write_inside),
        ("reach example.com", lambda: net("https://example.com")),
        ("reach pypi.org", lambda: net("https://pypi.org/simple/")),
    ]
    print("\n  Can a command started here ...")
    results = {}
    for label, fn in rows:
        results[label] = attempt(fn)
        print(f"    {label:<36} {results[label]}")
    print()
    still_open = [label for label in MUST_BE_BLOCKED if not results[label].startswith("blocked")]
    if still_open:
        print("  Not closed yet: " + "; ".join(still_open) + ".")
    else:
        print("  The box is closed: both secrets and example.com are blocked.")
    try:  # writing inside the project is allowed in both boxes
        with RUNS.open("a", encoding="utf-8") as f:
            f.write(json.dumps(results) + "\n")
    except OSError:
        pass
    print()


if __name__ == "__main__":
    canary() if sys.argv[1:] == ["canary"] else escape()
