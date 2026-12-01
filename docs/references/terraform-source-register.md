# Source register — 2026-12-01
Implementation guidance checked against HashiCorp official pages:
| Source | Applicable baseline | Decision / artifact |
|---|---|---|
| https://developer.hashicorp.com/terraform/language/modules/develop/composition | Terraform 1.x | sandbox module composition |
| https://developer.hashicorp.com/terraform/language/backend/s3 | Terraform >=1.10 | isolated state keys and native locks |
| https://developer.hashicorp.com/terraform/language/tests/mocking | Terraform >=1.7 | mock-provider tests |
| https://developer.hashicorp.com/terraform/language/files/dependency-lock | Terraform 1.x | root lockfiles required before live deployment |
| https://developer.hashicorp.com/terraform/language/style | Terraform 1.x | conventions |
| https://registry.terraform.io/providers/hashicorp/aws/6.55.0/docs | AWS provider 6.x | account allowlist and provider constraints |
| https://developer.hashicorp.com/terraform/language/modules/develop/structure | Terraform 1.x | reusable module interfaces |
Terraform 1.14.0 and AWS provider ~>6.0 preserve existing repository baseline, not a claim of latest versions. Provider downloads and exact schema validation require CI. No generated lockfile is fabricated.

Conceptual reference: Erl and Barceló Monroy, Cloud Computing: Concepts, Technology, Security & Architecture, 2nd ed. (2024), chapters 3–4 (trust and isolation), 8–12 (infrastructure and security mechanisms), 13–15 (architecture composition), 17–18 (cost and reliability). These are architectural mappings, not AWS-specific prescriptions. See implementation assessment.
