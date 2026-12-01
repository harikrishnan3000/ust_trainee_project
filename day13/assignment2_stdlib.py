from datetime import date, datetime, timedelta
import json
import logging
from pathlib import Path
from typing import Any

from gradebook import grade, parse_line

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def run_results_pipeline(base_dir: Path) -> dict[str, Any]:
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    scores_path = data_dir / "scores.txt"
    lines = [
        "alan:96",
        "james:59",
        "mary:75",
        "rohan:88",
        "neha:64",
    ]
    scores_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    records: list[dict[str, Any]] = []
    for raw_line in scores_path.read_text(encoding="utf-8").splitlines():
        if not raw_line.strip():
            continue
        name, score = parse_line(raw_line)
        records.append(
            {
                "name": name,
                "score": score,
                "grade": grade(score),
            }
        )

    payload: dict[str, Any] = {
        "generated": datetime.now().isoformat(timespec="seconds"),
        "count": len(records),
        "records": records,
    }

    results_path = data_dir / "results.json"
    with results_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    with results_path.open("r", encoding="utf-8") as f:
        loaded: dict[str, Any] = json.load(f)

    assert loaded["count"] == len(loaded["records"])

    parsed_dt = datetime.strptime(loaded["generated"][:16], "%Y-%m-%dT%H:%M")
    display_time = parsed_dt.strftime("%d %b %Y, %H:%M")
    logger.info("Saved %s (%d records) | Display time: %s", results_path.name, loaded["count"], display_time)
    return loaded


def days_until(deadline_iso: str) -> int:
    target = date.fromisoformat(deadline_iso)
    delta: timedelta = target - date.today()
    return delta.days


def check_bad_json() -> None:
    broken_json = '{"generated": "2026-12-01T16:30:00", "count": 1, "records": [}'
    try:
        json.loads(broken_json)
    except json.JSONDecodeError as exc:
        logger.error(
            "JSON decode error: %s (line %d, col %d, pos %d)",
            exc.msg,
            exc.lineno,
            exc.colno,
            exc.pos,
        )


def scan_json_files(data_dir: Path) -> None:
    # Stretch: find *.json under data/ via Path.glob and log each file's 'generated' field.
    if not data_dir.exists():
        logger.warning("Data folder missing: %s", data_dir)
        return

    for path in sorted(data_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            logger.info("%s -> generated: %s", path.name, data.get("generated", "missing"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning("Skipping %s due to error: %s", path.name, exc)


def main() -> None:
    here = Path(__file__).resolve().parent
    run_results_pipeline(here)

    today = date.today()
    next_year = today.year + (1 if today.month == 12 else 0)
    next_month = 1 if today.month == 12 else today.month + 1
    next_month_deadline = f"{next_year:04d}-{next_month:02d}-15"
    logger.info("Days until %s: %d", next_month_deadline, days_until(next_month_deadline))

    check_bad_json()
    scan_json_files(here / "data")


if __name__ == "__main__":
    main()


# Reflection:
# Storing ISO 8601 timestamps in files and APIs keeps dates/times unambiguous, sortable, and
# machine-readable, while `strftime` formats text only at the display edge. Exchanging ambiguous
# formats like `29/07/26` (or `07/04/26`) breaks when systems disagree on day/month order,
# misread two-digit years, or lose time/offset context.