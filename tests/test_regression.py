"""Regression checks for CLI, quality gate and invalid monitoring input."""
import contextlib
import io
import json
import runpy
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pwc_lab.etl import ROOT, run_etl, validate_quality
from pwc_lab.metadata import MAX_BYTES, inspect_path, inspect_xml
from pwc_lab.monitor import evaluate


class RegressionTests(unittest.TestCase):
    def invoke(self, *args):
        with patch("sys.argv", ["pwc_lab", *map(str, args)]), contextlib.redirect_stdout(io.StringIO()) as out:
            runpy.run_module("pwc_lab", run_name="__main__")
        return out.getvalue()

    def test_cli_all_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "output"
            self.assertIn("5 aceitos, 6 rejeitados", self.invoke("demo", "--output", out))
            result = json.loads((out / "etl.json").read_text())
            self.assertEqual((result["input_rows"], result["accepted"], result["rejected"]), (11, 5, 6))
            alerts = json.loads((out / "alerts.json").read_text())
            self.assertEqual(alerts, [json.loads(line) for line in (out / "alerts.jsonl").read_text().splitlines()])
            self.assertTrue((out / "report.html").is_file())
            self.assertEqual(result["accepted"], json.loads(self.invoke(
                "etl", "--data", ROOT / "data", "--db", out / "second.db"
            ))["accepted"])
            self.invoke("inspect", ROOT / "fixtures", "--output", out / "second_meta.json")
            self.assertEqual(json.loads((out / "second_meta.json").read_text()),
                             json.loads((out / "metadata.json").read_text()))
            self.invoke("monitor", ROOT / "fixtures/monitor_snapshot.json", "--output", out / "second_alerts.json")
            self.assertEqual(json.loads((out / "second_alerts.json").read_text()), alerts)

    def test_missing_assessment_identifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            shutil.copytree(ROOT / "data", data)
            path = data / "assessments.csv"
            with path.open("a", encoding="utf-8") as f:
                f.write("\n,S001,C01,70\n")
            db = Path(tmp) / "lab.db"
            result = run_etl(data, db)
            self.assertEqual((result["input_rows"], result["rejected"]), (12, 7))
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM reject_assessment WHERE reason='MISSING_ID'").fetchone()[0], 1)

    def test_quality_gate_rejects_accounting_and_orphans(self):
        with sqlite3.connect(":memory:") as conn:
            conn.executescript("CREATE TABLE parent(id INT PRIMARY KEY); CREATE TABLE child(parent_id INT REFERENCES parent(id));")
            with self.assertRaisesRegex(ValueError, "Reconciliação"):
                validate_quality(conn, 5, 2, 2)
            # Deliberately inject an orphan in a disposable database to test the guard itself.
            conn.execute("INSERT INTO child VALUES(42)")
            with self.assertRaisesRegex(ValueError, "Integridade referencial"):
                validate_quality(conn, 1, 1, 0)

    def test_xml_input_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with self.assertRaisesRegex(ValueError, "Caminho não encontrado"):
                inspect_path(folder / "absent")
            with self.assertRaisesRegex(ValueError, "Nenhum XML"):
                inspect_path(folder)
            (folder / "a.XML").write_bytes(b"<POWERMART/>")
            (folder / "ignored.txt").write_text("not XML")
            self.assertEqual([x["file"] for x in inspect_path(folder)], ["a.XML"])
        with self.assertRaisesRegex(ValueError, "limite"):
            inspect_xml(b"x" * (MAX_BYTES + 1))

    def test_monitor_rejects_incoherent_input(self):
        fixture = ROOT / "fixtures/monitor_snapshot.json"
        for update, msg in [
            ({"finish_due": "2025-11-08T00:00:00-03:00"}, "SLA inválido"),
            ({"status": "BOGUS"}, "Status desconhecido"),
            ({"started_at": "2025-11-09T00:00:00-03:00"}, "Timestamp de execução incoerente"),
            ({"ended_at": None}, "Execução finalizada sem término"),
            ({"status": "RUNNING"}, "Execução ativa incoerente"),
            ({"status": "WAITING"}, "Workflow não iniciado contém execução"),
        ]:
            with self.subTest(update=update):
                data = json.loads(fixture.read_text())
                data["workflows"][0].update(update)
                with self.assertRaisesRegex(ValueError, msg):
                    evaluate(data)
        data = json.loads(fixture.read_text())
        data["workflows"].append(dict(data["workflows"][0]))
        with self.assertRaisesRegex(ValueError, "Workflow duplicado"):
            evaluate(data)
