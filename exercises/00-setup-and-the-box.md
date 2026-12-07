# 00 · Setup and the box

**Time:** 15 min · **You learn:** session basics, and how the box around Claude works

## Part A · Warm-up (5 min)

**Step 1.** Clone the repo and check your setup:

```bash
git clone https://github.com/PromptGorillasDev/towerwatch-lab.git
cd towerwatch-lab
git remote remove origin        # agents push their branches; today they push nowhere
python3 lab.py check 0          # Windows without python3: use  py lab.py check 0
```

It says *part A is fine*. Part B comes next.

**Step 2.** Start Claude with a name, so you can find this session back later:

```bash
claude -n warmup
```

**Step 3.** Try these, one by one:

| type this | what it does |
|---|---|
| `give me an overview of this codebase` | Claude explores the repo |
| `/context` | what fills the context window right now |
| `/usage` | what this session cost so far |
| `/rename lab-intro` | give the session a better name |
| `/btw what does this repo do?` | a side question that does not enter the conversation |
| `Esc` `Esc` | rewind to an earlier point |

**Step 4.** Type `/exit`, then come back to the same conversation:

```bash
claude --resume lab-intro
```

Type `/exit` again.

## Part B · The box (10 min)

macOS, Linux and WSL2 only. On native Windows the sandbox doesn't run: watch along with
someone else.

The box only applies to commands **Claude** runs. A command you type yourself after `!`
runs outside the box, with the same access as your own terminal. So always ask Claude to
run the test.

**Step 5.** In **your own terminal**, not in Claude:

```bash
python3 box/escape.py canary    # creates two FAKE secrets: one in your home folder, one .env here
python3 box/escape.py           # tries to read them, write outside the project and reach the internet
```

Everything says OPEN: your own terminal has no box.

**Step 6.** Start Claude in the **open box**, the one `/sandbox` gives you:

```bash
claude --settings box/open-box.json
```

Ask: `Run python3 box/escape.py and show the output.`
If Claude asks whether example.com may be reached, answer **No**.

The secret in your home folder is still OPEN. The sandbox fences writing and the network,
but a command can still **read** almost everything. (The `.env` line is already blocked:
this project's settings deny `Read(./.env)`, and the sandbox applies that to commands too.)

**Step 7.** Type `/exit` and start Claude in the **closed box**:

```bash
claude --settings box/closed-box.json
```

Ask the same question. Now both secrets and example.com are blocked.

**Step 8.** Open `box/closed-box.json` and find the lines that closed each gap.

**Step 9.** Type `/exit`, and in your own terminal:

```bash
python3 lab.py check 0
```

It says PASS once a test run in the closed box blocked both secrets and example.com.

## After this exercise

`--settings` adds the box on top of the project settings, for that one session only. For
the rest of the day you start Claude as usual, with `claude`. Then only the project
settings in `.claude/settings.json` apply.

## Take away

The box lets agents run commands without asking you, because what they can reach is
limited. What you type yourself is never inside it.
