import logging
import os
from pathlib import Path
import re

from dotenv import load_dotenv

load_dotenv()

ID_VALID_PATTERN: re.Pattern[str] = re.compile(r"^T-\d{4}$")
ID_FIND_PATTERN: re.Pattern[str] = re.compile(r"\bT-\d{4}\b")
ID_REDACT_PATTERN: re.Pattern[str] = re.compile(r"\bT-(\d{4})\b")


def is_valid_id(tid: str) -> bool:
    return ID_VALID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    return ID_FIND_PATTERN.findall(text)


def redact(text: str) -> str:
    return ID_REDACT_PATTERN.sub("T-****", text)


def setup_logger(level_name: str, log_path: Path) -> logging.Logger:
    logger = logging.getLogger("assignment3")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    env_level = getattr(logging, level_name.upper(), logging.INFO)

    console = logging.StreamHandler()
    console.setLevel(env_level)
    console.setFormatter(logging.Formatter("%(asctime)s %(levelname)-8s %(name)s: %(message)s"))

    file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    # Stretch: include %(funcName)s and %(lineno)d in the file formatter.
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)-8s %(name)s %(funcName)s:%(lineno)d: %(message)s")
    )

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger


def parse_item(raw: str) -> tuple[str, int]:
    name, score_text = raw.split(":", maxsplit=1)
    return name.strip(), int(score_text.strip())


def run_checks(log: logging.Logger) -> None:
    checks = {tid: is_valid_id(tid) for tid in ("T-1041", "T-9", "XT-1041", "T-10411")}
    log.debug("ID check results: %s", checks)

    sample = "T-1041 passed, T-2210 failed"
    log.info("Found: %s | Redacted: %s", extract_ids(sample), redact(sample))

    log.debug("DEBUG message")
    log.info("INFO message")
    log.warning("WARNING message")
    log.error("ERROR message")
    log.critical("CRITICAL message")

    try:
        parse_item("bad_line_without_colon")
    except ValueError:
        log.exception("Planted parse failure caught; continuing execution")

    log.info("Continued after handling planted parse error")


def main() -> None:
    here = Path(__file__).resolve().parent
    data_dir = Path(os.environ.get("DATA_DIR", "data"))
    log_level = os.environ.get("LOG_LEVEL", "INFO")

    log = setup_logger(log_level, here / "run.log")
    log.debug("Config loaded -> DATA_DIR=%s, LOG_LEVEL=%s", data_dir, log_level)
    run_checks(log)


if __name__ == "__main__":
    main()


# .gitignore note:
# `.env` is ignored via `.env` in the repo root `.gitignore` file, while `.env.example` stays committed.

# Console output with LOG_LEVEL=INFO:
#2026-12-01 16:37:04,969 INFO     assignment3: Found: ['T-1041', 'T-2210'] | Redacted: T-**** passed, T-**** failed
#2026-12-01 16:37:04,969 INFO     assignment3: INFO message
#2026-12-01 16:37:04,969 WARNING  assignment3: WARNING message
#2026-12-01 16:37:04,969 ERROR    assignment3: ERROR message
#2026-12-01 16:37:04,969 CRITICAL assignment3: CRITICAL message
#2026-12-01 16:37:04,969 ERROR    assignment3: Planted parse failure caught; continuing execution
#Traceback (most recent call last):
#  File "/Users/harikrishnan/ust_trainee_project/day13/assignment3_config_logging.py", line 70, in run_checks
#    parse_item("bad_line_without_colon")
#  File "/Users/harikrishnan/ust_trainee_project/day13/assignment3_config_logging.py", line 52, in parse_item
#    name, score_text = raw.split(":", maxsplit=1)
#    ^^^^^^^^^^^^^^^^
#ValueError: not enough values to unpack (expected 2, got 1)
#2026-12-01 16:37:04,971 INFO     assignment3: Continued after handling planted parse error

# Console output with LOG_LEVEL=DEBUG:
#2026-12-01 16:45:05,231 DEBUG    assignment3: Config loaded -> DATA_DIR=data, LOG_LEVEL=DEBUG
#2026-12-01 16:45:05,231 DEBUG    assignment3: ID check results: {'T-1041': True, 'T-9': False, 'XT-1041': False, 'T-10411': False}
#2026-12-01 16:45:05,231 INFO     assignment3: Found: ['T-1041', 'T-2210'] | Redacted: T-**** passed, T-**** failed
#2026-12-01 16:45:05,231 DEBUG    assignment3: DEBUG message
#2026-12-01 16:45:05,231 INFO     assignment3: INFO message
#2026-12-01 16:45:05,231 WARNING  assignment3: WARNING message
#2026-12-01 16:45:05,231 ERROR    assignment3: ERROR message
#2026-12-01 16:45:05,231 CRITICAL assignment3: CRITICAL message
#2026-12-01 16:45:05,231 ERROR    assignment3: Planted parse failure caught; continuing execution
#Traceback (most recent call last):
#  File "/Users/harikrishnan/ust_trainee_project/day13/assignment3_config_logging.py", line 70, in run_checks
#    parse_item("bad_line_without_colon")
#  File "/Users/harikrishnan/ust_trainee_project/day13/assignment3_config_logging.py", line 52, in parse_item
#    name, score_text = raw.split(":", maxsplit=1)
#    ^^^^^^^^^^^^^^^^
#ValueError: not enough values to unpack (expected 2, got 1)
#2026-12-01 16:45:05,233 INFO     assignment3: Continued after handling planted parse error

# run.log verification:
# `run.log` contains DEBUG entries and the full traceback from `log.exception(...)`, while the script
# completed without crashing.

# Stretch note (lazy %-style vs f-strings):
# Lazy formatting (`log.debug("x %s", v)`) avoids formatting strings when log output is filtered
# out, saving formatting overhead on skipped log calls.

# Reflection:
# When nobody is watching the console at a client site, `run.log` records timestamps, levels,
# function/line locations, and full stack traces on disk so you can diagnose what failed and why
# without relying on live terminal output.