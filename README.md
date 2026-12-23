# Ops Trio — DevSecOps · MLOps · AIOps with GitHub Actions

A tiny, runnable demo that shows all three disciplines in one repo.
No cloud account, no secrets, no paid actions needed.


## Try it (5 minutes)
1. Create a new GitHub repo, push this folder to it.
2. Actions tab → watch `01-devsecops` run on push.
3. Actions → `02-mlops` → Run workflow → download the `model` artifact (model.json + metrics + model card).
4. Actions → `03-aiops` → Run workflow → read the incident summary in the job summary.
5. Actions → `04-release` → Run workflow → approve the `production` environment if you add a required reviewer
   (Settings → Environments → production → Required reviewers).

## Run locally first (no GitHub needed)
```bash
python -m pytest -q
python ml/train.py && python ml/evaluate.py --min-accuracy 0.80
python aiops/anomaly.py --demo-spike
python -m app.predict --age 45 --income-k 90 --tenure-yrs 5
```

## Layout
```
app/predict.py          # tiny scoring service logic (the "product")
ml/train.py             # reproducible training -> artifacts/model.json + metrics.json
ml/evaluate.py          # eval gate: accuracy + drift, exit 1 if below bar
aiops/anomaly.py        # telemetry anomaly + SLO burn check -> incident summary
data/sample.csv         # small labelled dataset
tests/                  # pytest
Dockerfile              # non-root, slim — scanned by Trivy in CI
.github/workflows/      # 01-devsecops · 02-mlops · 03-aiops · 04-release
```

## Break-it exercises (best way to learn)
- Add `API_KEY = "sk-live-fake123"` to a file → secret/SAST gate should complain. Remove it.
- Pin `requests==2.19.0` in requirements.txt → pip-audit gate fails.
- Run mlops with min-accuracy `0.99` → eval gate blocks promotion.
- Run aiops without `--demo-spike` (normal) vs with it (incident) → compare summaries.
