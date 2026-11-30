"""Phase 6 directed State Graph with deterministic cost-aware Dijkstra path search (AC-P6-01)."""

from __future__ import annotations

from dataclasses import dataclass
import heapq
import json
import math
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from ..core.errors import ScenarioConfigError, UnknownStateError, UnreachableStateError
from ..core.models import ActionKind, InputAction, PollingPolicy, ScenarioSpec
from ..execution.checkpoint import ensure_safe_directory_no_symlink
from ..execution.scenario_loader import load_structured_file


MAX_GRAPH_JSON_BYTES = 10 * 1024 * 1024


def _validate_state_name(value: Any, *, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ScenarioConfigError(f"{label} must be a non-empty string")
    return value.strip()


def _validate_cost(value: Any, *, label: str = "cost") -> float:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ScenarioConfigError(f"{label} must be a finite non-negative number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric < 0.0:
        raise ScenarioConfigError(f"{label} must be finite and >= 0.0 (got {value!r})")
    return numeric


def _parse_action(raw: Any, *, label: str) -> InputAction:
    if not isinstance(raw, Mapping):
        raise ScenarioConfigError(f"{label} must be an object")
    try:
        kind = ActionKind(str(raw.get("kind", "")))
    except ValueError as exc:
        raise ScenarioConfigError(f"{label}.kind is invalid") from exc
    keycode = raw.get("keycode")
    if keycode is not None:
        keycode = str(keycode).upper()
    return InputAction(
        kind=kind,
        x=raw.get("x"),
        y=raw.get("y"),
        x2=raw.get("x2"),
        y2=raw.get("y2"),
        duration_ms=raw.get("duration_ms"),
        keycode=keycode,
        text=raw.get("text"),
    )


def _parse_optional_polling(raw: Any, *, label: str) -> PollingPolicy | None:
    if raw is None:
        return None
    if not isinstance(raw, Mapping):
        raise ScenarioConfigError(f"{label} must be an object")
    return PollingPolicy(
        timeout_s=raw.get("timeout_s", 10.0),
        interval_s=raw.get("interval_s", 0.5),
        max_attempts=raw.get("max_attempts", 20),
    )


@dataclass(frozen=True)
class GraphTransition:
    """Directed weighted transition edge between two visual screen states."""

    from_state: str
    to_state: str
    action: InputAction
    cost: float = 1.0
    name: str | None = None
    polling: PollingPolicy | None = None

    def __post_init__(self) -> None:
        from_clean = _validate_state_name(self.from_state, label="GraphTransition.from_state")
        to_clean = _validate_state_name(self.to_state, label="GraphTransition.to_state")
        if not isinstance(self.action, InputAction):
            raise ScenarioConfigError("GraphTransition.action must be an InputAction")
        validated_cost = _validate_cost(self.cost, label="GraphTransition.cost")
        if self.name is not None and (not isinstance(self.name, str) or not self.name.strip()):
            raise ScenarioConfigError("GraphTransition.name must be a non-empty string when provided")
        object.__setattr__(self, "from_state", from_clean)
        object.__setattr__(self, "to_state", to_clean)
        object.__setattr__(self, "cost", validated_cost)

    @property
    def label(self) -> str:
        return self.name or f"{self.from_state}->{self.to_state}"

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "from_state": self.from_state,
            "to_state": self.to_state,
            "action": self.action.to_dict(),
            "cost": self.cost,
            "name": self.label,
        }
        if self.polling is not None:
            payload["polling"] = {
                "timeout_s": self.polling.timeout_s,
                "interval_s": self.polling.interval_s,
                "max_attempts": self.polling.max_attempts,
            }
        return payload


@dataclass(frozen=True)
class GraphPath:
    """Optimal directed transition sequence returned by StateGraph.find_path."""

    start_state: str
    target_state: str
    transitions: tuple[GraphTransition, ...]
    total_cost: float
    states: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "start_state": self.start_state,
            "target_state": self.target_state,
            "total_cost": round(self.total_cost, 6),
            "states": list(self.states),
            "transitions": [edge.to_dict() for edge in self.transitions],
        }


# Phase 6 spec name alias for GraphPath.
PathPlan = GraphPath


class StateGraph:
    """Directed weighted state transition graph with deterministic Dijkstra pathfinding."""

    def __init__(
        self,
        transitions: Sequence[GraphTransition] = (),
        *,
        states: Iterable[str] = (),
    ) -> None:
        registered: set[str] = set()
        for raw_state in states:
            registered.add(_validate_state_name(raw_state, label="StateGraph.states"))

        edges = tuple(transitions)
        adjacency: dict[str, list[GraphTransition]] = {}
        for edge in edges:
            registered.add(edge.from_state)
            registered.add(edge.to_state)
            adjacency.setdefault(edge.from_state, []).append(edge)

        if not registered:
            raise ScenarioConfigError("StateGraph must register at least one state")

        self._states = frozenset(registered)
        self._transitions = edges
        # Deterministic ordering for reproducible tie-breaking
        self._adjacency: dict[str, tuple[GraphTransition, ...]] = {
            state: tuple(
                sorted(
                    outgoing,
                    key=lambda e: (e.cost, e.to_state, e.label, json.dumps(e.action.to_dict(), sort_keys=True)),
                )
            )
            for state, outgoing in adjacency.items()
        }

    @property
    def states(self) -> frozenset[str]:
        return self._states

    @property
    def transitions(self) -> tuple[GraphTransition, ...]:
        return self._transitions

    def outgoing(self, state: str) -> tuple[GraphTransition, ...]:
        if state not in self._states:
            raise UnknownStateError(f"State '{state}' is not registered in StateGraph")
        return self._adjacency.get(state, ())

    def find_path(self, start_state: str, target_state: str) -> GraphPath:
        """Find minimum-cost directed path using Dijkstra with deterministic tie-breaking."""
        if start_state not in self._states:
            raise UnknownStateError(f"Start state '{start_state}' is not registered in StateGraph")
        if target_state not in self._states:
            raise UnknownStateError(f"Target state '{target_state}' is not registered in StateGraph")

        if start_state == target_state:
            return GraphPath(
                start_state=start_state,
                target_state=target_state,
                transitions=(),
                total_cost=0.0,
                states=(start_state,),
            )

        # Priority tuple: (total_cost, hop_count, state_sequence, edge_label_sequence, current_state, edges)
        heap: list[
            tuple[float, int, tuple[str, ...], tuple[str, ...], str, tuple[GraphTransition, ...]]
        ] = [(0.0, 0, (start_state,), (), start_state, ())]
        best_rank: dict[str, tuple[float, int, tuple[str, ...], tuple[str, ...]]] = {
            start_state: (0.0, 0, (start_state,), ()),
        }
        settled: set[str] = set()

        while heap:
            cost, hops, state_seq, label_seq, node, edge_seq = heapq.heappop(heap)
            if node in settled:
                continue
            settled.add(node)

            if node == target_state:
                return GraphPath(
                    start_state=start_state,
                    target_state=target_state,
                    transitions=edge_seq,
                    total_cost=cost,
                    states=state_seq,
                )

            for edge in self._adjacency.get(node, ()):
                nxt = edge.to_state
                if nxt in settled:
                    continue
                new_cost = cost + edge.cost
                new_hops = hops + 1
                new_states = (*state_seq, nxt)
                new_labels = (*label_seq, edge.label)
                candidate_rank = (new_cost, new_hops, new_states, new_labels)
                prev_rank = best_rank.get(nxt)
                if prev_rank is None or candidate_rank < prev_rank:
                    best_rank[nxt] = candidate_rank
                    heapq.heappush(
                        heap,
                        (new_cost, new_hops, new_states, new_labels, nxt, (*edge_seq, edge)),
                    )

        raise UnreachableStateError(start_state, target_state)

    @classmethod
    def from_scenario(cls, scenario: ScenarioSpec, *, default_cost: float = 1.0) -> StateGraph:
        """Build a StateGraph from a Phase 4 ScenarioSpec."""
        cost = _validate_cost(default_cost, label="default_cost")
        state_names = [s.name for s in scenario.states]
        edges: list[GraphTransition] = []
        previous_after: tuple[str, ...] = ()
        for step in scenario.steps:
            sources = step.expected_before_states or previous_after
            for src in sources:
                for dst in step.expected_after_states:
                    edges.append(
                        GraphTransition(
                            from_state=src,
                            to_state=dst,
                            action=step.action,
                            cost=cost,
                            name=step.name,
                            polling=step.polling,
                        )
                    )
            previous_after = step.expected_after_states
        return cls(edges, states=state_names)

    @classmethod
    def from_candidates_json(cls, path: str | Path, *, default_cost: float = 1.0) -> StateGraph:
        """Build a StateGraph directly from a Phase 5 ``candidates.json`` file."""
        cost = _validate_cost(default_cost, label="default_cost")
        if "\x00" in str(path):
            raise ScenarioConfigError("candidates.json path must not contain NUL bytes")
        file_path = Path(path)
        ensure_safe_directory_no_symlink(file_path.parent, label="candidates_dir")
        try:
            if file_path.is_symlink() or not file_path.is_file():
                raise ScenarioConfigError(f"candidates.json missing or unsafe: {file_path}")
            if file_path.stat().st_size > MAX_GRAPH_JSON_BYTES:
                raise ScenarioConfigError("candidates.json exceeds maximum allowed size")
            data = json.loads(file_path.read_text(encoding="utf-8"))
        except ScenarioConfigError:
            raise
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            raise ScenarioConfigError(f"Failed to read candidates.json: {exc}") from exc

        if not isinstance(data, Mapping):
            raise ScenarioConfigError("candidates.json root must be an object")
        raw_transitions = data.get("transition_candidates")
        if not isinstance(raw_transitions, list):
            raise ScenarioConfigError("candidates.json must contain transition_candidates list")

        states: list[str] = []
        raw_states = data.get("state_candidates", [])
        if isinstance(raw_states, list):
            for item in raw_states:
                if isinstance(item, Mapping) and isinstance(item.get("state_name"), str):
                    states.append(item["state_name"])

        edges: list[GraphTransition] = []
        for idx, item in enumerate(raw_transitions):
            if not isinstance(item, Mapping):
                raise ScenarioConfigError(f"transition_candidates[{idx}] must be an object")
            edges.append(
                GraphTransition(
                    from_state=item.get("from_state", ""),
                    to_state=item.get("to_state", ""),
                    action=_parse_action(item.get("action"), label=f"transition_candidates[{idx}].action"),
                    cost=cost,
                    name=str(item.get("step_name") or f"candidate_{idx + 1}"),
                )
            )
        return cls(edges, states=states)


def parse_state_graph_dict(data: Mapping[str, Any]) -> StateGraph:
    """Parse an in-memory mapping into a validated StateGraph."""
    if not isinstance(data, Mapping):
        raise ScenarioConfigError("state graph root must be an object")
    raw_states = data.get("states", [])
    if not isinstance(raw_states, list):
        raise ScenarioConfigError("state graph 'states' must be a list")
    raw_transitions = data.get("transitions")
    if not isinstance(raw_transitions, list):
        raise ScenarioConfigError("state graph 'transitions' must be a list")

    edges: list[GraphTransition] = []
    for idx, item in enumerate(raw_transitions):
        if not isinstance(item, Mapping):
            raise ScenarioConfigError(f"transitions[{idx}] must be an object")
        edges.append(
            GraphTransition(
                from_state=item.get("from_state", ""),
                to_state=item.get("to_state", ""),
                action=_parse_action(item.get("action"), label=f"transitions[{idx}].action"),
                cost=item.get("cost", 1.0),
                name=item.get("name"),
                polling=_parse_optional_polling(item.get("polling"), label=f"transitions[{idx}].polling"),
            )
        )
    return StateGraph(edges, states=raw_states)


def load_state_graph(path: str | Path) -> StateGraph:
    """Safely load and validate a StateGraph from a UTF-8 JSON or YAML file."""
    parsed = load_structured_file(path, label="state graph", max_bytes=MAX_GRAPH_JSON_BYTES)
    return parse_state_graph_dict(parsed)


def load_state_graph_json(path: str | Path) -> StateGraph:
    """Safely load and validate a StateGraph from a UTF-8 JSON file."""
    raw = str(path)
    if "\x00" in raw:
        raise ScenarioConfigError("State graph path must not contain NUL bytes")
    file_path = Path(path)
    ensure_safe_directory_no_symlink(file_path.parent, label="state_graph_dir")
    try:
        if file_path.is_symlink():
            raise ScenarioConfigError(f"State graph file must not be a symlink: {file_path}")
        if not file_path.is_file():
            raise ScenarioConfigError(f"State graph file does not exist: {file_path}")
        if file_path.stat().st_size > MAX_GRAPH_JSON_BYTES:
            raise ScenarioConfigError("State graph JSON exceeds maximum allowed size")
        parsed = json.loads(file_path.read_text(encoding="utf-8"))
    except ScenarioConfigError:
        raise
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        raise ScenarioConfigError(f"Failed to read state graph file '{file_path}': {exc}") from exc
    return parse_state_graph_dict(parsed)
