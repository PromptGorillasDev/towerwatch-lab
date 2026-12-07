# 00 · Setup and the box

**Time:** 15 min · **You learn:** session basics, and the box you'll run agents in today

Today you run many agents at once. Before that: a working setup, and a box around Claude.

> **Use the terminal.** The exercises are written for the Claude Code CLI: flags like
> `claude -n` and `claude --settings`, and keys like `Esc` `Esc`. Using VS Code? Open this
> folder, then run `claude` in the integrated terminal (`` Ctrl+` ``), not in the Claude
> panel of the extension.

## Part A · Setup (5 min)

```bash
git clone https://github.com/PromptGorillasDev/towerwatch-lab.git
cd towerwatch-lab
git remote remove origin        # agents push their branches; today they push nowhere
python3 lab.py check 0          # Windows without python3: use  py lab.py check 0
```

Start Claude with a name, so you can find this session back later:

```bash
claude -n warmup
```

Try these, one by one:

| type this | what it does |
|---|---|
| `give me an overview of this codebase` | Claude explores the repo |
| `/context` | what fills the context window right now |
| `/usage` | what this session cost so far |
| `/rename lab-intro` | give the session a better name |
| `/btw what does lab.py do?` | a side question that does not enter the conversation |
| `Esc` `Esc` | rewind to an earlier point |
| `/exit`, then `claude --resume lab-intro` | come back to the same conversation |

## Part B · The box (10 min)

macOS, Linux and WSL2 only. On native Windows the sandbox doesn't run: watch along.

1. In **your own terminal** (not in Claude):

   ```bash
   python3 lab.py canary     # creates two FAKE secrets: one in your home folder, one .env here
   python3 lab.py escape     # everything is OPEN: your terminal has no box
   ```

2. Start Claude in the **open box**, the one `/sandbox` gives you:

   ```bash
   claude --settings box/open-box.json
   ```

   Ask: `Run python3 lab.py escape and show the output.`
   If Claude asks whether example.com may be reached: answer **No**.

   **What is still OPEN?** That is the hole: the sandbox fences writing and the network,
   but a command can still **read** almost everything.

3. `/exit` and start Claude in the **closed box**:

   ```bash
   claude --settings box/closed-box.json
   ```

   Run the same test. Compare. Open `box/closed-box.json` and find the lines that closed
   each hole.

## Check

`python3 lab.py check 0` says PASS.

## Take away

The box is what makes the rest of today safe: inside it, agents may run commands without
asking you. Keep using `--settings box/closed-box.json` today if your machine supports it.
