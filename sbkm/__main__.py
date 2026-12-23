import argparse
import json
import sys
from pathlib import Path

from .validator import validate_repository
from .repository import (RepositoryError, load_repository, validate_loaded_repository,
                         inspect_repository, dependency_edges)
from .evolution.snapshot import create_snapshot
from .evolution.diff import compare_snapshots
from .evolution.impact import analyze_impact
from .evolution.validate import validate_evolution


def _print_report(report):
    print(f"\n== {report['repository']} ==")
    for check in report["checks"]:
        mark = "PASS" if check["passed"] else "FAIL"
        print(f"[{mark}] {check['name']}: {check['message']}")
    if "summary" in report:
        print("SUMMARY:", ", ".join(f"{k}={v}" for k, v in report["summary"].items()))
    return report["passed"]


def main():
    parser = argparse.ArgumentParser(prog="sbkm", description="SBKM Metamodel and Repository Runtime")
    sub = parser.add_subparsers(dest="command", required=True)
    p_validate = sub.add_parser("validate", help="Validate one legacy scenario")
    p_validate.add_argument("path", type=Path)
    p_all = sub.add_parser("validate-all", help="Validate all child scenarios")
    p_all.add_argument("path", type=Path)
    p_repo = sub.add_parser("validate-repo", help="Validate a complete SBKM Repository")
    p_repo.add_argument("path", type=Path)
    p_inspect = sub.add_parser("inspect", help="Show Repository inventory")
    p_inspect.add_argument("path", type=Path)
    p_graph = sub.add_parser("graph", help="Print Repository relation edges")
    p_graph.add_argument("path", type=Path)
    p_diff = sub.add_parser("diff", help="Compare two Repository snapshots")
    p_diff.add_argument("before", type=Path)
    p_diff.add_argument("after", type=Path)
    p_diff.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_impact = sub.add_parser("impact", help="Find directly linked impact candidates")
    p_impact.add_argument("before", type=Path)
    p_impact.add_argument("after", type=Path)
    p_impact.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_evolve = sub.add_parser("evolve-validate", help="Validate a repository evolution")
    p_evolve.add_argument("before", type=Path)
    p_evolve.add_argument("after", type=Path)
    p_evolve.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    try:
        if args.command == "validate":
            return 0 if _print_report(validate_repository(args.path)) else 1
        if args.command == "validate-all":
            reports = [validate_repository(p) for p in sorted(args.path.iterdir()) if p.is_dir() and (p / "metamodel.yaml").exists() and (p / "model.yaml").exists()]
            passed = all(_print_report(r) for r in reports)
            print("\nRESULT:", "ALL PASSED" if passed else "FAILED")
            return 0 if passed else 1

        if args.command in {"diff", "impact", "evolve-validate"}:
            before_repo = load_repository(args.before)
            after_repo = load_repository(args.after)
            diff = compare_snapshots(create_snapshot(before_repo), create_snapshot(after_repo))
            if args.command == "diff":
                result = diff
            elif args.command == "impact":
                result = analyze_impact([before_repo, after_repo], diff)
            else:
                result = validate_evolution(before_repo, after_repo, diff)
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            elif args.command == "diff":
                print(f"Repository: {result['repository_id']}")
                print("Summary:", ", ".join(f"{k}={v}" for k, v in result["summary"].items()))
                for item in result["changes"]:
                    fields = ", ".join(item.get("changed_fields", []))
                    print(f"{item['change']:12} {item['kind']:8} {item['id']}" + (f" [{fields}]" if fields else ""))
            elif args.command == "impact":
                print(result["note"])
                for item in result["impacts"]:
                    print(f"{item['changed_id']} -> {', '.join(item['impacted_candidates']) or '(none)'}")
            else:
                print(f"Repository: {result['repository_id']}")
                print("Summary:", ", ".join(f"{k}={v}" for k, v in result["summary"].items()))
                for item in result["validation"]:
                    print(f"[{item['status'].upper()}] {item['name']}")
                for item in result["recheck_required"]:
                    print(f"[RECHECK] {item['candidate_id']} (changed: {item['changed_id']})")
                if result.get("status") == "passed":
                    print("RESULT: PASSED")
                elif result.get("status") == "review_required":
                    print("RESULT: INTERNAL VALIDATION PASSED; REVIEW REQUIRED (impact candidates remain unverified)")
                else:
                    print("RESULT: FAILED")
            return 0 if args.command != "evolve-validate" or result["status"] == "passed" else 1

        repo = load_repository(args.path)
        if args.command == "validate-repo":
            report = validate_loaded_repository(repo)
            passed = _print_report(report)
            print("\nRESULT:", "ALL PASSED" if passed else "FAILED")
            return 0 if passed else 1
        if args.command == "inspect":
            for key, value in inspect_repository(repo).items():
                print(f"{key}: {value}")
            return 0
        if args.command == "graph":
            for source, target, rel_type in dependency_edges(repo):
                print(f"{source} --[{rel_type}]--> {target}")
            return 0
    except (RepositoryError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
