# Course card: Learn data ingestion

Getting data into a warehouse with Python, for people who know SQL and Python. The sources are files and a small booking API that comes with the course. The warehouse is a local DuckDB file. The learner writes one `.py` file per exercise. The course runs its tests on that file.

- **Command:** `ingestion-learn`, installed in the course's `.venv`. From your shell, run it as `.venv/bin/ingestion-learn`. If `.venv` is missing, the learner has not installed the course yet: send them to "Start" in `README.md`.
- **Stages and place:** `.venv/bin/ingestion-learn list`. `>>` marks the item the course is on. Its id is the first line of `progress.txt` after the warning (no file yet: the first item).
- **Files of an item:** exercise `exercises/stageN/<id>.py`, with the task in the docstring at the top. Hints `hints/stageN/<id>.md`. Lesson pages `lessons/stageN/*.md` (not the `.html`). An exercise has no page of its own: one page serves one to four exercises.
- **Check:** `.venv/bin/ingestion-learn verify`. It checks only the item the course is on. It exits with 0 on a fail too: read the `PASS` and `FAIL` lines. A pass is saved in the learner's progress. The check uses its own copy of the API and an empty database, so nothing has to run for it.
- **See their own output:** `.venv/bin/python -m source.warehouse "SHOW TABLES"` runs any SQL on the learner's warehouse, `work/warehouse.duckdb`. An exercise file with a `__main__` block also runs against the API: `.venv/bin/python -m exercises.stageN.<id>`. The learner types both without `.venv/bin/`, in their third terminal tab.
- **Must be running:** nothing for the check. The learner's own runs and `curl` commands need the booking API. The learner starts it with `python -m source.api` in a second tab (with `--day 2` or `--flaky` when the task says so). Never start or stop it yourself. It runs when `curl -s http://127.0.0.1:8765/health` answers with `"status": "ok"`.
- **Move to another item:** the learner types `ingestion-learn --go <number from list>` in the course tab. Do not run it yourself: it opens the course screen. A jump is safe: no exercise needs an earlier one.
- **Skill map:** the 9 stages from `list`, one line each.
- **Closed, never open:** `solutions/`, `checks/`, `SPEC.md`, `curriculum.yaml`, `tests/`, `source/generate.py` (it plants the cases the exercises must find), and the `answer` and `explanation` lines in `quiz/`.
- **Your eyes only, never show or reword:** `hints/` (Hint 3 gives the decisive lines), the quiz prompts, and `source/client.py` and `source/warehouse.py`. Those two are finished code that later exercises import. They answer exercises of Stages 2 to 5. The learner may open them. Read prompts only with `grep "prompt:" quiz/stageN.yaml`, and change the details when you use one.
- **Open:** `README.md`, `GLOSSARY.md`, `lessons/`, `exercises/`, `originals/` (the untouched exercise files), `data/` (what the API and the files hold).
