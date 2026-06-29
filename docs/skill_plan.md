# Agent Skill Plan

The agent skill should stay thin.

It should:

- accept structured nodule case JSON,
- call the deterministic `nodule_integral` core,
- return JSON plus a short audit report,
- flag missing evidence,
- refuse to diagnose or invent missing fields.

It should not:

- contain its own model logic,
- parse radiology free text in v1,
- output malignancy probability,
- output treatment instructions.

Proposed skill name:

`nodule-integral-router`

