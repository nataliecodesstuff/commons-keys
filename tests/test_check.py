import copy
import json
from pathlib import Path

import pytest

from commons_keys import append_entry, check_request, verify_log

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def load(path):
    return json.loads(Path(path).read_text())


@pytest.fixture
def agreement():
    return load(EXAMPLES / "sample-cdfi-commons-agreement.json")


def request(name):
    return load(EXAMPLES / "requests" / f"{name}.json")


def test_sample_agreement_matches_schema(agreement):
    jsonschema = pytest.importorskip("jsonschema")
    schema = load(ROOT / "schema" / "agreement.schema.json")
    jsonschema.validate(agreement, schema)


def test_aggregate_research_is_allowed(agreement):
    assert check_request(agreement, request("allowed-good-jobs-research")).allowed


def test_registered_model_with_human_decision_is_allowed(agreement):
    assert check_request(agreement, request("allowed-ai-risk-flag")).allowed


def test_ai_deciding_credit_is_denied_with_every_reason(agreement):
    decision = check_request(agreement, request("denied-ai-decides-credit"))
    assert not decision.allowed
    text = " ".join(decision.reasons)
    assert "owner_demographics" in text  # restricted field
    assert "prohibited use" in text  # automated adverse decision
    assert "not registered" in text  # unregistered vendor model
    assert "A person must make every credit decision" in text
    assert "plain-language explanation" in text


def test_record_level_output_denied_for_aggregate_purpose(agreement):
    req = request("allowed-good-jobs-research")
    req["output"] = "record_level"
    decision = check_request(agreement, req)
    assert not decision.allowed
    assert any("aggregate results only" in r for r in decision.reasons)


def test_stale_bias_review_blocks_model(agreement):
    req = request("allowed-ai-risk-flag")
    req["requested_on"] = "2028-02-01"  # more than 180 days after the 2027-05-15 review
    decision = check_request(agreement, req)
    assert not decision.allowed
    assert any("bias review" in r for r in decision.reasons)


def test_expired_agreement_denies_everything(agreement):
    req = request("allowed-good-jobs-research")
    req["requested_on"] = "2028-06-15"
    assert not check_request(agreement, req).allowed


def test_unknown_purpose_goes_to_community_review(agreement):
    req = request("allowed-good-jobs-research")
    req["purpose"] = "marketing-campaign"
    decision = check_request(agreement, req)
    assert not decision.allowed
    assert any("community body" in r for r in decision.reasons)


def test_audit_log_detects_tampering(agreement, tmp_path):
    log = tmp_path / "audit.jsonl"
    for name in ["allowed-good-jobs-research", "denied-ai-decides-credit"]:
        req = request(name)
        append_entry(log, agreement, req, check_request(agreement, req).to_dict())
    assert verify_log(log) == (True, "Audit log is intact.")

    lines = log.read_text().splitlines()
    first = json.loads(lines[0])
    first["decision"] = "deny"
    lines[0] = json.dumps(first, sort_keys=True)
    log.write_text("\n".join(lines) + "\n")
    ok, message = verify_log(log)
    assert not ok
    assert "Entry 1" in message
