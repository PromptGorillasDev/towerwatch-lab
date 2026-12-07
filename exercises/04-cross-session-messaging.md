# 04 · Cross-session messaging: sessions that need each other

**Time:** 20 min · **Docs:** [Message your other Claude Code sessions](https://code.claude.com/docs/en/cross-session-messaging) · Claude Code v2.1.224 or later

## The wall

T-108 adds a firmware field to the log parser. T-109 builds a command on top of that field.
Two sessions in two worktrees can't see each other's code. So who tells T-109 what the
field is called?

## Part A · Work blind

```bash
claude -w t108 -n parser          # terminal 1
claude -w t109 -n firmware-cmd    # terminal 2
```

- `parser`: `Implement tickets/T-108.md.`
- `firmware-cmd`: `Implement tickets/T-109.md.`

When `firmware-cmd` has a first version, ask it: `Which field on Event do you use for the
firmware, and how do you know?` It is guessing.

## Part B · Let them talk

In `parser`:

```
Tell @firmware-cmd exactly how the new firmware field on Event works:
its name, its type and when it is None.
```

Watch the message arrive in the other terminal (`Ctrl+O` shows it in full). Let
`firmware-cmd` adjust its code. Then try `/list-agents` in either session.

## Part C · Merge

Commit both branches, exit, merge both into your own branch, and run the tests.

## Check

`python3 lab.py check 4`

## Who reports to whom

| | reports to |
|---|---|
| subagent | the session that started it |
| agent view session | you |
| your own sessions, with messaging | each other, when you or Claude send a message |
| agent team teammates | each other and the lead: next exercise |

Messages are plain text. A message can't approve a permission for the other session, and a
slash command inside a message doesn't run.
