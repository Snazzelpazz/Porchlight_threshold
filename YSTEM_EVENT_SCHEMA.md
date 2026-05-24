# YSTEM Event Schema v1.0
## The Treaty: JS YSTEM ↔ Python SovereignRuntime

---

## Overview

Every event that flows between JS YSTEM and Python SovereignRuntime must conform to this schema.

This is not transport—it's semantic contract.

---

## Canonical Event Shape

```json
{
  "eventId": "evt_<uuid>",
  "timestamp": "2026-05-24T14:32:00.000Z",
  "eventType": "action|checkpoint|drift|verdict|violation|rollback|cordon",
  "source": "ystem|runtime|scout|marshal|wrangler|tribunal|observatory",
  "origin": "js|python",
  
  "self": {
    "seed": "string (identity anchor)",
    "karma": "neutral|corrupted|elevated (purity score)"
  },
  
  "system": {
    "friction": "number (0-1, operational resistance)",
    "cordon": "boolean (writes restricted?)",
    "checkpoint": "string | null (last safe state id)"
  },
  
  "society": {
    "love": "number (0-1, trust aggregation)",
    "bridge": "string | null (active relay id)"
  },
  
  "action": {
    "name": "string (semantic identifier)",
    "requiredPrivilege": "number (0-4, PrivilegeLevel)",
    "requiredCapabilities": ["string"],
    "tags": ["string"]
  },
  
  "payload": {
    "data": "any (the actual work)",
    "metadata": {
      "circuitId": "string",
      "pathId": "string | null",
      "lineageParent": "string | null"
    }
  },
  
  "context": {
    "privilege": "number (0-4)",
    "identity": {
      "id": "string",
      "roles": ["string"],
      "trustScore": "number (0-1)"
    },
    "signature": "YSTEMSEMANTICPAYLOAD (literal constant)"
  },
  
  "governance": {
    "marshal": {
      "decision": "allow|deny",
      "reason": "string"
    },
    "wrangler": {
      "valid": "boolean",
      "issues": ["string"]
    },
    "scout": {
      "anomalyScore": "number (0-1)",
      "window": ["number"]
    }
  },
  
  "decision": {
    "verdict": "accept|reject|cordon|rollback",
    "reason": "string",
    "checkpointId": "string | null",
    "sanctions": ["string"]
  }
}
```

---

## Field Semantics

### Root Level

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `eventId` | string | yes | Globally unique event identifier. Format: `evt_<uuid>`. Immutable. |
| `timestamp` | ISO 8601 | yes | When the event was created (UTC). Auditable. |
| `eventType` | enum | yes | Classifies the event's role in the system. |
| `source` | enum | yes | Which agent generated this event. |
| `origin` | enum | yes | Which runtime (js or python) emitted it. |

### The Three Universal Terms

#### `self`
- **`seed`**: Identity anchor. What is this actor fundamentally?
- **`karma`**: Purity score. Can this identity be trusted with high-privilege actions?
  - `neutral` = no history
  - `corrupted` = violation history present (Marshal penalizes privilege)
  - `elevated` = consistent success (future: privilege boost)

#### `system`
- **`friction`**: How much operational drag? (0 = smooth, 1 = stuck)
- **`cordon`**: Is the system in read-only mode? (true = writes blocked)
- **`checkpoint`**: Last safe state ID (for rollback reference)

#### `society`
- **`love`**: Trust aggregation (0 = nobody trusts anything, 1 = full consensus)
- **`bridge`**: Active relay node (which SovereignRuntime instance is coordinating?)

### Action

Describes the semantic intent and requirements.

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `name` | string | yes | Semantic identifier (e.g., `tai-fu::realm-engine-v5`) |
| `requiredPrivilege` | number | yes | Minimum privilege level (0-4, maps to PrivilegeLevel enum) |
| `requiredCapabilities` | array | no | List of capabilities the identity must possess |
| `tags` | array | no | Classification tags (e.g., `["write", "high-risk"]`) |

### Payload

The actual data being transported.

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `data` | any | yes | The semantic payload (tool params, state delta, etc.) |
| `metadata` | object | yes | Execution context |
| `metadata.circuitId` | string | yes | Which circuit loop is this part of? |
| `metadata.pathId` | string | no | If part of a fractured path, which one? |
| `metadata.lineageParent` | string | no | Parent event ID (for causality tracking) |

### Context

Runtime and identity information.

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `privilege` | number | yes | Actual privilege granted (0-4) |
| `identity.id` | string | yes | WHO is doing this? |
| `identity.roles` | array | yes | What roles do they have? |
| `identity.trustScore` | number | yes | Current trust score (0-1) |
| `signature` | string | yes | Must be literal `"YSTEMSEMANTICPAYLOAD"` (tamper check) |

### Governance

Records of what the POSSE agents decided.

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `marshal.decision` | enum | yes | Did Marshal permit this? |
| `marshal.reason` | string | yes | Why or why not? |
| `wrangler.valid` | boolean | yes | Did payload schema check pass? |
| `wrangler.issues` | array | no | List of schema violations (if any) |
| `scout.anomalyScore` | number | yes | Current drift signal |
| `scout.window` | array | yes | Last N anomaly readings |

### Decision

The final verdict and any remedial action.

| Field | Type | Required | Meaning |
|-------|------|----------|---------|
| `verdict` | enum | yes | accept \| reject \| cordon \| rollback |
| `reason` | string | yes | Why this verdict? |
| `checkpointId` | string | no | If rollback, which checkpoint to restore? |
| `sanctions` | array | no | If reject, what sanctions apply? |

---

## Event Type Taxonomy

### `action`
- Emitted by: Python SovereignRuntime (tool invocation) or JS YSTEM (decision gate)
- Meaning: A semantic action is being requested or permitted
- Example: Calling `tai-fu::realm-engine-v5` with specific parameters

### `checkpoint`
- Emitted by: YSTEM or SovereignRuntime (pre-event safety capture)
- Meaning: A safe state snapshot has been recorded
- Reason: "pre_event" | "pre_cordon" | "pre_rollback" | "auto"

### `drift`
- Emitted by: Scout (Observatory in Python, Scout in JS)
- Meaning: Anomaly score computed; system health assessed
- Contains: anomalyScore, window, consensus_level, recommendation

### `verdict`
- Emitted by: YSTEM (after execGate)
- Meaning: Marshal, Wrangler, Scout have rendered judgment
- Contains: Full governance snapshot

### `violation`
- Emitted by: Tribunal (Python) or Marshal (JS)
- Meaning: An authorization check failed; identity may be penalized
- Contains: violation reason, severity, identity, action attempted

### `rollback`
- Emitted by: YSTEM (triggered by high drift)
- Meaning: System state restored to last safe checkpoint
- Contains: checkpointId, reason, what was lost

### `cordon`
- Emitted by: YSTEM (triggered by moderate drift)
- Meaning: Write operations are now restricted
- Contains: reason (e.g., "high_anomaly")

---

## Invariants (Non-Negotiable)

1. **Every event must have `eventId`, `timestamp`, `eventType`, `source`, `origin`**
   - Missing any of these = malformed, reject at parse time

2. **`self`, `system`, `society` are always present**
   - Even if empty, the structure must exist
   - Signals that the event respects the Three Terms

3. **`context.signature` must be literal `"YSTEMSEMANTICPAYLOAD"`**
   - Wrangler checks this; if absent or wrong, immediate reject
   - Tamper-evident marker

4. **`governance` and `decision` fields are mutually informing**
   - If `governance.marshal.decision == "deny"`, then `decision.verdict != "accept"`
   - Consistency check; if violated, log anomaly

5. **`timestamp` is immutable after emission**
   - Prevents retroactive falsification of event ordering

6. **`lineageParent` creates an acyclic DAG**
   - Event A → Event B → Event C (no cycles)
   - Tracks causality across runtime boundaries

---

## Examples

### Example 1: Python → JS (Tool Invocation)

```json
{
  "eventId": "evt_a1b2c3d4",
  "timestamp": "2026-05-24T14:32:00.123Z",
  "eventType": "action",
  "source": "arsenal",
  "origin": "python",
  
  "self": {
    "seed": "identity::user-42",
    "karma": "neutral"
  },
  
  "system": {
    "friction": 0.3,
    "cordon": false,
    "checkpoint": "ckpt_prev_state"
  },
  
  "society": {
    "love": 0.8,
    "bridge": "runtime_main"
  },
  
  "action": {
    "name": "tai-fu::realm-engine-v5",
    "requiredPrivilege": 2,
    "requiredCapabilities": ["compute", "network"],
    "tags": ["write", "computational"]
  },
  
  "payload": {
    "data": {
      "operation": "transform",
      "target": "state_vector",
      "parameters": {...}
    },
    "metadata": {
      "circuitId": "main_loop",
      "pathId": null,
      "lineageParent": null
    }
  },
  
  "context": {
    "privilege": 2,
    "identity": {
      "id": "identity::user-42",
      "roles": ["operator", "analyst"],
      "trustScore": 0.95
    },
    "signature": "YSTEMSEMANTICPAYLOAD"
  },
  
  "governance": {
    "marshal": { "decision": "allow", "reason": "Privilege sufficient, no karma penalty" },
    "wrangler": { "valid": true, "issues": [] },
    "scout": { "anomalyScore": 0.15, "window": [0.1, 0.2, 0.15] }
  },
  
  "decision": {
    "verdict": "accept",
    "reason": "All gates passed",
    "checkpointId": null,
    "sanctions": []
  }
}
```

### Example 2: JS → Python (Cordon Signal)

```json
{
  "eventId": "evt_cordon_01",
  "timestamp": "2026-05-24T14:32:45.500Z",
  "eventType": "cordon",
  "source": "scout",
  "origin": "js",
  
  "self": {
    "seed": "ystem::main_organism",
    "karma": "neutral"
  },
  
  "system": {
    "friction": 0.72,
    "cordon": true,
    "checkpoint": "ckpt_pre_cordon"
  },
  
  "society": {
    "love": 0.55,
    "bridge": "runtime_main"
  },
  
  "action": {
    "name": "cordon_restrict",
    "requiredPrivilege": 3,
    "requiredCapabilities": [],
    "tags": ["system", "protective"]
  },
  
  "payload": {
    "data": {
      "reason": "high_anomaly_score",
      "threshold_crossed": 0.65,
      "current_score": 0.71
    },
    "metadata": {
      "circuitId": "main_loop",
      "pathId": null,
      "lineageParent": "evt_drift_03"
    }
  },
  
  "context": {
    "privilege": 4,
    "identity": {
      "id": "ystem::system",
      "roles": ["system_agent"],
      "trustScore": 1.0
    },
    "signature": "YSTEMSEMANTICPAYLOAD"
  },
  
  "governance": {
    "marshal": { "decision": "allow", "reason": "System privilege always granted" },
    "wrangler": { "valid": true, "issues": [] },
    "scout": { "anomalyScore": 0.71, "window": [0.4, 0.55, 0.63, 0.67, 0.71] }
  },
  
  "decision": {
    "verdict": "cordon",
    "reason": "Anomaly crossed threshold; writes restricted until recovery",
    "checkpointId": "ckpt_pre_cordon",
    "sanctions": []
  }
}
```

### Example 3: Rollback (Either Runtime)

```json
{
  "eventId": "evt_rollback_critical",
  "timestamp": "2026-05-24T14:33:12.000Z",
  "eventType": "rollback",
  "source": "ystem",
  "origin": "js",
  
  "self": {
    "seed": "ystem::organism",
    "karma": "neutral"
  },
  
  "system": {
    "friction": 0.95,
    "cordon": true,
    "checkpoint": "ckpt_safe_state"
  },
  
  "society": {
    "love": 0.2,
    "bridge": null
  },
  
  "action": {
    "name": "rollback_to_checkpoint",
    "requiredPrivilege": 4,
    "requiredCapabilities": [],
    "tags": ["recovery", "critical"]
  },
  
  "payload": {
    "data": {
      "checkpointId": "ckpt_safe_state",
      "reason": "critical_anomaly",
      "anomalyScore": 0.89,
      "threshold": 0.85
    },
    "metadata": {
      "circuitId": "main_loop",
      "pathId": null,
      "lineageParent": "evt_drift_05"
    }
  },
  
  "context": {
    "privilege": 4,
    "identity": {
      "id": "ystem::system",
      "roles": ["system_agent"],
      "trustScore": 1.0
    },
    "signature": "YSTEMSEMANTICPAYLOAD"
  },
  
  "governance": {
    "marshal": { "decision": "allow", "reason": "System privilege; emergency override" },
    "wrangler": { "valid": true, "issues": [] },
    "scout": { "anomalyScore": 0.89, "window": [0.7, 0.75, 0.81, 0.87, 0.89] }
  },
  
  "decision": {
    "verdict": "rollback",
    "reason": "Critical anomaly threshold exceeded; restoring to last known good state",
    "checkpointId": "ckpt_safe_state",
    "sanctions": []
  }
}
```

---

## Validation Rules (Parser-Level)

When consuming an event (in either runtime):

1. **Parse the JSON strictly** — reject if malformed
2. **Check required fields** — eventId, timestamp, eventType, source, origin
3. **Validate enums** — eventType and source must be in the taxonomy
4. **Verify signature** — context.signature must be `"YSTEMSEMANTICPAYLOAD"`
5. **Check Three Terms** — self, system, society must all be objects (can be empty)
6. **Verify timestamps** — must be valid ISO 8601 and not in the future
7. **Check consistency** — governance decisions must align with final verdict
8. **Validate lineage** — if lineageParent exists, parent must be findable in history

---

## Next Steps

1. **Python side**: Build an event emitter that produces this schema
2. **JS side**: Build a consumer that parses and acts on this schema
3. **Bridge**: HTTP or WebSocket transport (mechanical; schema is the hard part)
4. **Orchestration**: Wire Python → JS → Python feedback loop

---

## Version History

- **v1.0** (2026-05-24): Initial canonical schema. Three Terms first, POSSE envelope.
