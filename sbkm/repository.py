"""Repository loading, registry, reference resolution and validation for SBKM V0.1."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
import tempfile
from typing import Any

import yaml

from .validator import validate_repository as validate_model_repository


class RepositoryError(Exception):
    pass


def _read_yaml(path: Path) -> dict[str, Any]:
    try:
        value = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise RepositoryError(f"required file not found: {path}")
    except yaml.YAMLError as exc:
        raise RepositoryError(f"invalid YAML in {path}: {exc}")
    if not isinstance(value, dict):
        raise RepositoryError(f"{path} must contain a YAML mapping")
    return value


def _inside(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        raise RepositoryError(f"path escapes repository root: {relative}")
    return candidate


@dataclass
class Repository:
    root: Path
    manifest: dict[str, Any]
    metamodel: dict[str, Any]
    models: list[dict[str, Any]]
    contexts: list[dict[str, Any]] = field(default_factory=list)
    modules: list[dict[str, Any]] = field(default_factory=list)
    tests: list[dict[str, Any]] = field(default_factory=list)
    registry: dict[str, dict[str, Any]] = field(default_factory=dict)
    locations: dict[str, str] = field(default_factory=dict)

    @property
    def repository_id(self) -> str:
        return self.manifest["repository"]["id"]


def load_repository(root: str | Path) -> Repository:
    root = Path(root).resolve()
    manifest_path = root / "repository.yaml"
    manifest = _read_yaml(manifest_path)
    if set(manifest) - {"repository", "sbkm", "roots", "workspaces"}:
        raise RepositoryError(f"unknown repository manifest fields: {sorted(set(manifest) - {'repository', 'sbkm', 'roots', 'workspaces'})}")
    header = manifest.get("repository")
    if not isinstance(header, dict) or not all(isinstance(header.get(k), str) and header[k].strip() for k in ("id", "name", "version")):
        raise RepositoryError("repository must declare non-empty id, name and version")
    sbkm = manifest.get("sbkm")
    if not isinstance(sbkm, dict) or not isinstance(sbkm.get("schema_version"), str) or not isinstance(sbkm.get("metamodel"), str):
        raise RepositoryError("sbkm must declare schema_version and metamodel path")
    roots = manifest.get("roots")
    if not isinstance(roots, dict) or not all(isinstance(roots.get(k), str) for k in ("contexts", "models", "modules")):
        raise RepositoryError("roots must declare contexts, models and modules paths")

    meta_path = _inside(root, sbkm["metamodel"])
    metamodel = _read_yaml(meta_path)
    if metamodel.get("schema_version") != sbkm["schema_version"]:
        raise RepositoryError("repository schema_version does not match metamodel schema_version")

    models_root = _inside(root, roots["models"])
    if not models_root.is_dir():
        raise RepositoryError(f"models root does not exist: {models_root}")
    models = []
    for path in sorted(models_root.rglob("model.yaml")):
        data = _read_yaml(path)
        if set(data) - {"elements", "relations"}:
            raise RepositoryError(f"{path.relative_to(root)}: unknown model fields {sorted(set(data) - {'elements', 'relations'})}")
        if not isinstance(data.get("elements", []), list) or not isinstance(data.get("relations", []), list):
            raise RepositoryError(f"{path.relative_to(root)}: elements and relations must be lists")
        models.append({"path": path, "relative_path": str(path.relative_to(root)), "data": data})
    if not models:
        raise RepositoryError("no model.yaml files found under roots.models")

    def load_descriptors(root_key: str, filename: str, required_fields: tuple[str, ...]):
        base = _inside(root, roots[root_key])
        items = []
        if base.exists():
            for path in sorted(base.rglob(filename)):
                data = _read_yaml(path)
                if not all(isinstance(data.get(k), str) and data[k].strip() for k in required_fields):
                    raise RepositoryError(f"{path.relative_to(root)}: requires {', '.join(required_fields)}")
                items.append({"path": path, "relative_path": str(path.relative_to(root)), "data": data})
        return items

    contexts = load_descriptors("contexts", "context.yaml", ("id", "name"))
    modules = load_descriptors("modules", "module.yaml", ("id", "name"))
    repo = Repository(root, manifest, metamodel, models, contexts, modules)
    _build_registry(repo)
    return repo


def _build_registry(repo: Repository) -> None:
    for collection_name, collection in (("Element", "elements"), ("Relation", "relations")):
        for model in repo.models:
            for item in model["data"].get(collection, []):
                if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                    continue
                item_id = item["id"]
                if item_id in repo.registry:
                    raise RepositoryError(f"duplicate global ID '{item_id}' in {repo.locations[item_id]} and {model['relative_path']}")
                repo.registry[item_id] = {"kind": collection_name, "item": item, "model": model["relative_path"]}
                repo.locations[item_id] = model["relative_path"]


def resolve_references(repo: Repository) -> list[str]:
    errors = []
    for model in repo.models:
        for rel in model["data"].get("relations", []):
            if not isinstance(rel, dict):
                continue
            for endpoint in ("source", "target"):
                ref = rel.get(endpoint)
                found = repo.registry.get(ref) if isinstance(ref, str) else None
                if found is None or found["kind"] != "Element":
                    errors.append(f"{rel.get('id', '<unknown>')}: {endpoint} references unknown Element '{ref}'")

    for collection_name, collection in (("Context", repo.contexts), ("Module", repo.modules)):
        known_ids = {x["data"]["id"] for x in collection}
        seen_ids = set()
        dependency_graph = defaultdict(list)
        for descriptor in collection:
            data = descriptor["data"]
            descriptor_id = data["id"]
            if descriptor_id in seen_ids:
                errors.append(f"duplicate {collection_name} ID '{descriptor_id}'")
            seen_ids.add(descriptor_id)
            allowed = {"id", "name", "description", "elements", "references", "depends_on"}
            unknown = set(data) - allowed
            if unknown:
                errors.append(f"{descriptor_id}: unknown {collection_name} fields {sorted(unknown)}")
            for field_name in ("elements", "references", "depends_on"):
                value = data.get(field_name, [])
                if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                    errors.append(f"{descriptor_id}: {field_name} must be a list of IDs")
                    data[field_name] = []
            for ref in data.get("elements", []) + data.get("references", []):
                if ref not in repo.registry or repo.registry[ref]["kind"] != "Element":
                    errors.append(f"{descriptor_id}: unknown Element reference '{ref}'")
            for dependency in data.get("depends_on", []):
                if dependency not in known_ids:
                    errors.append(f"{descriptor_id}: unknown {collection_name} dependency '{dependency}'")
                else:
                    dependency_graph[descriptor_id].append(dependency)

        # A module/context dependency cycle makes topological loading ambiguous.
        visiting, visited = set(), set()
        def visit(node, trail):
            if node in visiting:
                cycle = trail[trail.index(node):] + [node] if node in trail else trail + [node]
                errors.append(f"{collection_name} dependency cycle: {' -> '.join(cycle)}")
                return
            if node in visited:
                return
            visiting.add(node)
            for child in dependency_graph.get(node, []):
                visit(child, trail + [node])
            visiting.remove(node)
            visited.add(node)
        for node in known_ids:
            visit(node, [])
    return errors


def validate_loaded_repository(repo: Repository) -> dict[str, Any]:
    """Run the existing model validator over a merged in-memory repository snapshot."""
    errors = resolve_references(repo)
    test_cases = []
    with tempfile.TemporaryDirectory(prefix="sbkm-repo-") as tmp:
        temp = Path(tmp)
        (temp / "metamodel.yaml").write_text(yaml.safe_dump(repo.metamodel, allow_unicode=True, sort_keys=False), encoding="utf-8")
        elements, relations = [], []
        for model in repo.models:
            elements.extend(model["data"].get("elements", []))
            relations.extend(model["data"].get("relations", []))
            test_path = model["path"].parent / "tests.yaml"
            if test_path.exists():
                tests = _read_yaml(test_path)
                test_cases.extend(tests.get("cases", []))
        (temp / "model.yaml").write_text(yaml.safe_dump({"elements": elements, "relations": relations}, allow_unicode=True, sort_keys=False), encoding="utf-8")
        if test_cases:
            (temp / "tests.yaml").write_text(yaml.safe_dump({"cases": test_cases}, allow_unicode=True, sort_keys=False), encoding="utf-8")
        report = validate_model_repository(temp)
    checks = report["checks"]
    checks.append({"name": "Repository references", "passed": not errors,
                   "message": "all cross-file references resolve" if not errors else "; ".join(errors)})
    report["repository"] = repo.repository_id
    report["passed"] = all(x["passed"] for x in checks)
    report["summary"] = {"models": len(repo.models), "elements": len(elements), "relations": len(relations),
                         "contexts": len(repo.contexts), "modules": len(repo.modules)}
    return report


def inspect_repository(repo: Repository) -> dict[str, Any]:
    counts = defaultdict(int)
    for entry in repo.registry.values():
        counts[entry["kind"].lower() + "s"] += 1
    return {"id": repo.repository_id, "name": repo.manifest["repository"]["name"],
            "version": repo.manifest["repository"]["version"], "models": len(repo.models),
            "elements": counts["elements"], "relations": counts["relations"],
            "contexts": len(repo.contexts), "modules": len(repo.modules)}


def dependency_edges(repo: Repository) -> list[tuple[str, str, str]]:
    edges = []
    for model in repo.models:
        for rel in model["data"].get("relations", []):
            if isinstance(rel, dict) and rel.get("source") and rel.get("target"):
                edges.append((rel["source"], rel["target"], rel.get("type", "relation")))
    return edges
