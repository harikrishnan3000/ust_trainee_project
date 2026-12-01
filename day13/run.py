# 1. Direct from-import, best when using a few core public functions frequently.
from gradebook import grade, parse_line, passing

# 2. Dotted module import, best when calling multiple helpers or keeping module ownership clear.
import gradebook.grading

# 3. Aliased import, best for shortening a long module name or avoiding name clashes.
import gradebook.parsing as gb_parsing


def main() -> None:
    alan, alan_score = parse_line("alan:96")
    james, james_score = gb_parsing.parse_line("james:59")
    mary, mary_score = parse_line("mary:75")
    records = [(alan, alan_score), (james, james_score), (mary, mary_score)]

    print(
        f"{alan}: {alan_score} ({grade(alan_score)}) | "
        f"{james}: {james_score} ({gradebook.grading.grade(james_score)}) | "
        f"{mary}: {mary_score} ({grade(mary_score)})"
    )
    print("Passing:", passing(records))


if __name__ == "__main__":
    main()


# Shadowing trap (do NOT commit a broken json.py):
# Python resolves imports along `sys.path` in order: current/script directory first, then the
# standard library, then `site-packages`. A `json.py` file next to `run.py` would shadow the
# standard library `json` module and break callers expecting attributes like `json.dumps` or
# `json.JSONDecodeError`.

# Reflection:
# `__init__.py` executes on the first import of a package. Putting slow code or side effects there
# slows down every import from the package, risks circular imports, and triggers unwanted work even
# when a caller only needs a single submodule.