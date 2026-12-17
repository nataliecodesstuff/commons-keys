# Sharing Data for Social Impact 2.0: outline

**Status: working outline, December 2026.**

This is the second edition of [Sharing Data for Social Impact: A Guidebook to Establishing Responsible Governance Practices](https://beeckcenter.georgetown.edu/report/sharing-data-for-social-impact-guidebook-to-establishing-responsible-governance-practices/), first published with the Beeck Center at Georgetown University in 2020. It is being updated with the Beeck Center's permission and collaboration.

The 2020 edition explained how to govern shared data. The second edition makes that governance easy to adopt. Every chapter pairs with a working, machine-readable template in this repository, so a coalition can go from reading a chapter to running its rules.

## Why a second edition

AI acts on shared data faster and at a scale people can't review, so one flawed rule can deny credit or services to many people, or expose their private data. That raises the stakes for governance. Yet adopting governance still means paper templates, PDFs and vendor contracts. Lenders, nonprofits and agencies stall, or they let vendors set the rules. This edition moves governance from paper to code and puts the rules in the hands of the communities the data describes.

## Structure: Govern, Connect, Deliver

| # | Chapter | The question it answers | Paired template or tool | Status |
| --- | --- | --- | --- | --- |
| **Part I: Why governance comes first** | | | | |
| 1 | Governance is the first mile | Why do data-sharing efforts that start with technology stall, and what changes with AI? | — | Planned |
| **Part II: Govern** | | | | |
| 2 | Who is at the table | Who contributes, uses and stewards the data, and who speaks for the people it describes? | `parties`, `community_oversight` in the [agreement schema](../schema/agreement.schema.json) | Template in v0.1 |
| 3 | Knowing your data | Which fields are shared, and how sensitive is each one? | `datasets` and field sensitivity levels | Template in v0.1 |
| 4 | Purposes and limits | What may the data be used for, by whom, and in what form may results leave? | `permitted_purposes`, including aggregate-only purposes | Template in v0.1 |
| 5 | Lines that are never crossed | Which uses are ruled out for everyone: sale, re-identification, surveillance, vendor model training? | `prohibited_uses` | Template in v0.1 |
| 6 | Rules for AI | What may AI do, which decisions must a person make, and how are models registered and reviewed for bias? | `ai_provisions` | Template in v0.1 |
| 7 | Privacy by design | How do purpose limits, sensitivity limits and aggregate-only outputs reduce privacy risk in practice? | Checker rules in [`check.py`](../commons_keys/check.py) | Checker in v0.1 |
| **Part III: Connect** | | | | |
| 8 | From paper to code | How does a signed agreement become rules a system enforces, without replacing existing systems? | Agreement file plus the [policy checker](../commons_keys/check.py) | Checker in v0.1 |
| 9 | Accountability anyone can verify | How do the community and partners confirm that every use followed the rules? | Tamper-evident [audit log](../commons_keys/audit.py) | Log in v0.1 |
| 10 | Changing the rules together | How are new purposes proposed, reviewed and approved by the community body? | Versioned agreements with recorded approvals | Planned |
| **Part IV: Deliver** | | | | |
| 11 | Case study: a CDFI data commons | What happened when community lenders governed pooled loan and job-quality data? | Pilot agreements from the CDFI Data Commons | Pilot, 2027 |
| 12 | Case study: state benefits data | How did a state agency apply the toolkit to benefits data, building on Maryland's statewide governance policy? | State and local agency agreement template | Pilot, 2027–2028 |
| 13 | Keeping it running | Who maintains the toolkit, funds it and decides its roadmap after launch? | Stewardship and maintenance plan | Planned |

## How each chapter is built

Each chapter follows the same pattern:

1. **The decision.** What a coalition has to decide, in plain language.
2. **The options.** Common choices, with the trade-offs for privacy, equity and cost.
3. **The template.** The matching section of the machine-readable agreement, filled in for the sample commons.
4. **The check.** What the policy checker enforces, with an example of an allowed and a denied request.
5. **Questions for the community body.** What borrowers, workers or residents should be asked before the rules are final.

## Timeline

- **Chapters 1–3:** drafted with the Beeck Center by November 2027
- **Chapters 4–10:** revised against live pilot agreements through February 2028
- **Chapters 11–13 and publication:** May 2028, alongside Commons Keys v1.0

## License

The second edition will be published under an open license (CC BY 4.0 proposed), confirmed with the Beeck Center and funders.
