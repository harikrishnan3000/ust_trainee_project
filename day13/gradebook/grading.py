from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= PASS_MARK:
        return "D"
    return "F"


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return [(name, score) for name, score in records if score >= PASS_MARK]


if __name__ == "__main__":
    # Runs only via `python -m gradebook.grading`; stays silent on import.
    sample: list[tuple[str, int]] = [("Alan", 96), ("James", 59), ("Mary", 75)]
    print(passing(sample))