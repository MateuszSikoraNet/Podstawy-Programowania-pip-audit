"""A visit counter stored in a text file.

Several programs can run at the same time and increase the same counter.
The file lock makes sure that only one of them reads and writes the file
at a time, so no visit is lost.
"""

from pathlib import Path

from filelock import FileLock


def increment(path: Path) -> int:
    """Increase the counter stored in the file by 1 and return the new value.

    A missing file means the counter is 0.
    """
    with FileLock(f"{path}.lock"):
        count = int(path.read_text()) if path.exists() else 0
        count += 1
        path.write_text(str(count))
    return count
