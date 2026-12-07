# 05 · Agent teams: one detective, or three who argue

**Time:** 35 min, plus 20 min for the optional part E · **Docs:** [Orchestrate teams of Claude Code sessions](https://code.claude.com/docs/en/agent-teams) · experimental, off by default

## When is a team worth it?

An agent team is a group of Claude sessions with one lead. The teammates share a task list
and send each other messages directly, so they can challenge each other's work instead of
only reporting back to you. The docs name four situations where that pays off:

- **Research and review:** several teammates look at different sides of a problem at the
  same time, then share and challenge each other's findings.
- **New modules or features:** each teammate owns a separate piece, without stepping on
  each other.
- **Debugging with competing hypotheses:** teammates test different theories in parallel
  and converge on the answer faster.
- **Cross-layer coordination:** a change that spans frontend, backend and tests, with each
  layer owned by a different teammate.

A team is the wrong choice for sequential work, for edits to the same file, or for work
with many dependencies. There, one session or a few subagents do the job for far fewer
tokens.

In this exercise you try the third situation twice: first with a single session, then with
a team. You compare the two answers, how each one got there, and what each one cost.

## The case

Read `docs/incident-2026-12-09.md`. Two people climbed the fence of a site at night. One
tower raised an alert, and the tower right next to the gate stayed silent. The site
manager already has a theory: the battery ran out. They want you to confirm it.

The docs put it like this: when the cause is unclear, *a single agent tends to find one
plausible explanation and stop looking.* A report that already contains a plausible
explanation makes that even more likely.

## Part A · Turn agent teams on

For this repo only, in `.claude/settings.local.json`:

```json
{
  "env": { "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1" }
}
```

Start Claude in your own folder, on your main branch, with `claude --model sonnet`.

## Part B · One detective

Ask a single session, without a team:

```
Read docs/incident-2026-12-09.md and the logs in data/incident. Is the site manager
right? Find the root cause of TW-036 staying silent and tell me how sure you are.
Don't change any code.
```

Copy its conclusion into `answers/05-solo.txt` and note what `/usage` shows. Don't fix
anything yet.

## Part C · Three detectives who try to prove each other wrong

Run `/clear`, then:

```
Read docs/incident-2026-12-09.md. Create an agent team with three teammates on Sonnet to
investigate why TW-036 raised no alert. Give each one a different starting hypothesis:
1. "power": the battery ran too low for the tower to work properly
2. "camera": the camera outage that night explains it
3. "software": something between the log line and the alert drops the event
Have them message each other and try to disprove each other's theories, like a scientific
debate. Nobody edits code. Wait for your teammates to finish, then write the root cause
they agree on, with the log lines that prove it, to answers/05.txt.
```

While they work:

- Use `↑` `↓` in the agent panel below the prompt, then `Enter`, to look at a teammate.
  You can type there to message that teammate yourself.
- `Ctrl+T` shows the shared task list.
- Read what the teammates send each other. The arguments are the point of this exercise.

When they're done, ask the lead to shut down each teammate by name. Then note `/usage`
again.

## Part D · Compare, then fix

Put `answers/05-solo.txt` and `answers/05.txt` side by side and ask yourself:

- Did both land on the same cause? Which one is backed by a log line?
- How many theories did the single session really test before it stopped?
- What did the team cost compared to the single session? Was it worth it here?

Sometimes the single session gets it right, and sometimes it confirms the manager's guess.
Either way, the difference you're looking for is in how the theories were ruled out.

Now fix the root cause in one normal session, with a test. That is sequential work in one
file, so it doesn't need a team.

## Check

`python3 lab.py check 5a`

## Part E · Optional: a builder and a checker (T-104)

In exercise 03 the T-104 session said it was done, and its tests were green. Yet
`python3 lab.py check 5b` fails: the ticket has six acceptance criteria and the tests cover
only two. The agent that built the code also judged it. That is like marking your own exam.

This is the "new modules or features" situation, with one extra role: a checker who sends
findings straight back to the builder.

```
Create an agent team for tickets/T-104.md. Spawn two teammates that use Sonnet:
- "builder" owns towerwatch/forecast.py and makes it meet every acceptance criterion.
- "checker" owns tests/test_forecast.py: one test per acceptance criterion. It reviews the
  builder's code against the ticket and sends its findings straight to the builder.
They keep going until the checker has no findings left. Wait for your teammates to finish
before you report back to me.
```

Check with `python3 lab.py check 5b`, and afterwards shut both teammates down by name.

## Subagents or a team?

| | subagents | agent team |
|---|---|---|
| context | their own; the result goes back to the caller | their own; fully independent |
| who talks to whom | each subagent reports back to the main agent | teammates message each other directly |
| coordination | the main agent manages all the work | a shared task list, and teammates coordinate themselves |
| best for | focused tasks where only the result matters | complex work that needs discussion |
| cost | lower | higher: every teammate is a separate Claude session |

## Good to know

- Teammates start from the project's CLAUDE.md and the prompt the lead gives them, not from
  the lead's conversation. Put what they need in the prompt.
- Give each teammate its own files. Two teammates editing the same file overwrite each
  other.
- Teammates start in the lead's permission mode. If the lead bypasses permissions, the
  whole team does.
- Start small. The costs page in the docs mentions about seven times the tokens of one
  session when teammates run in plan mode. Use Sonnet for teammates, and shut them down when
  they're done.
- One team per session, and a teammate can't start its own team.
