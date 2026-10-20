# Plan: Update Ansible Playbook for K3s-based freellmapi Deployment

## Goal
Update the Ansible playbook to remove freellmapi from the container_services list since it is now deployed via K3s (08-infra-k3s) instead of Docker Compose, preventing deployment conflicts and ensuring the playbook accurately reflects the current infrastructure state.

## Current Context / Assumptions
- The freellmapi service is currently deployed and running via K3s (verified: kubectl shows freellmapi deployment with 1/1 ready replicas, service active, and IngressRoute configured)
- The Ansible playbook's `container_services` list in `01-core-infra/ansible/roles/containers/defaults/main.yml` still includes `02-ai-freellmapi`, which would cause the playbook to attempt deploying freellmapi via Docker Compose on each run
- The K3s IngressRoute for freellmapi is properly defined in `/mnt/HDD1/dev/08-infra-k3s/manifests/ingress-configurations/freellm.yaml` and referenced in the service definition
- Other services in the `container_services` list are still correctly deployed via Docker Compose and should remain managed by Ansible
- The system follows the pattern where K3s-managed services are defined in `08-infra-k3s/manifests/service-definitions/` and Ansible-managed services use Docker Compose templates under `01-core-infra/templates/infra/`

## Architecture / Proposed Approach
The solution involves a simple but critical modification to the Ansible containers role:
1. Remove the `02-ai-freellmapi` entry from the `container_services` list in `defaults/main.yml`
2. This prevents Ansible from attempting to deploy freellmapi via Docker Compose, which would conflict with the existing K3s deployment
3. The K3s-managed freellmapi service will continue to be handled by the manifests in `08-infra-k3s/manifests/service-definitions/freellmapi/` and routes via `manifests/ingress-configurations/freellm.yaml`
4. No changes are needed to the K3s manifests as they are already correctly configured and deployed

This approach maintains separation of concerns: Ansible manages Docker Compose services, while K3s manifests manage Kubernetes services, with no overlap or conflict.

## Step-by-Step Tasks

### Task 1: Backup current containers defaults file
- Command: `cp /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml.backup`
- Expected output: No output on success; file copied
- Verification: `ls -la /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml.backup` should show the backup file exists

### Task 2: Remove freellmapi from container_services list
- File to edit: `/mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml`
- Current lines to remove (lines 22-23 based on earlier read):
  ```
  - name: 02-ai-freellmapi
    runtime_dir: "/home/aldo/dev/02-ai-freellmapi"
  ```
- After removal, the list should continue with the next entry (02-ai-mem0) at the same indentation level
- Use patch tool to remove these exact lines:
  ```
  old_string: |
    - name: 02-ai-freellmapi
      runtime_dir: "/home/aldo/dev/02-ai-freellmapi"
  new_string: ""
  ```
- Note: Since we're in plan mode, we're not executing this patch, but the implementer would use:
  `patch --path="/mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml" --old_string="    - name: 02-ai-freellmapi\n      runtime_dir: "/home/aldo/dev/02-ai-freellmapi"" --new_string=""`

### Task 3: Add clarifying comment (optional but recommended)
- File to edit: Same as above
- Location: Above the container_services list or near the top of the file
- Content to add:
  ```
  # NOTE: 02-ai-freellmapi is now managed via K3s (08-infra-k3s/manifests/service-definitions/freellmapi/)
  # and is NOT deployed via Docker Compose. Routes are defined in manifests/ingress-configurations/freellm.yaml
  ```
- This helps future maintainers understand why the service is absent from the list

### Task 4: Verify the syntax of the modified file
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --syntax-check`
- Expected output: Output ending with "playbook: PASS" (no syntax errors)
- If errors appear, correct them before proceeding

## Tests / Validation

### Validation Step 1: Confirm Ansible syntax is valid
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --syntax-check`
- Expected output: 
  ```
  [WARNING]: provided hosts list is empty, only localhost is available. Note that the implicit localhost does not match 'all'
  [WARNING]: Inventory file inventories/local.yml may not be found
  [WARNING]: No inventory was parsed, only implicit localhost is available
  playbook: PASS
  ```
- The key indicator is "playbook: PASS" at the end

### Validation Step 2: Confirm freellmapi is no longer in container_services
- Command: `grep -A1 "- name: 02-ai-freellmapi" /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml`
- Expected output: No output (or "grep: ...: No such file or directory" if completely removed)
- Alternative check: `grep "02-ai-freellmapi" /mnt/HDD1/dev/01-core-infra/ansible/roles/containers/defaults/main.yml` should return no matches

### Validation Step 3: Confirm K3s freellmapi deployment still exists and is healthy
- Command: `kubectl get deployment freellmapi -n default`
- Expected output:
  ```
  NAME         READY   UP-TO-DATE   AVAILABLE   AGE
  freellmapi   1/1     1            1           <time>
  ```
- Command: `kubectl get ingressroute freellmapi -n default`
- Expected output shows the IngressRoute exists with correct Host(`freellm.aldof.duckdns.org`) match

### Validation Step 4: Test service accessibility
- Command: `curl -fsS -o /dev/null -w "%{http_code}\n" https://freellm.aldof.duckdns.org/`
- Expected output: `200` (indicating service is reachable via Traefik)

### Validation Step 5: Run a limited Ansible dry-run to ensure no regressions for other services
- Command: `cd /mnt/HDD1/dev/01-core-infra/ansible && ansible-playbook -i inventories/local.yml playbooks/site.yml --tags containers --limit-services '["05-media-jellyfin"]' --check --diff`
- Expected output: Shows what would change for jellyfin service without errors, confirming other services still work correctly

## Risks, Tradeoffs, and Open Questions

### Risks
- **Accidental removal of wrong lines**: If the patch is not exact, it could remove unintended lines or break YAML syntax. Mitigation: Use exact string matching and verify with syntax check.
- **Service disruption during transition**: If the Ansible playbook runs before the K3s deployment is fully stable, there could be a brief conflict. Mitigation: Ensure K3s deployment is healthy before making this change (already verified).
- **Loss of Docker Compose fallback**: If someone needs to revert to Docker Compose deployment, they would need to re-add the entry. Mitigation: Document the change clearly in comments and commit message.

### Tradeoffs
- **Simplicity vs. explicitness**: Removing the entry makes the playbook simpler and more accurate, but requires maintainers to know to check the K3s manifests for freellmapi configuration. This is mitigated by adding a clear comment.
- **Centralization vs. separation**: Keeping service configuration in one place (Ansible) vs. splitting between Ansible and K3s. The tradeoff is accepted because K3s provides better orchestration for this service, and the separation is already established for other K3s services.

### Open Questions
- Should other services currently in `container_services` be evaluated for migration to K3s? (e.g., toolbox, heimdall, etc.) - This is out of scope for this specific task but worth considering for future work.
- Is there a need to add any K3s-specific variables or templates to the Ansible playbook to better integrate with the K3s deployments? (e.g., for syncing credentials or monitoring) - This would require additional analysis but is not needed for the immediate goal of removing the conflicting freellmapi entry.