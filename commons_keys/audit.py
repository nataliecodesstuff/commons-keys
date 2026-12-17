"""A tamper-evident audit log for data-use decisions.

Each entry stores the hash of the entry before it. Changing or deleting any
past entry breaks the chain, and `verify_log` reports where. Anyone the
agreement names in `audit.visible_to`, including the community body, can run
the verification themselves.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64


def _hash(entry: dict) -> str:
    body = json.dumps(entry, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(body).hexdigest()


def _last_hash(path: Path) -> str:
    if not path.exists():
        return GENESIS
    last = GENESIS
    with path.open() as f:
        for line in f:
            if line.strip():
                last = json.loads(line)["hash"]
    return last


def append_entry(path: str | Path, agreement: dict, request: dict, decision: dict) -> dict:
    """Append one decision to the log and return the stored entry."""
    path = Path(path)
    entry = {
        "logged_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agreement": f"{agreement['id']}@{agreement['version']}",
        "request_id": request.get("request_id"),
        "requesting_party": request.get("requesting_party"),
        "purpose": request.get("purpose"),
        "datasets": request.get("datasets"),
        "fields": request.get("fields"),
        "ai_model": (request.get("ai") or {}).get("model_id"),
        "decision": decision["decision"],
        "reasons": decision["reasons"],
        "prev_hash": _last_hash(path),
    }
    entry["hash"] = _hash(entry)
    with path.open("a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry


def verify_log(path: str | Path) -> tuple[bool, str]:
    """Check the hash chain. Returns (ok, message)."""
    path = Path(path)
    prev = GENESIS
    with path.open() as f:
        for n, line in enumerate(f, start=1):
            if not line.strip():
                continue
            entry = json.loads(line)
            stored = entry.pop("hash")
            if entry["prev_hash"] != prev:
                return False, f"Entry {n} does not follow entry {n - 1}; the log was altered or reordered."
            if _hash(entry) != stored:
                return False, f"Entry {n} was changed after it was written."
            prev = stored
    return True, "Audit log is intact."
