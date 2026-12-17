"""Check a proposed use of shared data against a Commons Keys agreement.

Every request gets a decision (allow or deny) with plain-language reasons.
Denials list every rule the request broke, not just the first one, so the
person asking can fix the request and the community can see why it was refused.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

SENSITIVITY_ORDER = ["public", "internal", "confidential", "restricted"]


@dataclass
class Decision:
    request_id: str
    allowed: bool
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "request_id": self.request_id,
            "decision": "allow" if self.allowed else "deny",
            "reasons": self.reasons,
        }


def _rank(level: str) -> int:
    return SENSITIVITY_ORDER.index(level)


def _parse_date(value: str) -> date:
    return date.fromisoformat(value)


def check_request(agreement: dict, request: dict) -> Decision:
    """Return a Decision for one data-use request."""
    problems: list[str] = []
    rid = request.get("request_id", "unknown")
    when = _parse_date(request["requested_on"])

    # 1. The agreement must be in force.
    if when < _parse_date(agreement["effective_date"]):
        problems.append("The agreement is not in effect yet on the request date.")
    if when > _parse_date(agreement["expires"]):
        problems.append("The agreement has expired; it must be renewed before any use.")

    # 2. The requester must be a party allowed to use data.
    parties = {p["id"]: p for p in agreement["parties"]}
    requester = request["requesting_party"]
    if requester not in parties:
        problems.append(f"'{requester}' is not a party to this agreement.")
    elif "user" not in parties[requester]["roles"] and "steward" not in parties[requester]["roles"]:
        problems.append(f"'{requester}' is not allowed to use data under this agreement.")

    # 3. The purpose must be permitted for this party.
    purposes = {p["id"]: p for p in agreement["permitted_purposes"]}
    purpose = purposes.get(request["purpose"])
    if purpose is None:
        problems.append(
            f"Purpose '{request['purpose']}' is not a permitted purpose. "
            "New purposes go to the community body for review."
        )
    else:
        if requester not in purpose["allowed_parties"]:
            problems.append(f"'{requester}' may not use data for '{purpose['id']}'.")

        # 4. Datasets and fields must fit the purpose.
        datasets = {d["id"]: d for d in agreement["datasets"]}
        field_levels: dict[str, str] = {}
        for ds_id in request["datasets"]:
            if ds_id not in purpose["datasets"]:
                problems.append(f"Dataset '{ds_id}' is not covered by purpose '{purpose['id']}'.")
            ds = datasets.get(ds_id)
            if ds is None:
                problems.append(f"Dataset '{ds_id}' is not part of this agreement.")
                continue
            for f in ds["fields"]:
                level = f["sensitivity"]
                if f["name"] not in field_levels or _rank(level) > _rank(field_levels[f["name"]]):
                    field_levels[f["name"]] = level

        for name in request["fields"]:
            level = field_levels.get(name)
            if level is None:
                problems.append(f"Field '{name}' is not in the requested datasets.")
            elif _rank(level) > _rank(purpose["max_sensitivity"]):
                problems.append(
                    f"Field '{name}' is {level}; purpose '{purpose['id']}' allows up to "
                    f"{purpose['max_sensitivity']}."
                )

        if purpose.get("aggregate_only") and request.get("output") != "aggregate":
            problems.append(f"Purpose '{purpose['id']}' allows aggregate results only.")

    # 5. Prohibited uses are never allowed.
    for use in request.get("use_types", []):
        if use in agreement["prohibited_uses"]:
            problems.append(f"'{use}' is a prohibited use under this agreement.")

    # 6. AI provisions.
    ai = request.get("ai")
    if ai:
        provisions = agreement["ai_provisions"]
        if ai["function"] not in provisions["allowed_functions"]:
            problems.append(f"AI function '{ai['function']}' is not allowed on shared data.")

        models = {m["id"]: m for m in provisions["registered_models"]}
        model = models.get(ai["model_id"])
        if model is None:
            problems.append(f"Model '{ai['model_id']}' is not registered; only registered models may touch shared data.")
        else:
            if request["purpose"] not in model["purpose_ids"]:
                problems.append(f"Model '{model['id']}' is not registered for purpose '{request['purpose']}'.")
            max_age = provisions.get("bias_review_max_age_days")
            last = model.get("last_bias_review")
            if max_age and (last is None or (when - _parse_date(last)).days > max_age):
                problems.append(
                    f"Model '{model['id']}' needs a bias review; the agreement requires one every {max_age} days."
                )

        decision_type = ai.get("informs_decision")
        if decision_type in provisions["human_decision_required"] and not ai.get("human_makes_decision"):
            problems.append(f"A person must make every {decision_type.replace('_', ' ')}; AI may only inform it.")

        if provisions.get("explanation_required") and not ai.get("explanation", "").strip():
            problems.append("AI-assisted uses must include a plain-language explanation of what the model does.")

    if problems:
        return Decision(rid, False, problems)
    return Decision(rid, True, ["Request fits the agreement."])
