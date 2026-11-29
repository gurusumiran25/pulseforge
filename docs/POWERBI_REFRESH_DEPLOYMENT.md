# Secure refresh deployment

Batch 1 CI evidence: c2c8ad459455928ec5c09a21344f344a5fe795a9, all 18 observed workflow runs successful.

Production execution is opt-in. Use a dedicated authorized Microsoft Entra identity with the minimum workspace and dataset permissions needed for parameter updates and refresh. Obtain short-lived access tokens at runtime; never store tokens in Git, checkpoint files, command-line arguments or logs.

Use a dedicated persistent runner state directory per dataset, with restricted filesystem permissions. Ephemeral GitHub-hosted runners alone cannot preserve unresolved refresh intent. Configure a single scheduler and prohibit competing native refresh schedules or manual parameter changes while it is active.

Run only after successful public snapshot publication. Verify the published immutable snapshot and freshness before changing parameters. Alert on blocked, failed or unconfirmed outcomes; follow POWERBI_REFRESH_RECOVERY.md before resuming. Do not enable unattended execution until the workspace owner has authorized access and live refresh certification has passed.

Service identity, tenant policy, licensing, persistent runner provisioning and actual scheduled execution are not yet verified.
