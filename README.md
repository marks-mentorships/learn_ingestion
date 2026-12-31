# Learn data ingestion

An interactive course that teaches how to get data into a warehouse. You write the code in your editor, and the course checks it in your terminal. Everything runs on your own computer: the source is a small booking API that comes with the course, and the warehouse is a [DuckDB](https://duckdb.org/) file. No account, no Docker. After the installation you do not need the internet.

You work for a small homestay booking company. Its bookings sit behind an API, its listings in a sheet that people type by hand, and its payments in daily files. You build the pipeline that brings them together every day. Then the API gets slow, rows arrive late, bookings disappear, and one morning the fields have new names.

## Who it is for

People who want to work as a data analyst, analytics engineer or data engineer. You should know:

- **SQL**: joins, `GROUP BY`, and what a window function is
- **Python**: functions, dictionaries, loops and `try` / `except`
- **The terminal**: moving around and running a command. If not, take [learn_terminal](https://github.com/marks-mentorships/learn_terminal) first.

## What you'll be able to do

- Load CSV and JSON files without losing or changing values
- Fetch every page of an API, with page numbers and with cursors
- Handle rate limits, timeouts and servers that fail for a moment
- Choose between a full and an incremental load, and remember where you stopped
- Write loads that can run twice without doubling anything
- Catch late rows and deleted rows
- Notice when the source changes its shape, and decide what may come in
- Build the same pipeline with [dlt](https://dlthub.com/docs), and say what it does for you

## What you need

- **Mac**, or **Windows with WSL** (Ubuntu)
- **git** and **curl**
- **uv**, the tool that installs Python packages. learn_terminal installs it. Check with `uv --version`. If it is missing, run this, then close the terminal and open it again:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

The course needs Python 3.11 to 3.14. The commands below ask uv for 3.13, and uv downloads it if you do not have it.

## Start

```bash
cd ~
git clone https://github.com/marks-mentorships/learn_ingestion.git
cd learn_ingestion
uv venv --python 3.13
source .venv/bin/activate
uv pip install -e .
ingestion-learn doctor
ingestion-learn
```

`doctor` checks that your computer is ready. Next time, only this:

```bash
cd ~/learn_ingestion
source .venv/bin/activate
ingestion-learn
```

The course remembers where you stopped.

## How it works

Every key in the course needs **Enter**: "press `v`" means type `v`, then press Enter.

The course runs in one terminal tab. When a task asks you to start the API, open a second tab for it and a third one for your own commands (Mac: **Cmd + T**, Windows Terminal: **Ctrl + Shift + D**). In each new tab, run `cd ~/learn_ingestion` and `source .venv/bin/activate`.

- **Lessons**: press `l` to read the lesson in your browser. Then press `n`.
- **Exercises**: open the file the course names, for example `exercises/stage2/page_numbers.py`. The task is at the top. Write your code, save, and press `v`. When it passes, press `n`.
- **Quizzes**: each stage ends with a short quiz.

| Key | Action |
| --- | --- |
| `l` | Open the lesson in your browser |
| `v` | Check your work |
| `h` | Show hints |
| `n` | Next item (an exercise must pass first) |
| `s` | Skip this exercise |
| `p` | Previous item |
| `c` | Open the full curriculum in your browser |
| `x` | Restore the exercise file to its start |
| `r` | Start over from the first item |
| `q` | Quit |

### The booking API

| Command | What it starts |
| --- | --- |
| `python -m source.api` | day 1, on `http://127.0.0.1:8765` |
| `python -m source.api --day 2` | the same source, one day later |
| `python -m source.api --flaky` | the same, but some requests fail, as in real life |

One API runs at a time. Stop it with **Ctrl + C** before you start the next one.

Look into your own warehouse at any time:

```bash
python -m source.warehouse "SHOW TABLES"
```

The checks use their own copy of the API and an empty database, so you cannot break them. What you make by hand goes to the folder `work/`. You can delete it.

## Study with an AI tutor

If you use an AI coding agent (Claude Code, Codex, Copilot, Cursor or Gemini CLI), the course has a tutor for it. Open the agent in the course folder and type:

```
tutor me
```

- The tutor asks a few questions to see what you already know. Then it teaches with one question at a time.
- Say `I'm stuck` when an exercise does not pass. The tutor checks your file with the course's own check and helps you find the mistake. It does not hand you the solution.
- Say `resume` next time. The tutor keeps your skill map in `tutor-state.md`, a private file that git ignores.
- Say `just tell me` if you want the answer to one question anyway.

You do not need an agent for the course. Everything works without one.

## Stages

| Stage | Lessons | Exercises |
| --- | --- | --- |
| 0 Setup and first contact | 2 | 2 |
| 1 Load files | 2 | 4 |
| 2 Extract from an API | 2 | 5 |
| 3 Rate limits and retries | 2 | 4 |
| 4 Full and incremental loads | 2 | 4 |
| 5 Loads you can repeat | 2 | 6 |
| 6 Schema drift | 2 | 4 |
| 7 The same pipeline with dlt | 3 | 5 |
| 8 Run it every day | 2 | 3 |
| **Total (56 items)** | **19** | **37** |

## Where this course fits

1. [learn_terminal](https://github.com/marks-mentorships/learn_terminal): the terminal
2. [learn_git_github](https://github.com/marks-mentorships/learn_git_github): Git and GitHub
3. Learn SQL
4. Learn Python
5. Learn Docker (this course does not need it)
6. The tool courses: **Learn data ingestion** (this course), data modeling, [learn_snowflake](https://github.com/marks-mentorships/learn_snowflake), [learn_ai_agents](https://github.com/marks-mentorships/learn_ai_agents) and others
7. The capstone project

After this course, data modeling is a good next step: it starts from the raw tables you can now load.

## For contributors

`CLAUDE.md` is the authoring guide. `SPEC.md` is the design of every lesson and exercise, the data and the checks. Run the tests with `uv run pytest -q`.
