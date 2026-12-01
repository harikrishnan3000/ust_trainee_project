from gradebook import grade, parse_line, passing


def main() -> None:
    # `python -m gradebook` executes `gradebook/__main__.py`.
    entries = ["alice:92", "bob:55", "carol:81"]
    parsed = [parse_line(item) for item in entries]
    summary = " | ".join(f"{name}: {score} ({grade(score)})" for name, score in parsed)
    print(summary)
    print("Passing:", passing(parsed))


if __name__ == "__main__":
    main()