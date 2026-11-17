# AGENTS.md — Operating rules for `~/dev/`

Single source of truth for humans and AI agents in this monorepo. Sub-project `AGENTS.md` files exist for domain-specific guidance but **yield to these rules** on conflicts.

> Overview / install: [`README.md`](./README.md)

---

## 1. Repo shape (single git root)

```
~/dev/                 ← .git lives HERE, nowhere else
├── AGENTS.md          ← this file
├── README.md
├── install.sh         ← THE entrypoint (clones/updates repo, runs ansible)
├── 01-core-infra/     ← Ansible playbook + editable infra templates
├── 02-ai-freellmapi/  (submodule) ← FreeLLM API gateway
├── 02-ai-hermes-hub/  ← Local GGUF chat hub
├── 02-ai-hermes-skills/ ← Hermes skill definitions
├── 02-ai-hermes-tq/   (submodule) ← Hermes TQ kanban
├── 02-ai-hermes-webui/ (submodule) ← Python + vanilla JS UI (port 8787)
├── 02-ai-llm-infra-sync/ (submodule) ← Credential sync CLI (Bun/TS)
├── 02-ai-mem0/        ← Mem0 memory layer
├── 02-ai-okf-home-lab/ ← RAG documentation system
├── 02-ai-opencode/    ← OpenCode integration
├── 02-ai-repository-cleanup/ ← Repository cleanup toolkit
├── 04-apps-seafile/   ← Seafile app runtime
├── 04-network-traefik/ (submodule) ← Legacy Traefik (archived — k3s Traefik replaces it)
├── 05-media-jellyfin/    ← Jellyfin media server (k3s)
├── 05-media-nextcloud/   ← Nextcloud media (k3s)
├── 05-media-qbittorrent/ ← qBittorrent downloader (k3s)
├── 05-media-seafile/     ← Seafile file sync (k3s)
├── 05-media-wordpress/   ← WordPress media (k3s)
├── 06-apps-aldo-f/              ← Personal Aldo-f app
├── 06-apps-aldo-f-github-io/    (submodule) ← MkDocs multirepo docs hub
├── 06-apps-bookstack/           ← Bookstack instance
├── 06-apps-bookstack-api/       ← Bookstack API
├── 06-apps-bookstack-theme/     ← Bookstack theme
├── 06-apps-cardio-log/          ← Cardio log app
├── 06-apps-clock/               (submodule) ← React clock studio
├── 06-apps-digipunt-dashboard/  ← Digipunt dashboard
├── 06-apps-homepage/            ← Homepage app
├── 06-apps-interest-calculator/ (submodule) ← Belgian mortgage calculator
├── 06-apps-lcp/                 ← LCP app
├── 06-apps-letspeppol/          (submodule) ← Belgian e-invoicing
├── 06-apps-mailrelay/           ← Mail relay
├── 06-apps-mkdocs-autotranslate/ ← MkDocs auto-translate
├── 06-apps-mkdocs-pivot-table/  ← MkDocs pivot table plugin
├── 06-apps-mkdocs-raw-markdown/ ← MkDocs raw markdown plugin
├── 06-apps-mkdocs-template/     ← MkDocs theme/plugin hooks
├── 06-apps-neobrutalism-demo/   ← Neobrutalist component library
├── 06-apps-neo-brutalist-home/  ← Neobrutalist homepage
├── 06-apps-nextcloud/           ← Nextcloud instance
├── 06-apps-nocturna/            ← Hermes kanban control center
├── 06-apps-opencode-multi-model-fallback/ ← OpenCode multi-model fallback
├── 06-apps-passive-income/      (submodule) ← PINO orchestrator
├── 06-apps-passive-income-sync/ ← PINO sync
├── 06-apps-playground/          ← Playground/experimentation
├── 06-apps-radio-community/     (submodule) ← Community radio platform
├── 06-apps-script-google/       ← Google Apps Script
├── 06-apps-serverkit/           ← ServerKit
├── 06-apps-thuis-plugin-dedrm/  ← Thuis DRM removal plugin
├── 06-apps-thuis-v4/            (submodule) ← Thuis v4 (VRT MAX downloader)
├── 06-apps-thuis-v5/            (submodule) ← Thuis v5
├── 06-apps-toolbox/             ← Node/Express + React tool suite
├── 06-apps-urbanfix/            (submodule) ← Road defect reporting
├── 06-apps-wordpress-stantonius/ (submodule) ← WordPress site
├── 06-apps-yt-dlp/              ← yt-dlp fork
├── 07-security-cockpit/         ← Cockpit web console
├── 07-security-portainer/       ← Portainer container management
├── 07-security-vaultwarden/     ← Vaultwarden password manager (k3s)
├── 07-security-vaultwarden-backup/ ← Vaultwarden backup
├── 08-infra-charts/             ← Helm charts
├── 08-infra-k3s/                ← K3s manifests + install.sh
├── 10-services-sablier-proxy/   ← Sablier proxy services
├── scripts/                     ← Utility scripts
├── tests/                       ← Infrastructure verification tests
├── skills/                      ← AI agent skills
├── specs/                       ← Project specifications
├── plans/                       ← Project plans
└── archives/                    ← Archived projects
```

Docker daemon is DISABLED (systemctl disable docker). All services run on k3s.
Gitignored host-local state: `media/`, `logs/`, `.omo/`, `.codegraph/`, `.ansible/`, `passive-income/`.

### Submodule map

| Submodule | Repo | Branch |
|-----------|------|--------|
| `02-ai-freellmapi` | Aldo-f/freellmapi | upstream |
| `02-ai-hermes-tq` | Aldo-f/02-ai-hermes-tq | main |
| `02-ai-hermes-webui` | nesquena/hermes-webui | exp branch |
| `02-ai-llm-infra-sync` | Aldo-f/02-ai-llm-infra-sync | main |
| `04-network-traefik` | Aldo-f/network-traefik | main |
| `06-apps-aldo-f-github-io` | Aldo-f/Aldo-f.github.io | main |
| `06-apps-clock` | Aldo-f/clock | main |
| `06-apps-interest-calculator` | Aldo-f/interest-calculator | main |
| `06-apps-letspeppol` | Aldo-f/letspeppol | fix branch |
| `06-apps-passive-income` | Aldo-f/06-apps-passive-income | main |
| `06-apps-radio-community` | Aldo-f/radio-community | main |
| `06-apps-thuis-v4` | Aldo-f/thuis | v4/main |
| `06-apps-thuis-v5` | Aldo-f/thuis | v5/main |
| `06-apps-wordpress-stantonius` | Aldo-f/wordpress-stantonius | main |
| `06-apps-urbanfix` | Aldo-f/urbanfix | main |
| `blanky` | Aldo-f/blanky | main |

> Non-submodule dirs (local-only): `02-ai-hermes-hub`, `02-ai-hermes-skills`, `02-ai-mem0`, `02-ai-okf-home-lab`, `02-ai-opencode`, `02-ai-repository-cleanup`, `05-media-*`, `06-apps-*` (various), `07-security-*`, `scripts`, `skills`, `tests`, `specs`, `plans`, `archives`.

---

## 2. Quickstart (idempotent)

```bash
# Bootstrap everything (safe to re-run)
cd ~/dev && ./install.sh

# Refresh one service via containers role
./install.sh --tags containers --limit-services '["05-media-jellyfin"]'

# Service + Traefik routes (common combo after adding a service)
./install.sh --tags containers \
    --limit-services '["05-media-jellyfin","04-network-traefik"]'
```

All services run on k3s (not Docker Compose). DuckDNS updated via cron job at 01-core-infra/duckdns-update.sh.
After bootstrap: services at `https://<service>.aldof.duckdns.org` (TLS via cert-manager + Let's Encrypt HTTP-01, see §4a).

---

## 3. Non-negotiable agent rules

| Rule | Why it matters |
|------|----------------|
| **Never edit runtime dirs** (`~/dev/<service>/docker-compose.yml (legacy)`, `04-network-traefik/routes.yml`) | Wiped on next `./install.sh` run. Edit `01-core-infra/templates/infra/<service>/` instead. |
| **One git root only** — no `git init` in subfolders | Nested `.git` was collapsed (commit `5b5d2018`). Use `git submodule add` from `~/dev/`. |
| **No hardcoded `/home/aldo`** | Use `__HOME__`, `__USER__`, `__CORE_INFRA__` placeholders (Ansible does this). |
| **Tool sentries first** | Add CLI tools to `01-core-infra/ansible/roles/tools/defaults/main.yml` (the `tools_sentries` dict), not `curl \| bash`. |
| **Pinned Docker images** | Tags only. `:latest` forbidden except Traefik. |
| **Idempotency** | Re-running playbook must produce zero changes after success. |
| **Safety confirm** | Before destructive ops (`docker compose down`, `docker rm`, `git reset --hard`, `rm -rf`, anything touching `07-security-vaultwarden/`). |

---

## 4. Architecture at a glance

```
Raspberry Pi 5 (Ubuntu, systemd)
├── templates/infra/  ──► ansible (site.yml)  ──► runtime dirs (regenerated)
│   (EDIT HERE)          roles in order:                           │
│                        base → tools → templates → systemd        │
│                        → llamacpp → neo-brutalist-home → cron    │
│                        → hermes-skills → mesh_sync → containers  │
└── 04-network-traefik/ (reverse proxy, *.aldof.duckdns.org, ports 80/443)
    └── cert-manager (Helm, cert-manager namespace) → Certificate aldof-domains → secret aldof-domains-tls
```

- **Templates** = only thing you edit. `containers` role syncs them → `docker compose up -d --remove-orphans`.
- **Traefik** in `04-network-traefik/`. `containers` role also syncs `routes.yml` + `traefik.yml` and reloads via handler.

---

## 4a. TLS Certificate Management (cert-manager + HTTP-01)

**The standard way to handle TLS for all `*.duckdns.org` domains.** No wildcards, no Traefik ACME resolver, no DNS-01. One cert-manager `Certificate` resource with explicit domain SANs, one shared Kubernetes TLS secret.

### Stack
- **cert-manager** (Helm chart `jetstack/cert-manager`, CRDs enabled) in namespace `cert-manager`.
- **ClusterIssuer** `letsencrypt-prod` — Let's Encrypt production, HTTP-01 solver, `ingress.class: traefik`.
- **Certificate** `aldof-domains` — one resource listing all explicit DuckDNS domains as `dnsNames`, storing the cert in secret `aldof-domains-tls`.
- **IngressRoutes** reference `tls.secretName: aldof-domains-tls` (NOT `tls.certResolver`).
- **Traefik** has ALL `--certificatesresolvers.*` args removed — cert-manager owns cert lifecycle.

### Adding a new domain
1. Add the domain to the `Certificate` resource `dnsNames` list:
   ```bash
   sudo k3s kubectl edit certificate aldof-domains -n default
   ```
2. cert-manager automatically requests a new cert via HTTP-01. No Traefik config change needed.
3. Create the IngressRoute with `tls.secretName: aldof-domains-tls`.

### Rules
- **Explicit domains only** — no wildcards. DuckDNS API limitations + nested subdomains (`docs.digipunt.aldof.duckdns.org`) require full FQDNs in the SAN list.
- **One shared secret** — all IngressRoutes reference `aldof-domains-tls`. Do not create per-domain secrets.
- **Traefik on pi5 only** — patch the Traefik deployment with `nodeSelector: kubernetes.io/hostname: pi5` + control-plane toleration. pi3 is unreliable.
- **IngressClass `traefik`** must exist with `ingressclass.kubernetes.io/is-default-class: "true"` so cert-manager's HTTP-01 solver ingresses are picked up by Traefik.
- **Verify after changes**: `openssl s_client -connect <domain>:443 -servername <domain> | openssl x509 -noout -subject -issuer` → expect `issuer=Let's Encrypt`. Also run `/mnt/HDD1/dev/tests/tls-verify.sh` for regression test.

### Pitfalls
- Removing Traefik's `--certificatesresolvers.*` args requires a deployment patch + rollout restart.
- Old per-domain TLS secrets (`freellmapi-tls`, `jellyfin-tls`, etc.) must be replaced with `aldof-domains-tls` in all IngressRoutes AND standard Ingresses.
- cert-manager HTTP-01 solver creates standard Kubernetes `Ingress` resources (not IngressRoute CRDs). Without a default IngressClass, Traefik ignores them and challenges stay `pending` (404 on `/.well-known/acme-challenge/`).
- If challenges stay `pending`, check: (1) port 80 reachable externally, (2) IngressClass exists, (3) Traefik pod on pi5, (4) svclb-traefik DaemonSet running.

---

## 5. Key commands

| Task | Command |
|------|---------|
| Full deploy | `cd ~/dev && ./install.sh` |
|| Deploy all k3s services | `cd ~/dev/08-infra-k3s && ./install.sh --apply` ||
| One service | `./install.sh --tags containers --limit-services '["<svc>"]'` |
| Service + Traefik | `./install.sh --tags containers --limit-services '["<svc>","04-network-traefik"]'` |
| Dry-run / diff | `cd ~/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags containers -e 'limit_services=["<svc>"]' --check --diff` |
| Verify container health | `docker exec <container> curl -fsS http://127.0.0.1:<port>/health` |
| Tail Traefik logs | `docker logs -f traefik 2>&1 \| tail -100` |
| Check port conflicts | `lsof -i :8787` (Hermes), `lsof -i :3001` (FreeLLM) |

**Ansible flags** (forwarded by `install.sh`):
- `--tags <name>` — run only roles with that tag (default: `containers`)
- `--limit-services '["<svc>"]'` — restrict `containers` role to those template names
- `-e key=value` — arbitrary extra vars

---

## 6. Infrastructure verification (required before "done")

When changing `templates/infra/`, prove it works against **real runtime** (not venv):

1. **Python** — `tests/verify_deployment.py` (container network + health checks)
2. **Ansible** — `tests/verify.yml` (connection: local) — asserts infra state
3. **Template validation** — structural parse of `docker-compose.yml (legacy)` (services, networks, volumes)

All three must pass against real containers.

---

## 7. Secrets & Vault

- **Ansible Vault** with password file `vaults/master.key` (declared in `ansible.cfg`).
- **Never commit `vaults/master.key`** — gitignored; create once: `openssl rand -base64 32` + `chmod 600`.
- Decrypt/encrypt: `ansible-vault decrypt\|encrypt --vault-password-file vaults/master.key vaults/<file>.yml`.
- Encrypted vars loaded with `no_log: true` (see `roles/freellmapi/tasks/main.yml`).

---

## 8. Common pitfalls & fixes

| Symptom | Fix |
|---------|-----|
| Missing CLI tools | Run `./install.sh` (installs sentries from `tools/defaults/main.yml`) |
| Port conflict | `lsof -i :<port>` before starting service |
| Env vars missing | Keep proper `.env` at repo root; avoid `HERMES_WEBUI_PRESERVE_ENV=1` locally |
| Docker permission errors | User must be in `docker` group (else Ansible leaves root-owned files) |
| Ansible sudo fails | Configure passwordless sudo OR run playbook as root |
| Traefik ignores new routes | Re-run with `--limit-services '["04-network-traefik"]'` (handler only triggers on `routes.yml` change) |
| TLS cert issues | Check cert-manager: `kubectl get certificate aldof-domains -n default` — must show `Ready: True`. See §4a. |
| `install.sh` update skipped | Dirty tracked files auto-stashed; `INSTALL_SKIP_IF_DIRTY=1` skips entirely; unpushed commits always skip. Commit + push first. |

---

## 9. For AI agents — quick reference

**Run/test one-liners:**
```bash
cd ~/dev/01-core-infra && ./install.sh                    # bootstrap infra + sentries
cd ~/dev/02-ai-hermes-webui && python3 bootstrap.py && ./ctl.sh start
cd ~/dev/02-ai-freellmapi && npm install && npm run dev
cd ~/dev/02-ai-llm-infra-sync && bun install && bun run src/index.ts
./install.sh --tags containers --limit-services '["05-media-jellyfin"]'
```

**Preflight:** verify `.env` exists, check ports 8787/3001, confirm docker group, read `~/dev/01-core-infra/install.sh` before system changes.

**Load skills first** for infra changes:
- `k3s-traefik-routes` — IngressRoute creation, TLS via cert-manager (§4a)
- `ansible-infrastructure`
- `infrastructure-deployment-verification`
- `traefik-routes`

**Where to look first:** `ansible/`, `01-core-infra/templates/`, `02-ai-hermes-webui/bootstrap.py`, `02-ai-hermes-webui/ctl.sh`, per-project `package.json` / `pyproject.toml`.

---

## CODE MAP

| Symbol | Type | Location | Refs | Role |
|--------|------|----------|------|------|
| `install.sh` | script | monorepo root | - | Entrypoint for all deployments |
| `01-core-infra/playbooks/site.yml` | ansible playbook | 01-core-infra | - | Main orchestration (roles in order: base → tools → templates → systemd → llamacpp → neo-brutalist-home → cron → hermes-skills → mesh_sync → containers) |
| `01-core-infra/roles/containers/` | ansible role | 01-core-infra | - | Container deployment (reads `container_services` from defaults, copies to runtime dirs, runs `docker compose up -d --remove-orphans`) |
| `01-core-infra/templates/infra/` | templates dir | 01-core-infra | - | EDIT HERE — source of truth for all docker-compose services |
| `02-ai-hermes-webui/bootstrap.py` | bootstrap script | 02-ai-hermes-webui | - | Hermes WebUI startup, dependency detection |
| `02-ai-freellmapi/server/src/index.ts` | API router | 02-ai-freellmapi | - | FreeLLM API gateway entry point |
| `02-ai-llm-infra-sync/src/index.ts` | sync engine | 02-ai-llm-infra-sync | - | Credential sync engine |

> Note: LSP servers configured but not actively running; use direct tools (`read`, `grep`, `glob`) for code queries. Codegraph index primarily covers `06-apps-nextcloud` submodule.

## CONVENTIONS

{Project-specific deviations from standard patterns}

- **Single git root**: All code under `~/dev/` with `.git` at root — no nested `git init`. Use `git submodule add` from root for new modules.
- **No hardcoded `/home/aldo`**: Use `__HOME__`, `__USER__`, `__CORE_INFRA__` Ansible placeholders.
- **Pinned Docker images**: Tags only; `:latest` forbidden except Traefik.
- **Tool sentries**: CLI tools declared in `01-core-infra/ansible/roles/tools/defaults/main.yml` (`tools_sentries` dict) first.
- **Idempotent playbook**: Re-running `./install.sh` must produce zero changes after success.
- **Template editing**: Only edit `01-core-infra/templates/infra/<service>/` — never edit runtime dirs directly.
- **Docker Compose v2**: Only `docker compose` (never `docker-compose`).
- **Ansible Vault**: Secrets in `vaults/master.key` (gitignored, `chmod 600`).

## ANTI-PATTERNS (THIS PROJECT)

- ❌ Never edit runtime dirs (`~/dev/<service>/docker-compose.yml (legacy)`, generated) — they're wiped on next `./install.sh` run. Edit `01-core-infra/templates/infra/<service>/` instead.
- ❌ Never hardcode `/home/aldo` — use `__HOME__`, `__USER__`, `__CORE_INFRA__` placeholders.
- ❌ Never use `:latest` Docker tags except Traefik — pin to specific versions.
- ❌ Never add CLI tools without declaring sentry entries in `tools/defaults/main.yml` first.
- ❌ Never commit `vaults/master.key` — create once with `openssl rand -base64 32` + `chmod 600`.
- ❌ Never bypass Ansible syntax-check — always `--syntax-check` before deploying.

## NOTES

- Codegraph index primarily covers the `06-apps-nextcloud` submodule; other directories have limited indexing.
- This monorepo uses git submodules for modularity while maintaining a single git root — do not `git init` in subfolders.
- Traefik route changes require re-running `./install.sh --limit-services '["04-network-traefik"]'` for the handler to trigger.
- **TLS certificates** are managed by cert-manager (Helm, `cert-manager` namespace) via Let's Encrypt HTTP-01. One `Certificate` resource (`aldof-domains`) with explicit domain SANs → secret `aldof-domains-tls`. All IngressRoutes use `tls.secretName: aldof-domains-tls`. To add a domain: `kubectl edit certificate aldof-domains -n default` and add it to `dnsNames`. See §4a for full procedure.
- Infrastructure verification (Python/Ansible/template checks) is required before marking any deployment "done" (see §6).
- `ansible/site.yml` exists alongside `playbooks/site.yml` — the former is a leftover bootstrap-only playbook; use the latter.

---

## 10. Sub-project AGENTS.md files

| File | Domain |
|------|--------|
| `01-core-infra/AGENTS.md` | Ansible playbook internals, role contracts, idempotency, vault, group taxonomy |
| `01-core-infra/templates/AGENTS.md` | Editable infra templates (source of truth for all docker-compose services) |
| `02-ai-freellmapi/AGENTS.md` | FreeLLM API gateway |
| `02-ai-hermes-hub/AGENTS.md` | Local GGUF chat hub |
| `02-ai-hermes-tq/AGENTS.md` | Hermes TQ kanban automation control center |
| `02-ai-hermes-webui/AGENTS.md` + `ARCHITECTURE.md` | Hermes WebUI internals |
| `02-ai-llm-infra-sync/AGENTS.md` | Credential sync CLI |
| `02-ai-mem0/AGENTS.md` | Mem0 memory layer |
| `02-ai-okf-home-lab/AGENTS.md` | RAG documentation system |
| `02-ai-repository-cleanup/AGENTS.md` | Repository cleanup toolkit (gh CLI + shell) |
| `04-network-traefik/AGENTS.md` | Traefik reverse proxy runtime |
| `05-media-jellyfin/AGENTS.md` | Jellyfin media server (k3s) |
| `05-media-nextcloud/AGENTS.md` | Nextcloud media (k3s) |
| `05-media-qbittorrent/AGENTS.md` | qBittorrent downloader (k3s) |
| `05-media-wordpress/AGENTS.md` | WordPress media (k3s) |
| `06-apps-aldo-f/AGENTS.md` | Personal profile app |
| `06-apps-aldo-f-github-io/AGENTS.md` | MkDocs multirepo documentation hub |
| `06-apps-bookstack/AGENTS.md` | Bookstack (DigiPunt fork) instance |
| `06-apps-bookstack-api/AGENTS.md` | Bookstack API |
| `06-apps-clock/AGENTS.md` | React clock studio |
| `06-apps-interest-calculator/AGENTS.md` | Belgian mortgage interest calculator |
| `06-apps-lcp/AGENTS.md` | LCP app |
| `06-apps-letspeppol/AGENTS.md` | Belgian e-invoicing platform (Java + Aurelia) |
| `06-apps-mailrelay/AGENTS.md` | Mail relay |
| `06-apps-mkdocs-autotranslate/AGENTS.md` | MkDocs auto-translate |
| `06-apps-mkdocs-pivot-table/AGENTS.md` | MkDocs pivot table plugin |
| `06-apps-mkdocs-raw-markdown/AGENTS.md` | MkDocs raw markdown plugin |
| `06-apps-mkdocs-template/AGENTS.md` | MkDocs theme/plugin hooks for multirepo docs |
| `06-apps-neobrutalism-demo/AGENTS.md` | React + Vite neobrutalist component library |
| `06-apps-neo-brutalist-home/AGENTS.md` | React + Vite neobrutalist homepage (static site) |
| `06-apps-nextcloud/AGENTS.md` | Nextcloud instance with custom apps |
| `06-apps-nocturna/AGENTS.md` | Hermes kanban control center |
| `06-apps-opencode-multi-model-fallback/AGENTS.md` | OpenCode multi-model fallback server |
| `06-apps-passive-income/AGENTS.md` | PINO orchestrator |
| `06-apps-passive-income-sync/AGENTS.md` | PINO sync |
| `06-apps-radio-community/AGENTS.md` | Community radio platform |
| `06-apps-radio-community/streams/AGENTS.md` | Stream management module |
| `06-apps-script-google/AGENTS.md` | Google Apps Script |
| `06-apps-serverkit/AGENTS.md` | ServerKit |
| `06-apps-thuis-plugin-dedrm/AGENTS.md` | Thuis DRM removal plugin |
| `06-apps-thuis-v4/AGENTS.md` | Thuis v4 (VRT MAX downloader) |
| `06-apps-thuis-v5/AGENTS.md` | Thuis v5 (next iteration) |
| `06-apps-toolbox/AGENTS.md` | Node/Express + React tool suite |
| `06-apps-urbanfix/AGENTS.md` | Road defect reporting app |
| `06-apps-urbanfix/src/AGENTS.md` | Frontend React module |
| `06-apps-wordpress-stantonius/AGENTS.md` | WordPress site (WZC Sint-Antonius) |
| `06-apps-yt-dlp/AGENTS.md` | yt-dlp fork — CLI video downloader |
| `07-security-cockpit/AGENTS.md` | Cockpit web console |
| `07-security-portainer/AGENTS.md` | Portainer container management |
| `07-security-vaultwarden/AGENTS.md` | Vaultwarden password manager runtime |
| `07-security-vaultwarden-backup/AGENTS.md` | Vaultwarden backup |
| `08-infra-charts/AGENTS.md` | Helm charts |
| `08-infra-k3s/AGENTS.md` | K3s Kubernetes infrastructure (manifests, Helm values, IngressRoutes) |
| `10-services-sablier-proxy/AGENTS.md` | Sablier proxy services |
| `scripts/AGENTS.md` | Utility scripts |

> For deeper docs, follow per-project links in `README.md`.
