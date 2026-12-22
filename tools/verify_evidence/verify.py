#!/usr/bin/env python3
"""Standalone CLI evidence manifest verifier. Exit 0 on valid, 1 on tamper/error."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.services.evidence import verify_export_dir


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: verify.py <export_dir> [expected_manifest_sha256]")
        return 2
    exp_dir = Path(sys.argv[1])
    expected = sys.argv[2] if len(sys.argv) > 2 else None
    res = verify_export_dir(exp_dir, expected)
    print(json.dumps(res, indent=2))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
