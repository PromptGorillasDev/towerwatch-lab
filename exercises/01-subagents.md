# 01 · Subagents: let a helper do the digging

**Time:** 25 min · **Docs:** [Create custom subagents](https://code.claude.com/docs/en/sub-agents)

## The question

The towers log every event in `data/logs/` (40 files, one per tower).

> Which towers had their camera offline for **more than 15 minutes in total** on
> **3 December 2026** (UTC, 00:00 up to 24:00)?

## Part A · Ask it straight (the wall)

Start a fresh session (`claude -n logs`) and ask the question. When Claude has answered:

```
/context
/usage
```

Write down the context percentage and the cost. All the logs Claude read, every search
result and every script output now sit in your conversation, and stay there for every
next question.

## Part B · Ask a subagent

```
/clear
Use a subagent to answer this, and give me only the tower ids: <the question>
```

Run `/context` and `/usage` again. What changed? The subagent read the logs in its **own**
context window. Only its answer came back.

## Part C · Build your own specialist

Ask Claude to create `.claude/agents/log-analyst.md`:

- name `log-analyst`, used for questions about the tower logs
- may only use `Read`, `Grep`, `Glob` and `Bash`
- runs on `haiku`, the fast and cheap model
- answers in a fixed format: **Answer**, **How I found it**, **Doubts**

Open the file and read it. Then `/clear` and ask:

```
Ask the log-analyst: <the question>
```

While it runs, type `/tasks` and look at which model it uses.

## Check

Put the tower ids in `answers/01.txt` (any format) and run `python3 lab.py check 1`.

Hint if it fails: the edges matter. An outage that crosses midnight only counts for the part
on 3 December, and *more than* 15 means 15 itself doesn't count.

## When to use a subagent

| use a subagent when | keep it in your own conversation when |
|---|---|
| you only need the result, not the search | each step depends on what the last one found |
| the search would flood your context | you want to steer along the way |
| a cheap model or fresh eyes help | it's a quick, small change |

Need a helper that **does** know your whole conversation? `/subtask <task>` starts a
*forked* subagent: same context as you, its own window for the work.
