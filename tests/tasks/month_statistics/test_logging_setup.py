import os

from tasks.month_statistics.logging_setup import setup_logging


def test_setup_logging_creates_missing_logs_directory(tmp_path):
    """The deploy re-clones the repo, so logs/ is missing — it must be created."""
    script_dir = tmp_path / "tasks" / "month_statistics"
    script_dir.mkdir(parents=True)
    # note: tmp_path / "logs" does NOT exist here

    log_file_path = setup_logging(str(script_dir))

    assert os.path.dirname(log_file_path) == str(tmp_path / "logs")
    assert os.path.exists(log_file_path)
    assert log_file_path.endswith(os.path.join("logs", "month_statistics.log"))


def test_setup_logging_is_idempotent(tmp_path):
    script_dir = tmp_path / "tasks" / "month_statistics"
    script_dir.mkdir(parents=True)

    first = setup_logging(str(script_dir))
    second = setup_logging(str(script_dir))

    assert first == second
