# Plan: Remove All Docker Container Management from Ansible

## Goal
Eliminate all Docker container management from Ansible. Every service must be either:
1. **K3s-managed** (declared in `08-infra-k3s/manifests/service-definitions/<name>/`) — Ansible does NOT touch these
2. **Independent** (runs directly on the host via `npm run dev`, `bun run`, or shell scripts) — Ansible deploys and enables the corresponding `app-*.service` systemd unit

No service should be started, stopped, or managed via Docker Compose by Ansible.

## Current Context / Assumptions
- The `containers` role in `site.yml` (line 80) still deploys Docker Compose services and syncs Traefik routes for the Docker-based Traefik — this must be removed entirely
- The `systemd` role currently only copies unit files and reloads systemd; it does NOT enable or start services — needs to be extended
- `app-freellmapi.service` is currently a Docker Compose unit (`ExecStart=...docker-compose up freellmapi -d`) — this conflicts with the K3s deployment and must be removed
- K3s-managed services confirmed: freellmapi, toolbox, homepage (via `08-infra-k3s/manifests/service-definitions/`)
- Independent services confirmed: app-opencode-web (`opencode web --mdns`), app-sensors-monitor (`sensors-monitor.sh`), app-llama-server
- Stub units (app-hermes-gateway, app-hermes-web) with `/bin/true` exist but do nothing — out of scope for this plan, but should not break anything
- Traefik routes for K3s services are managed via IngressRoute CRDs, NOT the Docker-based `routes.yml` — no route sync needed

## Architecture / Proposed Approach
1. **Remove `containers` role from playbook** (`site.yml`) — this eliminates all Docker Compose starts/stops
2. **Remove `app-freellmapi.service` from `systemd_services` list** and delete the template — it's a Docker Compose unit and conflicts with K3s
3. **Extend the `systemd` role** to enable and start independent services (via `systemctl enable --now`)
4. **Verify** that all services are accounted for in either K3s manifests or systemd units

This is a clean break from Docker-based deployment. Ansible becomes purely a system configuration and unit-deployment tool.

## Step-by-Step Tasks

### Task 1: Remove the `containers` role from the playbook
- File: `/mnt/HDD1/dev/01-core-infra/ansible/playbooks/site.yml`
- Remove lines 80-81 (the containers role entry):
  ```yaml
  - role: "containers"
    tags: [containers, infra]
  ```
- Expected result: The role is no longer listed; running the playbook will skip all container deployment
- Verification: `grep -n "containers" playbooks/site.yml` should return no matches for the role line

### Task 2: Remove freellmapi from systemd_services (it's K3s-managed)
- File: `/mnt/HDD1/dev/01-core-infra/ansible/roles/systemd/defaults/main.yml`
- Remove the line `- app-freellmapi` from the list
- Expected result: systemd_services no longer includes freellmapi
- Verification: `grep "app-freellmapi" defaults/main.yml` should return nothing

### Task 3: Delete the obsolete app-freellmapi.service template
- File: `/mnt/HDD1/dev/01-core-infra/templates/systemd/app-freellmapi.service`
- Delete the entire file (it contains Docker Compose commands)
- Expected result: File no longer exists
- Verification: `ls templates/systemd/app-freellmapi.service` should show "No such file"

### Task 4: Extend the systemd role to enable and start services
- File: `/mnt/HDD1/dev/01-core-infra/ansible/roles/systemd/tasks/main.yml`
- Append after the existing loop (after `notify: Reload systemd`):
  ```yaml
  - name: Enable and start independent services
    ansible.builtin.systemd:
      name: "{{ item }}"
      enabled: yes
      state: started
    loop: "{{ systemd_services }}"
    become: true
  ```
- Expected result: Each `app-*.service` is enabled (survives reboot) and started on each playbook run
- Verification: `systemctl is-enabled app-opencode-web` → `enabled`; `systemctl is-active app-opencode-web` → `active`

### Task 5: Update the AGENTS.md to reflect the new model
- File: `/mnt/HDD1/dev/01-core-infra/AGENTS.md`
- Replace the containers role description with a note that all services are K3s or independent
- Remove references to `./install.sh --tags containers` from the quickstart
- Expected result: Documentation matches reality
- Verification: `grep -n "containers" AGENTS.md` should not show the role as a deploy mechanism

## Tests / Validation

### Validation Step 1: Playbook syntax check
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --syntax-check`
- Expected output: `playbook: PASS` (no syntax errors from removing the containers role)

### Validation Step 2: Confirm containers role is not referenced
- Command: `grep -r "role:.*containers" playbooks/site.yml roles/*/tasks/main.yml`
- Expected output: No matches (the containers role is not invoked anywhere)

### Validation Step 3: Verify freellmapi is not in systemd_services
- Command: `grep "app-freellmapi" roles/systemd/defaults/main.yml`
- Expected output: No matches

### Validation Step 4: Verify app-freellmapi.service template is gone
- Command: `ls templates/systemd/app-freellmapi.service 2>&1`
- Expected output: `ls: cannot access 'templates/systemd/app-freellmapi.service': No such file or directory`

### Validation Step 5: Test independent service deployment (dry-run)
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags systemd --check --diff`
- Expected output: Shows what would change for systemd units (no errors)

### Validation Step 6: Verify K3s services still healthy after playbook run
- Command: `kubectl get deployment freellmapi` and `curl -fsS -o /dev/null -w "%{http_code}\n" https://freellm.aldof.duckdns.org/`
- Expected output: freellmapi deployment shows 1/1 ready; curl returns `200`
- This confirms removing Ansible container management does not break the K3s-deployed service

### Validation Step 7: Verify independent services are running
- Command: `systemctl is-active app-opencode-web` and `systemctl is-active app-sensors-monitor`
- Expected output: `active` for each
- This confirms the extended systemd role correctly starts independent services

### Validation Step 8: End-to-end test — run the full playbook (non-check)
- Command: `cd /mnt/HDD1/dev && ./install.sh --tags systemd`
- Expected output: Deploys systemd units, enables and starts them, no Docker Compose actions
- Follow-up: `systemctl is-active app-opencode-web` → `active`; `docker ps` shows no freellmapi container

## Risks, Tradeoffs, and Open Questions

### Risks
- **Services left unmanaged**: If a service was previously Docker-based and has no K3s manifest AND no systemd unit, it will silently stop working after removing the containers role. Mitigation: Audit all services in `container_services` before removing the role (Task 6 in a follow-up, not in this plan — but recommend listing them here).
- **Systemd unit conflicts**: If a systemd unit and a K3s deployment both try to run the same service, resource conflicts occur. Mitigation: Removed app-freellmapi.service; other units should be checked.
- **Playbook idempotency**: Enabling/starting services on every run is idempotent (systemd module is), but if a service crashes between runs, Ansible will restart it — which is desired behavior.

### Tradeoffs
- **No more Docker-based rollback**: With Docker Compose, you could `docker-compose down` and `up` to rollback. With K3s + systemd, rollbacks are via `kubectl rollout undo` or restarting the systemd unit. This is acceptable since K3s provides better orchestration.
- **Loss of unified deployment**: The `containers` role provided a single command to deploy all services. Now deployment is split between K3s (kubectl) and Ansible (systemd units). This is more explicit and aligns with the user's preference for separation.
- **Independent services require manual setup**: New independent services need a systemd unit template added to `templates/systemd/`. This is a deliberate choice — it forces explicit configuration.

### Open Questions
- Should we add a new Ansible role for K3s manifest management? (e.g., `k3s-manifests` that runs `kubectl apply -f 08-infra-k3s/manifests/`). Currently K3s manifests are managed manually or via a separate process. If yes, this role should run after `systemd` in the playbook order.
- What about the stub units (app-hermes-gateway, app-hermes-web) with `/bin/true`? Should they be removed, configured, or left as placeholders? They currently do nothing and might be confusing.
- Are there any other systemd units that still reference Docker Compose (e.g., app-llama-server)? Need to audit all `app-*.service` templates for Docker references before removing the containers role.