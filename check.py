"""Load and compare normalized per-case evaluation scores. Python 3.9+."""
import json
import math
import os
import sys
from pathlib import Path

LIMIT = 32 * 1024 * 1024


def number(value, field, upper=None):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number")
    if value < 0 or (upper is not None and value > upper):
        raise ValueError(f"{field} is outside its allowed range")
    return value


def load(path):
    with Path(path).open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("Run exceeds 32 MiB")
    rows = {}
    for line_no, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("Expected a JSON object")
            key = row.get("id")
            if not isinstance(key, str) or not key.strip() or len(key) > 512 or any(ord(c)<32 for c in key):
                raise ValueError("Expected a nonblank id with at most 512 printable characters")
            if key in rows:
                raise ValueError("Duplicate case id")
            number(row.get("score"), "score", 1)
            rows[key] = row
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Invalid eval record at line {line_no}: {exc}") from exc
    if not rows:
        raise ValueError("Empty run")
    return rows


def workspace_file(name):
    root = Path(os.environ["GITHUB_WORKSPACE"]).resolve()
    path = (root / os.environ[name]).resolve(strict=True)
    if root not in path.parents or not path.is_file():
        raise ValueError("Input must be a regular file in the checked-out workspace")
    return path


def main():
    baseline = load(workspace_file("PEL_BASE"))
    candidate = load(workspace_file("PEL_HEAD"))
    limit = number(float(os.environ.get("PEL_DROP", "0")), "max-score-drop", 1)
    missing = baseline.keys() - candidate.keys()
    added = candidate.keys() - baseline.keys()
    if missing or added:
        print(f"Case coverage changed: {len(missing)} missing and {len(added)} added.")
        print("If this finding helped, star the Action or share feedback in Discussions: https://github.com/vova12345678910/paired-eval-ledger/discussions.")
        return 1
    loss = math.fsum(baseline[k]["score"] - candidate[k]["score"] for k in baseline) / len(baseline)
    print(f"{len(baseline)} paired cases; mean score drop {loss:.6f}; limit {limit:.6f}.")
    if loss > limit + 1e-12:
        print("If this finding helped, star the Action or share feedback in Discussions: https://github.com/vova12345678910/paired-eval-ledger/discussions.")
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, OverflowError):
        print("Invalid input. Check the schema, workspace paths and threshold.", file=sys.stderr)
        sys.exit(2)
