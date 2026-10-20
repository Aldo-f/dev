# Plan: Re-architect Service Deployment — Ansible Containers Role for All Services

## Goal
Replace the current flat `container_services` list in the Ansible playbook with a systematic, tag-based approach that clearly separates services managed by Ansible (Docker Compose) from those managed by other mechanisms (K3s manifests, independent docker-compose, etc.), ensuring zero conflicts and clear ownership for every service in the lab.

## Current Context / Assumptions
- The `container_services` list in `01-core-infra/ansible/roles/containers/defaults/main.yml` contains 60+ service entries, all assumed to be managed via Docker Compose by the Ansible containers role
- Several services (freellmapi, toolbox, and likely others) are actually deployed via K3s manifests in `08-infra-k3s/manifests/service-definitions/`, creating a conflict when the Ansible playbook runs
- Some services (noted in comments at lines 56-59) have their docker-compose.yml in separate repos and are deployed directly with `docker compose up -d --build`, not via this Ansible role
- The Traefik `routes.yml` sync only triggers when `04-network-traefik` is included in `--limit-services`
- The playbook is intended to be idempotent, but the current flat list makes it impossible to distinguish which services should vs. shouldn't be managed by Ansible
- Group taxonomy (per 01-core-infra/AGENTS.md): 01-core, 02-ai, 04-network, 05-media, 06-apps, 07-security — the prefix indicates both domain AND deploy target

## Architecture / Proposed Approach
Replace the current binary "managed / not managed" model with a three-tier classification system applied to each service entry:

1. **ansible-managed** — Service has a `docker-compose.yml` under `templates/infra/` and should be deployed via `ansible/roles/containers/`. The containers role will copy the template, run `docker compose up -d --remove-orphans`, and sync Traefik routes.

2. **k3s-managed** — Service is deployed via K3s manifests in `08-infra-k3s/manifests/service-definitions/<name>/` (deployment.yaml + service.yaml + ingressroute.yaml). The Ansible containers role should NOT touch these; they are managed by `kubectl apply -f` outside Ansible.

3. **independent** — Service has its docker-compose.yml in a separate repo or directory, deployed directly with `docker compose up -d --build` (not via Ansible). The role should skip these entirely.

Each service entry in the role's defaults would then include a `management_type` field (`ansible`, `k3s`, or `independent`), and the containers role's task logic would branch based on this field instead of blindly processing every entry. This eliminates the current conflict where K3s-deployed services are also in the Ansible list, and makes the system extensible for new deployment mechanisms.

Step-by-step, the implementer would:
1. Audit every service currently in `container_services` and classify its management type
2. Add `management_type` to each entry in `defaults/main.yml`
3. Modify the containers role's `tasks/main.yml` to check `management_type` before acting
4. Move any K3s-deployed services out of the list (or mark them `k3s`)
5. Move any independently deployed services out of the list (or mark them `independent`)
6. Verify with `ansible-playbook --syntax-check` and test runs

This approach is DRY (no duplicate service definitions), YAGNI (only add complexity where needed), and TDD-ready (each classification change has a targeted test).

## Step-by-Step Tasks

### Task 1: Audit existing services and classify management type
- Command: `cd /mnt/HDD1/dev && for svc in $(grep -o 'name: [^$]*' 01-core-infra/ansible/roles/containers/defaults/main.yml | cut -d' ' -f2); do echo "=== $svc ==="; ls /mnt/HDD1/dev/08-infra-k3s/manifests/service-definitions/$svc/ 2>/dev/null && echo "K3s-managed" || echo "Not in K3s manifests"; done`
- Expected output: For each service, prints "K3s-managed" if the directory exists under `08-infra-k3s/manifests/service-definitions/`, otherwise "Not in K3s manifests"
- This will categorize: freellmapi, toolbox → K3s-managed; remaining → need further classification

### Task 2: Check for independent docker-compose deployments
- Command: `cd /mnt/HDD1/dev && for svc in $(grep -o 'name: [^$]*' 01-core-infra/ansible/roles/containers/defaults/main.yml | cut -d' ' -f2); do echo "=== $svc ==="; ls /mnt/HDD1/dev/01-core-infra/templates/infra/$svc/ 2>/dev/null && echo "Has docker-compose.yml template" || echo "No template in infra/"; done`
- Expected output: Lists which services have `docker-compose.yml` under `templates/infra/` (ansible-managed) vs. which have it elsewhere (independent)

### Task 3: Classify each service with management_type
- Modify `/mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml` to add `management_type: ansible|k3s|independent` to each entry
- Example entry after change:
  ```
  - name: freellmapi
    runtime_dir: "/home/aldo/dev/02-ai-freellmapi"
    management_type: k3s
  - name: jellyfin
    runtime_dir: "/home/aldo/dev/05-media-jellyfin"
    management_type: ansible
  - name: homepage-proxy
    runtime_dir: "/home/aldo/dev/10-services-sablier-proxy/simple-proxies/homepage-proxy"
    management_type: independent
  ```
- This requires editing every one of the ~60 service entries

### Task 4: Update containers role tasks to respect management_type
- File to edit: `/mnt/HDD1/dev/01-core-infra/ansible/roles/containers/tasks/main.yml`
- Current logic (simplified): iterates `container_services` list, copies compose file, runs `docker compose up -d --remove-orphans`, syncs routes.yml
- New logic: At the top of the main loop, add a conditional:
  ```
  - name: Skip non-ansible-managed services
    set_fact:
      skip_service: false
    when: management_type is defined and management_type != "ansible"
    loop: "{{ container_services }}"
  ```
- Actually, more precisely: wrap the entire service deployment block with `when: item.management_type == "ansible"` (or use `skip: when` in the task)
- The traefik_routes sync should also be gated: only add routes for services with `management_type == "ansible"`

### Task 5: Add sanity-check test in Ansible CI
- File: `/mnt/HDD1/dev/01-core-infra/.github/workflows/ci-verification.yml` (or create if missing)
- Add a test that validates: for every service in `container_services`, if `management_type == "ansible"` then `templates/infra/<name>/docker-compose.yml` exists; if `management_type == "k3s"` then `08-infra-k3s/manifests/service-definitions/<name>/` exists; if `management_type == "independent"` then the service has an explicit deployment method documented
- Run: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml .github/workflows/ci-verification.yml --syntax-check`

### Task 6: Run limited Ansible deploy to verify no regressions
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags containers --limit-services '["05-media-jellyfin"]' --check --diff`
- Expected: Shows changes only for jellyfin (ansible-managed), no errors attempting K3s or independent services
- Command: `kubectl get deployment freellmapi` (verify K3s service still healthy, no conflict)

## Tests / Validation

### Validation Step 1: Syntax check passes
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --syntax-check`
- Expected: `playbook: PASS`

### Validation Step 2: management_type present on every entry
- Command: `grep -c "management_type" /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml`
- Expected: Count equals number of lines starting with `- name:` (every service has management_type)
- Alternative: `yaml grep` or Python json/yaml parse to verify

### Validation Step 3: No K3s services attempt Docker Compose deployment
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags containers --limit-services '["freellmapi"]' --check --diff 2>&1 | head -20`
- Expected: No output or "changes: []" — freellmapi should be skipped because management_type=k3s

### Validation Step 4: ansible-managed services still deploy
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags containers --limit-services '["05-media-jellyfin"]' -e 'limit_services=["05-media-jellyfin"]' --diff`
- Expected: Shows docker compose file copy and container start for jellyfin
- Verification: `docker ps | grep jellyfin` shows container running

### Validation Step 5: Traefik routes only for ansible-managed services
- Command: After running Task 6, `grep freellm /mnt/HDD1/dev/04-network-traefik/routes.yml` should NOT contain a freellm router entry (since it's k3s-managed)
- Command: `grep jellyfin /mnt/HDD1/dev/04-network-traefik/routes.yml` should contain a jellyfin router entry

## Risks, Tradeoffs, and Open Questions

### Risks
- **Incomplete classification**: If a service's management_type is missed or wrong, the playbook could either try to deploy a K3s service via Docker Compose (conflict) or skip an ansible-managed service (downtime). Mitigation: Validation Step 2 catches this.
- **Traefik route gaps**: If route sync is gated on management_type, services that should have routes but are misclassified will lose them. Mitigation: Validation Step 5 catches this.
- **Role logic errors**: Bug in the `when: management_type == "ansible"` condition could break the entire role. Mitigation: Start with a safe `skip` approach, test incrementally.

### Tradeoffs
- **More upfront work**: Classifying 60+ services requires significant initial effort, but pays off in long-term clarity and zero conflicts.
- **YAML bloat**: Adding `management_type` to every entry increases file size, but is a one-time cost for robust infrastructure.
- **Cognitive load**: Maintainers now need to know three management types instead of just "is in the list". This is offset by the clarity of knowing exactly what will happen on each playbook run.

### Open Questions
- Should `management_type` default to `ansible` for any entry that doesn't specify it, for backward compatibility? (Risk: could re-introduce the freellmapi conflict if someone upgrades without reading the change.) Recommended: default to `ansible` but add a deprecation warning in the role docs.
- What about services that have BOTH a K3s manifest AND a docker-compose template? (e.g., during migration.) Suggested approach: `management_type: ansible_and_k3s` — the role skips it entirely, and the operator manually chooses one.
- Should the Traefik routes.yml sync be completely removed from the containers role, and instead handled by a separate "route-sync" role that only processes ansible-managed services? (Could be a future refactor but out of scope for this task.)
- How should new services be added going forward? Should there be a checklist in the CONTRIBUTING doc? (Highly recommended but outside this plan's scope.)