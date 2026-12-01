# Centralized provisioning architecture — initial vertical slice
Context: application owners propose nonsecret environment specifications; platform engineers review generated root configurations and policy results. GitHub hosts source and offline CI; AWS is a separate trust boundary. Terraform is the provisioning engine. No deployment identity is granted to pull requests.

Module view: factory validates inventory and emits a root; root configures provider allowed_account_ids and distinct S3 state key; sandbox blueprint composes existing network and private-bucket modules. Bootstrap is independent. Local module references bind to the same reviewed Git commit.

Deployment view: future authorized deployment runner uses short-lived identities, approved backend, and reviewed saved plan. This path is not yet enabled. Separate account roles, prefix-scoped backend access, and separate administrative state remain mandatory. Example account IDs cannot be used for live provisioning.

Security view: isolated subnets have no external routing; S3 ownership enforcement, public access blocks, versioning, TLS-only policy and SSE-S3. Bootstrap uses KMS. Plan guard covers supported types, public subnet flags, public block flags and destructive actions; it does not prove all controls, and is not wired into a privileged deployment workflow. No credentials in CI. Threats: malicious PRs, untrusted providers, state disclosure, conflicting ownership, plan substitution, privilege escalation; mitigate with read-only CI, immutable action pins, approved provider lockfiles, protected roles/environments and review. Remaining controls are tracked in the release assessment.

Operational view: offline checks are not live drift detection. Define actual workload RTO/RPO with owners, review cost of storage and KMS, and conduct restore and cleanup exercises before launch. No SLA or hard spending limit is claimed.
