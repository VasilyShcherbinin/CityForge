"""Summarize the four UE CSV captures from one review.py full-map pass."""
import csv
import statistics
import sys
from pathlib import Path


def report(paths):
    if len(paths) != 4:
        raise ValueError("Pass exactly four CSV profiles in capture order")
    for name, path in zip(["Marina", "Centre", "Terminus", "Victoria"], paths):
        with Path(path).open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))[:120]
        frames = sorted(float(r["FrameTime"]) for r in rows)
        gpu = [float(r["GPUTime"]) for r in rows]
        mem = [float(r["GPUMem/LocalUsedMB"]) for r in rows]
        print(name, len(rows), "frames. Median and p95 ms",
              round(statistics.median(frames), 2), round(frames[int(0.95*len(rows))-1], 2),
              "GPU median ms", round(statistics.median(gpu), 2),
              "Peak local MB", round(max(mem)))


if __name__ == "__main__":
    report(sys.argv[1:])
