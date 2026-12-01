# Environment factory
Version 0.1.0 supports the sandbox blueprint only, approved example regions us-east-1 and us-east-2, and RFC1918 CIDRs /16–/24. Use JSON (valid YAML subset) to avoid additional runtime dependencies; full YAML parsing is not supported. The schema is versioned and the validator rejects unknown fields and duplicate JSON keys. AZ names are proposed, not verified against a real account; validate AZ availability before deployment. CIDR collision checks cover only registered specifications, not externally managed networks.

Run from repository root:
```sh
python3 factory/cloud_platform.py validate inventory/examples/example-sandbox-a.json
python3 factory/cloud_platform.py generate inventory/examples/example-sandbox-a.json
python3 factory/cloud_platform.py check
python3 factory/cloud_platform.py status
python3 -m unittest discover -s tests/factory -v
```

Generation writes JSON to stdout only. Register an approved spec and review its generated root in a PR. The example inventory is not an authoritative account registry. No apply, destroy, live plan, status or PR creation is automated in this release. Do not use the illustrative account IDs as deployment targets. The provider account allowlist protects against accidental cross-account selection. All future deployments must use a reviewed remote backend and authorized workflow.
