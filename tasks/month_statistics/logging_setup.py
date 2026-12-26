"""Logging configuration for the month statistics task."""

import logging
import os


def setup_logging(script_dir: str) -> str:
    """Configure logging for the month statistics task.

    The ``logs/`` directory lives in the repository root and is not tracked by
    git, so on a freshly cloned checkout (which is what the deploy does) it
    does not exist.  Create it before attaching the ``FileHandler``; otherwise
    the task dies with ``FileNotFoundError`` before doing any work.

    Args:
        script_dir (str): Directory of the ``tasks/month_statistics`` module.

    Returns:
        str: Path of the log file that was configured.
    """
    log_level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    log_dir = os.path.normpath(os.path.join(script_dir, "..", "..", "logs"))
    os.makedirs(log_dir, exist_ok=True)
    log_file_path = os.path.join(log_dir, "month_statistics.log")

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file_path),
            logging.StreamHandler(),
        ],
    )
    return log_file_path
