"""ingestion-learn: Learn data ingestion."""

import shutil
from pathlib import Path

from learn_engine import Course, Hooks, run

ROOT = Path(__file__).resolve().parent.parent


def clear_work(course: Course, yes: bool) -> None:
    """Delete the learner's own databases and dlt state, so old rows do not show up in a new start."""
    if (course.root / "work").exists():
        shutil.rmtree(course.root / "work")


app = run(
    ROOT,
    name="ingestion-learn",
    hooks=Hooks(reset_steps=[clear_work]),
    reset_warning="It also deletes the folder work/: your warehouse files and dlt pipelines.",
)

if __name__ == "__main__":
    app()
