# 00 · Setup and the box

**Time:** 15 min · **You learn:** session basics, and the box you'll run agents in today

Today you run many agents at once. Before that: a working setup, and a box around Claude.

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

The box only applies to commands **Claude** runs. A command you type yourself after `!`
runs outside the box, with the same access as your own terminal. So in steps 2 and 3,
always ask Claude to run the test.

1. In **your own terminal** (not in Claude):

   ```bash
   python3 box/escape.py canary   # creates two FAKE secrets: one in your home folder, one .env here
   python3 box/escape.py          # everything is OPEN: your terminal has no box
   ```

2. Start Claude in the **open box**, the one `/sandbox` gives you:

   ```bash
   claude --settings box/open-box.json
   ```

   Ask: `Run python3 box/escape.py and show the output.`
   If Claude asks whether example.com may be reached: answer **No**.

   **What is still OPEN?** The secret in your home folder. The sandbox fences writing and
   the network, but a command can still **read** almost everything. (The `.env` line is
   already blocked: this project's settings deny `Read(./.env)`, and the sandbox applies
   that to commands too.)

3. `/exit` and start Claude in the **closed box**:

   ```bash
   claude --settings box/closed-box.json
   ```

   Ask Claude to run the same test, and compare. Open `box/closed-box.json` and find the
   lines that closed each hole.

## Check

`python3 lab.py check 0`, in your own terminal.

- Right after part A it says: *part A is fine. Part B: ...* That is expected.
- It says PASS once Claude has run the test in the **closed box** and both secrets and
  example.com were blocked. Every run of `box/escape.py` is saved, and the check looks at
  the last one.

## Take away

The box is what makes the rest of today safe: inside it, agents may run commands without
asking you. Keep using `--settings box/closed-box.json` today if your machine supports it.
