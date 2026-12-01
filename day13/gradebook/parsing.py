PASS_MARK: int = 60


def parse_line(raw: str) -> tuple[str, int]:
    if ":" not in raw:
        raise ValueError(f"Expected 'name:score', got {raw!r}")
    name, score_str = raw.split(":", maxsplit=1)
    clean_name = name.strip().title()
    if not clean_name:
        raise ValueError(f"Name cannot be empty in {raw!r}")
    score = int(score_str.strip())
    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got {score}")
    return clean_name, score


if __name__ == "__main__":
    # Runs only when executed directly
    print(parse_line("Demo:75"))