"""
event_emitter.py — Python EventEmitter for YSTEM Event Schema v1.0

Transforms SovereignRuntime operations into canonical YSTEM events.
Every event conforms to YSTEMEVENTSCHEMA and can be consumed by JS YSTEM.

Usage:
    emitter = EventEmitter()
    event = emitter.emit_action(
        name="tool_invocation",
        identity=my_identity,
        action_name="tai-fu::realm-engine-v5",
        payload_data={...},
        runtime_state=sovereign_runtime.state
    )
    # event is now YSTEMEVENTSCHEMA-compliant
    # send to JS YSTEM via HTTP/WS
"""

from __future__ import annotations
import uuid
import time
from typing import Optional, Any, List, Dict
from dataclasses import dataclass, asdict
from datetime import datetime

# ── Canonical Event Schema Types ─────────────────────────────────────────────

@dataclass
class SelfTerm:
    """SELF — Identity anchor + purity (karma)"""
    seed: Optional[str] = None
    karma: Optional[str] = None  # neutral | corrupted | elevated


@dataclass
class SystemTerm:
    """SYSTEM — Operational state (friction, cordon)"""
    friction: Any = None  # float 0-1 or semantic description
    fail: Optional[bool] = None


@dataclass
class SocietyTerm:
    """SOCIETY — Trust + bridge"""
    love: Any = None  # float 0-1 or semantic aggregation
    bridge: Any = None  # relay ID or null


@dataclass
class ActionSpec:
    """Action specification (semantic intent)"""
    name: str
    requiredPrivilege: int = 0
    capabilities: List[str] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []
        if self.metadata is None:
            self.metadata = {}


@dataclass
class PayloadContent:
    """Canonical payload with Three Universal Terms"""
    signature: str = "YSTEMSEMANTICPAYLOAD"
    self: Optional[SelfTerm] = None
    system: Optional[SystemTerm] = None
    society: Optional[SocietyTerm] = None
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.self is None:
            self.self = SelfTerm()
        if self.system is None:
            self.system = SystemTerm()
        if self.society is None:
            self.society = SocietyTerm()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class Identity:
    """Identity context (Marshal's jurisdiction)"""
    id: str
    roles: List[str]
    trust: float = 1.0


@dataclass
class ContextContent:
    """Execution context (identity, privilege, lineage)"""
    identity: Identity
    privilege: int
    origin: str = "python"  # python | js
    lineage: List[str] = None  # parent event IDs

    def __post_init__(self):
        if self.lineage is None:
            self.lineage = []


@dataclass
class RuntimeSnapshot:
    """Bridge back to SovereignRuntime state (Scout, cordon, checkpoint)"""
    drift: float = 0.0
    cordon: bool = False
    checkpoint: Optional[str] = None


@dataclass
class CanonicalEvent:
    """The complete YSTEMEVENTSCHEMA v1.0 event"""
    event_id: str
    timestamp: int  # unix milliseconds
    action: ActionSpec
    payload: PayloadContent
    context: ContextContent
    runtime: RuntimeSnapshot

    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dict"""
        return {
            "event_id": self.event_id,
            "timestamp": self.timestamp,
            "action": {
                "name": self.action.name,
                "requiredPrivilege": self.action.requiredPrivilege,
                "capabilities": self.action.capabilities,
                "metadata": self.action.metadata,
            },
            "payload": {
                "signature": self.payload.signature,
                "self": {
                    "seed": self.payload.self.seed,
                    "karma": self.payload.self.karma,
                },
                "system": {
                    "friction": self.payload.system.friction,
                    "fail": self.payload.system.fail,
                },
                "society": {
                    "love": self.payload.society.love,
                    "bridge": self.payload.society.bridge,
                },
                "metadata": self.payload.metadata,
            },
            "context": {
                "identity": {
                    "id": self.context.identity.id,
                    "roles": self.context.identity.roles,
                    "trust": self.context.identity.trust,
                },
                "privilege": self.context.privilege,
                "origin": self.context.origin,
                "lineage": self.context.lineage,
            },
            "runtime": {
                "drift": self.runtime.drift,
                "cordon": self.runtime.cordon,
                "checkpoint": self.runtime.checkpoint,
            },
        }


# ── EventEmitter ─────────────────────────────────────────────────────────────

class EventEmitter:
    """
    Transforms SovereignRuntime operations into canonical YSTEM events.
    
    Every method returns a CanonicalEvent that conforms to YSTEMEVENTSCHEMA v1.0.
    """

    def __init__(self):
        self.event_history: List[CanonicalEvent] = []
        self._lineage_chain: Dict[str, List[str]] = {}

    def _make_event_id(self) -> str:
        """Generate a canonical event ID"""
        return f"evt_{uuid.uuid4().hex[:12]}"

    def _now_ms(self) -> int:
        """Current time in milliseconds"""
        return int(time.time() * 1000)

    def _track_lineage(self, event_id: str, parent_id: Optional[str] = None):
        """Track parent-child relationship for causality"""
        if parent_id:
            self._lineage_chain.setdefault(parent_id, []).append(event_id)
        else:
            self._lineage_chain[event_id] = []

    # ── Public API: Emit semantic operations ──────────────────────────────

    def emit_action(
        self,
        action_name: str,
        identity: Identity,
        self_term: Optional[SelfTerm] = None,
        system_term: Optional[SystemTerm] = None,
        society_term: Optional[SocietyTerm] = None,
        payload_metadata: Optional[Dict[str, Any]] = None,
        required_privilege: int = 0,
        required_capabilities: Optional[List[str]] = None,
        runtime_state: Optional[Dict[str, Any]] = None,
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit an ACTION event (tool invocation, semantic operation).
        
        Args:
            action_name: Semantic identifier (e.g., "tai-fu::realm-engine-v5")
            identity: Identity performing the action
            self_term: SELF term (seed, karma)
            system_term: SYSTEM term (friction, fail flag)
            society_term: SOCIETY term (love, bridge)
            payload_metadata: Additional metadata
            required_privilege: Privilege level required
            required_capabilities: Capabilities required
            runtime_state: Current SovereignRuntime state snapshot
            parent_event_id: Parent event (for lineage)
        
        Returns:
            CanonicalEvent conforming to YSTEMEVENTSCHEMA v1.0
        """
        event_id = self._make_event_id()
        
        if self_term is None:
            self_term = SelfTerm()
        if system_term is None:
            system_term = SystemTerm()
        if society_term is None:
            society_term = SocietyTerm()
        if payload_metadata is None:
            payload_metadata = {}
        if required_capabilities is None:
            required_capabilities = []
        if runtime_state is None:
            runtime_state = {}
        
        # Build canonical event
        event = CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name=action_name,
                requiredPrivilege=required_privilege,
                capabilities=required_capabilities,
            ),
            payload=PayloadContent(
                self=self_term,
                system=system_term,
                society=society_term,
                metadata=payload_metadata,
            ),
            context=ContextContent(
                identity=identity,
                privilege=required_privilege,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(
                drift=runtime_state.get("drift_score", 0.0),
                cordon=runtime_state.get("cordon", False),
                checkpoint=runtime_state.get("checkpoint", None),
            ),
        )
        
        self.event_history.append(event)
        self._track_lineage(event_id, parent_event_id)
        return event

    def emit_drift(
        self,
        drift_score: float,
        consensus_level: str,
        identity: Identity,
        context_delta: Optional[Dict[str, Any]] = None,
        recommendation: str = "Monitor",
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit a DRIFT event (Scout detected anomaly).
        
        Args:
            drift_score: Anomaly score (0-1)
            consensus_level: "emerging" | "stable" | "high_confidence"
            identity: Identity of the observer (usually SYSTEM)
            context_delta: Observation details
            recommendation: Remedial action recommendation
            parent_event_id: Parent event
        
        Returns:
            CanonicalEvent with runtime.drift populated
        """
        event_id = self._make_event_id()
        
        return CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name="scout::drift_detection",
                requiredPrivilege=3,
            ),
            payload=PayloadContent(
                system=SystemTerm(friction=drift_score),
                metadata={
                    "consensus_level": consensus_level,
                    "recommendation": recommendation,
                    "context_delta": context_delta or {},
                },
            ),
            context=ContextContent(
                identity=identity,
                privilege=3,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(
                drift=drift_score,
                cordon=drift_score > 0.6,
                checkpoint=None,
            ),
        )

    def emit_violation(
        self,
        action_attempted: str,
        identity: Identity,
        reason: str,
        severity: str = "medium",
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit a VIOLATION event (authorization failure).
        
        Args:
            action_attempted: What was the failed action?
            identity: Identity that violated policy
            reason: Why was it denied?
            severity: "low" | "medium" | "high"
            parent_event_id: Parent event
        
        Returns:
            CanonicalEvent with action as denial
        """
        event_id = self._make_event_id()
        
        # Mark identity karma as corrupted if severity is high
        karma = "corrupted" if severity == "high" else "neutral"
        
        return CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name="tribunal::violation_recorded",
                requiredPrivilege=2,
                metadata={"severity": severity},
            ),
            payload=PayloadContent(
                self=SelfTerm(karma=karma),
                metadata={
                    "action_attempted": action_attempted,
                    "reason": reason,
                    "severity": severity,
                },
            ),
            context=ContextContent(
                identity=identity,
                privilege=0,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(drift=0.5 if severity == "high" else 0.2),
        )

    def emit_cordon(
        self,
        reason: str,
        identity: Identity,
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit a CORDON event (restricting writes).
        
        Args:
            reason: Why is cordon being triggered?
            identity: System identity
            parent_event_id: Parent event
        
        Returns:
            CanonicalEvent with runtime.cordon=True
        """
        event_id = self._make_event_id()
        
        return CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name="ystem::cordon_activate",
                requiredPrivilege=4,
            ),
            payload=PayloadContent(
                system=SystemTerm(friction=0.7),
                metadata={"reason": reason},
            ),
            context=ContextContent(
                identity=identity,
                privilege=4,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(
                drift=0.65,
                cordon=True,
                checkpoint=None,
            ),
        )

    def emit_rollback(
        self,
        checkpoint_id: str,
        reason: str,
        identity: Identity,
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit a ROLLBACK event (restoring to checkpoint).
        
        Args:
            checkpoint_id: Which checkpoint to restore?
            reason: Why rollback?
            identity: System identity
            parent_event_id: Parent event
        
        Returns:
            CanonicalEvent with runtime.checkpoint populated
        """
        event_id = self._make_event_id()
        
        return CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name="ystem::rollback_restore",
                requiredPrivilege=4,
            ),
            payload=PayloadContent(
                system=SystemTerm(friction=0.95),
                metadata={"reason": reason, "checkpoint_id": checkpoint_id},
            ),
            context=ContextContent(
                identity=identity,
                privilege=4,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(
                drift=0.85,
                cordon=True,
                checkpoint=checkpoint_id,
            ),
        )

    def emit_checkpoint(
        self,
        checkpoint_id: str,
        reason: str,
        identity: Identity,
        state_snapshot: Optional[Dict[str, Any]] = None,
        parent_event_id: Optional[str] = None,
    ) -> CanonicalEvent:
        """
        Emit a CHECKPOINT event (safe state captured).
        
        Args:
            checkpoint_id: ID of checkpoint
            reason: Why checkpoint? ("pre_event" | "pre_cordon" | "pre_rollback")
            identity: System identity
            state_snapshot: Runtime state at checkpoint
            parent_event_id: Parent event
        
        Returns:
            CanonicalEvent recording the checkpoint
        """
        event_id = self._make_event_id()
        
        return CanonicalEvent(
            event_id=event_id,
            timestamp=self._now_ms(),
            action=ActionSpec(
                name="ystem::checkpoint_recorded",
                requiredPrivilege=3,
                metadata={"reason": reason},
            ),
            payload=PayloadContent(
                metadata={
                    "checkpoint_id": checkpoint_id,
                    "state_size": len(state_snapshot or {}),
                },
            ),
            context=ContextContent(
                identity=identity,
                privilege=3,
                origin="python",
                lineage=[parent_event_id] if parent_event_id else [],
            ),
            runtime=RuntimeSnapshot(
                drift=0.0,
                cordon=False,
                checkpoint=checkpoint_id,
            ),
        )

    # ── History & Query ──────────────────────────────────────────────────

    def get_event_by_id(self, event_id: str) -> Optional[CanonicalEvent]:
        """Look up event by ID"""
        return next((e for e in self.event_history if e.event_id == event_id), None)

    def get_lineage(self, event_id: str) -> List[str]:
        """Get all child events from a given event"""
        return self._lineage_chain.get(event_id, [])

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent events as JSON-serializable dicts"""
        return [e.to_dict() for e in self.event_history[-limit:]]

    def status(self) -> Dict[str, Any]:
        """Return emitter status"""
        return {
            "events_emitted": len(self.event_history),
            "lineage_roots": len(self._lineage_chain),
            "last_event": self.event_history[-1].event_id if self.event_history else None,
        }
