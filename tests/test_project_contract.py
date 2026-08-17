"""Lightweight repository checks that run without generated data files."""

from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProjectContractTests(unittest.TestCase):
    def test_required_project_assets_exist(self) -> None:
        required = [
            "README.md",
            "requirements.txt",
            "dashboard/powerbi/SalesPerformance.pbip",
            "dashboard/powerbi/SalesPerformance.Report/definition/report.json",
            "dashboard/powerbi/SalesPerformance.SemanticModel/definition/model.tmdl",
        ]
        for relative_path in required:
            with self.subTest(path=relative_path):
                self.assertTrue((ROOT / relative_path).is_file())

    def test_power_bi_json_is_valid(self) -> None:
        for json_file in (ROOT / "dashboard" / "powerbi").rglob("*.json"):
            with self.subTest(path=json_file.relative_to(ROOT)):
                json.loads(json_file.read_text(encoding="utf-8"))

    def test_sql_scripts_use_numeric_execution_prefixes(self) -> None:
        prefixes = [path.name.split("_", maxsplit=1)[0] for path in (ROOT / "sql").glob("*.sql")]
        self.assertTrue(all(prefix.isdigit() and len(prefix) == 2 for prefix in prefixes))


if __name__ == "__main__":
    unittest.main()
