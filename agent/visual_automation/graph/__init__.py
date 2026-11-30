"""Phase 6 State Graph & ``goto_state`` subpackage (graph model, Dijkstra pathfinding, navigator).

Layering: depends on ``core`` / ``adapters`` / ``vision`` / ``execution`` / ``recording`` only.
"""

from .navigator import (
    NavigationEvent,
    NavigationResult,
    RecoveryEvent,
    StateNavigator,
    TransitionExecutionRecord,
)
from .state_graph import (
    MAX_GRAPH_JSON_BYTES,
    GraphPath,
    GraphTransition,
    PathPlan,
    StateGraph,
    load_state_graph,
    load_state_graph_json,
    parse_state_graph_dict,
)

__all__ = [
    "MAX_GRAPH_JSON_BYTES",
    "GraphPath",
    "GraphTransition",
    "NavigationEvent",
    "NavigationResult",
    "PathPlan",
    "RecoveryEvent",
    "StateGraph",
    "StateNavigator",
    "TransitionExecutionRecord",
    "load_state_graph",
    "load_state_graph_json",
    "parse_state_graph_dict",
]
