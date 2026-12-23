import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

from sbkm.repository import load_repository
from sbkm.evolution.snapshot import create_snapshot
from sbkm.evolution.diff import compare_snapshots
from sbkm.evolution.impact import analyze_impact
from sbkm.evolution.validate import validate_evolution

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "repository-demo"


class SemanticEvolutionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.before_path = self.base / "before"
        self.after_path = self.base / "after"
        shutil.copytree(DEMO, self.before_path)
        shutil.copytree(DEMO, self.after_path)

    def tearDown(self):
        self.temp.cleanup()

    def _edit_model(self, relative, callback):
        path = self.after_path / relative
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        callback(data)
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")

    def _diff(self):
        before = load_repository(self.before_path)
        after = load_repository(self.after_path)
        return before, after, compare_snapshots(create_snapshot(before), create_snapshot(after))

    def test_unchanged_repository_has_empty_diff(self):
        _, _, diff = self._diff()
        self.assertEqual(diff["changes"], [])
        self.assertEqual(sum(diff["summary"].values()), 0)

    def test_detects_added_and_removed_elements(self):
        def edit(data):
            data["elements"] = [x for x in data["elements"] if x["id"] != "supplier"]
            data["elements"].append({"id": "product.brand", "type": "Attribute", "name": "品牌", "definition": "商品品牌", "properties": {"data_type": "String", "required": False}})
        self._edit_model("knowledge/models/product/model.yaml", edit)
        _, _, diff = self._diff()
        changes = {x["id"]: x["change"] for x in diff["changes"]}
        self.assertEqual(changes["product.brand"], "added")
        self.assertEqual(changes["supplier"], "removed")

    def test_detects_structural_and_content_changes(self):
        def edit(data):
            product = next(x for x in data["elements"] if x["id"] == "product.code")
            product["properties"]["data_type"] = "Integer"
            product["definition"] = "用于识别商品的数字编码。"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        _, _, diff = self._diff()
        item = next(x for x in diff["changes"] if x["id"] == "product.code")
        self.assertEqual(item["categories"], ["structural", "content"])
        self.assertEqual(item["changed_fields"], ["definition", "properties"])

    def test_file_location_and_yaml_order_do_not_change_identity(self):
        # The snapshot intentionally indexes objects by ID, not source path or list order.
        def edit(data):
            data["elements"].reverse()
            data["relations"].reverse()
        self._edit_model("knowledge/models/product/model.yaml", edit)
        _, _, diff = self._diff()
        self.assertEqual(diff["changes"], [])

    def test_detects_relation_change(self):
        def edit(data):
            rel = next(x for x in data["relations"] if x["id"] == "product.belongs-to-category")
            rel["target"] = "supplier"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        _, _, diff = self._diff()
        item = next(x for x in diff["changes"] if x["id"] == "product.belongs-to-category")
        self.assertEqual(item["kind"], "relation")
        self.assertEqual(item["categories"], ["structural"])

    def test_impact_uses_links_from_both_snapshots(self):
        def edit(data):
            product_code = next(x for x in data["elements"] if x["id"] == "product.code")
            product_code["definition"] = "商品编码，用于唯一识别商品。"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        before, after, diff = self._diff()
        impact = analyze_impact([before, after], diff)
        entry = next(x for x in impact["impacts"] if x["changed_id"] == "product.code")
        self.assertIn("product", entry["impacted_candidates"])
        self.assertIn("product.has-code", entry["impacted_candidates"])

    def test_evolution_validation_reports_no_regression_for_valid_change(self):
        def edit(data):
            product = next(x for x in data["elements"] if x["id"] == "product.code")
            product["definition"] = "用于唯一识别商品的业务编码。"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        before, after, diff = self._diff()
        report = validate_evolution(before, after, diff)
        self.assertFalse(report["passed"])
        self.assertEqual(report["status"], "review_required")
        self.assertTrue(report["repository_validation_passed"])
        self.assertEqual(report["summary"]["regressions"], 0)
        self.assertTrue(any(x["status"] == "passed" for x in report["validation"]))

    def test_evolution_validation_detects_new_validation_regression(self):
        def edit(data):
            product_code = next(x for x in data["elements"] if x["id"] == "product.code")
            product_code["properties"]["required"] = "yes"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        before, after, diff = self._diff()
        report = validate_evolution(before, after, diff)
        self.assertFalse(report["passed"])
        self.assertGreater(report["summary"]["regressions"], 0)
        regression = next(x for x in report["validation"] if x["status"] == "regression")
        self.assertEqual(regression["name"], "Type property constraints")

    def test_evolution_validation_marks_impacted_candidates_unexecuted(self):
        def edit(data):
            product_code = next(x for x in data["elements"] if x["id"] == "product.code")
            product_code["definition"] = "商品编码，用于唯一识别商品。"
        self._edit_model("knowledge/models/product/model.yaml", edit)
        before, after, diff = self._diff()
        report = validate_evolution(before, after, diff)
        candidates = {x["candidate_id"] for x in report["recheck_required"]}
        self.assertIn("product", candidates)
        self.assertIn("product.has-code", candidates)
        self.assertTrue(all(x["status"] == "not_executed" for x in report["recheck_required"]))

    def test_rejects_different_repository_identity(self):
        before, after, _ = self._diff()
        after.manifest["repository"]["id"] = "another-repo"
        with self.assertRaisesRegex(ValueError, "different repositories"):
            compare_snapshots(create_snapshot(before), create_snapshot(after))


if __name__ == "__main__":
    unittest.main()
