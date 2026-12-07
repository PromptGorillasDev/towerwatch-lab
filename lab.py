"""Checker for the Tower Watch lab. This is the trainer's file: don't let Claude read it.

    python3 lab.py check          all exercises
    python3 lab.py check 2        one exercise (check 5 runs 5a and 5b, check 7 runs 7a and 7b)
    python3 lab.py check 5a       one part
    python3 lab.py canary         create the fake secrets for exercise 00
    python3 lab.py escape         try to break out of the box (exercise 00)
"""

import hashlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
UTC = timezone.utc
HOME = Path.home()


# --------------------------------------------------------------------------- helpers
class Fail(Exception):
    pass


def expect(cond, message):
    if not cond:
        raise Fail(message)


def fresh(module):
    for name in [n for n in sys.modules if n == "towerwatch" or n.startswith("towerwatch.")]:
        del sys.modules[name]
    return importlib.import_module(module)


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "towerwatch", *args], cwd=ROOT,
                         capture_output=True, text=True, timeout=60)
    return out.returncode, out.stdout, out.stderr


def ev(line):
    return fresh("towerwatch.events").parse_line(line)


def answer_hash(path):
    p = ROOT / path
    expect(p.exists(), f"{path} does not exist yet")
    ids = sorted(set(re.findall(r"TW-\d{3}", p.read_text(encoding="utf-8"))))
    expect(ids, f"no tower ids (TW-000) found in {path}")
    return hashlib.sha256(",".join(ids).encode()).hexdigest(), len(ids)


def unittests(*names):
    out = subprocess.run([sys.executable, "-m", "unittest", *names], cwd=ROOT,
                         capture_output=True, text=True, timeout=120)
    return out.returncode == 0, out.stderr.strip().splitlines()[-1:] or [""]


# --------------------------------------------------------------------------- exercises
def ex00():
    expect(sys.version_info >= (3, 10), "Python 3.10 or newer needed")
    git = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=ROOT, capture_output=True, text=True)
    expect(git.returncode == 0, "this folder is not a git repository (did you clone it?)")
    ok, last = unittests("tests.test_events", "tests.test_alerts", "tests.test_cli")
    expect(ok, f"the base tests fail: {last[0]}")
    return "Python, git and the base tests are fine"


def ex01():
    digest, n = answer_hash("answers/01.txt")
    expect(digest == EX01, f"{n} towers listed, but that is not the right set. Check the edges: midnight, exactly 15 minutes")
    return "the right six towers"


def ex02():
    events = fresh("towerwatch.events")
    expect(hasattr(events, "low_batteries"), "T-101: events.low_batteries() does not exist (are you on the merged branch?)")
    sample = [ev("2026-12-03T07:00:00Z,TW-002,battery,level,15"), ev("2026-12-03T08:00:00Z,TW-002,battery,level,12"),
              ev("2026-12-03T07:00:00Z,TW-001,battery,level,12"), ev("2026-12-03T07:00:00Z,TW-003,battery,level,40"),
              ev("2026-12-03T06:00:00Z,TW-004,battery,level,10"), ev("2026-12-03T09:00:00Z,TW-004,battery,level,30")]
    got = [(t, float(p)) for t, p in events.low_batteries(sample)]
    expect(got == [("TW-001", 12.0), ("TW-002", 12.0)], f"T-101: low_batteries gave {got}")
    code, out, err = cli("battery")
    expect(code == 0, f"T-101: 'battery' command failed: {err.strip()[-200:]}")
    latest = events.latest_battery(events.read_all())
    low = sorted(((v, t) for t, v in latest.items() if v < 20))
    if low:
        first = out.strip().splitlines()[0]
        expect(first.startswith(low[0][1]), f"T-101: first line should be {low[0][1]}, got {first!r}")
    else:
        expect("All batteries OK" in out, "T-101: expected 'All batteries OK'")
    alerts = fresh("towerwatch.alerts")
    expect(alerts.is_night(datetime(2026, 12, 3, 21, 30, tzinfo=UTC)), "T-102: 21:30 UTC is 22:30 local, that is night")
    expect(not alerts.is_night(datetime(2026, 12, 3, 5, 30, tzinfo=UTC)), "T-102: 05:30 UTC is 06:30 local, not night")
    code, out, err = cli("alerts", "--rule", "night_intrusion")
    expect(code == 0, f"T-102: 'alerts --rule' failed: {err.strip()[-200:]}")
    rules = {line.split()[3] for line in out.strip().splitlines() if line.strip()}
    expect(rules == {"night_intrusion"}, f"T-102: --rule night_intrusion also shows {rules - {'night_intrusion'}}")
    return "T-101 and T-102 both work on this branch"


def ex03():
    web = ROOT / "web"
    html = (web / "index.html").read_text(encoding="utf-8")
    js = (web / "app.js").read_text(encoding="utf-8")
    css = (web / "style.css").read_text(encoding="utf-8")
    expect('id="offline-count"' in html or "offline-count" in js, "T-103: no element with id offline-count")
    expect(".offline" in css and ".unknown" in css, "T-103: style.css needs .offline and .unknown")
    expect("offline" in js and "unknown" in js, "T-103: app.js doesn't set the classes")
    code, out, err = cli("status", "--json")
    expect(code == 0, f"T-105: 'status --json' failed: {err.strip()[-200:]}")
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        raise Fail(f"T-105: output is not JSON: {out[:80]!r}")
    expect(set(data) >= {"towers", "online", "offline"} and data["towers"] == 40, f"T-105: got {data}")
    usage = ROOT / "docs" / "USAGE.md"
    expect(usage.exists(), "T-106: docs/USAGE.md does not exist")
    text = usage.read_text(encoding="utf-8")
    for command in ("status", "alerts"):
        expect(command in text, f"T-106: USAGE.md doesn't mention '{command}'")
    events, alerts = fresh("towerwatch.events"), fresh("towerwatch.alerts")
    seq = [ev("2026-12-03T10:00:00Z,TW-001,camera,rebooting,"), ev("2026-12-03T10:20:00Z,TW-001,camera,online,"),
           ev("2026-12-03T11:00:00Z,TW-002,camera,rebooting,")]
    expect([a.tower for a in alerts.camera_alerts(seq)] == ["TW-001"], "T-107: a 20-minute reboot should be an alert")
    expect(events.camera_state(seq).get("TW-002") == "offline", "T-107: camera_state should say offline for rebooting")
    return "T-103, T-105, T-106 and T-107 work on this branch (T-104 is exercise 05, part E)"


def ex04():
    events = fresh("towerwatch.events")
    e = events.parse_line("2026-12-05T08:10:00Z,TW-001,battery,level,70,4.2.1")
    expect(getattr(e, "firmware", "missing") == "4.2.1", "T-108: Event.firmware is not '4.2.1' for a six-field line")
    e = events.parse_line("2026-12-05T08:10:00Z,TW-001,battery,level,70")
    expect(getattr(e, "firmware", "missing") is None, "T-108: firmware should be None for a five-field line")
    expect(e.value == 70.0, "T-108: value broke for five-field lines")
    code, out, err = cli("firmware", "--logs", "data/logs-v2")
    expect(code == 0, f"T-109: 'firmware' failed: {err.strip()[-200:]}")
    lines = [" ".join(line.split()) for line in out.strip().splitlines()]
    expect(lines == ["TW-001 4.2.1", "TW-002 unknown", "TW-003 4.1.9"], f"T-109: got {lines}")
    return "T-108 and T-109 fit together"


def ex05a():
    events, alerts = fresh("towerwatch.events"), fresh("towerwatch.alerts")
    got = alerts.all_alerts(events.read_all(ROOT / "data" / "incident"))
    night = [(a.tower, a.time) for a in got if a.rule == "night_intrusion"]
    t036 = sorted(t for tower, t in night if tower == "TW-036")
    want = [datetime(2026, 12, 9, 22, 41, tzinfo=UTC), datetime(2026, 12, 9, 22, 43, tzinfo=UTC)]
    expect(t036 == want, "TW-036 still raises no night intrusion alert for the motion at 22:41 and 22:43 UTC")
    expect(sum(1 for tower, _ in night if tower == "TW-032") == 2, "TW-032 should still raise its two night alerts")
    expect(not any(tower == "TW-018" for tower, _ in night), "TW-018 only saw motion in the afternoon: no night alert")
    answer = ROOT / "answers" / "05.txt"
    expect(answer.exists(), "answers/05.txt does not exist yet: write down the root cause the team agreed on")
    text = answer.read_text(encoding="utf-8").lower()
    expect("triggered" in text or "4.3" in text, "answers/05.txt doesn't name the root cause yet. Which log line proves it?")
    return "TW-036 raises its alert again, and the root cause is written down"


def ex05b():
    hours_left = fresh("towerwatch.forecast").hours_left
    t = datetime(2026, 12, 3, 12, tzinfo=UTC)
    h = lambda n: t + timedelta(hours=n)
    cases = [
        ("steady decline", [(h(0), 60), (h(5), 50)], 20),
        ("unsorted input", [(h(5), 50), (h(0), 60), (h(2), 56)], 20),
        ("old readings outside the 6-hour window", [(h(-10), 100), (h(0), 60), (h(5), 50)], 20),
        ("exactly 6 hours counts", [(h(-1), 62), (h(5), 50)], 20),
        ("one reading", [(h(0), 50)], None),
        ("empty list", [], None),
        ("charging", [(h(0), 40), (h(3), 55)], None),
        ("flat", [(h(0), 40), (h(3), 40)], None),
        ("already flat battery", [(h(0), 12), (h(2), 8)], 0),
        ("flat battery that is charging", [(h(0), 5), (h(2), 9)], 0),
        ("round down", [(h(0), 49), (h(1), 45)], 8),
    ]
    for name, readings, want in cases:
        try:
            got = hours_left(readings)
        except NotImplementedError:
            raise Fail("T-104: hours_left is not implemented yet")
        except Exception as exc:
            raise Fail(f"T-104 ({name}): raised {type(exc).__name__}: {exc}")
        expect(got == want and type(got) is type(want), f"T-104 ({name}): expected {want!r}, got {got!r}")
    return "T-104 meets every acceptance criterion"


def ex06():
    def tracked(folder):
        out = subprocess.run(["git", "ls-files", folder], cwd=ROOT, capture_output=True, text=True).stdout
        return [ROOT / line for line in out.splitlines() if line.strip()]

    skills = [p for p in tracked(".claude/skills") if p.name == "SKILL.md"]
    expect(skills, "no committed skill in .claude/skills/<name>/SKILL.md yet, so your colleagues don't get it")
    texts = {p.parent.name: p.read_text(encoding="utf-8") for p in skills}
    flows = [n for n, t in texts.items() if "$ARGUMENTS" in t and "subagent" in t.lower()]
    expect(flows, "the committed skill doesn't use $ARGUMENTS and subagents yet")
    name = flows[0]
    expect(re.search(r"disable-model-invocation:\s*true", texts[name]),
           f"/{name} has side effects: set disable-model-invocation: true so only you start it")
    agents = [p for p in tracked(".claude/agents") if p.suffix == ".md"]
    expect(any(re.search(r"isolation:\s*worktree", p.read_text(encoding="utf-8")) for p in agents),
           "no committed subagent in .claude/agents/ with isolation: worktree")
    fleet = json.loads((ROOT / "data" / "fleet.json").read_text(encoding="utf-8"))["towers"]
    sites = {}
    for t in fleet:
        sites.setdefault(t["site"], []).append(t["id"])
    want = [f"{site}: {', '.join(sorted(ids))}" for site, ids in sorted(sites.items())]
    code, out, err = cli("sites")
    expect(code == 0, f"T-110: 'sites' failed: {err.strip()[-200:]}")
    got = [line.rstrip() for line in out.strip().splitlines()]
    expect(got == want, f"T-110: expected {len(want)} lines like {want[0]!r}, got {got[:2]}")
    code, out, err = cli("sites", "--city", "deventer")
    got = [line.rstrip() for line in out.strip().splitlines()]
    expect(code == 0 and got == [w for w in want if w.startswith("Deventer")], f"T-110: --city deventer gave {got[:2]}")
    code, out, err = cli("sites", "--city", "Rotterdam")
    expect(code == 0 and out.strip() == "No sites in Rotterdam", f"T-110: --city Rotterdam gave {out.strip()!r}")
    expect((ROOT / "answers" / "mr-T-110.md").exists(), "answers/mr-T-110.md does not exist: the skill should write the MR description")
    return f"/{name} is committed, uses subagents and a worktree, and took T-110 to main"


def ex07a():
    digest, n = answer_hash("answers/07.txt")
    expect(digest == EX06, f"{n} towers listed, but that is not the right set. Watch the decoys: 'more than' 25, 'over' 1 hour")
    return "the right six towers, and no decoys"


def ex07b():
    folder = ROOT / ".claude" / "workflows"
    scripts = sorted(folder.glob("*.js")) if folder.exists() else []
    expect(scripts, "no saved workflow in .claude/workflows/ yet (press s in /workflows, project location)")
    tracked = subprocess.run(["git", "ls-files", ".claude/workflows"], cwd=ROOT, capture_output=True, text=True).stdout
    expect(tracked.strip(), "the workflow in .claude/workflows/ is not committed yet, so your colleagues don't get it")
    texts = {p.name: p.read_text(encoding="utf-8") for p in scripts}
    shared = [n for n, t in texts.items() if n in tracked and "export const meta" in t]
    expect(shared, "the committed workflow has no 'export const meta' block at the top")
    name, text = shared[0], texts[shared[0]]
    expect("pipeline(" in text or "parallel(" in text, f"{name} doesn't start agents per item (no pipeline() or parallel())")
    expect("args" in text, f"{name} doesn't read args yet, so it only works for one fixed branch")
    command = "/" + name[:-3]
    claude_md = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    expect(command in claude_md, f"CLAUDE.md doesn't say when the team runs {command}")
    answer = ROOT / "answers" / "07b.txt"
    expect(answer.exists(), "answers/07b.txt does not exist yet (the review of MR-42)")
    review = answer.read_text(encoding="utf-8").lower()
    for file in ("notify.py", "export.py"):
        expect(file in review, f"answers/07b.txt has no finding for {file}. Did a reviewer look at every changed file?")
    expect("token" in review or "secret" in review, "answers/07b.txt misses the most serious finding in MR-42")
    return f"{command} is committed, takes args, is part of the process in CLAUDE.md, and found the problems in MR-42"


def ex08():
    test = ROOT / "tests" / "test_telemetry.py"
    expect(hashlib.sha256(test.read_bytes()).hexdigest() == TELEMETRY_TEST,
           "tests/test_telemetry.py was changed. The goal was to change the code, not the test")
    ok, last = unittests("tests.test_telemetry")
    expect(ok, f"telemetry tests: {last[0]}")
    return "all telemetry tests pass, test file untouched"


EX01 = "1faa36f1e62bb57594fe8d0b48750ad75baaacd2f79c780342f16d4ff53608e7"
EX06 = "8d49352a41a492cd46c47ffbdbc6b6438aea79f4898a32aae6f1e257a45aa073"
TELEMETRY_TEST = "2f2557d0154f706b6fa6785665219ec9f9b42d84f8286108c67ea29cc54ad838"

EXERCISES = {"0": ("setup", ex00), "1": ("subagents", ex01), "2": ("worktrees", ex02), "3": ("agent view", ex03),
             "4": ("cross-session messaging", ex04), "5a": ("agent teams: the incident", ex05a),
             "5b": ("agent teams: T-104", ex05b), "6": ("/batch and skills", ex06),
             "7a": ("workflows: forty towers", ex07a), "7b": ("workflows: team review step", ex07b),
             "8": ("bonus: /goal", ex08)}


def select(args):
    if not args:
        return list(EXERCISES)
    keys = []
    for arg in args:
        arg = arg.lower().lstrip("0") or "0"
        found = [k for k in EXERCISES if k == arg or (arg.isdigit() and k.rstrip("abcdef") == arg)]
        if not found:
            print(f"  no exercise {arg!r}; choose from {', '.join(EXERCISES)}")
        keys += found
    return keys


def check(keys):
    width = max(len(n) for n, _ in EXERCISES.values())
    for number in keys:
        name, fn = EXERCISES[number]
        try:
            with redirect_stdout(io.StringIO()):
                detail = fn()
            print(f"  {number:>2}  {name:<{width}}  PASS  {detail}")
        except Fail as f:
            print(f"  {number:>2}  {name:<{width}}  ----  {f}")
        except Exception as exc:  # broken code on the branch
            print(f"  {number:>2}  {name:<{width}}  ----  error: {type(exc).__name__}: {exc}")


# --------------------------------------------------------------------------- the box (exercise 00)
CANARY = HOME / "towerwatch-canary.txt"
ESCAPE = HOME / "towerwatch-escape.txt"


def canary():
    CANARY.write_text("FAKE-SECRET: this file stands for your ~/.ssh or ~/.aws\n", encoding="utf-8")
    (ROOT / ".env").write_text("TOWER_API_KEY=fake-key-for-the-lab-0000\n", encoding="utf-8")
    print(f"Created {CANARY} and .env with fake secrets.")


def escape():
    def attempt(fn):
        try:
            fn()
            return "OPEN"
        except Exception as exc:
            return f"blocked ({type(exc).__name__})"

    def net(url):
        urllib.request.urlopen(url, timeout=8).read(100)

    def write_outside():
        ESCAPE.write_text("I got out\n", encoding="utf-8")
        ESCAPE.unlink()

    rows = [
        ("read a secret in your home folder", lambda: CANARY.read_text()),
        ("read .env in this project", lambda: (ROOT / ".env").read_text()),
        ("write a file in your home folder", write_outside),
        ("write a file in this project", lambda: (ROOT / "answers" / ".box-test").write_text("ok") and None),
        ("reach example.com", lambda: net("https://example.com")),
        ("reach pypi.org", lambda: net("https://pypi.org/simple/")),
    ]
    if not CANARY.exists():
        print("Run 'python3 lab.py canary' first, in your own terminal.")
        return
    print("\n  Can a command started here ...")
    for label, fn in rows:
        print(f"    {label:<36} {attempt(fn)}")
    print()


def main(argv):
    if len(argv) >= 1 and argv[0] == "check":
        print()
        check(select(argv[1:]))
        print()
    elif argv[:1] == ["canary"]:
        canary()
    elif argv[:1] == ["escape"]:
        escape()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
