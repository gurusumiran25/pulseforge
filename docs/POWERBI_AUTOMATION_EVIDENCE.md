# Power BI automation evidence

Verified candidate: 31bc0c3d974d67a027b0d0149a890c9e65249a9e.
All 18 reported GitHub Actions runs completed successfully.

- Regression: https://github.com/gurusumiran25/pulseforge/actions/runs/46282465652
- Secret scan: https://github.com/gurusumiran25/pulseforge/actions/runs/46282465668
- Native TOM: https://github.com/gurusumiran25/pulseforge/actions/runs/46282465449
- Acceptance: https://github.com/gurusumiran25/pulseforge/actions/runs/46282465692

The public repository workflow is hosted preflight only, disabled by default.
Do not attach a privileged persistent self-hosted runner to this public repository.
An isolated external scheduler must acquire authorized managed identity credentials,
verify successful upstream publication and snapshot provenance, and invoke the
refresh CLI with durable dataset-specific state and exclusive execution.
GitHub preflight checks do not prove exact snapshot provenance.
Live authentication, scheduling, refresh and external alerts are not certified.

Remaining release gates: latest native Desktop execution and visual evidence,
14-day growth and quality KPI parity, final exact-commit security and CI,
production snapshot publication, and explicit exclusion or certification of live Service deployment.
