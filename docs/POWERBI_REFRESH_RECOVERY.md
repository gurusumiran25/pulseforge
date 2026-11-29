# Power BI refresh reconciliation

Use a dedicated persistent state directory per workspace and dataset. Never share checkpoints across datasets. Only one authorized scheduler may update the dataset.

## Unresolved operation

1. Disable scheduled and manual refresh submissions. Confirm the previous runner has stopped before touching its lock.
2. Preserve copies of checkpoint.json, pending.refresh and available execution logs.
3. Inspect Power BI refresh history and the SnapshotId parameter. Correlate the exact request ID with the intended immutable snapshot using trusted execution evidence. Do not infer success from the newest history row or parameter equality alone.
4. If a refresh is active, wait for its terminal result. If its identity or outcome cannot be established, leave the operation blocked.
5. For a confirmed successful operation, record the verified snapshot and request ID using save_checkpoint under the exclusive dataset lock. If the old lock survived a crash, remove it only after confirming no runner remains.
6. For a confirmed failed operation, preserve the old checkpoint. Verify the previous immutable snapshot remains available and intact before any authorized restoration. A restoration requires its own correlated successful refresh.
7. Clear pending.refresh under the exclusive lock only after reconciliation is documented and no operation remains outstanding. Re-enable the scheduler afterward.

## Limitations

The local lock is not a distributed lease. A persistent filesystem and exclusive external scheduler are required. The current intent marker does not store the submitted request ID; ambiguous outcomes require operator evidence and may remain blocked. No automatic rollback or retry is authorized. Live Service execution and credential configuration remain unverified.
