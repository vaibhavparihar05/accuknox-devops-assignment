# Changelog

## 2026-12-29
- Initial submission for the AccuKnox DevOps Engineer Trainee assignment.
- Problem 1: Wisecow Dockerfile (non-root, healthcheck, port 4499),
  Kubernetes deployment/service/ingress, and a CI/CD workflow
  (build, smoke test, Docker Hub push, kubectl deploy with rollout check).
  `app/wisecow.sh` is an openly labelled behaviour-compatible stand-in
  because the original source was not publicly reachable; the Docker Hub
  username in `deployment.yaml` is a placeholder.
- Problem 2: `system_health.py`, `backup.py`, `log_analyzer.py` and
  `app_health.py`, each tested locally before submission.
