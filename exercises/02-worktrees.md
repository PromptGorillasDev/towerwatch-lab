# 02 · Worktrees: two sessions, one repo

**Time:** 30 min · **Docs:** [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees)

Two tickets, `tickets/T-101.md` and `tickets/T-102.md`. You want both done at the same time.
Everything in this exercise is plain git on your own machine: no GitHub or GitLab needed.

## Part A · Two sessions in one folder (the wall)

**Step 1.** Open **two terminals**, both in the repo root. Start `claude` in each.

- Terminal 1: `Implement tickets/T-101.md and run the tests.`
- Terminal 2: `Implement tickets/T-102.md and run the tests.`

**Step 2.** When both are done, look in a third terminal:

```bash
git status
git diff --stat
```

One list of changed files. Nothing tells you which change belongs to which ticket.

**Step 3.** Look at the file both tickets need:

```bash
git diff towerwatch/cli.py
```

Find the lines of T-101 (the `battery` command) and of T-102 (the `--rule` filter). They sit
next to each other, sometimes in the same block. In VS Code you see the same in the Source
Control panel: click `cli.py`.

**Step 4.** Answer for yourself:

- How would you commit T-101 without T-102?
- Did a test run fail because of the **other** session's half-finished edit?

That is the wall: the work runs fine, but you can't take it apart per ticket anymore.

**Step 5.** Stop both sessions and throw the mess away:

```bash
git checkout -- . && git clean -fd towerwatch tests
```

## Part B · One worktree per session

**Step 6.** Same two tickets, now each in its own copy of the repo:

```bash
claude -w t101       # terminal 1
claude -w t102       # terminal 2
```

Give each the same prompt as before, and add: `When the tests pass, commit on your branch.`

**Step 7.** When both have committed, look in the third terminal:

```bash
git worktree list    # three folders: yours and two under .claude/worktrees/
git status           # your own folder: untouched
git log --oneline --graph --all
```

The graph shows two branches, `worktree-t101` and `worktree-t102`, each with its own commit
on top of `main`. Every ticket is now one commit you can take or leave. In VS Code: the
Source Control Graph at the bottom of the Source Control panel.

## Part C · Bring it together

**Step 8.** Exit both sessions (keep the worktrees when asked). In your own folder:

```bash
git merge worktree-t101
git merge worktree-t102      # conflict in cli.py: both tickets changed the same place
```

**Step 9.** Start `claude` and ask:
`Resolve the merge conflict. Keep both features. Run the tests, then commit the merge.`

**Step 10.** Look at the graph again:

```bash
git log --oneline --graph --all
```

Both branches now come together in one merge commit on `main`.

**Step 11.** Check:

```bash
python3 lab.py check 2
```

## Good to know

- A worktree is a fresh checkout. Ignored files such as `.env` are **not** in it. List the
  ones you need in `.worktreeinclude`.
- Worktrees stop agents from overwriting each other's files. They don't stop two tickets
  from touching the same code: that conflict comes at the merge, and you saw who solves it.
