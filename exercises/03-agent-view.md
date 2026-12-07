# 03 · Agent view: five tasks, one screen

**Time:** 30 min · **Docs:** [Manage multiple agents with agent view](https://code.claude.com/docs/en/agent-view) · research preview

## The wall

Two worktrees in two terminals worked. Now there are five tickets: T-103 to T-107.
Five terminals, five worktrees to create, and you keep switching tabs to see which one is
waiting for an answer.

## Part A · Dispatch

```bash
claude agents
```

Type one prompt per ticket in the input at the bottom, and press Enter after each:

```
Implement tickets/T-103.md. Run the tests. Commit on your branch when done.
Implement tickets/T-104.md. Run the tests. Commit on your branch when done.
Implement tickets/T-105.md. Run the tests. Commit on your branch when done.
Implement tickets/T-106.md. Commit on your branch when done.
Implement tickets/T-107.md. Run the tests. Commit on your branch when done.
```

## Part B · Steer

| key | what it does |
|---|---|
| `↑` `↓` | pick a session |
| `Space` | peek: see what it does, reply without leaving the list |
| `Enter` | attach: open the full conversation |
| `←` | back to the list (on an empty prompt) |
| `Ctrl+X` | stop a session |

Watch the states: **Working**, **Needs input**, **Ready for review**. Answer the ones that
wait for you. You can even close the terminal: the sessions keep running.
`claude agents` brings you back.

In another terminal:

```bash
git worktree list     # every session moved into its own worktree, by itself
git branch
```

You didn't create one worktree. Agent view does that before a session edits a file.

## Part C · Merge

When all five are ready, start a normal session in your own folder:

```
Merge the branches of the five sessions into my branch. Resolve conflicts, run the tests.
```

## Check

```bash
python3 lab.py check 3     # T-103, T-105, T-106, T-107
python3 lab.py check 5b    # T-104 ...?
```

Every session said **done**. Does check 5b agree? Keep the answer for exercise 05, part E.

## Good to know

- Each line you type in agent view starts a **new** session. Sessions don't share context.
- A session reports to **you**, not to the other sessions.
- Deleting a session in agent view also deletes its worktree, uncommitted work included.
- Ten agents at once use your quota roughly ten times as fast as one.
