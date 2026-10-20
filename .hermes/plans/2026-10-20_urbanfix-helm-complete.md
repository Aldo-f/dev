# Plan: Complete UrbanFix Helm Deployment on k3s

## Goal

Ensure `https://urbanfix.dev.aldof.duckdns.org/` (dev, for user editing + AI Studio) and `https://urbanfix.aldof.duckdns.org/` (prod) are fully managed by a Helm chart at `/mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/`, with the raw conflicting manifests removed.

---

## Current Context / Assumptions

### What's already working
| Resource | Status |
|---|---|
| `Deployment/urbanfix` | Running (1/1) — image `urbanfix:dev`, revision 2 Helm release |
| `Service/urbanfix` | ClusterIP `10.43.170.67`, port 3000 |
| `IngressRoute/urbanfix` | Host rule for both domains, port **3000**, TLS secret `aldof-domains-tls` ✅ |
| `PVC/urbanfix-data` | Bound, 2Gi |
| `https://urbanfix.dev.aldof.duckdns.org/` | HTTP 200, TLS valid ✅ |
| `https://urbanfix.aldof.duckdns.org/` | HTTP 200 (routes to same pod) ✅ |
| Images on node | `urbanfix:dev` (1.14GB), `urbanfix:local` (967MB), `urbanfix:prod` (967MB) ✅ |

### What needs fixing
| Issue | Detail |
|---|---|
| **Chart source missing from disk** | Recovered from Helm secret v2 → restored to `/home/aldo/charts/urbanfix/` (wrong location) |
| **Raw manifests stale** | `deployment.yaml` (portless), `service.yaml` (no labels), `urbanfix.yaml` (port 8080, wrong TLS secret `urbanfix-tls-secret`), `urbanfix-dev.yaml` (same). These conflict with Helm and would re-apply on next `install.sh --apply`. |
| **Chart not in `08-infra-k3s/helm-charts/`** | User requirement: all charts in `08-infra-k3s`. Currently only in `/home/aldo/charts/`. |
| **`install.sh` has no Helm support** | Currently only does `kubectl apply -f`. Must support `helm upgrade --install`. |

### Architecture decisions confirmed by user
1. **Chart location**: `08-infra-k3s/helm-charts/urbanfix/`
2. **Two hostnames, one Service** — same pod serves both, but two *image variants*:
   - `urbanfix:dev` → `urbanfix.dev.aldof.duckdns.org` (user edits this version)
   - `urbanfix:prod` → `urbanfix.aldof.duckdns.org` (AI Studio edits this version)
3. **Same database** — both hosts share `PVC/urbanfix-data`
4. **Delete `urbanfix-tls-secret`** if it exists (it doesn't — already confirmed gone)

### App details (from `/mnt/HDD1/dev/06-apps-urbanfix`)
- Stack: React/Vite frontend + Express backend (`server.ts`)
- Port: 3000
- Image build: `docker build -t urbanfix:<tag> .` on pi5
- `APP_URL` env controls the origin the app uses for links/email
- No per-domain database — single shared data volume

---

## Architecture / Proposed Approach

Single Helm release `urbanfix` in namespace `default`, using a **values override file** (`values-prod.yaml`) for the production variant and the default `values.yaml` for dev. The IngressRoute serves **both** hostnames from one rule. The chart lives in `/mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/` alongside the existing `helm-charts/` directory (currently empty). Raw manifests are deleted so `install.sh --apply` stops fighting Helm. The app-local `06-apps-urbanfix/install.sh` is rewritten to drive `helm upgrade --install`.

---

## Step-by-step Tasks

### Task 1 — Move chart to the correct location

The chart was recovered from the Helm secret and saved to `/home/aldo/charts/urbanfix/`. It must be moved to the monorepo-convention location.

```bash
# Create the target directory
mkdir -p /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/templates

# Move the chart
cp -r /home/aldo/charts/urbanfix/* /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/

# Verify
ls -la /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/
ls -la /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/templates/
# expect: Chart.yaml, values.yaml, values-dev.yaml, templates/
# templates/expect: deployment.yaml, service.yaml, ingressroute.yaml
```

**Commit:** `cd /mnt/HDD1/dev/08-infra-k3s && git add helm-charts/urbanfix/ && git commit -m "infra(k3s): add urbanfix Helm chart (recovered from release secret)"`

---

### Task 2 — Create `values-prod.yaml` for the production variant

This overrides the dev defaults so the **same chart** can deploy a production image (`urbanfix:prod`) with `APP_URL` pointing to the prod domain. The user will run this separately when they want to update the production image.

**File:** `/mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/values-prod.yaml`

```yaml
# Production variant: urbanfix:prod image
image:
  repository: urbanfix
  tag: prod
  pullPolicy: IfNotPresent

env:
  NODE_ENV: production
  APP_URL: https://urbanfix.aldof.duckdns.org
  DB_BACKEND: ""
  DISPLAY: ":99"
  DRY_RUN_DEFAULT: "true"
  HEADLESS: "false"
  MELDPUNT_MODE: "real"
  PORT: "3000"

command: []
```

**Verify:**

```bash
helm template urbanfix-prod /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/ \
  -f /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/values-prod.yaml \
  | grep -E 'image:|APP_URL:'
# expect:
#   image: "urbanfix:prod"
#   APP_URL: "https://urbanfix.aldof.duckdns.org"
```

---

### Task 3 — Delete stale raw manifests

The raw manifests in `08-infra-k3s/manifests/` reference port 8080 (non-existent) and `urbanfix-tls-secret` (doesn't exist). If left in place, `install.sh --apply` will re-apply them and fight the Helm release.

```bash
# Remove the raw urbanfix service-definitions (deployment + service)
rm -f /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/deployment.yaml
rm -f /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/service.yaml
rmdir /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/ 2>/dev/null || true

# Remove the raw ingress configurations (wrong port 8080, wrong TLS secret)
rm -f /mnt/HDD1/dev/08-infra-k3s/manifests/ingress-configurations/urbanfix.yaml
rm -f /mnt/HDD1/dev/08-infra-k3s/manifests/ingress-configurations/urbanfix-dev.yaml

# Verify they're gone
ls /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/ 2>/dev/null || echo "service-definitions/urbanfix/ removed"
ls /mnt/HDD1/dev/08-infra-k3s/manifests/ingress-configurations/urbanfix*.yaml 2>/dev/null || echo "raw ingress routes removed"
```

**Commit:** `cd /mnt/HDD1/dev/08-infra-k3s && git add -A && git commit -m "infra(k3s): remove stale raw urbanfix manifests in favour of Helm chart"`

---

### Task 4 — Install (or re-install) the Helm release from the new chart location

The current release (rev 2) points at the old chart that's no longer on disk. Re-install from the new location to bind the release to the canonical chart.

```bash
# First: dry-run template to confirm rendering
helm template urbanfix /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/ \
  | grep -E 'name:|image:|APP_URL:|Host\(`'
# expect: name: urbanfix, image: urbanfix:dev, APP_URL: urbanfix.dev..., Host match for both domains

# Apply the release (upgrade from rev 2 → rev 3)
helm upgrade --install urbanfix /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/ \
  --namespace default

# Verify
helm list -n default | grep urbanfix
# -> urbanfix  default  3  <date>  deployed  urbanfix-0.1.0

kubectl rollout status deployment/urbanfix --timeout=120s
# -> deployment "urbanfix" successfully rolled out

kubectl get ingressroute urbanfix -n default -o yaml | grep -A2 'match:'
# -> match: Host(`urbanfix.aldof.duckdns.org`) || Host(`urbanfix.dev.aldof.duckdns.org`)
```

---

### Task 5 — Update `06-apps-urbanfix/install.sh` to drive Helm

Replace the current `kubectl apply`-based script with a Helm-driven one that supports both dev and prod variants.

**File:** `/mnt/HDD1/dev/06-apps-urbanfix/install.sh` (replace entirely)

```bash
#!/bin/bash
# install.sh — Deploy urbanfix to k3s via Helm
# Usage:
#   ./install.sh           # deploy dev variant (default)
#   ./install.sh prod      # deploy prod variant (uses values-prod.yaml)
set -euo pipefail

CHART_DIR="${URBANFIX_CHART_DIR:-/mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix}"
RELEASE="${URBANFIX_RELEASE:-urbanfix}"
NAMESPACE="${URBANFIX_NAMESPACE:-default}"
VARIANT="${1:-dev}"

case "$VARIANT" in
  prod)
    VALUES_FILE="$CHART_DIR/values-prod.yaml"
    echo "=== Deploying urbanfix (prod) from ${CHART_DIR} ==="
    ;;
  dev|*)
    VALUES_FILE=""
    echo "=== Deploying urbanfix (dev) from ${CHART_DIR} ==="
    ;;
esac

helm_args=("upgrade" "--install" "${RELEASE}" "${CHART_DIR}" "--namespace" "${NAMESPACE}")
[[ -n "$VALUES_FILE" && -f "$VALUES_FILE" ]] && helm_args+=("-f" "$VALUES_FILE")

helm "${helm_args[@]}"

echo "=== Waiting for rollout ==="
kubectl rollout status "deployment/${RELEASE}" --namespace "${NAMESPACE}" --timeout=180s

echo "=== Done. Verify with: helm status ${RELEASE} -n ${NAMESPACE}"
```

**Verify:**

```bash
# Dev (default)
cd /mnt/HDD1/dev/06-apps-urbanfix && bash install.sh
# -> Release "urbanfix" has been upgraded. Happy Helming!
# -> deployment "urbanfix" successfully rolled out

# Prod variant
bash install.sh prod
# -> same output but with values-prod.yaml applied
```

**Commit (inside the urbanfix submodule):**
```bash
cd /mnt/HDD1/dev/06-apps-urbanfix
git add install.sh
git commit -m "chore: deploy via Helm chart (support dev/prod variants)"
```

---

### Task 6 — End-to-end verification

```bash
# 1. Both endpoints return 200
for url in https://urbanfix.dev.aldof.duckdns.org https://urbanfix.aldof.duckdns.org; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "$url")
  echo "$url -> HTTP $code"
done
# expect: both 200

# 2. TLS cert covers both hosts
for host in urbanfix.dev.aldof.duckdns.org urbanfix.aldof.duckdns.org; do
  openssl s_client -connect "$host":443 -servername "$host" </dev/null 2>/dev/null \
    | openssl x509 -noout -ext subjectAltName 2>/dev/null | grep -q "$host" \
    && echo "$host: TLS OK" || echo "$host: TLS MISSING"
done

# 3. Helm release is healthy
helm status urbanfix -n default | head -6

# 4. Pod is running and serving real content (not Traefik error page)
kubectl get pods -n default -l app.kubernetes.io/name=urbanfix
# -> 1/1 Running
curl -s https://urbanfix.dev.aldof.duckdns.org/ | grep -iE '<title>|UrbanFix' | head -1
# -> <title>UrbanFix | Wegen & Verkeersveiligheid Platform</title>

# 5. Raw manifests directory is clean
ls /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/ 2>/dev/null && echo "FAIL: raw manifests still present" || echo "OK: raw manifests removed"
```

---

### Task 7 — (Optional) Add a `build-and-deploy.sh` helper for the app developer

Since the user edits code locally on pi5 and needs to rebuild the Docker image before the dev pod picks up changes, add a convenience script:

**File:** `/mnt/HDD1/dev/06-apps-urbanfix/build-and-deploy.sh`

```bash
#!/bin/bash
# Rebuild urbanfix:dev image and redeploy via Helm
set -euo pipefail
cd "$(dirname "$0")"

echo "=== Building urbanfix:dev ==="
docker build -t urbanfix:dev .
echo "=== Deploying via Helm ==="
bash install.sh
```

---

## Tests / Validation

| Check | Command | Expected |
|---|---|---|
| Chart renders (dev) | `helm template urbanfix /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/ \| grep image:` | `image: "urbanfix:dev"` |
| Chart renders (prod) | `helm template urbanfix /mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/ -f values-prod.yaml \| grep image:` | `image: "urbanfix:prod"` |
| Dev endpoint | `curl -s -o /dev/null -w "%{http_code}" https://urbanfix.dev.aldof.duckdns.org/` | `200` |
| Prod endpoint | `curl -s -o /dev/null -w "%{http_code}" https://urbanfix.aldof.duckdns.org/` | `200` |
| TLS SAN includes both hosts | `openssl s_client -connect urbanfix.dev.aldof.duckdns.org:443 ... \| openssl x509 -noout -ext subjectAltName` | `DNS:urbanfix.dev.aldof.duckdns.org` AND `DNS:urbanfix.aldof.duckdns.org` |
| Helm release healthy | `helm status urbanfix -n default` | `STATUS: deployed` |
| Pod running | `kubectl get pods -n default -l app.kubernetes.io/name=urbanfix` | `1/1 Running` |
| No raw manifest conflict | `ls /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/urbanfix/` | directory gone |
| Idempotent re-run | Run `bash /mnt/HDD1/dev/06-apps-urbanfix/install.sh` twice | second run reports `has been upgraded`, no resource churn |

No application-code changes are in scope. The existing `npm test` / vitest suite in `06-apps-urbanfix` is not affected.

---

## Risks, Tradeoffs, and Open Questions

### Risks
1. **Image rebuild before deploy** — the dev pod runs `npm run dev` from the hostPath mount (`/mnt/HDD1/dev/06-apps-urbanfix`). If the user edits code but doesn't rebuild `urbanfix:dev`, the new code won't appear in the pod because the container runs the *pre-built* dist from the image. Mitigation: Task 7 adds `build-and-deploy.sh` to remind the user to rebuild.
2. **Raw manifest stale-date fighting** — if `08-infra-k3s/install.sh --apply` is run after this plan, the deleted raw manifests won't be recreated (they were manually removed). But any future `install.sh --apply` that re-scans `service-definitions/` or `ingress-configurations/` will find the directories gone and skip them harmlessly. **Verified safe.**
3. **Helm release loses chart binding on next `install.sh --apply`** — once Task 3 deletes the raw manifests and Task 4 re-installs from the new chart location, the release is bound to `/mnt/HDD1/dev/08-infra-k3s/helm-charts/urbanfix/`. Future `helm upgrade` calls must use that path (Task 5 enforces this).

### Tradeoffs
- **Single chart, two values files** vs. two separate Helm releases — the single-release approach shares the PVC and Service between dev and prod (same database, as user confirmed). A two-release approach would require separate PVCs, which is unnecessary complexity.
- **Image tag in `values.yaml` vs. `command`** — keeping `npm run dev` (dev mode with hot reload) in the dev variant and `npm start` (built dist) in the prod variant is intentional: the user edits the dev image frequently and benefits from fast rebuild cycles; the prod image is rebuilt only when explicitly updated.

### Open Questions
1. Should the `values-prod.yaml` variant also use `npm start` (built dist) instead of `npm run dev`? Currently it only changes the image tag and env vars. Recommend confirming this with the user before proceeding.
2. Should the chart also include a second `IngressRoute` per-domain (instead of one rule with `||`) for clearer per-host management? The current single-rule approach (`Host(A) || Host(B)`) works but is less explicit. Out of scope for this pass.
