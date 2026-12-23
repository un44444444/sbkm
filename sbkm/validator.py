from pathlib import Path
from collections import Counter, defaultdict
import yaml


def _load(path):
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must contain a YAML mapping")
    return data


def _check(name, condition, message):
    return {"name": name, "passed": bool(condition), "message": message}


def _is_nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def _valid_maximum(value):
    return value == "*" or (isinstance(value, int) and not isinstance(value, bool) and value >= 0)


def _matches_property_type(value, expected):
    # bool is a subclass of int in Python, so handle it explicitly.
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    return False


def _validate_metamodel(meta):
    """Validate the V0.3 metamodel contract and return its type registry."""
    errors = []
    allowed_root = {"schema_version", "metamodel", "types"}
    unknown_root = set(meta) - allowed_root
    if unknown_root:
        errors.append(f"unknown metamodel root fields: {sorted(unknown_root)}")

    if meta.get("schema_version") != "0.3":
        errors.append("schema_version must be '0.3'")

    header = meta.get("metamodel")
    if not isinstance(header, dict):
        errors.append("metamodel must be a mapping")
    else:
        allowed_header = {"id", "name", "version", "description"}
        unknown = set(header) - allowed_header
        if unknown:
            errors.append(f"unknown metamodel metadata fields: {sorted(unknown)}")
        for field in ("id", "name", "version"):
            if not _is_nonempty_string(header.get(field)):
                errors.append(f"metamodel.{field} must be a non-empty string")

    types = meta.get("types")
    if not isinstance(types, list):
        errors.append("types must be a list")
        return errors, {}

    type_defs = {}
    common_type_fields = {"id", "kind", "description"}
    element_type_fields = common_type_fields | {"properties"}
    relation_type_fields = common_type_fields | {"source_types", "target_types", "cardinality"}
    supported_property_types = {"string", "boolean", "integer", "number", "object", "array"}

    for index, item in enumerate(types):
        prefix = f"types[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be a mapping")
            continue
        type_id, kind = item.get("id"), item.get("kind")
        if not _is_nonempty_string(type_id):
            errors.append(f"{prefix}.id must be a non-empty string")
            continue
        if type_id in type_defs:
            errors.append(f"duplicate type id: {type_id}")
            continue
        if kind not in ("element", "relation"):
            errors.append(f"{prefix}.kind must be 'element' or 'relation'")
            type_defs[type_id] = item
            continue

        allowed_fields = element_type_fields if kind == "element" else relation_type_fields
        unknown = set(item) - allowed_fields
        if unknown:
            errors.append(f"{prefix} has unknown fields: {sorted(unknown)}")
        if "description" in item and not _is_nonempty_string(item["description"]):
            errors.append(f"{prefix}.description must be a non-empty string when provided")
        type_defs[type_id] = item

        if kind == "element":
            props = item.get("properties", {})
            if not isinstance(props, dict):
                errors.append(f"{prefix}.properties must be a mapping")
                continue
            for prop_name, spec in props.items():
                prop_prefix = f"{prefix}.properties.{prop_name}"
                if not _is_nonempty_string(prop_name):
                    errors.append(f"{prefix}.properties contains an invalid property name")
                    continue
                if not isinstance(spec, dict):
                    errors.append(f"{prop_prefix} must be a mapping")
                    continue
                unknown_spec = set(spec) - {"type", "required", "allowed_values"}
                if unknown_spec:
                    errors.append(f"{prop_prefix} has unknown fields: {sorted(unknown_spec)}")
                if spec.get("type") not in supported_property_types:
                    errors.append(f"{prop_prefix}.type must be one of {sorted(supported_property_types)}")
                if "required" in spec and not isinstance(spec["required"], bool):
                    errors.append(f"{prop_prefix}.required must be a boolean")
                if "allowed_values" in spec:
                    values = spec["allowed_values"]
                    if not isinstance(values, list) or not values:
                        errors.append(f"{prop_prefix}.allowed_values must be a non-empty list")
                    elif spec.get("type") in supported_property_types and not all(
                        _matches_property_type(value, spec["type"]) for value in values
                    ):
                        errors.append(f"{prop_prefix}.allowed_values contains a value with the wrong type")

        else:
            for field in ("source_types", "target_types"):
                values = item.get(field)
                if not isinstance(values, list) or not values or not all(_is_nonempty_string(x) for x in values):
                    errors.append(f"{prefix}.{field} must be a non-empty list of element type IDs")
            cardinality = item.get("cardinality", {})
            if not isinstance(cardinality, dict):
                errors.append(f"{prefix}.cardinality must be a mapping")
            else:
                unknown_ends = set(cardinality) - {"source", "target"}
                if unknown_ends:
                    errors.append(f"{prefix}.cardinality has unknown endpoints: {sorted(unknown_ends)}")
                for endpoint in ("source", "target"):
                    spec = cardinality.get(endpoint, {})
                    if not isinstance(spec, dict):
                        errors.append(f"{prefix}.cardinality.{endpoint} must be a mapping")
                        continue
                    unknown_bounds = set(spec) - {"min", "max"}
                    if unknown_bounds:
                        errors.append(f"{prefix}.cardinality.{endpoint} has unknown fields: {sorted(unknown_bounds)}")
                    minimum, maximum = spec.get("min", 0), spec.get("max", "*")
                    if not isinstance(minimum, int) or isinstance(minimum, bool) or minimum < 0:
                        errors.append(f"{prefix}.cardinality.{endpoint}.min must be a non-negative integer")
                    if not _valid_maximum(maximum):
                        errors.append(f"{prefix}.cardinality.{endpoint}.max must be a non-negative integer or '*'")
                    elif isinstance(minimum, int) and not isinstance(minimum, bool) and maximum != "*" and minimum > maximum:
                        errors.append(f"{prefix}.cardinality.{endpoint}.min cannot exceed max")

    # Relation endpoint declarations must reference declared element types.
    for type_id, item in type_defs.items():
        if item.get("kind") == "relation":
            for field in ("source_types", "target_types"):
                values = item.get(field, [])
                for endpoint_type in values if isinstance(values, list) else []:
                    target = type_defs.get(endpoint_type)
                    if target is None or target.get("kind") != "element":
                        errors.append(f"relation type '{type_id}' {field} references unknown/non-element type '{endpoint_type}'")
    return errors, type_defs


def _run_rule(rule, datasets):
    expr = rule.get("expression", {})
    kind = expr.get("kind")
    if kind == "unique_by":
        rows = datasets.get(expr.get("dataset"), [])
        fields = expr.get("fields", [])
        if not isinstance(rows, list) or not fields:
            return False, "unique_by requires a dataset list and at least one field"
        seen, duplicates = set(), []
        for row in rows:
            if not isinstance(row, dict):
                return False, "unique_by dataset rows must be mappings"
            key = tuple(row.get(field) for field in fields)
            if key in seen:
                duplicates.append(key)
            seen.add(key)
        return not duplicates, f"{'no duplicate keys' if not duplicates else 'duplicate keys: ' + repr(duplicates)}"
    if kind == "allowed_transitions":
        entity = expr.get("entity")
        allowed = {tuple(pair) for pair in expr.get("transitions", []) if isinstance(pair, list) and len(pair) == 2}
        transitions = datasets.get("transitions", {}).get(entity, [])
        invalid = [(x.get("from"), x.get("to")) for x in transitions
                   if (x.get("from"), x.get("to")) not in allowed]
        return not invalid, f"{'all transitions allowed' if not invalid else 'invalid transitions: ' + repr(invalid)}"
    return False, f"unsupported expression kind: {kind!r}"


def validate_repository(path: Path):
    checks = []
    try:
        meta = _load(path / "metamodel.yaml")
        model = _load(path / "model.yaml")
    except Exception as exc:
        return {"repository": path.name, "passed": False,
                "checks": [_check("Load", False, str(exc))]}

    meta_errors, type_defs = _validate_metamodel(meta)
    checks.append(_check("Metamodel structure", not meta_errors,
                         "metamodel declarations are structurally valid" if not meta_errors else "; ".join(meta_errors)))
    if meta_errors:
        return {"repository": path.name, "passed": False, "checks": checks}

    unknown_model_fields = set(model) - {"elements", "relations"}
    elements = model.get("elements", [])
    relations = model.get("relations", [])
    collection_ok = isinstance(elements, list) and isinstance(relations, list) and not unknown_model_fields
    if not collection_ok:
        detail = "elements and relations must be lists"
        if unknown_model_fields:
            detail += f"; unknown model fields: {sorted(unknown_model_fields)}"
        checks.append(_check("Model structure", False, detail))
        return {"repository": path.name, "passed": False, "checks": checks}

    # Structural integrity and globally unique IDs.
    element_shape = all(
        isinstance(x, dict) and _is_nonempty_string(x.get("id")) and
        _is_nonempty_string(x.get("type")) and _is_nonempty_string(x.get("name")) and
        _is_nonempty_string(x.get("definition"))
        for x in elements
    )
    relation_shape = all(
        isinstance(x, dict) and _is_nonempty_string(x.get("id")) and
        _is_nonempty_string(x.get("type")) and _is_nonempty_string(x.get("source")) and
        _is_nonempty_string(x.get("target"))
        for x in relations
    )
    all_ids = [x.get("id") for x in elements + relations if isinstance(x, dict)]
    ids_unique = len(all_ids) == len(set(all_ids))
    structural_ok = element_shape and relation_shape and ids_unique
    checks.append(_check("Structural", structural_ok,
                         "required fields present and IDs unique" if structural_ok else
                         "missing required fields, invalid collection item, or duplicate IDs"))

    # Type references and element property contracts.
    element_types_ok = all(x.get("type") in type_defs and type_defs[x["type"]].get("kind") == "element"
                            for x in elements if isinstance(x, dict))
    relation_types_ok = all(x.get("type") in type_defs and type_defs[x["type"]].get("kind") == "relation"
                             for x in relations if isinstance(x, dict))
    checks.append(_check("Type references", element_types_ok and relation_types_ok,
                         "all elements and relations reference types of the correct kind" if element_types_ok and relation_types_ok else
                         "unknown type or element/relation kind mismatch"))

    property_errors = []
    allowed_element_fields = {"id", "type", "name", "definition", "properties", "expression"}
    allowed_relation_fields = {"id", "type", "source", "target"}
    for element in elements:
        if not isinstance(element, dict):
            continue
        unknown = set(element) - allowed_element_fields
        if unknown:
            property_errors.append(f"{element.get('id')}: unknown Element fields {sorted(unknown)}")
        type_def = type_defs.get(element.get("type"), {})
        if type_def.get("kind") != "element":
            continue
        props = element.get("properties", {})
        if not isinstance(props, dict):
            property_errors.append(f"{element.get('id')}: properties must be a mapping")
            continue
        schema = type_def.get("properties", {})
        for prop_name, spec in schema.items():
            if spec.get("required", False) and prop_name not in props:
                property_errors.append(f"{element.get('id')}: missing required property '{prop_name}'")
        for prop_name, value in props.items():
            spec = schema.get(prop_name)
            if spec is None:
                property_errors.append(f"{element.get('id')}: property '{prop_name}' is not declared by type '{element['type']}'")
                continue
            if not _matches_property_type(value, spec["type"]):
                property_errors.append(f"{element.get('id')}: property '{prop_name}' must be {spec['type']}")
            if "allowed_values" in spec and value not in spec["allowed_values"]:
                property_errors.append(f"{element.get('id')}: property '{prop_name}' is not an allowed value")
    checks.append(_check("Type property constraints", not property_errors,
                         "all element properties satisfy their type contracts" if not property_errors else "; ".join(property_errors)))

    by_id = {x.get("id"): x for x in elements if isinstance(x, dict) and x.get("id")}
    refs_ok, endpoint_types_ok = True, True
    outgoing, incoming = defaultdict(Counter), defaultdict(Counter)
    relation_shape_errors = []
    for rel in relations:
        if not isinstance(rel, dict):
            refs_ok = endpoint_types_ok = False
            continue
        unknown = set(rel) - allowed_relation_fields
        if unknown:
            relation_shape_errors.append(f"{rel.get('id')}: unknown Relation fields {sorted(unknown)}")
        src, tgt = by_id.get(rel.get("source")), by_id.get(rel.get("target"))
        if src is None or tgt is None:
            refs_ok = False
            continue
        rtype = type_defs.get(rel.get("type"), {})
        if rtype.get("kind") != "relation":
            endpoint_types_ok = False
            continue
        if src.get("type") not in rtype.get("source_types", []):
            endpoint_types_ok = False
        if tgt.get("type") not in rtype.get("target_types", []):
            endpoint_types_ok = False
        outgoing[(rel.get("type"), rel.get("source"))]["count"] += 1
        incoming[(rel.get("type"), rel.get("target"))]["count"] += 1

    checks.append(_check("Reference integrity", refs_ok,
                         "all relation endpoints resolve" if refs_ok else "relation endpoint not found"))
    checks.append(_check("Relation endpoint typing", endpoint_types_ok,
                         "relation endpoints satisfy declared source/target types" if endpoint_types_ok else
                         "relation endpoint type violates relation type declaration"))
    checks.append(_check("Relation structure", not relation_shape_errors,
                         "relation fields are valid" if not relation_shape_errors else "; ".join(relation_shape_errors)))

    cardinality_errors = []
    for relation_type_id, rtype in type_defs.items():
        if rtype.get("kind") != "relation":
            continue
        card = rtype.get("cardinality", {})
        for endpoint, type_field, counts in (
            ("source", "source_types", outgoing),
            ("target", "target_types", incoming),
        ):
            spec = card.get(endpoint, {})
            minimum, maximum = spec.get("min", 0), spec.get("max", "*")
            for element in elements:
                if not isinstance(element, dict) or element.get("type") not in rtype.get(type_field, []):
                    continue
                count = counts[(relation_type_id, element.get("id"))]["count"]
                if count < minimum or (maximum != "*" and count > maximum):
                    cardinality_errors.append(
                        f"{element.get('id')}: {relation_type_id}.{endpoint} count {count} outside {minimum}..{maximum}"
                    )
    checks.append(_check("Relation cardinality", not cardinality_errors,
                         "all relation counts satisfy declared cardinalities" if not cardinality_errors else "; ".join(cardinality_errors)))

    semantic_errors = []
    for element in elements:
        if not isinstance(element, dict):
            continue
        if not _is_nonempty_string(element.get("definition")):
            semantic_errors.append(f"{element.get('id')}: definition must be non-empty")
        if "expression" in element and not isinstance(element.get("expression"), dict):
            semantic_errors.append(f"{element.get('id')}: expression must be a mapping when provided")
        if element.get("type") == "Rule":
            expr = element.get("expression")
            if not isinstance(expr, dict) or not _is_nonempty_string(expr.get("kind")):
                semantic_errors.append(f"{element.get('id')}: Rule requires expression.kind")
    checks.append(_check("Semantic minimum", not semantic_errors,
                         "definitions and standard Rule expression declarations are present" if not semantic_errors else "; ".join(semantic_errors)))

    rules = [x for x in elements if isinstance(x, dict) and x.get("type") == "Rule"]
    if rules:
        try:
            tests = _load(path / "tests.yaml")
            cases = tests.get("cases", [])
            outcomes = []
            for case in cases:
                rule = next((r for r in rules if r.get("id") == case.get("rule")), None)
                if rule is None:
                    outcomes.append((False, f"unknown rule in case {case.get('id')}"))
                    continue
                actual, detail = _run_rule(rule, case.get("datasets", {}))
                expected = case.get("expected", True)
                outcomes.append((actual == expected, f"{case.get('id')}: expected {expected}, got {actual} ({detail})"))
            covered = {case.get("rule") for case in cases}
            all_rules_covered = all(rule.get("id") in covered for rule in rules)
            logical_ok = bool(cases) and all_rules_covered and all(ok for ok, _ in outcomes)
            checks.append(_check("Logical/behavioral examples", logical_ok,
                                 "; ".join(msg for _, msg in outcomes) if outcomes else "no rule test cases"))
        except FileNotFoundError:
            checks.append(_check("Logical/behavioral examples", False, "tests.yaml is required when rules exist"))
        except Exception as exc:
            checks.append(_check("Logical/behavioral examples", False, f"test execution error: {exc}"))

    passed = all(c["passed"] for c in checks)
    return {"repository": path.name, "passed": passed, "checks": checks}
