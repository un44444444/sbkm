"""Create a stable, in-memory snapshot from an SBKM Repository."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

from ..repository import Repository


def create_snapshot(repo: Repository) -> dict[str, Any]:
    """Capture repository content keyed by stable Element/Relation IDs.

    File paths and YAML ordering are intentionally excluded: moving an object
    between files must not make it a new business object.
    """
    objects: dict[str, dict[str, Any]] = {}
    for model in repo.models:
        for collection, kind in (("elements", "element"), ("relations", "relation")):
            for item in model["data"].get(collection, []):
                objects[item["id"]] = {"kind": kind, "data": deepcopy(item)}
    return {
        "repository_id": repo.repository_id,
        "objects": objects,
    }
