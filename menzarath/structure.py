"""Modality-neutral structural representation."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


def _validate_identifier(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")

    if not value.strip():
        raise ValueError(f"{name} must not be empty")

    return value.strip()


def _validate_size(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("node size must be a real number")

    result = float(value)

    if not math.isfinite(result):
        raise ValueError("node size must be finite")

    if result < 0:
        raise ValueError("node size must not be negative")

    return result


@dataclass(frozen=True, slots=True)
class Node:
    """A node in a rooted structural hierarchy."""

    identifier: str
    label: str
    size: float
    size_unit: str
    children: tuple["Node", ...] = ()

    def __post_init__(self) -> None:
        identifier = _validate_identifier(
            self.identifier,
            "identifier",
        )

        if not isinstance(self.label, str):
            raise TypeError("label must be a string")

        size = _validate_size(self.size)

        if not isinstance(self.size_unit, str):
            raise TypeError("size_unit must be a string")

        if not self.size_unit.strip():
            raise ValueError("size_unit must not be empty")

        try:
            children = tuple(self.children)
        except TypeError as exc:
            raise TypeError("children must be iterable") from exc

        if any(not isinstance(child, Node) for child in children):
            raise TypeError("every child must be a Node")

        object.__setattr__(self, "identifier", identifier)
        object.__setattr__(self, "size", size)
        object.__setattr__(self, "size_unit", self.size_unit.strip())
        object.__setattr__(self, "children", children)


@dataclass(frozen=True, slots=True)
class Relation:
    """A typed relation between two nodes."""

    source: str
    target: str
    relation_type: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "source",
            _validate_identifier(self.source, "source"),
        )
        object.__setattr__(
            self,
            "target",
            _validate_identifier(self.target, "target"),
        )
        object.__setattr__(
            self,
            "relation_type",
            _validate_identifier(
                self.relation_type,
                "relation_type",
            ),
        )


@dataclass(frozen=True, slots=True)
class Structure:
    """A validated rooted hierarchy with optional typed relations."""

    root: Node
    relations: tuple[Relation, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.root, Node):
            raise TypeError("root must be a Node")

        try:
            relations = tuple(self.relations)
        except TypeError as exc:
            raise TypeError("relations must be iterable") from exc

        if any(not isinstance(item, Relation) for item in relations):
            raise TypeError("every relation must be a Relation")

        nodes = self._collect_nodes(self.root)
        identifiers = set(nodes)

        for relation in relations:
            if relation.source not in identifiers:
                raise ValueError(
                    f"relation source does not exist: {relation.source}"
                )

            if relation.target not in identifiers:
                raise ValueError(
                    f"relation target does not exist: {relation.target}"
                )

        object.__setattr__(self, "relations", relations)

    @staticmethod
    def _collect_nodes(root: Node) -> dict[str, Node]:
        """Collect nodes while rejecting duplicate IDs and cycles."""
        collected: dict[str, Node] = {}
        active: set[int] = set()
        visited: set[int] = set()

        stack: list[tuple[Node, bool]] = [(root, False)]

        while stack:
            node, exiting = stack.pop()
            identity = id(node)

            if exiting:
                active.remove(identity)
                visited.add(identity)
                continue

            if identity in active:
                raise ValueError("cycle detected in structural hierarchy")

            if identity in visited:
                raise ValueError(
                    "a Node instance cannot occur more than once "
                    "in a hierarchy"
                )

            if node.identifier in collected:
                raise ValueError(
                    f"duplicate node identifier: {node.identifier}"
                )

            collected[node.identifier] = node
            active.add(identity)
            stack.append((node, True))

            for child in reversed(node.children):
                stack.append((child, False))

        return collected

    def nodes(self) -> tuple[Node, ...]:
        """Return nodes in root-first traversal order."""
        result: list[Node] = []
        stack = [self.root]

        while stack:
            node = stack.pop()
            result.append(node)
            stack.extend(reversed(node.children))

        return tuple(result)

    def node_count(self) -> int:
        return len(self.nodes())

    def relation_count(self) -> int:
        return len(self.relations)

    def depth(self) -> int:
        """Return structural depth, with a root-only structure at depth 1."""
        maximum = 0
        stack: list[tuple[Node, int]] = [(self.root, 1)]

        while stack:
            node, level = stack.pop()
            maximum = max(maximum, level)

            for child in node.children:
                stack.append((child, level + 1))

        return maximum

    def nodes_per_level(self) -> dict[int, int]:
        """Return node counts indexed by one-based hierarchy level."""
        counts: dict[int, int] = {}
        stack: list[tuple[Node, int]] = [(self.root, 1)]

        while stack:
            node, level = stack.pop()
            counts[level] = counts.get(level, 0) + 1

            for child in node.children:
                stack.append((child, level + 1))

        return dict(sorted(counts.items()))

    def nodes_with_unit(self, unit: str) -> tuple[Node, ...]:
        """Return nodes whose size unit exactly matches the requested unit."""
        if not isinstance(unit, str) or not unit.strip():
            raise ValueError("unit must be a non-empty string")

        requested = unit.strip()

        return tuple(
            node
            for node in self.nodes()
            if node.size_unit == requested
        )

    def size_units(self) -> tuple[str, ...]:
        """Return distinct size units in first-occurrence order."""
        return tuple(dict.fromkeys(
            node.size_unit for node in self.nodes()
        ))