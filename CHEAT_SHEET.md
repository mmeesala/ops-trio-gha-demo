# DevSecOps vs MLOps vs AIOps — GitHub Actions Cheat Sheet


> **Build safely → Learn reliably → Heal intelligently**

> **DevSecOps ships CODE**

> **MLOps ships MODELS**

> **AIOps runs OPERATIONS**

|  | **DevSecOps** | **MLOps** | **AIOps** |
|---|---|---|---|
| Question it answers | Is this code safe to ship? | Is this model good enough, and reproducible? | Is production healthy, and what should we do next? |
| Main artifact | Container image, IaC, release | Trained model + data + params + metrics | Incident insight, alert, remediation |
| Trigger | Push / PR | Data, code, or schedule change | Telemetry: logs, metrics, traces, events |
| CI checks | Lint, test, SAST, SCA, secrets, IaC scan, container scan | Data validation, train, evaluate, bias/drift check | Anomaly detection, correlation, SLO burn check |
| Gate (fail the pipeline if…) | Critical CVE, leaked secret, failed test | Accuracy < threshold, drift too high, worse than baseline | Error/latency burn rate breaches SLO |
| CD / promotion | Staging → approval → prod, signed image | Registry → shadow → canary → prod model | Auto-ticket, rollback suggestion, auto-remediation |
| Prod signal | Vulns, patch age, deploy frequency | Accuracy, drift, prediction latency, cost/task | MTTD, MTTR, alert noise, SLO |
| Classic failure | Shipping a known CVE / secret in git | Model works in notebook, dies on real data | 500 alerts, nobody knows the root cause |
| GitHub Actions job | `01-devsecops.yml` | `02-mlops.yml` | `03-aiops.yml` |
| Tools to name-drop | CodeQL, Semgrep, Bandit, Gitleaks, Trivy, Checkov, Syft (SBOM), Cosign, SLSA | MLflow / SageMaker / Vertex AI, DVC, Great Expectations, Evidently | Prometheus, Grafana, OpenTelemetry, CloudWatch, PagerDuty |
| KPI to quote | Lead time, change-fail %, vuln MTTR | Model accuracy, drift score, retrain time | MTTD ↓, MTTR ↓, alerts auto-closed % |
| Interview line | "Security is a pipeline gate, not a final audit." | "A model is code + data + params — version all three." | "We don't page on symptoms; we correlate signals and act." |

## The end-to-end flow (this repo)

```mermaid
flowchart LR
  PR[Push / PR] --> D[DevSecOps<br/>test · SAST · secrets · SCA<br/>IaC · container · SBOM]
  DATA[New data / schedule] --> M[MLOps<br/>validate · train · eval gate<br/>drift · register model]
  D --> R[Release gate<br/>needs: both green<br/>environment approval]
  M --> R
  R --> P[Deploy staging → smoke → prod]
  P --> T[Telemetry<br/>logs · metrics · traces]
  T --> A[AIOps<br/>anomaly · SLO burn<br/>incident issue + fix hint]
  A -. retrain / rollback .-> M
  A -. fix code .-> PR
```

## GitHub Actions anatomy — the 10 things to know cold

```yaml
name: 01-devsecops            # shows in Actions tab
on: [push, pull_request]      # trigger: push, PR, schedule (cron), workflow_dispatch (manual)
permissions:                  # least privilege — default is too broad
  contents: read
  security-events: write      # only if uploading SARIF to Code Scanning
  id-token: write             # only for OIDC cloud login (no long-lived AWS keys!)
concurrency:                  # cancel stale runs on same branch
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:                       # jobs run in parallel unless `needs:`
    runs-on: ubuntu-latest    # or self-hosted for private network / GPU
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pytest -q        # `run:` = shell, `uses:` = reusable action
  deploy:
    needs: [test]             # gate: only if test passed
    environment: production   # required-reviewer approval lives here
    steps:
      - run: echo "deploy"
```

**Remember:** `secrets.*` = sensitive, masked, never in code · `vars.*` = non-sensitive config ·
`artifacts` = files passed between jobs / kept after run · `cache` = speed only, never correctness ·
**reusable workflows** (`workflow_call`) = DRY pipelines across repos · **matrix** = test many versions at once.

## Security gates, in pipeline order (shift-left → shift-right)

1. **Pre-commit / PR:** Gitleaks (secrets) → Semgrep/Bandit/CodeQL (SAST)
2. **Build:** pip-audit / Dependabot (SCA) → Checkov/tfsec (IaC) → Trivy (container + filesystem)
3. **Package:** Syft SBOM → Cosign sign (keyless OIDC) → SLSA provenance attestation
4. **Deploy:** OIDC to AWS/GCP/Azure (no stored cloud keys) → environment approval → policy check (OPA)
5. **Runtime:** GuardDuty / Defender, drift detection, AIOps anomaly alerts

## MLOps gates, in order

Data validation (schema, nulls, range) → reproducible train (seed + data hash) →
**eval gate** (accuracy ≥ threshold AND ≥ baseline) → drift check vs reference data →
model registry with version + model card → shadow/canary → monitor → retrain trigger.
*For LLM/agent work add:* prompt/version eval, guardrail tests, token cost per accepted task.

## AIOps loop, in order

Collect (OTel) → detect (anomaly vs baseline, not static thresholds) →
correlate (logs + metrics + deploys in same window) → decide (SLO burn rate) →
act (ticket / rollback / scale / retrain) → learn (post-incident, tune thresholds).

## 5-minute demo script 

1. **Push a commit** → `01-devsecops` runs: tests, Bandit, pip-audit, Trivy, SBOM artifact. *"Code can't merge red."*
2. **Break it on purpose:** add a fake secret or `requests==2.19.0` → gate fails. *"That's shift-left."* Revert.
3. **Run `02-mlops` manually** (Actions → Run workflow) → trains, eval gate passes, model + metrics artifact uploaded. Change threshold to `0.99` → gate blocks promotion. *"Bad models don't ship either."*
4. **Run `03-aiops`** → injects a latency/error spike, detects anomaly, opens/updates an incident summary in the job summary. *"Prod talks back."*
5. **Run `04-release`** → shows `needs:` gating + `production` environment approval. *"One release, three disciplines."*

## Traps that lose marks — and the fix

- Long-lived AWS keys in GitHub secrets → **OIDC federation** (`aws-actions/configure-aws-credentials`, `role-to-assume`).
- `permissions: write-all` / no permissions block → **least privilege per job**.
- Actions pinned to `@main` → **pin to version/SHA**; Dependabot keeps them current.
- Model file committed to git, no metrics → **artifact/registry + model card + data hash**.
- Alert on every CPU spike → **SLO burn-rate + anomaly vs baseline**.
- Secrets in logs/artifacts → mask, never `echo` secrets, scan artifacts too.

## Where this maps to your stack
AgentCore/Strands agents = MLOps eval gates (quality + token cost/task) + DevSecOps image/IaC gates
(Terraform, Guardrails) + AIOps observability (traces, latency, cost anomaly). Same three loops, agent flavour.
