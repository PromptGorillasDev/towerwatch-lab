# 07 · Bonus: keep going until it's green with /goal

**Time:** 15 min · **Docs:** [Keep Claude working toward a goal](https://code.claude.com/docs/en/goal)

`towerwatch/telemetry.py` should decode raw sensor frames. The spec is in
`docs/telemetry-spec.md`, there are 15 tests in `tests/test_telemetry.py`, and nothing is
implemented.

## The wall

A long task, and Claude stops halfway: "Shall I continue?" You want it to keep working until
a check you trust says done, and you want something other than the worker to judge that.

## Do it

```
/goal python3 -m unittest tests.test_telemetry exits 0, tests/test_telemetry.py is not
modified, or stop after 15 turns
```

The goal starts working right away. After every turn a small, fast model reads the
conversation and decides: not yet, met, or impossible. Run `/goal` without text to see the
status, turns and tokens so far.

## A good condition has

- **one measurable end state**: a test result, an exit code
- **how to prove it**: the command whose output shows it
- **what must not change**: here, the test file
- **a limit**: turns or time

## Check

`python3 lab.py check 7`

## Related

| | next turn starts when |
|---|---|
| `/goal` | the previous turn ends, until the condition holds |
| `/loop 5m <prompt>` | an interval has passed, for example polling a pipeline |
