from collections.abc import Callable
from functools import wraps
import logging
import os
from time import perf_counter
from typing import Any, ParamSpec, TypeVar

from dotenv import load_dotenv
import requests

load_dotenv()

API_BASE: str = os.environ.get("API_BASE", "https://jsonplaceholder.typicode.com").rstrip("/")
TIMEOUT_SECONDS: float = 5.0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

session = requests.Session()
session.headers.update({"Accept": "application/json"})

P = ParamSpec("P")
R = TypeVar("R")


def timed(func: Callable[P, R]) -> Callable[P, R]:
    # Stretch: log duration of decorated service calls at DEBUG level.
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (perf_counter() - start) * 1000
            logger.debug("%s took %.2f ms", func.__qualname__, elapsed_ms)

    return wrapper


def run_five_verbs() -> None:
    try:
        resp = requests.get(f"{API_BASE}/users", timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        users: list[dict[str, Any]] = resp.json()
        logger.info("fetched %d users", len(users))
    except requests.exceptions.RequestException:
        logger.exception("GET /users failed")

    try:
        resp = requests.get(f"{API_BASE}/users", params={"id": 3}, timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        matched: list[dict[str, Any]] = resp.json()
        if matched:
            print(matched[0]["name"])
        logger.info("GET /users?id=3 matched %d user(s)", len(matched))
    except requests.exceptions.RequestException:
        logger.exception("GET /users?id=3 failed")

    try:
        new_post = {"title": "Day 13 POST test", "body": "Payload body", "userId": 1}
        resp = requests.post(f"{API_BASE}/posts", json=new_post, timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        created: dict[str, Any] = resp.json()
        logger.info("POST /posts returned id=%s with status %d", created.get("id"), resp.status_code)
    except requests.exceptions.RequestException:
        logger.exception("POST /posts failed")

    try:
        updated_post = {
            "id": 1,
            "title": "Updated Day 13 title",
            "body": "Updated post body",
            "userId": 1,
        }
        resp = requests.put(f"{API_BASE}/posts/1", json=updated_post, timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        updated: dict[str, Any] = resp.json()
        logger.info("PUT /posts/1 status %d, title=%r", resp.status_code, updated.get("title"))
    except requests.exceptions.RequestException:
        logger.exception("PUT /posts/1 failed")

    try:
        resp = requests.delete(f"{API_BASE}/posts/1", timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        logger.info("DELETE /posts/1 status %d", resp.status_code)
    except requests.exceptions.RequestException:
        logger.exception("DELETE /posts/1 failed")


def _drill_single_case(url: str, timeout: float, label: str) -> None:
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        _ = resp.json()
    except requests.exceptions.Timeout:
        logger.error("API timed out (%s)", label)
    except requests.exceptions.ConnectionError:
        logger.error("API unreachable / connection error (%s)", label)
    except requests.exceptions.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else "unknown"
        logger.error("bad response: %s (%s)", status_code, label)
    except requests.exceptions.RequestException:
        logger.exception("Unexpected HTTP failure (%s)", label)


def run_failure_drill() -> None:
    _drill_single_case(f"{API_BASE}/users/9999", timeout=TIMEOUT_SECONDS, label="404 check")
    _drill_single_case(API_BASE, timeout=0.001, label="short timeout check")
    _drill_single_case("https://no-such-host.invalid/users", timeout=TIMEOUT_SECONDS, label="invalid host")


@timed
def get_all_users() -> list[dict[str, Any]]:
    try:
        resp = session.get(f"{API_BASE}/users", timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else []
    except requests.exceptions.Timeout:
        logger.error("get_all_users timed out")
    except requests.exceptions.ConnectionError:
        logger.error("get_all_users connection failed")
    except requests.exceptions.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        logger.error("get_all_users HTTP error: %s", code)
    except requests.exceptions.RequestException:
        logger.exception("get_all_users unexpected error")
    return []


@timed
def get_user(user_id: int) -> dict[str, Any] | None:
    try:
        resp = session.get(f"{API_BASE}/users/{user_id}", timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, dict) else None
    except requests.exceptions.Timeout:
        logger.error("get_user(%d) timed out", user_id)
    except requests.exceptions.ConnectionError:
        logger.error("get_user(%d) connection failed", user_id)
    except requests.exceptions.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        logger.error("get_user(%d) HTTP error: %s", user_id, code)
    except requests.exceptions.RequestException:
        logger.exception("get_user(%d) unexpected error", user_id)
    return None


@timed
def create_post(title: str, body: str, user_id: int) -> dict[str, Any]:
    payload = {"title": title, "body": body, "userId": user_id}
    try:
        resp = session.post(f"{API_BASE}/posts", json=payload, timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, dict) else {}
    except requests.exceptions.Timeout:
        logger.error("create_post timed out")
    except requests.exceptions.ConnectionError:
        logger.error("create_post connection failed")
    except requests.exceptions.HTTPError as exc:
        code = exc.response.status_code if exc.response is not None else "unknown"
        logger.error("create_post HTTP error: %s", code)
    except requests.exceptions.RequestException:
        logger.exception("create_post unexpected error")
    return {}


def main() -> None:
    run_five_verbs()
    run_failure_drill()

    # Sprint 4 service-layer mapping:
    # - `get_all_users()` maps to `get_all` (list collection)
    # - `get_user(user_id)` maps to `get_one` (fetch single item by ID)
    # - `create_post(title, body, user_id)` maps to `create` (create new resource)
    users_list = get_all_users()
    one_user = get_user(1)
    created = create_post("Sprint 4 prep", "Mini service layer call", user_id=1)
    logger.info(
        "Services summary -> all_users=%d, user_1=%s, new_post_id=%s",
        len(users_list),
        one_user.get("name") if one_user else None,
        created.get("id"),
    )


if __name__ == "__main__":
    main()


# Reflection:
# If a `requests` call omits `timeout=`, the underlying socket can block indefinitely when a server
# accepts a connection or blackholes packets without replying. In production, hung requests hold
# onto worker threads/processes; under load, enough hung calls can exhaust available workers and
# cause cascading outages across the application.