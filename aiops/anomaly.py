"""AIOps demo: anomaly vs baseline + SLO burn check -> incident summary."""
import argparse, json, pathlib, statistics
p = argparse.ArgumentParser(); p.add_argument("--demo-spike", action="store_true"); a = p.parse_args()
latency = [120,118,125,121,119,122,120,124] + ([850,920,880] if a.demo_spike else [121,119,123])
errors  = [0.002,0.003,0.002,0.004,0.002,0.003] + ([0.08,0.11,0.09] if a.demo_spike else [0.002,0.003,0.002])
base, recent = statistics.mean(latency[:8]), statistics.mean(latency[-3:])
err = statistics.mean(errors[-3:]); slo_budget = 0.01  # 99% SLO
burn = err / slo_budget
incident = recent > base * 2 or burn > 2
summary = {"baseline_latency_ms": round(base,1), "recent_latency_ms": round(recent,1),
           "error_rate": round(err,4), "slo_burn_rate": round(burn,2),
           "incident": incident,
           "action": "Page on-call, check last deploy, consider rollback" if incident else "No action — within SLO"}
pathlib.Path("artifacts").mkdir(exist_ok=True)
pathlib.Path("artifacts/incident.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
