# Initial release assessment and roadmap
Scope: working offline factory vertical slice, sandbox composition, state bootstrap configuration, policy guard and static CI. Not production-ready.
| Gate | Evidence | Remaining work |
|---|---|---|
| Foundation/isolation | distinct example accounts and state paths; account allowlist | real account registry, OIDC identities, landing zone integration |
| Networking/IAM | private network and negative mock test | scoped IAM, endpoint access, flow logs |
| State/secrets | S3/KMS bootstrap code and native locking | backend IAM, audit, lockfiles, recovery exercise |
| Reusability | two example roots, shared blueprint, deterministic generation tests | more blueprints, versioned releases, approved inventory |
| Observability/recovery | storage versioning | CloudTrail, monitoring, drift, backup and restore |
| CI/CD governance | read-only static CI, pinned actions, policy unit tests | protected live plan/apply/destroy workflows, external branch protections, IaC scanners |
Do not mark a gate complete without verification. No cloud deployment is authorized. Terraform tests are pending CI; check the actual workflow result. Lockfiles must be produced and reviewed from trusted provider initialization; no credentials or raw plans committed. Terraform JSON is not covered by fmt; validate and review generated configurations.
Prioritized backlog: 1. lockfiles and CI remediation; 2. IAM/OIDC and landing zone registration; 3. logging/security policies and approved plan evaluation; 4. protected deployment workflows and sandbox integration; 5. observability, cost alerts, backup and restoration; 6. compute/container/database blueprints and multicloud extension. Broader documentation and rendered PlantUML artifacts remain outstanding.
