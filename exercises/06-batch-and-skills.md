# 06 · /batch and your own process as a skill

**Time:** 40 min · **Docs:** [Extend Claude with skills](https://code.claude.com/docs/en/skills) · [`/batch` in the commands reference](https://code.claude.com/docs/en/commands)

## The idea

By now you've seen the separate pieces: subagents that dig in their own context, and
worktrees that give each session its own copy of the code. `/batch` puts them together. You
describe one large change, and Claude researches the code, splits the change into 5 to 30
independent units and shows you the plan. Once you approve, it starts one background
subagent per unit, each in its own worktree. Each subagent implements its unit, runs the
tests, and opens a pull request or reports what happened.

What makes `/batch` interesting is *what* it is. It isn't a program inside Claude Code. It's
a **skill**: a set of written instructions that Claude follows, using its normal tools to
start subagents and worktrees. And that means you can write a skill like it yourself, for
your own team's process.

## Part A · Watch /batch at work

A change that touches many files, with every unit independent of the others:

```
/batch add a docstring to every public function in towerwatch/ that doesn't have one
```

1. Before anything changes, read the plan. How many units did Claude make, and is the split
   sensible? If your budget is tight, answer **No** here: the plan is the most instructive
   part.
2. If you approve, run `git worktree list` and `git branch` in another terminal while it
   works, and look at `/tasks`. Every unit has its own worktree and branch.
3. When it's done, look at the diff of one branch. This lab has no remote, so the agents
   report what they did instead of opening a pull request.

## Part B · A skill is a folder with instructions

A skill is a folder with a `SKILL.md` file in it. At the top is a short frontmatter block
that says what the skill is for and how it may be used. Below that are the instructions,
written the way you would explain the process to a new colleague.

A few things make a skill more than a saved prompt:

- `$ARGUMENTS` is replaced with whatever you type after the command, such as a ticket id.
- A line like `` !`git status --short` `` runs before Claude reads the skill, so the
  instructions arrive with live data already filled in.
- `disable-model-invocation: true` means only you can start it. Use that for a process
  with side effects, so Claude doesn't decide on its own that the moment has come.
- The instructions can tell Claude to use subagents, and a subagent can be defined with
  `isolation: worktree`, so its edits land in a worktree of its own.

Where you put it decides who gets it: `.claude/skills/` in the repo for the whole team,
`~/.claude/skills/` for yourself in every project, or a plugin to share it across repos.

## Part C · Put your team's ticket process in a skill

Your team handles every ticket the same way: find the code it touches, implement it on a
branch, have someone check it against the acceptance criteria and the review checklist,
run the tests, and write a merge request description. Instead of explaining that to
Claude every time, you write it down once.

1. Ask Claude to create two subagents in `.claude/agents/`:
   - `implementer`: implements a ticket, runs the tests, commits on its own branch.
     It uses `model: sonnet` and `isolation: worktree`.
   - `ticket-reviewer`: read-only tools, `model: sonnet`. It checks a branch against the
     ticket's acceptance criteria and `docs/REVIEW.md`, and lists findings with file and line.
2. Then ask Claude to create `.claude/skills/ticket-flow/SKILL.md` with
   `disable-model-invocation: true` and `argument-hint: [ticket-id]`, and these steps:

   ```
   Take ticket $ARGUMENTS from tickets/ to a branch that is ready for a merge request.

   Current state of the repo:
   !`git status --short`

   1. Read tickets/$ARGUMENTS.md.
   2. Use the Explore subagent to find the code this ticket touches. Keep only its summary.
   3. Give the ticket and that summary to the implementer subagent.
   4. Let the ticket-reviewer subagent check the implementer's branch. Send its findings
      back to the implementer, at most two rounds.
   5. Run the tests on that branch.
   6. Write a merge request description to answers/mr-$ARGUMENTS.md: what changed, how it
      was tested, and what is still open.
   Stop and ask me before you merge anything.
   ```

3. Open the file and read it. It is plain Markdown that anyone on the team can improve
   in a merge request.

## Part D · Run it on a new ticket

```
/ticket-flow T-110
```

While it runs, watch which subagents start (`/tasks`) and check `git worktree list`: the
implementer works in a worktree of its own. When it asks you, look at the review
findings and the merge request description, then merge the branch into main yourself.

Then commit the skill and both subagents, so every colleague who pulls the repo gets the
same `/ticket-flow`:

```bash
git add .claude/skills .claude/agents
git commit -m "Team process: /ticket-flow"
```

## Check

`python3 lab.py check 6` (on main, after the merge)

## Think about it

Which process does your team explain to Claude again and again? A release checklist, a
firmware log analysis after an update, a frontend change that always needs the same three
checks? Write down one, and what its steps would be.

A skill and a workflow can both hold a process. In a skill, Claude follows the
instructions and decides each step, and it can stop to ask you something halfway. In a
workflow, a script decides what comes next. That pays off when the same step has to run
for many items at once, which is the next exercise.
