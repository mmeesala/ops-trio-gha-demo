"""Eval gate: fail (exit 1) if accuracy below bar or feature drift too high."""
import argparse, csv, json, pathlib, statistics, sys
p = argparse.ArgumentParser(); p.add_argument("--min-accuracy", type=float, default=0.80); a = p.parse_args()
m = json.loads(pathlib.Path("artifacts/metrics.json").read_text())
rows = list(csv.DictReader(open("data/sample.csv")))
drift = abs(statistics.mean(float(r["income_k"]) for r in rows) - 75) / 75  # vs reference mean 75k
print(f"accuracy={m['accuracy']} (min {a.min_accuracy})  income_drift={drift:.3f} (max 0.30)")
if m["accuracy"] < a.min_accuracy: print("GATE FAILED: accuracy"); sys.exit(1)
if drift > 0.30: print("GATE FAILED: drift"); sys.exit(1)
print("GATE PASSED: model promotable")
