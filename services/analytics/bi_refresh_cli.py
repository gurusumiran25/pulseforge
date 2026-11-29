"""Authorized refresh entry point; credentials are injected at runtime."""
import argparse
import json
import os
from pathlib import Path

from services.analytics.bi_auth import acquire_access_token
from services.analytics.bi_refresh_runner import run_refresh
from services.analytics.bi_service import PowerBIService


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-root", type=Path, required=True)
    parser.add_argument("--state-root", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--managed-identity", action="store_true")
    args = parser.parse_args()
    if not args.execute:
        parser.error("Explicit --execute authorization required")
    try:
        token = (acquire_access_token(os.environ.get("POWERBI_MANAGED_IDENTITY_CLIENT_ID"))
                 if args.managed_identity else os.environ["POWERBI_ACCESS_TOKEN"])
        service = PowerBIService(
            os.environ["POWERBI_WORKSPACE_ID"],
            os.environ["POWERBI_DATASET_ID"],
            token,
        )
        result = run_refresh(service, args.snapshot_root, args.state_root)
    except Exception as error:
        # Do not print exception messages that may contain sensitive API data.
        print(json.dumps({"status": "error", "error_type": type(error).__name__}))
        return 1
    print(json.dumps({"status": result["status"]}))
    return 0 if result["status"] in {"completed", "noop"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
