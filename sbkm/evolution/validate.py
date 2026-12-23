"""Validate a repository change against the existing repository checks."""
from __future__ import annotations

from typing import Any

from ..repository import Repository, validate_loaded_repository
from .impact import analyze_impact


def _checks_by_name(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    # Check names are currently unique within one validation report.
    return {item["name"]: item for item in report.get("checks", [])}


def validate_evolution(before: Repository, after: Repository, diff: dict[str, Any]) -> dict[str, Any]:
    """Run repository validation before/after and identify validation regressions.

    This is deliberately conservative: validation checks are repository-wide,
    not attributed to individual Elements. Impact candidates therefore remain
    explicit re-check recommendations rather than claims of proven failure.
    """
    if before.repository_id != after.repository_id:
        raise ValueError("cannot validate evolution across different repositories")
    if diff.get("repository_id") != before.repository_id:
        raise ValueError("diff does not belong to the compared repository")

    before_report = validate_loaded_repository(before)
    after_report = validate_loaded_repository(after)
    old_checks, new_checks = _checks_by_name(before_report), _checks_by_name(after_report)
    check_results = []

    for name in sorted(set(old_checks) | set(new_checks)):
        old, new = old_checks.get(name), new_checks.get(name)
        if old is None or new is None:
            check_results.append({
                "name": name,
                "status": "not_comparable",
                "before": None if old is None else old["passed"],
                "after": None if new is None else new["passed"],
                "message": "check exists in only one validation report",
            })
        elif old["passed"] and new["passed"]:
            status = "passed"
        elif old["passed"] and not new["passed"]:
            status = "regression"
        elif not old["passed"] and new["passed"]:
            status = "resolved"
        else:
            status = "pre_existing_failure"
        if old is not None and new is not None:
            check_results.append({
                "name": name,
                "status": status,
                "before": old["passed"],
                "after": new["passed"],
                "before_message": old.get("message", ""),
                "after_message": new.get("message", ""),
            })

    impact = analyze_impact([before, after], diff)
    rechecks = []
    for item in impact["impacts"]:
        for candidate in item["impacted_candidates"]:
            rechecks.append({
                "changed_id": item["changed_id"],
                "candidate_id": candidate,
                "status": "not_executed",
                "reason": "no object-specific validation is registered for this candidate; manual or external verification is required",
            })

    regressions = [x for x in check_results if x["status"] == "regression"]
    pre_existing = [x for x in check_results if x["status"] == "pre_existing_failure"]
    not_comparable = [x for x in check_results if x["status"] == "not_comparable"]
    repository_validation_passed = after_report["passed"] and not regressions
    if not repository_validation_passed:
        status = "failed"
    elif rechecks or not_comparable:
        status = "review_required"
    else:
        status = "passed"
    return {
        "repository_id": before.repository_id,
        "status": status,
        "passed": status == "passed",
        "repository_validation_passed": repository_validation_passed,
        "summary": {
            "changes": len(diff.get("changes", [])),
            "checks": len(check_results),
            "regressions": len(regressions),
            "resolved": sum(x["status"] == "resolved" for x in check_results),
            "pre_existing_failures": len(pre_existing),
            "not_comparable": len(not_comparable),
            "recheck_candidates": len(rechecks),
        },
        "validation": check_results,
        "recheck_required": rechecks,
        "limitations": [
            "Checks are repository-wide; this report does not prove which individual Element caused a failed check.",
            "Impact candidates are derived from explicit links and are not automatically verified.",
            "BDD, external design models and CI results are not executed unless represented by supported repository validation inputs.",
        ],
    }
