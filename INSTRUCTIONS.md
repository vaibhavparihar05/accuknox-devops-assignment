# Instructions

## Problem 1 — Wisecow on Kubernetes
```bash
cd problem1-wisecow-k8s
docker build -t wisecow:latest .
docker run --rm -p 4499:4499 wisecow:latest   # open http://localhost:4499
kubectl apply -f k8s/
```
Before deploying, set your Docker Hub username in `k8s/deployment.yaml`
(it is a placeholder). The CI/CD pipeline needs the repository secrets
`DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN` and `KUBECONFIG`
(base64-encoded) to push the image and deploy.

Note: the original `accuknox/wisecow` source was not publicly reachable
when this was built, so `app/wisecow.sh` is a minimal
behaviour-compatible stand-in (fortune + cowsay over HTTP on port 4499).
Dropping the original source into `app/` needs no other change.

## Problem 2 — Automation scripts
```bash
cd problem2-automation-scripts
python3 system_health.py --threshold 80
python3 backup.py ~/documents /backup/documents --mode incremental
python3 log_analyzer.py sample_access.log --top 5
python3 app_health.py https://example.com
```
Only `system_health.py` can optionally use `psutil`
(`pip install -r requirements.txt`); everything else is standard library.
