# Commons Keys

**Community-governed rules for shared data and AI.**

Coalitions of community lenders, nonprofits and public agencies are pooling data to prove what works and to use AI responsibly. The rules for that data (who sees it, what AI may do with it, who answers for it) usually live in PDFs, vendor contracts and platforms they rent. The people the data describes have no say.

Commons Keys makes those rules executable and owned by the community:

- **Agreements as code.** A data-sharing agreement, including its AI provisions, written as a machine-readable file ([schema](schema/agreement.schema.json)).
- **A checker that runs before every use.** Each proposed use is approved or denied, with every reason spelled out in plain language ([commons_keys/check.py](commons_keys/check.py)).
- **An audit log anyone named in the agreement can verify.** Every decision is chained to the one before it, so any edit or deletion is detectable ([commons_keys/audit.py](commons_keys/audit.py)).

AI may match and flag. People make the decisions that affect someone's access to capital or services.

> **Status: early draft (v0.1).** This repository is the starting point for a 2027–2028 pilot with a CDFI data commons and a state agency. The sample agreement uses fictional parties.

## Why governance first

Most data-sharing efforts invest in connecting systems and expect better outcomes to follow. They stall because they skip governance. Commons Keys follows a three-part framework:

1. **Govern** data responsibly, with the community in the room.
2. **Connect** systems without forcing giant migrations.
3. **Deliver** outcomes people can actually feel.

Governance is usually treated as the last mile. It should be the first.

## What an agreement covers

| Section | What it sets |
| --- | --- |
| `parties` | Who contributes, uses, stewards and represents the community |
| `community_oversight` | The borrower or community body, its rights (view the log, veto new purposes, suspend a use) and how anyone can object |
| `datasets` | Each field and its sensitivity: public, internal, confidential or restricted |
| `permitted_purposes` | What the data may be used for, by whom, up to what sensitivity, and whether only aggregate results may leave |
| `prohibited_uses` | Never allowed: sale, marketing, sharing with law enforcement or immigration, vendor model training, re-identification, automated adverse decisions |
| `ai_provisions` | Allowed AI functions, decisions a person must make, registered models, bias-review age limit, plain-language explanations |
| `audit` | Every request logged, and who can see the log |

See the full [sample agreement](examples/sample-cdfi-commons-agreement.json).

## Try it

Requires Python 3.10 or newer. The checker uses only the standard library.

```bash
# Approve a registered risk-flagging model where a person makes the credit decision
python -m commons_keys check examples/sample-cdfi-commons-agreement.json \
  examples/requests/allowed-ai-risk-flag.json --log audit.jsonl

# Deny an unregistered vendor model that would auto-decline borrowers
python -m commons_keys check examples/sample-cdfi-commons-agreement.json \
  examples/requests/denied-ai-decides-credit.json --log audit.jsonl

# Confirm nobody has altered the log
python -m commons_keys verify-log audit.jsonl
```

The denied request comes back with every rule it broke:

```json
{
  "request_id": "req-003",
  "decision": "deny",
  "reasons": [
    "Field 'owner_demographics' is restricted; purpose 'underwriting-research' allows up to confidential.",
    "'automated_adverse_decision' is a prohibited use under this agreement.",
    "AI function 'classification' is not allowed on shared data.",
    "Model 'vendor-auto-decline' is not registered; only registered models may touch shared data.",
    "A person must make every credit decision; AI may only inform it.",
    "AI-assisted uses must include a plain-language explanation of what the model does."
  ]
}
```

Run the tests:

```bash
pip install pytest jsonschema
python -m pytest
```

## Roadmap

See [ROADMAP.md](ROADMAP.md). In short: co-design with lenders and borrower representatives, a live pilot, a public-sector test, then v1.0 with a stewardship plan and *Sharing Data for Social Impact 2.0*, an open playbook that pairs each chapter with a working template.

## Background

Commons Keys builds on [Sharing Data for Social Impact: A Guidebook to Establishing Responsible Governance Practices](https://beeckcenter.georgetown.edu/report/sharing-data-for-social-impact-guidebook-to-establishing-responsible-governance-practices/) (Beeck Center, 2020) and on Maryland's statewide data governance work.

A second edition is underway with the Beeck Center, pairing every chapter with a working template from this repository. See the [Guidebook 2.0 outline](docs/guidebook-2.0-outline.md).

## License

Code: MIT (see [LICENSE](LICENSE)). Documentation and templates: CC BY 4.0. Final licensing will be confirmed with funders and partners.

## Maintainer

[Natalie Evans Harris](https://www.linkedin.com/in/nevansharris)
