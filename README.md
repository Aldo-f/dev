# ~/dev — Home Lab Monorepo (Submodule-based)

This repository is the **single source of truth** for the home lab running on a Raspberry Pi 5.
Everything that used to live in nested git repositories has been **consolidated** into this
single git root at `~/dev/.git`, while maintaining modularity via git submodules.

> **Read first:** [`AGENTS.md`](./AGENTS.md) — operating rules for humans *and* AI coding
> agents, including how to run the playbook, how services are exposed, and what *not* to edit.

---

## What's in here

| Directory | Purpose | Stack |
|-----------|---------|-------|
| `01-core-infra/` | **Editable infra templates + Ansible playbook** that bootstraps the whole lab. Run `./install.sh` once per host. | Ansible, Bash |
| `02-ai-freellmapi/` | FreeLLM API gateway | TypeScript/Node |
| `02-ai-hermes-hub/` | Local GGUF chat hub | Python |
| `02-ai-hermes-skills/` | Hermes skill definitions | YAML |
| `02-ai-hermes-tq/` | Hermes TQ kanban | Python |
| `02-ai-hermes-webui/` | Hermes WebUI — Python server + vanilla JS UI, no build step. Port 8787. | Python, JS |
| `02-ai-llm-infra-sync/` | Sync scripts that mirror AI provider credentials across clients. | Bun / TypeScript |
| `02-ai-mem0/` | Mem0 memory layer | Python |
| `02-ai-okf-home-lab/` | RAG documentation system | Python |
| `02-ai-opencode/` | OpenCode integration | TypeScript |
| `02-ai-repository-cleanup/` | Repository cleanup toolkit | Shell |
| `04-apps-seafile/` | Seafile app runtime | Docker |
| `04-network-traefik/` | Traefik reverse-proxy runtime. **Not edited** — only Ansible touches it. | Docker Compose v2 |
| `05-media-jellyfin/` | Jellyfin media server (k3s) | Docker/k3s |
| `05-media-nextcloud/` | Nextcloud media (k3s) | Docker/k3s |
| `05-media-qbittorrent/` | qBittorrent downloader (k3s) | Docker/k3s |
| `05-media-seafile/` | Seafile file sync (k3s) | Docker/k3s |
| `05-media-wordpress/` | WordPress media (k3s) | Docker/k3s |
| `06-apps-aldo-f/` | Personal profile app | varies |
| `06-apps-aldo-f-github-io/` | MkDocs multirepo docs hub | MkDocs |
| `06-apps-bookstack/` | Bookstack (DigiPunt fork) instance | Docker |
| `06-apps-bookstack-api/` | Bookstack API | Node |
| `06-apps-bookstack-theme/` | Bookstack theme | CSS |
| `06-apps-cardio-log/` | Cardio log app | varies |
| `06-apps-clock/` | React clock studio | React |
| `06-apps-digipunt-dashboard/` | Digipunt dashboard | varies |
| `06-apps-homepage/` | Homepage app | varies |
| `06-apps-interest-calculator/` | Belgian mortgage interest calculator | varies |
| `06-apps-lcp/` | LCP app | varies |
| `06-apps-letspeppol/` | Belgian e-invoicing platform | Java/Aurelia |
| `06-apps-mailrelay/` | Mail relay | varies |
| `06-apps-mkdocs-autotranslate/` | MkDocs auto-translate | Python |
| `06-apps-mkdocs-pivot-table/` | MkDocs pivot table plugin | TypeScript |
| `06-apps-mkdocs-raw-markdown/` | MkDocs raw markdown plugin | TypeScript |
| `06-apps-mkdocs-template/` | MkDocs theme/plugin hooks for multirepo docs | TypeScript |
| `06-apps-neobrutalism-demo/` | Neobrutalist component library | React/Vite |
| `06-apps-neo-brutalist-home/` | Neobrutalist homepage (static site) | React/Vite |
| `06-apps-nextcloud/` | Nextcloud instance with custom apps | Docker |
| `06-apps-nocturna/` | Hermes kanban control center | varies |
| `06-apps-opencode-multi-model-fallback/` | OpenCode multi-model fallback server | Node |
| `06-apps-passive-income/` | PINO orchestrator | varies |
| `06-apps-passive-income-sync/` | PINO sync | varies |
| `06-apps-playground/` | Playground/experimentation | varies |
| `06-apps-radio-community/` | Community radio platform | varies |
| `06-apps-script-google/` | Google Apps Script | Apps Script |
| `06-apps-serverkit/` | ServerKit | varies |
| `06-apps-thuis-plugin-dedrm/` | Thuis DRM removal plugin | varies |
| `06-apps-thuis-v4/` | Standalone app (thuis v4) — managed as a GitHub submodule. | varies |
| `06-apps-thuis-v5/` | Standalone app (thuis v5) — managed as a GitHub submodule. | varies |
| `06-apps-toolbox/` | Node/Express + React tool suite | Node/React |
| `06-apps-urbanfix/` | Road defect reporting app | varies |
| `06-apps-wordpress-stantonius/` | WordPress site (WZC Sint-Antonius) | WordPress |
| `06-apps-yt-dlp/` | yt-dlp fork — CLI video downloader | Python |
| `07-security-cockpit/` | Cockpit web console | Docker |
| `07-security-portainer/` | Portainer container management | Docker |
| `07-security-vaultwarden/` | Vaultwarden runtime (pinned image, DuckDNS domain). | Docker |
| `07-security-vaultwarden-backup/` | Vaultwarden backup | Shell |
| `08-infra-charts/` | Helm charts | Helm |
| `08-infra-k3s/` | **K3s manifests + install.sh** — THE deployment method for all services. | Kubernetes (k3s) |
| `10-services-sablier-proxy/` | Sablier proxy services | varies |
| `scripts/` | Utility scripts | Shell |
| `tests/` | Infrastructure verification tests | Python/Shell |
| `skills/` | AI agent skills | YAML |
| `specs/` | Project specifications | Markdown |
| `plans/` | Project plans | Markdown |
| `archives/` | Archived projects | varies |
| `media/`, `logs/`, `.omo/`, `.codegraph/` | Host-local state — **gitignored**. | — |

> **Submodules** provide modularity while keeping a single git root. Each submodule has its own lifecycle but integrates seamlessly with the Ansible-managed infrastructure.

---

## Quickstart

```bash
# 1. Bootstrap the entire lab (idempotent — safe to re-run).
cd ~/dev
./install.sh

# 1b. Deploy all k3s services (the primary deployment method).
cd ~/dev/08-infra-k3s && ./install.sh --apply
# 2. Run just the containers role (e.g. to refresh Jellyfin only).
./install.sh --tags containers --limit-services '["05-media-jellyfin"]'

# 3. Add Traefik routing to that refresh:
./install.sh --tags containers \
    --limit-services '["05-media-jellyfin","04-network-traefik"]'
```

Fresh machine one-liner:

```bash
curl -o- https://raw.githubusercontent.com/Aldo-f/dev/main/install.sh | bash
```

TLS verification: `/mnt/HDD1/dev/tests/tls-verify.sh` (automatic regression test for cert-manager certs; see §4a of AGENTS.md). After step 1, services are reachable at their DuckDNS subdomains on TLS — e.g.
`https://jellyfin.aldof.duckdns.org`, `https://vault.aldof.duckdns.org`,
`https://freellm.aldof.duckdns.org`.

---

## Architecture at a glance

```
┌─────────────────────────────────────────────────────────────────────┐
│                  Raspberry Pi 5 (Ubuntu, systemd)                    │
│                                                                      │
│   ┌──────────────────────────────┐    ┌──────────────────────────┐  │
│   │  01-core-infra/              │    │  apps (06-*, 07-*)       │  │
│   │   ├── templates/infra/…      │    │   ├── docker-compose.yml │  │
│   │   ├── ansible/playbooks/     │    │   └── source             │  │
│   │   └── install.sh ───────────►│    │                          │  │
│   └──────────────────────────────┘    └──────────────────────────┘  │
│             │                                │                       │
│             ▼                                ▼                       │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │   04-network-traefik/  (reverse proxy, TLS via Let's Encrypt)│  │
│   │   ── public: *.aldof.duckdns.org                             │   │
│   │   ── listens on 80 / 443, joins `traefik_net`                │   │
│   └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

- **Templates** are the only thing humans (or AI agents) edit. Ansible copies them into
  runtime directories (`01-core-infra/jellyfin/`, `04-network-traefik/`, …) and runs
  `docker compose up -d`.
- **Runtime directories are not committed** — see `.gitignore`. They are regenerated every
  run, so any manual edit is wiped on the next `./install.sh`.
- **Submodules** maintain their own commit history and can be developed independently while
  integrating with the shared monorepo infrastructure.

---

## Repository conventions

- **Single git root** at `~/dev/.git`. Nested `.git/` directories are an *anti-pattern* —
  do not `git init` inside a project folder. If you need a submodule, add it with
  `git submodule add …` from `~/dev/`.
- **Path templates** use the `__HOME__` macro or env vars, never `/home/aldo` literals.
  The Ansible playbook already does this; if you write a script, copy the convention.
- **Docker images are pinned** by tag (e.g. `jellyfin/jellyfin:10.11.11`). Floating
  `:latest` is forbidden except for Traefik itself.
- **Tool sentries** — `01-core-infra/ansible/roles/tools/defaults/main.yml` is the single
  list of CLI tools the playbook guarantees. Add new tools there, not by ad-hoc curl | bash.

---

## For AI coding agents

The full operating contract is in [`AGENTS.md`](./AGENTS.md). Highlights:

1. **Never** edit generated runtime directories (anything under `~/dev/<service>/` that
   looks like a deployed copy). Edit `templates/infra/<service>/` and re-run the
   playbook.
2. **Always** verify your work against the *real* runtime (containers, ports, DNS) —
   not just `ansible --syntax-check`. See the `Infrastructure Verification Pattern`
   section in `AGENTS.md`.
3. **Prefer** `./install.sh --tags containers --limit-services '["<service>"]'` over
   touching the host directly.
4. **Skills** — load `ansible-infrastructure` or `infrastructure-deployment-verification`
   before making infra changes.

---

## Useful commands

```bash
# Show all running containers and their exposed ports
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}"

# Tail Traefik's access log
docker logs -f traefik 2>&1 | tail -100

# Verify a DuckDNS endpoint
curl -I https://jellyfin.aldof.duckdns.org

# Run the playbook in dry-run / diff mode for a single service
cd ~/dev/01-core-infra/ansible
ansible-playbook -i inventories/local.yml playbooks/site.yml \
    --tags containers \
    -e 'limit_services=["05-media-jellyfin"]' \
    --check --diff
```

---

## See also

- [`AGENTS.md`](./AGENTS.md) — operating rules.
- `01-core-infra/AGENTS.md` — Ansible playbook deep-dive.
- `02-ai-hermes-webui/ARCHITECTURE.md` — Hermes WebUI internals.
- `06-apps-*/` — per-app `AGENTS.md` / `README.md`.
