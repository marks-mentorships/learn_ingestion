@AGENTS.md

Everything below is the authoring guide: it applies only when a maintainer asks you to change the course itself, not when you help a learner.

# learn_ingestion: authoring guide

An interactive, rustlings-style CLI course for data ingestion (`ingestion-learn`). It runs on **Mac** (zsh) and on **Windows through WSL** (Ubuntu, bash). Learners know SQL and Python, and have finished [learn_terminal](https://github.com/marks-mentorships/learn_terminal). Do not teach `cd`, `ls`, joins or how a Python function works. Do explain window functions, transactions and generators in one or two lines when they first appear.

The course runs on the shared engine (`learn_engine`). This repo holds only content, the booking API and a short `cli/main.py`. The clone lives at `~/learn_ingestion`. Words are defined in `GLOSSARY.md`.

**`SPEC.md` is the design of every item**: goal, outline, scaffold, solution, check and hints, and the dataset. Read its sections 1 to 7 and your own stage before you write. If you change an item, change `SPEC.md` in the same commit.

## Files for one item

| What | Path |
|---|---|
| Lesson page | `lessons/stageN/<id>.md` and its built `.html`. Lesson items only |
| Exercise file | `exercises/stageN/<id>.py`: the task in the docstring, then the scaffold |
| Original | `originals/stageN/<id>.py`: byte for byte the same as the exercise file. `x` and `reset` restore it |
| Solution | `solutions/stageN/<id>.py`: the smoke test copies it over the exercise |
| Check | `checks/stageN/test_<id>.py`, named by `test:` on the item |
| Hints | `hints/stageN/<id>.md`: exactly 3 `## Hint N` sections. Hint 3 gives the decisive lines |
| Quiz | `quiz/stageN.yaml`, attached to the stage's last item |
| Drawing | `drawings/src/stageN/<lesson id>/NN_name.js`, rendered to `images/stageN/<lesson id>/NN_name.png` |

An exercise has no page of its own. Its `lesson:` points at the page that teaches it, so one page serves one to four exercises. Make sure the page covers all of them. An id never changes: `progress.txt` stores it.

Build pages and drawings as "Building lessons and drawings" below says. Never edit `.html` by hand.

Scaffolds, solutions and checks are in `SPEC.md` as complete, tested files. The script in its section 3 has already copied them into the repo. If you change one, change both places. Do not retype or "improve" them without running the tests again.

## Shared code

| File | What it is |
|---|---|
| `source/api.py` | the booking API. `python -m source.api --day 2 --flaky --busy` |
| `source/generate.py` | builds `data/`. The output is committed, and running it again must change nothing (`git diff --exit-code data`) |
| `source/client.py` | the finished client. Exercises from stage 4 on import it |
| `source/warehouse.py` | connect, insert, upsert and state helpers, and `python -m source.warehouse "SELECT ..."` |
| `checks/conftest.py` | fixtures for the checks |

`client.py` and `warehouse.py` hold the answers to some exercises. That is on purpose: a learner who skips one can still do the next. Say so in the lesson, and do not hide it.

## Writing style

- Short, plain sentences. Active voice. One idea per sentence. Bold a term the first time you define it.
- Show the code or command, then say what each part does in a short list.
- In lessons and the README, no `# comment` after a command in a `bash` block. zsh, the Mac shell, passes it to the command as arguments.
- Show real output. Run it and paste what you see. The API, the days and the data are fixed, so learners see the same numbers.
- The cast is the one from the learn-data comic. **An** is the analyst and builds the pipeline. **Tuan** is the engineer who owns the app and its API. **Linh** is the founder who asks for numbers. Do not use Sam, Priya, Diego or Mei from the git course.
- Use the planted bookings as examples, by number: 44 (the comic), 501 (the tie), 401 (an update), 121 and 122 (late), 77 (deleted), 571 (new shape), 575 and 577 (`amount` as text).
- Where Mac and WSL differ, write both, as `**Mac:** ...` and `**WSL:** ...` lines. The common case is the new-tab key: Mac **Cmd + T**, Windows Terminal **Ctrl + Shift + D**, which duplicates the current Ubuntu tab.
- No filler words, no hype, no em dashes. (The dash in stage titles is fixed by the engine's format.)

**Say it the same way everywhere:** extract, load, **watermark** (the largest cursor value loaded), **cursor field** (the column, `updated_at`), **state** (the saved watermark), **page cursor** (the `next_cursor` of an API), **raw** and **staging** tables, **late row**, **lookback**, **drift**, **quarantine**. The API's `cursor` and the pipeline's cursor field are different things. Name them apart each time both are near.

**Lesson page:** `# Title`, short sections with `##` headings, the drawing next to the text it explains, a `## Common mistakes` list, and the last line `Press \`n\` and do the exercise.` or `Press \`n\` to move on.` A lesson fits in about ten minutes of reading.

**Exercise file:** the docstring starts with `Exercise: ...`, one or two lines of context, then `TASK:` with a bullet per requirement. Everything the check tests must be in that list. Then the scaffold: imports, signatures with types, `# TODO` lines, `raise NotImplementedError`. Where it helps, a `__main__` block lets the learner run the file against the API with `python -m exercises.stageN.<id>`.

## Course-wide conventions

- **Offline.** No exercise, lesson command or test needs the internet. dlt telemetry is off in `.dlt/config.toml`. Do not remove that file.
- **Ports.** 8765 is for the learner's own runs. Checks start a server on a free port. Never use 8765 in a check.
- **Nothing depends on an earlier exercise.** Learners can skip. A check builds the tables it needs, and an exercise imports helpers only from `source/`.
- **`work/`** holds what learners make by hand: `warehouse.duckdb`, `final.duckdb`, and one database per dlt exercise (`dlt_first`, `dlt_incremental`, `dlt_rest`). Two dlt pipelines must not share a database here: they create the same tables with different rules, and the second one fails.
- **Time** is UTC. The API sends text such as `2020-01-10T23:59:30Z`. DuckDB tables use TIMESTAMP in UTC. Turn TIMESTAMP WITH TIME ZONE into TIMESTAMP with `AT TIME ZONE 'UTC'`, never with a cast. One exception: `loaded_at` in `load_many_files` is `now()`, so it keeps its time zone.
- **No real sleeping** in checked code. Functions that wait take `sleep=time.sleep` as an argument.
- **SQL exercises** are Python files with one constant (`LOAD_LISTINGS = """..."""`), so the engine's local verifier can check them.
- **Versions** are pinned in `pyproject.toml` and listed in `SPEC.md`. When you raise one, run all tests and check the outputs quoted in lessons. dlt 1.33.0 does not declare support for Python 3.15.

## Checks

- Every exercise fails on its untouched scaffold and passes with its solution. The smoke test proves it.
- Check what the code did (rows, files, requests received), not how it is written. Any correct answer passes.
- For each check, name the wrong answer it catches. If you cannot, delete it.
- Give every assert a message that says the fix in one sentence. The engine shows the first line only.
- Use the fixtures: `api`, `conn`, `sleeps`, `tmp_path`, and the helpers `load_exercise`, `call` and `run_sql`.
- **Do not run the learner's code inside a pytest fixture.** The learner would see "collection error". Use a plain function such as `prepare(conn)` and call it in each test.
- **Do not call `pytest.fail` inside an `except` block.** The engine would show the original exception and not your message.
- Nothing random and nothing from the clock. Failures in the API are planned by request number: `api(faults={2: (503, {})})`.
- `verifier: local` is the only verifier. Do not add a `verifier/` folder without a check that pytest cannot do.

## Quizzes

One file per stage, 6 to 8 questions, on the topics in `SPEC.md`: `multiple_choice` with options `a` to `d` or True/False, an `explanation`, and a `related_item` that names an item id from this stage.

- The correct option must not be the longest one.
- Spread the correct answers across a, b, c and d.
- The engine shuffles options. Never refer to an option by letter or position, and never write "all of the above".
- Ask about a situation ("the run stopped after the insert, before the state was saved"), not about a definition.

## Drawings

Load the `draw-like-me` skill and follow its style: ink on white, handwriting, one violet highlight on the point, at most one blue accent. `SPEC.md` names the one drawing each lesson must have. Add a second only if a section needs it.

- Draw real data: booking numbers, times, row counts and field names from `SPEC.md` section 4.
- Open every PNG. Check for cut-off text, overlaps, arrows that point at the wrong thing, and wrong numbers. Render again until it is clean.
- The alt text says what the picture shows, not "diagram".

## Building lessons and drawings

Run everything from the repo root. Prefix `uv run` with `env -u VIRTUAL_ENV` if another virtual environment is active.

**A lesson page.** Write `lessons/stageN/<id>.md`, where `<id>` is the item id in `curriculum.yaml`. Then build that one page and commit both files:

```bash
uv run python build_lessons.py lessons/stageN/<id>.md     # writes lessons/stageN/<id>.html
```

- Without arguments it builds every page. Do not do that while others are working.
- The first line must be `# Title`. It becomes the browser title.
- Put flags and code in backticks. In plain prose, `--day` becomes a dash and straight quotes become curly.
- Leave an empty line before a list, a table and a code fence.
- Show an image with `![what the picture shows](../../images/stageN/<id>/01_name.png)`.

**A drawing.** Write `drawings/src/stageN/<lesson id>/NN_name.js`. Number from `01`. Use lowercase words and `_` in the name. Then render that one file and commit the `.js` and the `.png`:

```bash
(cd drawings && npm ci && npx playwright install chromium-headless-shell)   # once per clone
~/.nvm/versions/node/v22.23.2/bin/node drawings/render.mjs drawings/src/stageN/<lesson id>/NN_name.js
```

Use Node 22 (the path above is where nvm puts it). `drawings/node_modules` is not committed. If it already exists, skip the first line.

The file starts with three comment lines. `out:` decides where the PNG goes, and its folder and name must match the source file:

```js
// size: 2000x1050
// out: images/stage0/what_is_ingestion/01_extract_and_load.png
// Reader gets: one sentence, what the reader understands at a glance.
```

The rest is JavaScript with these helpers in scope (defined in `drawings/render.mjs`):

| Helper | Draws |
|---|---|
| `rect(x,y,w,h,o)`, `ell(cx,cy,w,h,o)`, `line(x1,y1,x2,y2,o)`, `curve(points,o)` | rough ink shapes. `o` is optional, such as `{strokeWidth:2.6}` |
| `arrow(points,o)` | a curved arrow through 3 points. `{stroke:BLUE}` for the one accent |
| `highlight(x,y,w,h)` | the violet swipe. Call it before the ink that goes on top |
| `text(s,x,y,size,anchor,color)` | one line. `anchor` is `'middle'` (default), `'start'` or `'end'` |
| `lines(array,x,y,size,lineHeight,anchor,color)` | several lines, for code and output |
| `cyl(x,y,w,h)` | a database cylinder |
| `frame(x,y,w,h,'terminal' or 'browser' or 'editor',title)` | a window. Returns the y where its content starts |
| `person(x,groundY,{pose,mood,look,s})` | a stick person. `s:0.7` makes it smaller |
| `signature()` | `AE Handbook`, bottom right. Every drawing ends with it |

Colours: `INK`, `GREY`, `BLUE`, `VIOLET`. The canvas is `W` by `H`.

Rules for the picture:

- 2000 wide, 900 to 1200 high. No title in the picture.
- Text is 34px or larger, code 36 to 44px. The page shows the image at about 40% of its size.
- Ink on white, rough.js, handwriting. At most one violet highlight and one blue accent. Everything else is black or grey.
- Real data and not icons: booking numbers, times, row counts, field names. No logos.

`drawings/src/stage0/what_is_ingestion/01_extract_and_load.js` is a working example.

## Tests

```bash
uv run pytest -q                          # solutions pass, scaffolds fail (about 2 minutes)
uv run python -m pytest checks/stage5     # your own answers in exercises/, as the learner's check runs them
uv run ingestion-learn lint               # curriculum and files agree
```

## Rules for agents working in parallel

- Touch only your own stage's files: `lessons/stageN/`, `exercises/stageN/`, `originals/stageN/`, `solutions/stageN/`, `checks/stageN/`, `hints/stageN/`, `quiz/stageN.yaml`, `drawings/src/stageN/`, `images/stageN/`.
- Build and render only your own files, by path.
- Do not edit `curriculum.yaml`, `cli/`, `source/`, `data/`, `checks/conftest.py` or `tests/`. If something there is wrong, say so in your report.
- To try a solution, copy the repo to a scratch folder. `exercises/` must stay unsolved: it is what learners get.
- Use your own database file for trial runs. Everything in `work/` is shared, and DuckDB allows one writing program at a time.
- Do not start the API on port 8765 while another agent may be using it. Pass `--port`.
- Do not commit or push unless your task says so.
- Link only to public repos. Some courses of this series are private: open a link without signing in before you add it.
