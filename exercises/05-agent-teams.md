# 05 · Agent teams: a builder and a checker

**Time:** 30 min · **Docs:** [Orchestrate teams of Claude Code sessions](https://code.claude.com/docs/en/agent-teams) · experimental, off by default

## The wall

In exercise 03 the T-104 session said it was done, and its two tests were green. Run:

```bash
python3 lab.py check 5
```

The ticket has six acceptance criteria; the tests cover two. The agent that built the code
also judged it. That is like marking your own exam.

## Part A · Turn agent teams on

For this repo only, in `.claude/settings.local.json`:

```json
{
  "env": { "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1" }
}
```

Restart Claude in your own folder, on the branch where T-104 was merged.

## Part B · Build a team

```
Create an agent team for tickets/T-104.md. Spawn two teammates that use Sonnet:
- "builder" owns towerwatch/forecast.py and makes it meet every acceptance criterion.
- "checker" owns tests/test_forecast.py: one test per acceptance criterion. It reviews the
  builder's code against the ticket and sends its findings straight to the builder.
They keep going until the checker has no findings left. Wait for your teammates to finish
before you report back to me.
```

While they work:

- `↑` `↓` in the agent panel below the prompt, then `Enter`: look at a teammate and type to
  message it yourself (`x` stops a selected teammate)
- `Ctrl+T`: the shared task list
- Read what `checker` sends to `builder`. That conversation is the point.

When they're done: `Clean up the team.`

## Check

`python3 lab.py check 5`

## Why a team, and not a subagent?

A reviewer **subagent** reports to you once and is gone. To fix its findings, you start the
next round yourself. **Teammates** talk to each other and iterate without you.

| | subagent reviewer | agent team |
|---|---|---|
| who talks to whom | reviewer → you | builder ↔ checker, both → lead |
| rounds | one | until done |
| cost | low | high: every teammate is a full session |

## Rules for teams

- Teammates **don't** get worktrees. Give each its own files, as above, or they overwrite
  each other.
- Start small: two or three teammates. The docs mention about 7x the tokens of one session
  when teammates run in plan mode.
- Use Sonnet for teammates. Shut them down when they're done.
