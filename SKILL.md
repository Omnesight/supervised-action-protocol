---
name: supervised-action-protocol
description: Implement, validate, and test Omnesight's Supervised Action Protocol (SAP v1.0.0) using `sap_verifier.py` and `schemas/action.schema.json`. Use when defining custom industrial or financial safety axioms, verifying entity grounding against raw telemetry, validating SHA-256 provenance proofs, or handling `SUPERVISED_APPROVAL_MANDATED` escalations before ERP write-backs.
---

# Supervised Action Protocol (SAP v1.0.0) Integration Guide

Use this skill when validating agentic or automated enterprise write-backs against the SAP state machine, JSON Schema (`schemas/action.schema.json`), and deterministic reference verifier (`sap_verifier.py`).

## 1. Non-Negotiable Protocol Rules

Never bypass SAP governance before executing ERP, banking, or SCADA write-backs:
1. **Valid `action_id` format:** Must match `^ACT-[A-Z0-9]{5,12}$`.
2. **Boundary-safe entity grounding:** `target_entity_id` must appear in `source_telemetry` as a complete boundary-delimited identifier (not a substring inside another token — enforced via lookaround regex in `sap_verifier.py`).
3. **Human Escalation Thresholds (`SAPVerifier`):**
   - `MAX_AUTONOMOUS_USD = 10_000.0`: any action with `financial_impact_usd > 10_000.0` triggers `SUPERVISED_APPROVAL_MANDATED` (human cryptographic sign-off required).
   - `MIN_CONFIDENCE = 0.92`: actions below threshold cannot auto-commit.
4. **Cryptographic Provenance & Rollback:** Every verification emits a 64-char hex `proof_sha256` (`^[a-f0-9]{64}$`) binding telemetry, policy checks, and target identity; state machine supports `COMMITTED -> REVERTED` compensating rollbacks.

## 2. Valid `action_type`, `target_system`, and `state` Enums (`schemas/action.schema.json`)

- `protocol_version`: `"1.0.0"`
- `action_type`: `ERP_LEDGER_WRITE`, `PURCHASE_ORDER_CORRECTION`, `FREIGHT_DISPATCH_REROUTE`, `INVENTORY_ALLOCATION_REBALANCE`, `SUPPLIER_SLA_PENALTY_NOTICE`, `GRID_THERMAL_CONTAINMENT`, `PIPELINE_VALVE_ACTUATION`
- `target_system`: `SAP_S4HANA`, `ORACLE_NETSUITE`, `MICROSOFT_DYNAMICS`, `CUSTOM_SCADA`, `OMNESIGHT_SOVEREIGN_GRID`
- `state`: `PROPOSED`, `VALIDATING`, `SUPERVISED_APPROVAL_MANDATED`, `APPROVED`, `COMMITTED`, `REVERTED`

## 3. Custom Axiom Registration & Verification (`sap_verifier.py`)

```python
from sap_verifier import AxiomRule, verify_action_payload

custom_rule = AxiomRule(
    name="AXIOM_LINE_AMPACITY",
    description="Conductor current must stay below rated ampacity.",
    predicate=lambda p: float(p.get("current_amps", 0.0)) <= float(p.get("rated_amps", 800.0)),
)

report = verify_action_payload(
    action_payload,
    source_telemetry,
    extra_axioms=[custom_rule],
)

if not report.is_valid or not report.sat_verified:
    raise RuntimeError(f"SAP blocked write-back: {report.violations}")
if report.requires_human_escalation:
    # Route to human supervisor approval queue before ERP commit
    print("Escalated:", report.state, report.proof_sha256)
```

## 4. Running Reference Tests

Run the local test suite after adding axioms or updating schema checks:

```bash
pytest -q
```
