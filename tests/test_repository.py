import shutil
import tempfile
import unittest
from pathlib import Path
import yaml

from sbkm.repository import (RepositoryError, load_repository, resolve_references,
                             validate_loaded_repository, inspect_repository)

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "repository-demo"


class RepositoryRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.temp.name) / "repo"
        shutil.copytree(DEMO, self.repo_path)

    def tearDown(self):
        self.temp.cleanup()

    def test_loads_and_indexes_complete_repository(self):
        repo = load_repository(self.repo_path)
        self.assertIn("product", repo.registry)
        self.assertIn("rule.product-code-unique", repo.registry)
        self.assertEqual(len(repo.models), 2)

    def test_repository_validation_passes(self):
        report = validate_loaded_repository(load_repository(self.repo_path))
        self.assertTrue(report["passed"], report["checks"])
        self.assertEqual(report["summary"]["elements"], 8)

    def test_detects_duplicate_global_ids(self):
        path = self.repo_path / "knowledge/models/rules/model.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["elements"].append({"id":"product", "type":"Rule", "name":"duplicate", "definition":"duplicate"})
        path.write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False),encoding="utf-8")
        with self.assertRaisesRegex(RepositoryError, "duplicate global ID"):
            load_repository(self.repo_path)

    def test_detects_dangling_cross_file_relation_reference(self):
        path = self.repo_path / "knowledge/models/rules/model.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["relations"][0]["target"] = "missing.element"
        path.write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False),encoding="utf-8")
        repo = load_repository(self.repo_path)
        self.assertTrue(any("unknown Element" in e for e in resolve_references(repo)))

    def test_rejects_manifest_path_escape(self):
        path = self.repo_path / "repository.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["sbkm"]["metamodel"] = "../../outside.yaml"
        path.write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False),encoding="utf-8")
        with self.assertRaisesRegex(RepositoryError, "escapes repository root"):
            load_repository(self.repo_path)

    def test_detects_module_dependency_cycle(self):
        path = self.repo_path / "knowledge/modules/product/module.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["depends_on"] = ["module.product"]
        path.write_text(yaml.safe_dump(data,allow_unicode=True,sort_keys=False),encoding="utf-8")
        repo = load_repository(self.repo_path)
        self.assertTrue(any("dependency cycle" in e for e in resolve_references(repo)))

    def test_inspect_reports_inventory(self):
        info = inspect_repository(load_repository(self.repo_path))
        self.assertEqual(info["models"], 2)
        self.assertEqual(info["elements"], 8)
        self.assertEqual(info["relations"], 7)


if __name__ == "__main__":
    unittest.main()
