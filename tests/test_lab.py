import copy
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from pwc_lab.etl import ROOT, run_etl
from pwc_lab.metadata import graph_info, inspect_path, inspect_xml
from pwc_lab.monitor import evaluate
from pwc_lab.report import render_report


class ETLTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        shutil.copytree(ROOT / "data", self.data)
        self.db = self.root / "lab.db"

    def rows(self, sql):
        with sqlite3.connect(self.db) as conn:
            return conn.execute(sql).fetchall()

    def test_reconciliation(self):
        run = run_etl(self.data, self.db)
        self.assertEqual((run["input_rows"], run["accepted"], run["rejected"]), (11, 5, 6))
        self.assertEqual(self.rows("SELECT COUNT(*) FROM fact_assessment"), [(5,)])
        self.assertEqual(self.rows("SELECT COUNT(*) FROM reject_assessment"), [(6,)])

    def test_reason_counts(self):
        run_etl(self.data, self.db)
        actual = dict(self.rows("SELECT reason, COUNT(*) FROM reject_assessment GROUP BY reason"))
        self.assertEqual(actual, {"INVALID_SCORE": 3, "DUPLICATE_ID": 1,
                                  "UNKNOWN_COURSE": 1, "UNKNOWN_STUDENT": 1})

    def test_metrics(self):
        result = run_etl(self.data, self.db)["metrics"]
        self.assertEqual(result[0]["avg_score"], 68.0)
        self.assertEqual(result[1]["approval_pct"], 100.0)
        self.assertIsNone(result[2]["approval_pct"])
        self.assertEqual(result[2]["assessments"], 0)

    def test_idempotent_snapshot_and_stable_keys(self):
        run_etl(self.data, self.db)
        before = self.rows("SELECT * FROM fact_assessment ORDER BY assessment_id")
        keys = self.rows("SELECT student_id, student_key FROM dim_student ORDER BY student_id")
        run_etl(self.data, self.db)
        self.assertEqual(before, self.rows("SELECT * FROM fact_assessment ORDER BY assessment_id"))
        self.assertEqual(keys, self.rows("SELECT student_id, student_key FROM dim_student ORDER BY student_id"))
        self.assertEqual(self.rows("SELECT COUNT(*) FROM etl_run"), [(2,)])

    def test_scd1_update(self):
        run_etl(self.data, self.db)
        p = self.data / "students.csv"
        p.write_text(p.read_text().replace("Aluno Alfa", "Aluno Alfa Atualizado"))
        run_etl(self.data, self.db)
        self.assertEqual(self.rows("SELECT student_name FROM dim_student WHERE student_id='S001'"),
                         [("Aluno Alfa Atualizado",)])

    def test_rollback_preserves_previous_snapshot(self):
        run_etl(self.data, self.db)
        before = self.rows("SELECT * FROM fact_assessment ORDER BY assessment_id")
        (self.data / "assessments.csv").write_text("invalid\n")
        with self.assertRaises(ValueError):
            run_etl(self.data, self.db)
        self.assertEqual(before, self.rows("SELECT * FROM fact_assessment ORDER BY assessment_id"))
        self.assertEqual(self.rows("SELECT status FROM etl_run ORDER BY run_id"), [("SUCCESS",), ("FAILED",)])
        self.assertEqual(self.rows("SELECT status FROM etl_step WHERE run_id=2 AND step_name='dimensions'"),
                         [("ROLLED_BACK",)])

    def test_dimension_duplicate_fails(self):
        p = self.data / "students.csv"
        p.write_text(p.read_text() + "S001,Duplicado\n")
        with self.assertRaises(ValueError):
            run_etl(self.data, self.db)
        self.assertEqual(self.rows("SELECT COUNT(*) FROM dim_student"), [(0,)])

    def test_malformed_csv_row(self):
        (self.data / "assessments.csv").write_text(
            "assessment_id,student_id,course_id,score\nA1,S001,C01\n")
        with self.assertRaises(ValueError):
            run_etl(self.data, self.db)

    def test_foreign_keys(self):
        run_etl(self.data, self.db)
        self.assertEqual(self.rows("PRAGMA foreign_key_check"), [])


class MetadataTests(unittest.TestCase):
    def test_fixture(self):
        r = inspect_path(ROOT / "fixtures/powermart_example.xml")[0]
        self.assertEqual(r["transformations"]["Router"], 1)
        self.assertEqual(r["transformations"]["Lookup Procedure"], 2)
        self.assertEqual(r["sessions"], 4)
        self.assertFalse(r["workflows"][0]["graph"]["has_cycle"])

    def test_cycle(self):
        self.assertTrue(graph_info(["A", "B"], [("A", "B"), ("B", "A")])["has_cycle"])

    def test_dangling(self):
        r = graph_info(["A"], [("A", "B")])
        self.assertEqual(r["dangling_links"], [["A", "B"]])
        self.assertIsNone(r["topological_order"])

    def test_no_entities(self):
        with self.assertRaises(ValueError):
            inspect_xml(b'<!DOCTYPE POWERMART [<!ENTITY x "test">]><POWERMART/>')

    def test_standard_dtd(self):
        self.assertEqual(inspect_xml(b'<!DOCTYPE POWERMART SYSTEM "powrmart.dtd"><POWERMART/>')["mappings"], [])

    def test_unexpected_root(self):
        with self.assertRaises(ValueError):
            inspect_xml(b"<OTHER/>")

    def test_utf16_rejected(self):
        with self.assertRaises(ValueError):
            inspect_xml("<POWERMART/>".encode("utf-16"))


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads((ROOT / "fixtures/monitor_snapshot.json").read_text())
        self.by_name = {x["workflow"]: x for x in evaluate(self.snapshot)}

    def test_healthy_workflow(self):
        self.assertEqual(self.by_name["wf_LAB_STAGING"]["severity"], "OK")

    def test_late_finish_duration(self):
        row = self.by_name["wf_LAB_FACT_ASSESSMENTS"]
        self.assertEqual(row["events"], ["LATE_FINISH", "DURATION_ANOMALY"])
        self.assertEqual(row["baseline_median_min"], 80)

    def test_waiting_dependency(self):
        row = self.by_name["wf_LAB_KPI_ACADEMIC"]
        self.assertEqual(row["events"], ["LATE_START", "PREDECESSOR_PENDING"])
        self.assertEqual(row["predecessors_not_successful"], ["wf_LAB_FACT_ASSESSMENTS"])

    def test_failure_critical(self):
        self.assertEqual(self.by_name["wf_LAB_EXPORT"]["severity"], "CRITICAL")

    def test_unknown_not_assumed_late(self):
        self.assertEqual(self.by_name["wf_LAB_AD_HOC"]["events"], ["UNKNOWN_STATUS"])

    def test_bad_timestamp(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["as_of"] = "2025-11-08T05:30:00"
        with self.assertRaises(ValueError):
            evaluate(snapshot)

    def test_uncatalogued_dependency(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"][0]["predecessors"] = ["missing"]
        with self.assertRaises(ValueError):
            evaluate(snapshot)

    def test_dependency_cycle(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"][0]["predecessors"] = ["wf_LAB_DIM_STUDENT"]
        with self.assertRaises(ValueError):
            evaluate(snapshot)

    def test_nan_baseline(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"][0]["successful_history_minutes"] = [float("nan")]
        with self.assertRaises(ValueError):
            evaluate(snapshot)

    def test_monitor_boundary(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"] = [snapshot["workflows"][4]]
        workflow = snapshot["workflows"][0]
        workflow["predecessors"] = []
        workflow["start_due"] = snapshot["as_of"]
        self.assertEqual(evaluate(snapshot)[0]["events"], [])

    def test_completed_late(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"][0]["finish_due"] = "2025-11-08T01:10:00-03:00"
        self.assertIn("LATE_FINISH", evaluate(snapshot)[0]["events"])

    def test_insufficient_baseline(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["workflows"][3]["successful_history_minutes"] = [1, 2]
        self.assertNotIn("DURATION_ANOMALY", evaluate(snapshot)[3]["events"])


class ReportTests(unittest.TestCase):
    def test_escaping(self):
        html = render_report({"input_rows": 0, "accepted": 0, "rejected": 0, "metrics": []},
                             [], [{"file": "<script>", "mappings": [], "workflows": [],
                                   "sessions": 0, "transformations": {}}])
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
