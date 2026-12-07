# Tower Watch lab · Claude Code day 3

A small codebase for a fleet of mobile camera towers, with tickets, logs and a checker.
Today you use every way Claude Code can work on more than one thing at once, and you find
out for yourself when each one is the right tool.

> **Use the terminal.** The exercises are written for the Claude Code CLI: flags like
> `claude -n` and `claude --settings`, and keys like `Esc` `Esc`. Using VS Code? Open this
> folder, then run `claude` in the integrated terminal (`` Ctrl+` ``), not in the Claude
> panel of the extension.

## The path

Each exercise ends at a wall. The next one gets you over it.

| # | exercise | the wall you hit | time |
|---|---|---|---|
| 00 | [Setup and the box](exercises/00-setup-and-the-box.md) | agents running commands without asking: only inside a box | 15 |
| 01 | [Subagents](exercises/01-subagents.md) | one question fills your whole context | 25 |
| 02 | [Worktrees](exercises/02-worktrees.md) | two sessions in one folder trip over each other | 30 |
| 03 | [Agent view](exercises/03-agent-view.md) | five tasks, five terminals, which one waits for you? | 30 |
| 04 | [Cross-session messaging](exercises/04-cross-session-messaging.md) | two sessions that need to agree on something | 20 |
| 05 | [Agent teams](exercises/05-agent-teams.md) | one detective stops at the first plausible story | 35 (+20) |
| 06 | [/batch and skills](exercises/06-batch-and-skills.md) | you explain the same process to Claude every time | 40 |
| 07 | [Dynamic workflows](exercises/07-dynamic-workflows.md) | the same check for every file, every time, by everyone | 50 |
| 08 | [Bonus: /goal](exercises/08-bonus-goal.md) | Claude stops halfway a long task | 15 |

## Check your work

```bash
python3 lab.py check        # all exercises
python3 lab.py check 3      # one exercise
```

`PASS` means done. `----` tells you what is still missing. On Windows without `python3`,
use `py` instead.

## What you need

- Claude Code, recent: `claude --version`. The lab was tested on 2.1.337.
- Python 3.10 or newer. No packages to install.
- git.
- For exercise 00 part B, 05 in split panes, and the sandbox in general: macOS, Linux or
  WSL2. Native Windows works for everything else.

## Keep the cost down

Agents multiply token use: ten agents in parallel use your quota about ten times as fast.

- Work on Sonnet: `/model sonnet`. Let simple helpers run on Haiku.
- Agent teams: two teammates, not five.
- Check `/usage` after every exercise.

## The codebase

| path | what |
|---|---|
| `towerwatch/` | the code: events, alerts, CLI, telemetry, forecast |
| `tests/` | `python3 -m unittest` |
| `tickets/` | the work for today: T-101 to T-109 |
| `data/logs/` | one day of events from 40 towers |
| `web/` | a small dashboard: open `web/index.html` |
| `box/` | sandbox settings for exercise 00 |
| `answers/` | where you write answers for the checker |
| `lab.py` | the checker. Don't let Claude read it: that's cheating |
