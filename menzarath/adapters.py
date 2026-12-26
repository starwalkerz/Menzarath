"""Dependency-free adapters from plain mappings into core structures."""

from __future__ import annotations

from typing import Any, Mapping

from menzarath.structure import Node, Relation, Structure


def _require_mapping(value: object, name: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError(f"{name} must be a mapping")
    return value


def node_from_mapping(data: Mapping[str, Any]) -> Node:
    """Build a Node recursively from a mapping."""
    data = _require_mapping(data, "node")

    required = ("identifier", "label", "size", "size_unit")
    missing = [key for key in required if key not in data]

    if missing:
        raise ValueError(
            "node is missing required fields: " + ", ".join(missing)
        )

    raw_children = data.get("children", ())

    if not isinstance(raw_children, (list, tuple)):
        raise TypeError("children must be a list or tuple")

    children = tuple(
        node_from_mapping(child)
        for child in raw_children
    )

    return Node(
        identifier=data["identifier"],
        label=data["label"],
        size=data["size"],
        size_unit=data["size_unit"],
        children=children,
    )


def structure_from_mapping(data: Mapping[str, Any]) -> Structure:
    """Build a validated Structure from a plain mapping."""
    data = _require_mapping(data, "structure")

    if "root" not in data:
        raise ValueError("structure is missing root")

    root = node_from_mapping(
        _require_mapping(data["root"], "root")
    )

    raw_relations = data.get("relations", ())

    if not isinstance(raw_relations, (list, tuple)):
        raise TypeError("relations must be a list or tuple")

    relations: list[Relation] = []

    for raw_relation in raw_relations:
        relation_data = _require_mapping(
            raw_relation,
            "relation",
        )

        required = ("source", "target", "relation_type")
        missing = [
            key for key in required
            if key not in relation_data
        ]

        if missing:
            raise ValueError(
                "relation is missing required fields: "
                + ", ".join(missing)
            )

        relations.append(
            Relation(
                source=relation_data["source"],
                target=relation_data["target"],
                relation_type=relation_data["relation_type"],
            )
        )

    return Structure(
        root=root,
        relations=tuple(relations),
    )