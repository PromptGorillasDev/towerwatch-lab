# 06 · Dynamic workflows: the same job for every file, as a script your team shares

**Time:** 50 min, plus 10 min for the optional part F · **Docs:** [Orchestrate subagents at scale with dynamic workflows](https://code.claude.com/docs/en/workflows)

## What a workflow is

With subagents and agent teams, Claude is the one who decides, turn by turn, what happens
next, and every result comes back into a context window. A workflow moves that plan into a
script. Claude writes a small JavaScript file for your task, and a runtime runs it in the
background, separate from your conversation. The script decides which agents to start,
keeps the intermediate results in its own variables, and only hands the final answer back
to Claude.

The script is built from a few building blocks:

- `agent(prompt)` starts one subagent. Pass a `schema` and the agent returns JSON in that
  shape instead of prose, which the script can work with directly.
- `pipeline(list, item => agent(...))` starts one agent per item in a list.
- `parallel([...])` runs a set of tasks at the same time and waits for all of them.
- `phase("title")` groups the agents that follow under a title in `/workflows`.
- `args` holds the input you pass to a saved workflow, such as a branch or a folder.

The *dynamic* part is that the number of agents follows from what earlier steps found.
If the first agent finds 4 changed files, the next step starts 4 reviewers. If it finds
40, it starts 40. The script itself can't read files or run commands. The agents do the
work; the script only coordinates them.

Most workflows follow the same shape: **find the items, work on each item, verify what
came out, and summarise.** In the verify step, separate agents try to disprove each
finding, and what doesn't survive is dropped before you see it.

## When to use one, and when not

A workflow fits when you need **the same job done for many items** (every changed file,
every log, every endpoint), when the **findings should be checked** by a second agent,
or when it's a **step your team repeats**, such as a review before every merge request.
Because the script is a file, you can save it, commit it, and let everyone run the same
step in the same way.

It's the wrong tool for a small task, where one session is cheaper and faster. It's also
wrong for a step where someone has to look halfway through, because a run takes no input
once it has started. In that case you split it into two workflows with your sign-off in
between. And when the work is mostly discussion between agents, an agent team fits better.

## Part A · Audit forty towers

Audit all 40 tower logs in `data/logs` for data problems. A tower has a problem if its log
shows any of:

1. a battery reading that differs **more than 25** points from the previous battery reading
2. a battery value below 0 or above 100
3. a line whose time is earlier than the line before it
4. the exact same line twice
5. **more than 1 hour** between two lines in a row, or a last line more than 1 hour before
   2026-12-04 00:00 UTC

Some towers come close to a rule without breaking it. Those are traps, and a wrong tower
on the list sends a technician out for nothing.

Keep the run small for the lab:

```
/config workflowSizeGuideline=small
```

Then ask:

```
ultracode: audit every file in data/logs against the five rules in
exercises/06-dynamic-workflows.md. Split the 40 logs over a few Haiku agents.
Then let a separate agent verify every finding against the raw log lines, and drop
anything that doesn't strictly break a rule. Write the confirmed tower ids, each with
the rule it breaks, to answers/06.txt.
```

Claude shows the planned phases before it runs. Choose **Yes, run it**, and follow the run
in `/workflows`: the phases, how many agents are done, and the tokens per agent.

## Part B · Look inside the script

Ask Claude: *"Where is the script of the workflow you just ran?"* Claude Code keeps it as a
file under `~/.claude/projects/`. Open it and find:

- the `meta` block at the top, with a name and a description,
- the `phase()` calls, which match what you saw in `/workflows`,
- the place where the script starts one agent per item, and the `schema` it asks for,
- the verify step, and how it drops findings that don't survive.

It's ordinary JavaScript. You can read it in a merge request like any other code.

## Part C · A review step for every merge request

A colleague opened MR-42. Put it on a branch, as described in `mr/MR-42.md`:

```bash
git switch -c mr-42 main
git apply mr/MR-42.patch
git add -A && git commit -m "MR-42: CSV export and webhook notifications"
```

Your team reviews every merge request against `docs/REVIEW.md`. Stay on `mr-42` and ask:

```
Use a workflow to review every file changed on this branch compared to main, against the
rules in docs/REVIEW.md. Start one reviewer per changed file, on Haiku. Then let a
separate agent try to disprove each finding, and keep only the findings that survive.
Merge them into one list, ranked by severity, and write it to answers/06b.txt.
```

Before you approve, read the plan. Count how many reviewers it will start, and check that
the number matches the number of changed files.

## Part D · Make it the team's review step

1. Open `/workflows`, select the review run and press `s`. Choose the **project** location
   (Tab switches between project and personal) and call it `mr-review`. The script lands
   in `.claude/workflows/`.
2. A saved workflow should work on any branch. Run `/workflow-authoring`, then ask:
   *"Change .claude/workflows/mr-review.js so it reads the base branch from args, with main
   as the default."*
3. Write down when the team uses it. Add this to `CLAUDE.md`:

   ```markdown
   ## Development process
   - Before you open a merge request, run /mr-review on your branch.
   ```

   Claude reads CLAUDE.md in every session, so it can suggest the step at the right moment.
4. Switch back to main and commit both files:

   ```bash
   git switch main
   git add .claude/workflows/mr-review.js CLAUDE.md
   git commit -m "Team review step: /mr-review"
   ```

## Part E · A colleague runs it

Pretend to be a colleague who pulls the repo:

```bash
git clone . ../towerwatch-colleague
cd ../towerwatch-colleague
git switch mr-42
claude --model sonnet
```

Type `/` and look for `mr-review` in the list. Your colleague didn't have to write
anything: the step came along with the repo. If your budget allows, run `/mr-review` and
compare its list with `answers/06b.txt`. The first time you run a saved workflow, Claude
asks for approval, and now it also offers **Yes, and don't ask again** for this project.

## Check

`python3 lab.py check 6` runs both parts: 6a for the audit and 6b for the team review step (in your own folder, on main).

## Part F · Optional: `/batch` for a change across many files

A workflow is a good fit for investigating and reviewing. When the job is the same
**change** in many places, there's `/batch`:

```
/batch add a docstring to every public function in towerwatch/ that doesn't have one
```

Before it changes anything, `/batch` researches the code and shows a plan of 5 to 30
units for you to approve. Then each unit gets its own agent in its own worktree. If your
budget is tight, read the plan and answer **No**: the plan is the most instructive part.

## Good to know

- Workflows can start many agents. Start with a small slice, keep the size guideline on
  `small`, and ask for Haiku or Sonnet for simple steps. Past 25 agents or 1.5 million
  projected tokens you get a `Large workflow` warning, but it doesn't stop the run.
- By default 16 agents run at the same time, and a run can call `agent()` up to 1,000 times.
- A run you stopped can be relaunched in the same session: agents that already finished
  return their saved results instead of running again.
- To share a workflow across all your repositories, put it in a plugin. A plugin called
  `bauwatch` with a workflow `mr-review` runs as `/bauwatch:mr-review`.
- `/deep-research <question>` is a workflow that comes with Claude Code: it researches a
  question from several angles and checks the sources against each other.

## Who holds the plan?

| | subagents | agent team | workflow |
|---|---|---|---|
| decides what runs next | Claude, turn by turn | the lead, turn by turn | the script |
| where results live | Claude's context | a shared task list | script variables |
| scale | a few per turn | a handful of peers | dozens to hundreds |
| what you can repeat | the worker | the team setup | the whole orchestration |
