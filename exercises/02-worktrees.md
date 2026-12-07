# 02 · Worktrees: two sessions, one repo

**Time:** 30 min · **Docs:** [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees)

Two tickets, `tickets/T-101.md` and `tickets/T-102.md`. You want both done at the same time.

## Part A · Two sessions in one folder (the wall)

Open **two terminals**, both in the repo root. Start `claude` in each.

- Terminal 1: `Implement tickets/T-101.md and run the tests.`
- Terminal 2: `Implement tickets/T-102.md and run the tests.`

While they work, open a third terminal and look:

```bash
git status
git diff --stat
```

Questions:

- Whose changes are in `towerwatch/cli.py`?
- Did a test run fail because of the **other** session's half-finished edit?
- How would you commit T-101 without T-102?

Stop both sessions and throw the mess away:

```bash
git checkout -- . && git clean -fd towerwatch tests
```

## Part B · One worktree per session

Same two tickets, now each in its own copy of the repo:

```bash
claude -w t101       # terminal 1
claude -w t102       # terminal 2
```

Give each the same prompt as before, and add: `When the tests pass, commit on your branch.`

In the third terminal:

```bash
git worktree list    # three folders now: yours and two under .claude/worktrees/
git branch           # worktree-t101 and worktree-t102
git status           # your own folder: untouched
```

## Part C · Bring it together

Exit both sessions (keep the worktrees when asked). In your own folder:

```bash
git merge worktree-t101
git merge worktree-t102      # conflict in cli.py: both tickets changed the same place
```

Start `claude` and ask: `Resolve the merge conflict. Keep both features. Run the tests.`

## Check

`python3 lab.py check 2` on your main branch.

## Good to know

- A worktree is a fresh checkout. Ignored files such as `.env` are **not** in it. List the
  ones you need in `.worktreeinclude`.
- Worktrees stop agents from overwriting each other's files. They don't stop two tickets
  from touching the same code: that conflict comes at the merge, and you saw who solves it.
