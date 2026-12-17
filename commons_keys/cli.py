"""Command line: check a request, or verify an audit log.

    python -m commons_keys check AGREEMENT REQUEST [--log audit.jsonl]
    python -m commons_keys verify-log audit.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys

from .audit import append_entry, verify_log
from .check import check_request


def _load(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="commons_keys", description="Commons Keys policy checker")
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="Check a data-use request against an agreement")
    c.add_argument("agreement")
    c.add_argument("request")
    c.add_argument("--log", help="Append the decision to this audit log (JSON Lines)")

    v = sub.add_parser("verify-log", help="Verify an audit log has not been altered")
    v.add_argument("log")

    args = parser.parse_args(argv)

    if args.command == "check":
        agreement, request = _load(args.agreement), _load(args.request)
        decision = check_request(agreement, request).to_dict()
        if args.log:
            append_entry(args.log, agreement, request, decision)
        print(json.dumps(decision, indent=2))
        return 0 if decision["decision"] == "allow" else 1

    ok, message = verify_log(args.log)
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
