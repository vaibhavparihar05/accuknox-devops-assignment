# AccuKnox DevOps Engineer Trainee — Assignment

Two problems, one repo.

## Problem 1 — Wisecow on Kubernetes (`problem1-wisecow-k8s/`)
- `Dockerfile` — containerises the Wisecow bash app (port 4499, non-root user, healthcheck)
- `k8s/deployment.yaml` — 2 replicas, resource requests/limits, readiness + liveness probes
- `k8s/service.yaml` — ClusterIP service, port 80 → container 4499
- `k8s/ingress.yaml` — NGINX ingress with optional TLS via cert-manager
- `.github/workflows/ci-cd.yml` — build → smoke test → push to Docker Hub → `kubectl apply` + rollout check

Run locally:
```bash
cd problem1-wisecow-k8s
docker build -t wisecow:latest .
docker run --rm -p 4499:4499 wisecow:latest   # open http://localhost:4499
```
Deploy: `kubectl apply -f k8s/` (set your Docker Hub username in
`deployment.yaml` first; pipeline secrets: `DOCKERHUB_USERNAME`,
`DOCKERHUB_TOKEN`, `KUBECONFIG` base64-encoded).

Note on source: the original `accuknox/wisecow` repo was not publicly
reachable when this was built, so `app/wisecow.sh` is a minimal
behaviour-compatible stand-in (fortune + cowsay over HTTP on 4499).
Dropping the original source into `app/` needs no other change.

## Problem 2 — Automation scripts (`problem2-automation-scripts/`)
| Script | What it does |
|---|---|
| `system_health.py` | CPU/memory/disk/processes; ALERT + log file above threshold (default 80%) |
| `backup.py` | Full/incremental directory backup with hash manifest + success/failure report |
| `log_analyzer.py` | Apache/Nginx log: status counts, 404/500, top pages, top IPs |
| `app_health.py` | HTTP uptime checks with status + response time; non-zero exit if down |

```bash
cd problem2-automation-scripts
python3 system_health.py --threshold 80
python3 backup.py ~/documents /backup/documents --mode incremental
python3 log_analyzer.py sample_access.log --top 5
python3 app_health.py https://example.com
```
Only `system_health.py` can optionally use `psutil`
(`pip install -r requirements.txt`); everything else is standard library.
