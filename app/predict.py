"""Tiny churn-risk scoring logic. Deterministic, dependency-free."""
import argparse, json, pathlib

MODEL = pathlib.Path("artifacts/model.json")

def load_weights():
    if MODEL.exists():
        return json.loads(MODEL.read_text())["weights"]
    return {"age": -0.01, "income_k": -0.02, "tenure_yrs": -0.15, "bias": 2.0}

def predict(age: float, income_k: float, tenure_yrs: float) -> dict:
    w = load_weights()
    score = w["bias"] + w["age"]*age + w["income_k"]*income_k + w["tenure_yrs"]*tenure_yrs
    prob = 1 / (1 + pow(2.718281828, -score))
    return {"churn_probability": round(prob, 4), "risk": "high" if prob >= 0.5 else "low"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--age", type=float, required=True)
    p.add_argument("--income-k", type=float, required=True); p.add_argument("--tenure-yrs", type=float, required=True)
    a = p.parse_args(); print(json.dumps(predict(a.age, a.income_k, a.tenure_yrs), indent=2))
