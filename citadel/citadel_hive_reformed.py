#!/usr/bin/env python3
"""
Raysnflow / Citadel — Variable Existence Maps + Hive Node Communication
Reformed application layer for Project Juniper / Site 33 node network.

Reverse-conducted from original scope (citadel-system-file.yaml + baseline snapshot).
Formulates variable existence maps and a coherent hive mapping for inter-node communication.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple
from enum import Enum
import hashlib
import time
import json


# ---------------------------------------------------------------------------
# Enums & Core Types (from original scope)
# ---------------------------------------------------------------------------

class Tier(str, Enum):
    DATA = "DATA"
    HOLD = "HOLD"
    DEV_TRACE = "DEV_TRACE"
    USER_REPORTED = "USER_REPORTED"
    SILENT = "SILENT"


class VariableScope(str, Enum):
    SYSTEM = "system"
    COUPLING = "coupling"
    GEO = "geo"
    NODE = "node"
    CONNECTOR = "connector"
    AUTONOMOUS = "autonomous"
    BASELINE = "baseline"


# ---------------------------------------------------------------------------
# Variable Existence Map
# ---------------------------------------------------------------------------

@dataclass
class VariableExistence:
    """Formal existence record for a variable reverse-conducted from original scope."""
    name: str
    scope: VariableScope
    defined_in: List[str] = field(default_factory=list)
    used_in: List[str] = field(default_factory=list)
    type_hint: str = "any"
    unit: Optional[str] = None
    baseline: Any = None
    residual: Optional[float] = None
    threshold: Optional[float] = None
    tier_rule: Optional[str] = None
    dependencies: Set[str] = field(default_factory=set)
    description: str = ""

    def existence_hash(self) -> str:
        payload = f"{self.name}|{self.scope}|{self.baseline}|{self.residual}|{self.threshold}"
        return hashlib.sha256(payload.encode()).hexdigest()[:12]


class VariableExistenceMap:
    """
    Central registry of all variables reverse-conducted from the original Citadel / Raysnflow scope.
    Provides lookup, dependency graph, and existence proofs.
    """

    def __init__(self):
        self.variables: Dict[str, VariableExistence] = {}
        self._load_from_original_scope()

    def _load_from_original_scope(self):
        """Reverse-conduct formatting variables from citadel-system-file.yaml + baseline snapshot."""

        # --- Coupling / RF variables ---
        self.register(VariableExistence(
            name="band_GHz_5",
            scope=VariableScope.COUPLING,
            defined_in=["yaml:coupling_event_loads[kj-map-rf5]"],
            type_hint="tuple[float, float]",
            baseline=(4.8, 5.2),
            residual=0.035,
            description="5 GHz impedance + pulse band"
        ))
        self.register(VariableExistence(
            name="band_GHz_30",
            scope=VariableScope.COUPLING,
            defined_in=["yaml:coupling_event_loads[kj-map-rf30]"],
            type_hint="tuple[float, float]",
            baseline=(29.5, 30.5),
            residual=0.030,
            description="30 GHz layered impedance + propagation band"
        ))
        self.register(VariableExistence(
            name="coherence_min",
            scope=VariableScope.AUTONOMOUS,
            defined_in=["yaml:next_coupling_event", "yaml:autonomous_variants"],
            type_hint="float",
            baseline=0.92,
            threshold=0.92,
            description="Minimum coherence gate for promotion"
        ))
        self.register(VariableExistence(
            name="e_Z_5",
            scope=VariableScope.COUPLING,
            defined_in=["yaml:next_coupling_event.residuals"],
            type_hint="float",
            residual=0.035,
            description="Residual impedance error at 5 GHz"
        ))
        self.register(VariableExistence(
            name="e_Z_30",
            scope=VariableScope.COUPLING,
            defined_in=["yaml:next_coupling_event.residuals"],
            type_hint="float",
            residual=0.030,
            description="Residual impedance error at 30 GHz"
        ))

        # --- Geoconductive ---
        self.register(VariableExistence(
            name="e_sigma",
            scope=VariableScope.GEO,
            defined_in=["yaml:geoconductive_variants[GEO-SHIFT-DATA-001]"],
            type_hint="float",
            residual=0.040,
            threshold=0.040,
            description="Geoconductive conductivity residual"
        ))
        self.register(VariableExistence(
            name="e_alpha",
            scope=VariableScope.GEO,
            defined_in=["yaml:geoconductive_variants"],
            type_hint="float",
            residual=0.040,
            description="Geoconductive alpha residual"
        ))

        # --- Membrane ---
        self.register(VariableExistence(
            name="e_epsilon",
            scope=VariableScope.CONNECTOR,
            defined_in=["yaml:MEMBRANE-POTENTIAL", "yaml:connectors_integration"],
            type_hint="float",
            residual=0.028,
            threshold=0.028,
            description="Membrane permittivity residual"
        ))
        self.register(VariableExistence(
            name="e_V",
            scope=VariableScope.CONNECTOR,
            defined_in=["yaml:MEMBRANE-POTENTIAL"],
            type_hint="float",
            residual=0.032,
            threshold=0.032,
            description="Membrane potential residual"
        ))

        # --- Node development ---
        self.register(VariableExistence(
            name="runtime_h",
            scope=VariableScope.NODE,
            defined_in=["yaml:node_development_variants[epoch-signal-node]"],
            type_hint="float",
            baseline=72,
            threshold=72,
            unit="hours",
            description="Minimum runtime before field gate"
        ))
        self.register(VariableExistence(
            name="packet_loss_pct",
            scope=VariableScope.NODE,
            defined_in=["yaml:node_development_variants"],
            type_hint="float",
            baseline=2,
            threshold=2,
            unit="percent",
            description="Max packet loss for node promotion"
        ))
        self.register(VariableExistence(
            name="heartbeat_s",
            scope=VariableScope.NODE,
            defined_in=["yaml:connectors_integration[node-dev]"],
            type_hint="int",
            baseline=60,
            unit="seconds",
            description="Node heartbeat interval"
        ))

        # --- Baseline corridor / ranking variables ---
        self.register(VariableExistence(
            name="node_spacing_rule",
            scope=VariableScope.BASELINE,
            defined_in=["py:VARIABLE_BASELINE", "py:RANKING_FREEZE"],
            type_hint="tuple[float, float]",
            baseline=(8, 10),
            unit="miles",
            description="Corridor node spacing rule"
        ))
        self.register(VariableExistence(
            name="prototype_node_count",
            scope=VariableScope.BASELINE,
            defined_in=["py:VARIABLE_BASELINE"],
            type_hint="tuple[int, int]",
            baseline=(6, 9),
            description="Expected prototype node count range"
        ))
        self.register(VariableExistence(
            name="node_filter",
            scope=VariableScope.BASELINE,
            defined_in=["py:VARIABLE_BASELINE"],
            type_hint="str",
            baseline="6-out-of-10",
            description="Node acceptance filter ratio"
        ))

        # Cross-dependencies
        self.variables["coherence_min"].dependencies.update(["e_Z_5", "e_Z_30", "e_epsilon", "e_V"])
        self.variables["e_Z_5"].dependencies.add("band_GHz_5")
        self.variables["e_Z_30"].dependencies.add("band_GHz_30")

    def register(self, var: VariableExistence):
        self.variables[var.name] = var

    def get(self, name: str) -> Optional[VariableExistence]:
        return self.variables.get(name)

    def by_scope(self, scope: VariableScope) -> List[VariableExistence]:
        return [v for v in self.variables.values() if v.scope == scope]

    def dependency_graph(self) -> Dict[str, Set[str]]:
        return {name: var.dependencies for name, var in self.variables.items()}

    def existence_proof(self, name: str) -> Optional[Dict]:
        var = self.get(name)
        if not var:
            return None
        return {
            "name": var.name,
            "scope": var.scope.value,
            "hash": var.existence_hash(),
            "defined_in": var.defined_in,
            "baseline": var.baseline,
            "residual": var.residual,
            "threshold": var.threshold,
            "tier_rule": var.tier_rule,
        }

    def to_json(self) -> str:
        data = {
            name: {
                "scope": v.scope.value,
                "defined_in": v.defined_in,
                "type_hint": v.type_hint,
                "baseline": v.baseline,
                "residual": v.residual,
                "threshold": v.threshold,
                "dependencies": list(v.dependencies),
                "hash": v.existence_hash(),
            }
            for name, v in self.variables.items()
        }
        return json.dumps(data, indent=2, default=str)


# ---------------------------------------------------------------------------
# Hive Mapping for Node Communication
# ---------------------------------------------------------------------------

@dataclass
class HiveMessage:
    """Coherent message between nodes in the hive."""
    sender_id: str
    receiver_id: Optional[str]  # None = broadcast
    topic: str
    payload: Dict[str, Any]
    coherence: float
    timestamp: float = field(default_factory=time.time)
    signature: str = ""

    def __post_init__(self):
        if not self.signature:
            self.signature = hashlib.sha256(
                f"{self.sender_id}|{self.topic}|{self.timestamp}|{json.dumps(self.payload, sort_keys=True)}".encode()
            ).hexdigest()[:16]


@dataclass
class HiveNode:
    """A single node in the Raysnflow hive (epoch-signal-node style)."""
    node_id: str
    position_mile: float
    tier: Tier = Tier.DEV_TRACE
    variables: Dict[str, Any] = field(default_factory=dict)
    inbox: List[HiveMessage] = field(default_factory=list)
    neighbors: Set[str] = field(default_factory=set)
    last_heartbeat: float = field(default_factory=time.time)
    runtime_h: float = 0.0

    def heartbeat(self):
        self.last_heartbeat = time.time()

    def receive(self, msg: HiveMessage):
        if msg.receiver_id is None or msg.receiver_id == self.node_id:
            self.inbox.append(msg)

    def process_inbox(self, var_map: VariableExistenceMap) -> List[Dict]:
        """Process received messages and apply coherence gating."""
        results = []
        for msg in self.inbox:
            # Coherence gate from original scope
            coherence_min = var_map.get("coherence_min")
            min_coh = coherence_min.baseline if coherence_min else 0.92
            if msg.coherence < min_coh:
                results.append({"status": "HOLD", "reason": "coherence_below_gate", "msg_sig": msg.signature})
                continue
            # Apply payload to local variables if valid
            for k, v in msg.payload.items():
                if var_map.get(k):
                    self.variables[k] = v
            results.append({"status": "ACCEPTED", "topic": msg.topic, "msg_sig": msg.signature})
        self.inbox.clear()
        return results


class HiveMapping:
    """
    Coherent hive mapping formulation for communication between nodes.
    Nodes form a spatial hive along the corridor (8-10 mile spacing).
    Supports heartbeat, residual exchange, coherence-gated promotion, and broadcast.
    """

    def __init__(self, var_map: VariableExistenceMap):
        self.var_map = var_map
        self.nodes: Dict[str, HiveNode] = {}
        self.message_log: List[HiveMessage] = []

    def add_node(self, node_id: str, position_mile: float, tier: Tier = Tier.DEV_TRACE) -> HiveNode:
        node = HiveNode(node_id=node_id, position_mile=position_mile, tier=tier)
        self.nodes[node_id] = node
        self._rebuild_neighbors()
        return node

    def _rebuild_neighbors(self):
        """Rebuild neighbor graph based on 8-10 mile spacing rule."""
        spacing = self.var_map.get("node_spacing_rule")
        min_sp, max_sp = spacing.baseline if spacing else (8, 10)
        for nid, node in self.nodes.items():
            node.neighbors.clear()
            for other_id, other in self.nodes.items():
                if nid == other_id:
                    continue
                dist = abs(node.position_mile - other.position_mile)
                if min_sp <= dist <= max_sp:
                    node.neighbors.add(other_id)

    def send(self, sender_id: str, topic: str, payload: Dict[str, Any],
             receiver_id: Optional[str] = None, coherence: float = 0.95) -> HiveMessage:
        """Send a coherent message. receiver_id=None broadcasts to neighbors."""
        if sender_id not in self.nodes:
            raise ValueError(f"Unknown sender node: {sender_id}")

        msg = HiveMessage(
            sender_id=sender_id,
            receiver_id=receiver_id,
            topic=topic,
            payload=payload,
            coherence=coherence,
        )
        self.message_log.append(msg)

        targets = [receiver_id] if receiver_id else list(self.nodes[sender_id].neighbors)
        for tid in targets:
            if tid in self.nodes:
                self.nodes[tid].receive(msg)
        return msg

    def heartbeat_round(self):
        """All nodes emit heartbeat; used for runtime tracking and packet-loss simulation."""
        for node in self.nodes.values():
            node.heartbeat()
            node.runtime_h += 1 / 60.0  # approximate if called once per minute
            self.send(
                sender_id=node.node_id,
                topic="heartbeat",
                payload={"runtime_h": node.runtime_h, "tier": node.tier.value},
                coherence=0.98,
            )

    def exchange_residuals(self, source_id: str, residuals: Dict[str, float]):
        """Exchange residual values (e_Z, e_sigma, etc.) under coherence gate."""
        self.send(
            sender_id=source_id,
            topic="residual_exchange",
            payload=residuals,
            coherence=0.94,
        )

    def status_report(self) -> Dict[str, Any]:
        return {
            "node_count": len(self.nodes),
            "nodes": {
                nid: {
                    "position_mile": n.position_mile,
                    "tier": n.tier.value,
                    "neighbors": list(n.neighbors),
                    "runtime_h": round(n.runtime_h, 2),
                    "local_vars": list(n.variables.keys()),
                }
                for nid, n in self.nodes.items()
            },
            "total_messages": len(self.message_log),
        }


# ---------------------------------------------------------------------------
# Reformed Application Entry
# ---------------------------------------------------------------------------

def reform_application():
    """
    Reform the current application around variable existence maps + hive mapping.
    """
    print("=== Raysnflow Citadel — Reformed Application ===")
    print("Variable Existence Map + Hive Node Communication\n")

    # 1. Build existence map from original scope
    var_map = VariableExistenceMap()
    print(f"Loaded {len(var_map.variables)} variables from original scope.")
    print("Existence proof for coherence_min:")
    print(json.dumps(var_map.existence_proof("coherence_min"), indent=2))
    print()

    # 2. Instantiate hive
    hive = HiveMapping(var_map)

    # 3. Place prototype nodes along corridor (example positions)
    positions = [0.0, 8.5, 17.2, 26.0, 34.8, 43.5]  # within 8-10 mile rule
    for i, pos in enumerate(positions, 1):
        hive.add_node(f"NODE-{i:02d}", position_mile=pos, tier=Tier.DEV_TRACE)

    print(f"Hive initialized with {len(hive.nodes)} nodes.")
    print("Neighbor graph (spacing rule enforced):")
    for nid, n in hive.nodes.items():
        print(f"  {nid} @ {n.position_mile} mi → neighbors: {sorted(n.neighbors)}")

    # 4. Demonstrate communication
    hive.exchange_residuals("NODE-01", {"e_Z_5": 0.032, "e_sigma": 0.038, "coherence_min": 0.93})
    hive.heartbeat_round()

    # Process inbox on a receiving node
    results = hive.nodes["NODE-02"].process_inbox(var_map)
    print("\nNODE-02 inbox processing results:")
    for r in results:
        print(f"  {r}")

    print("\n=== Hive Status ===")
    print(json.dumps(hive.status_report(), indent=2))

    # Export maps
    with open("/workspace/artifacts/variable_existence_map.json", "w") as f:
        f.write(var_map.to_json())
    print("\nVariable existence map written to variable_existence_map.json")

    return var_map, hive


if __name__ == "__main__":
    reform_application()
