# AccuKnox QA Trainee Assignment — Ganesh Bomma

## Problem 1: Wisecow on Kubernetes

Wisecow is a Bash web server (port 4499) that serves a random fortune in cowsay ASCII art.
Source: https://github.com/nyrahul/wisecow (`wisecow.sh` copied into this repo).

### Files
| File | Purpose |
|---|---|
| `Dockerfile` | Ubuntu 22.04 + fortune-mod + cowsay + netcat, non-root user, healthcheck |
| `k8s/deployment.yaml` | 2 replicas, probes, resource limits, security context |
| `k8s/service.yaml` | ClusterIP service 80 → 4499 |
| `k8s/ingress-tls.yaml` | Challenge: Ingress + cert-manager Let's Encrypt TLS |
| `k8s/kustomization.yaml` | `kubectl apply -k k8s/` |
| `.github/workflows/build-push-deploy.yaml` | Build + push to GHCR on push; optional deploy job |

### Run locally with Docker
```bash
docker build -t wisecow .
docker run -d --name wisecow -p 4499:4499 wisecow
curl http://localhost:4499
# open http://localhost:4499 in browser — cow with a fortune
```

### Deploy on Kubernetes
```bash
# 1. Replace YOUR_GITHUB_USERNAME in k8s/deployment.yaml with your GitHub username
kubectl apply -k k8s/
kubectl get pods,svc
kubectl port-forward svc/wisecow 8080:80
curl http://localhost:8080
```

### CI/CD (GitHub Actions)
Every push to `main` builds the image and pushes it to
`ghcr.io/<owner>/wisecow` tagged with the short commit SHA and `latest`,
using the built-in `GITHUB_TOKEN` (no extra secret needed).
Challenge deploy job: set repository variable `DEPLOY_ENABLED=true` and secret
`KUBE_CONFIG` (base64-encoded kubeconfig); the job then runs
`kubectl set image` + `kubectl rollout status`.

### Challenge: TLS
1. Install ingress-nginx and cert-manager in the cluster.
2. Point DNS `wisecow.example.com` to the ingress load balancer.
3. Set your email in `k8s/ingress-tls.yaml`, uncomment it in `kustomization.yaml`, apply.
4. cert-manager issues a Let's Encrypt certificate into secret `wisecow-tls`;
   HTTP automatically redirects to HTTPS.

## Problem 2: Python scripts

### System Health Monitoring — `problem2/system_health_monitor.py`
Reports CPU %, memory, disk usage, top 5 processes; prints ALERT and exits 1
when a threshold is crossed. Standard library only (uses psutil if installed).
```bash
python3 problem2/system_health_monitor.py
python3 problem2/system_health_monitor.py --cpu-threshold 70 --json
```
Sample output: `sample-outputs/system-health-output.txt`

### Log File Analyzer — `problem2/log_file_analyzer.py`
Counts CRITICAL/ERROR/WARNING/INFO/DEBUG lines, error rate, top error
messages (numbers normalised so repeats group together), unmatched lines.
```bash
python3 problem2/log_file_analyzer.py problem2/sample.log
python3 problem2/log_file_analyzer.py problem2/sample.log --json
```
Sample output: `sample-outputs/log-analyzer-output.txt`

## Test Cases
`test-cases/test-cases.xlsx` (import into Google Sheets via File → Import)
and `test-cases/test-cases.csv` — 22 functional/negative/security cases
covering Docker, Kubernetes, TLS, CI/CD and both Python scripts.
Script cases marked Pass were executed and verified locally.

## Verification done locally
- Both Python scripts executed; outputs saved in `sample-outputs/`.
- Missing-file error path verified (clean message, exit code 2).
- All Kubernetes/workflow YAML files parse-validated; `wisecow.sh` syntax checked.
- Docker build could not be run in the preparation environment (Docker not
  installed there); run the two Docker commands above to verify the image.
