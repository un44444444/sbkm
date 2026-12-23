import shutil
import tempfile
import unittest
from pathlib import Path
import yaml

from sbkm.validator import validate_repository

ROOT = Path(__file__).resolve().parents[1]


class RuntimeNegativeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "scenario"
        shutil.copytree(ROOT / "examples" / "02-information-model", self.repo)

    def tearDown(self):
        self.temp.cleanup()

    def load_yaml(self, name):
        path = self.repo / name
        return yaml.safe_load(path.read_text(encoding="utf-8"))

    def save_yaml(self, name, data):
        (self.repo / name).write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")

    def failed_check(self, report, check_name):
        return next(c for c in report["checks"] if c["name"] == check_name)

    def test_rejects_wrong_property_type(self):
        model = self.load_yaml("model.yaml")
        attribute = next(x for x in model["elements"] if x["id"] == "product.code")
        attribute["properties"]["required"] = "yes"
        self.save_yaml("model.yaml", model)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Type property constraints")["passed"])

    def test_rejects_cardinality_violation(self):
        model = self.load_yaml("model.yaml")
        model["relations"] = [r for r in model["relations"] if r["target"] != "product.code"]
        self.save_yaml("model.yaml", model)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Relation cardinality")["passed"])

    def test_rejects_unknown_relation_endpoint_type(self):
        meta = self.load_yaml("metamodel.yaml")
        relation = next(x for x in meta["types"] if x["id"] == "has-attribute")
        relation["target_types"] = ["UnknownType"]
        self.save_yaml("metamodel.yaml", meta)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Metamodel structure")["passed"])


    def test_rejects_missing_required_property(self):
        model = self.load_yaml("model.yaml")
        attribute = next(x for x in model["elements"] if x["id"] == "product.code")
        del attribute["properties"]["required"]
        self.save_yaml("model.yaml", model)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Type property constraints")["passed"])


    def test_rejects_property_value_outside_allowed_values(self):
        meta = self.load_yaml("metamodel.yaml")
        attribute_type = next(x for x in meta["types"] if x["id"] == "Attribute")
        attribute_type["properties"]["data_type"]["allowed_values"] = ["String", "Number"]
        self.save_yaml("metamodel.yaml", meta)
        model = self.load_yaml("model.yaml")
        attribute = next(x for x in model["elements"] if x["id"] == "product.code")
        attribute["properties"]["data_type"] = "Binary"
        self.save_yaml("model.yaml", model)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Type property constraints")["passed"])

    def test_rejects_unknown_metamodel_field(self):
        meta = self.load_yaml("metamodel.yaml")
        meta["types"][0]["unknow_field"] = True
        self.save_yaml("metamodel.yaml", meta)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Metamodel structure")["passed"])

    def test_rejects_unsupported_schema_version(self):
        meta = self.load_yaml("metamodel.yaml")
        meta["schema_version"] = "9.9"
        self.save_yaml("metamodel.yaml", meta)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Metamodel structure")["passed"])

    def test_rejects_duplicate_element_ids(self):
        model = self.load_yaml("model.yaml")
        model["elements"].append(dict(model["elements"][0]))
        self.save_yaml("model.yaml", model)
        report = validate_repository(self.repo)
        self.assertFalse(self.failed_check(report, "Structural")["passed"])


if __name__ == "__main__":
    unittest.main()
