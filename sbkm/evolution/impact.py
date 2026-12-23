"""Conservative one-hop impact discovery using explicit repository relations."""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from ..repository import Repository


def analyze_impact(repositories: list[Repository], diff: dict[str, Any]) -> dict[str, Any]:
    """Return directly connected objects from either snapshot; not proof of impact."""
    adjacency: dict[str, set[str]] = defaultdict(set)
    for repo in repositories:
        for model in repo.models:
            for relation in model["data"].get("relations", []):
                source, target, relation_id = relation.get("source"), relation.get("target"), relation.get("id")
                if not source or not target or not relation_id:
                    continue
                adjacency[source].update((target, relation_id))
                adjacency[target].update((source, relation_id))
                adjacency[relation_id].update((source, target))
        for descriptor in [*repo.contexts, *repo.modules]:
            descriptor_id = descriptor["data"].get("id")
            for field in ("elements", "references"):
                for element_id in descriptor["data"].get(field, []):
                    adjacency[element_id].add(descriptor_id)
                    adjacency[descriptor_id].add(element_id)

    changed_ids = {item["id"] for item in diff["changes"]}
    results = []
    for changed_id in sorted(changed_ids):
        direct = sorted(adjacency.get(changed_id, set()) - changed_ids)
        results.append({"changed_id": changed_id, "impacted_candidates": direct})
    return {
        "repository_id": diff["repository_id"],
        "scope": "direct-neighbors",
        "note": "Candidates are derived from explicit links in either snapshot; impact does not prove that downstream changes are required.",
        "impacts": results,
    }
