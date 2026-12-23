"""Reproducible training: fixed seed, data hash, metrics + model card."""
import csv, hashlib, json, pathlib, random
random.seed(42)
rows = list(csv.DictReader(open("data/sample.csv")))
data_hash = hashlib.sha256(pathlib.Path("data/sample.csv").read_bytes()).hexdigest()[:12]
# Simple hand-fit logistic weights (demo: swap in sklearn / SageMaker / Vertex here)
weights = {"age": -0.01, "income_k": -0.02, "tenure_yrs": -0.15, "bias": 2.0}
def prob(r):
    s = weights["bias"] + weights["age"]*float(r["age"]) + weights["income_k"]*float(r["income_k"]) + weights["tenure_yrs"]*float(r["tenure_yrs"])
    return 1/(1+pow(2.718281828, -s))
acc = sum((prob(r) >= 0.5) == (r["churned"] == "1") for r in rows) / len(rows)
pathlib.Path("artifacts").mkdir(exist_ok=True)
pathlib.Path("artifacts/model.json").write_text(json.dumps(
    {"weights": weights, "data_hash": data_hash, "rows": len(rows), "seed": 42}, indent=2))
pathlib.Path("artifacts/metrics.json").write_text(json.dumps(
    {"accuracy": round(acc, 4), "data_hash": data_hash, "rows": len(rows)}, indent=2))
pathlib.Path("artifacts/MODEL_CARD.md").write_text(
    f"# Model card\n- Task: churn risk\n- Accuracy: {acc:.4f}\n- Data hash: {data_hash}\n- Rows: {len(rows)}\n- Seed: 42\n")
print(f"trained rows={len(rows)} accuracy={acc:.4f} data_hash={data_hash}")
