"""End-to-end regression fixture for product-code uniqueness scope evolution."""
import unittest
from pathlib import Path

from sbkm.repository import load_repository, validate_loaded_repository
from sbkm.evolution.snapshot import create_snapshot
from sbkm.evolution.diff import compare_snapshots
from sbkm.evolution.impact import analyze_impact
from sbkm.evolution.validate import validate_evolution

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / "examples" / "evolution" / "product-code-scope"


class ProductCodeScopeEvolutionCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = load_repository(CASE / "before")
        cls.after = load_repository(CASE / "after")
        cls.diff = compare_snapshots(create_snapshot(cls.before), create_snapshot(cls.after))

    def test_before_and_after_repositories_are_valid(self):
        self.assertTrue(validate_loaded_repository(self.before)["passed"])
        self.assertTrue(validate_loaded_repository(self.after)["passed"])

    def test_same_business_rule_identity_is_preserved(self):
        changes = {item["id"]: item for item in self.diff["changes"]}
        self.assertIn("rule.product-code-unique", changes)
        self.assertEqual(changes["rule.product-code-unique"]["change"], "modified")
        self.assertNotIn("rule.product-code-unique", self.before.registry.keys() - self.after.registry.keys())

    def test_behavior_changes_at_management_scope_boundary(self):
        before_report = validate_loaded_repository(self.before)
        after_report = validate_loaded_repository(self.after)
        before_logic = next(x for x in before_report["checks"] if x["name"] == "Logical/behavioral examples")
        after_logic = next(x for x in after_report["checks"] if x["name"] == "Logical/behavioral examples")
        self.assertTrue(before_logic["passed"])
        self.assertTrue(after_logic["passed"])
        self.assertIn("unique-rejects-same-code-across-management-scopes-under-old-rule: expected False, got False", before_logic["message"])
        self.assertIn("unique-allows-same-code-across-management-scopes: expected True, got True", after_logic["message"])
        self.assertIn("unique-rejects-duplicate-in-same-management-scope: expected False, got False", after_logic["message"])

    def test_impact_identifies_product_and_product_code(self):
        impact = analyze_impact([self.before, self.after], self.diff)
        entry = next(x for x in impact["impacts"] if x["changed_id"] == "rule.product-code-unique")
        self.assertIn("product", entry["impacted_candidates"])
        self.assertIn("product.code", entry["impacted_candidates"])

    def test_evolution_validation_has_no_runtime_regression(self):
        report = validate_evolution(self.before, self.after, self.diff)
        self.assertFalse(report["passed"])
        self.assertEqual(report["status"], "review_required")
        self.assertTrue(report["repository_validation_passed"])
        self.assertEqual(report["summary"]["regressions"], 0)
        self.assertGreater(report["summary"]["recheck_candidates"], 0)
        self.assertTrue(all(x["status"] == "not_executed" for x in report["recheck_required"]))


if __name__ == "__main__":
    unittest.main()
