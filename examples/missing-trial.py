"""Reproduce an apparently higher pass rate caused by a dropped fixture."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CHECK = Path(__file__).resolve().parents[1] / "check.py"

def write_scores(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

def check_pair(work, expected):
    env = dict(os.environ, GITHUB_WORKSPACE=str(work), PEL_BASE="baseline.jsonl",
               PEL_HEAD="candidate.jsonl", PEL_DROP="0")
    result = subprocess.run([sys.executable, str(CHECK)], env=env, capture_output=True, text=True)
    print(result.stdout.strip())
    if result.returncode != expected:
        raise RuntimeError(f"Expected exit {expected}, got {result.returncode}: {result.stderr}")

def main():
    rows = [{"id": f"{fixture}/trial-{trial}", "score": int(fixture in "abc")}
            for fixture in "abcdef" for trial in range(5)]
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        write_scores(work / "baseline.jsonl", rows)
        write_scores(work / "candidate.jsonl", rows[:-5])
        print("Incomplete run: 15/30 baseline passes, 15/25 candidate passes.")
        check_pair(work, 1)
        write_scores(work / "candidate.jsonl", list(reversed(rows)))
        print("Complete run: same 30 trial IDs, returned in reverse order.")
        check_pair(work, 0)

if __name__ == "__main__":
    main()
