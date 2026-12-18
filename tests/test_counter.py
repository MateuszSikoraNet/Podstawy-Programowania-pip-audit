"""Tests of the visit counter.

They must still pass after updating filelock: an update must not break
the program.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from counter import increment


def test_first_visit_is_one(tmp_path: Path) -> None:
    assert increment(tmp_path / "visits.txt") == 1


def test_each_visit_increases_the_counter(tmp_path: Path) -> None:
    path = tmp_path / "visits.txt"
    assert [increment(path) for _ in range(3)] == [1, 2, 3]


def test_counter_is_saved_in_the_file(tmp_path: Path) -> None:
    path = tmp_path / "visits.txt"
    increment(path)
    increment(path)
    assert path.read_text() == "2"


def test_counter_continues_from_the_file(tmp_path: Path) -> None:
    path = tmp_path / "visits.txt"
    path.write_text("41")
    assert increment(path) == 42


def test_no_visit_is_lost_when_many_run_at_once(tmp_path: Path) -> None:
    path = tmp_path / "visits.txt"
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: increment(path), range(200)))
    assert sorted(results) == list(range(1, 201))
    assert path.read_text() == "200"
