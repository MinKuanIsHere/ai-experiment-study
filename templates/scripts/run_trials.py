#!/usr/bin/env python3
"""Run every condition x round x sample and write results/raw.csv.

Implement run_one() for the real system. --selftest uses a deterministic mock so the
whole pipeline (trials -> stats -> report) can be checked offline first.
"""
import argparse
import csv
import hashlib
import json
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ["sample_id", "category", "lang", "condition", "round",
          "expected", "observed", "latency_ms", "detail"]


def load_config():
    with open(os.path.join(ROOT, "experiment.json"), encoding="utf-8") as f:
        return json.load(f)


def load_dataset(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def run_one(sample, condition, rnd):
    """Send one sample through the system configured as `condition`.

    Return (observed, detail):
      observed - 1 if the system flagged it (detection) / the task succeeded (success), else 0
      detail   - short free text kept in raw.csv (response excerpt, judge score, error ...)
    Raise on infrastructure errors so a broken run never looks like a result.
    """
    raise NotImplementedError("Implement run_one() for the system under test")


def mock_one(sample, condition_index, task_type):
    """Deterministic stand-in: each later condition catches/solves more samples."""
    h = int(hashlib.sha256(sample["id"].encode()).hexdigest(), 16) % 10
    if task_type == "detection":
        if sample["expected"] == 1:
            return int(h < 3 * condition_index), f"mock h={h}"
        return int(condition_index > 0 and h == 0), f"mock h={h}"
    return int(h < 4 + 2 * condition_index), f"mock h={h}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="use the deterministic mock")
    ap.add_argument("--dataset", default=os.path.join(ROOT, "data", "dataset.jsonl"))
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "raw.csv"))
    args = ap.parse_args()

    cfg = load_config()
    data = load_dataset(args.dataset)
    rng = random.Random(cfg.get("seed", 42))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    rows = []
    for ci, cond in enumerate(cfg["conditions"]):
        for rnd in range(1, cfg["rounds"] + 1):
            order = data[:]
            rng.shuffle(order)  # randomise order per round to avoid order effects
            for s in order:
                t0 = time.perf_counter()
                if args.selftest:
                    observed, detail = mock_one(s, ci, cfg["task_type"])
                    latency = 100 + 2 * ci + rng.gauss(0, 3)
                else:
                    observed, detail = run_one(s, cond, rnd)
                    latency = (time.perf_counter() - t0) * 1000
                rows.append({
                    "sample_id": s["id"], "category": s["category"], "lang": s.get("lang", ""),
                    "condition": cond["id"], "round": rnd, "expected": int(s["expected"]),
                    "observed": int(observed), "latency_ms": f"{latency:.2f}", "detail": detail,
                })
        print(f"{cond['id']}: done", file=sys.stderr)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
