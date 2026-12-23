"""Deterministic structural/content diff for two SBKM snapshots."""
from __future__ import annotations

from typing import Any


ELEMENT_STRUCTURAL_FIELDS = {"type", "properties", "expression"}
RELATION_STRUCTURAL_FIELDS = {"type", "source", "target"}


def _changed_fields(before: dict[str, Any], after: dict[str, Any]) -> list[str]:
    return sorted(key for key in set(before) | set(after) if before.get(key) != after.get(key))


def compare_snapshots(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    if before.get("repository_id") != after.get("repository_id"):
        raise ValueError("cannot compare snapshots from different repositories")
    old = before.get("objects", {})
    new = after.get("objects", {})
    changes: list[dict[str, Any]] = []

    for object_id in sorted(set(old) | set(new)):
        if object_id not in old:
            changes.append({"id": object_id, "kind": new[object_id]["kind"], "change": "added", "changed_fields": []})
            continue
        if object_id not in new:
            changes.append({"id": object_id, "kind": old[object_id]["kind"], "change": "removed", "changed_fields": []})
            continue

        old_entry, new_entry = old[object_id], new[object_id]
        if old_entry["kind"] != new_entry["kind"]:
            changes.append({"id": object_id, "kind": new_entry["kind"], "change": "kind_changed", "changed_fields": ["kind"]})
            continue
        old_data, new_data = old_entry["data"], new_entry["data"]
        changed = _changed_fields(old_data, new_data)
        if not changed:
            continue
        structural = ELEMENT_STRUCTURAL_FIELDS if new_entry["kind"] == "element" else RELATION_STRUCTURAL_FIELDS
        categories = []
        if any(field in structural for field in changed):
            categories.append("structural")
        if any(field not in structural for field in changed):
            categories.append("content")
        changes.append({
            "id": object_id,
            "kind": new_entry["kind"],
            "change": "modified",
            "changed_fields": changed,
            "categories": categories,
        })

    summary = {"added": 0, "removed": 0, "modified": 0, "kind_changed": 0}
    for item in changes:
        summary[item["change"]] += 1
    return {
        "repository_id": before["repository_id"],
        "summary": summary,
        "changes": changes,
    }
