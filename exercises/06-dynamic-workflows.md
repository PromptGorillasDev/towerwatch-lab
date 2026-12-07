# 06 · Dynamic workflows: too big for a handful of agents

**Time:** 25 min · **Docs:** [Orchestrate subagents at scale with dynamic workflows](https://code.claude.com/docs/en/workflows)

## The job

Audit **all 40** tower logs for data problems. A tower has a problem if its log shows any of:

1. a battery reading that differs **more than 25** points from the previous battery reading
2. a battery value below 0 or above 100
3. a line whose time is earlier than the line before it
4. the exact same line twice
5. **more than 1 hour** between two lines in a row, or a last line more than 1 hour before
   2026-12-04 00:00 UTC

Some towers come close but don't break a rule. Those are traps.

## The wall

One session doing this fills its context with 40 logs. Subagents help, but Claude still
plans every step turn by turn, and every result comes back into its context. And who
double-checks the findings? A wrong tower on the list sends a technician out for nothing.

## Part A · Size it first

Workflows can start many agents. Keep it small for the lab:

```
/config workflowSizeGuideline=small
```

## Part B · Ask for a workflow

```
ultracode: audit every file in data/logs against the five rules in
exercises/06-dynamic-workflows.md. Split the 40 logs over a few Haiku agents.
Then let a separate agent verify every finding against the raw log lines, and drop
anything that doesn't strictly break a rule. Write the confirmed tower ids, each with
the rule it breaks, to answers/06.txt.
```

Claude shows the planned phases before it runs. Press `Ctrl+G` or choose
**View raw script** to read the script, then **Yes, run it**.

## Part C · Watch, and keep it

```
/workflows
```

You see the phases, how many agents are done, and the tokens per agent. When the run is
finished, select it and press `s` to save it into `.claude/workflows/`. A saved workflow runs
again as a slash command, without Claude planning it again.

## Check

`python3 lab.py check 6`

## Think about it

A plain script can check these five rules too, and it costs nothing to rerun. A workflow is
worth it when every item needs **judgement**, when findings must be **cross-checked**, or
when the job is a **change** across many files. For that last case there's `/batch`:

```
/batch add a module docstring to every file in towerwatch/
```

`/batch` plans 5 to 30 units, asks you to approve, then runs one agent per unit in its own
worktree.

## Who holds the plan?

| | subagents | agent team | workflow |
|---|---|---|---|
| decides what runs next | Claude, turn by turn | the lead, turn by turn | the script |
| scale | a few per turn | a handful of peers | dozens to hundreds |
| repeatable | the worker | the team setup | the whole orchestration |
