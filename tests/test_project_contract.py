"""Lightweight repository checks that run without generated data files."""

from __future__ import annotations

import csv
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

    def test_power_bi_uses_supported_measure_table_name(self) -> None:
        tables = ROOT / "dashboard" / "powerbi" / "SalesPerformance.SemanticModel" / "definition" / "tables"
        model = (tables.parent / "model.tmdl").read_text(encoding="utf-8")
        self.assertTrue((tables / "KpiMeasures.tmdl").is_file())
        self.assertFalse((tables / "Measures.tmdl").exists())
        self.assertIn("ref table KpiMeasures", model)
        self.assertNotIn("ref table Measures", model)

    def test_power_bi_has_no_orphaned_auto_date_tables(self) -> None:
        tables = ROOT / "dashboard" / "powerbi" / "SalesPerformance.SemanticModel" / "definition" / "tables"
        generated_tables = [
            *tables.glob("LocalDateTable_*.tmdl"),
            *tables.glob("DateTableTemplate_*.tmdl"),
        ]
        self.assertEqual([], generated_tables)

    def test_sql_scripts_use_numeric_execution_prefixes(self) -> None:
        prefixes = [path.name.split("_", maxsplit=1)[0] for path in (ROOT / "sql").glob("*.sql")]
        self.assertTrue(all(prefix.isdigit() and len(prefix) == 2 for prefix in prefixes))

    def test_power_bi_date_extracts_use_iso_date_values(self) -> None:
        extracts = ROOT / "data" / "processed" / "powerbi"
        for csv_file in extracts.glob("*.csv"):
            with csv_file.open(encoding="utf-8", newline="") as handle:
                rows = csv.DictReader(handle)
                for row in rows:
                    for column, value in row.items():
                        if value and (column == "date" or column.endswith("_date")):
                            with self.subTest(file=csv_file.name, column=column, value=value):
                                self.assertRegex(value, r"^\d{4}-\d{2}-\d{2}$")


if __name__ == "__main__":
    unittest.main()
