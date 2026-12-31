"""ETL de referência local: não é o motor PowerCenter."""
import csv
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_csv(path, fields):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != fields:
            raise ValueError(f"Cabeçalho inválido: {path.name}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Linha malformada: {path.name}")
            yield {key: val.strip() for key, val in row.items()}


def load_dimension(conn, rows, table, identifier, name):
    # Parâmetros SQL são usados para valores; os nomes vêm de constantes internas.
    seen = set()
    for row in rows:
        code = row[identifier]
        if not code or not row[name] or code in seen:
            raise ValueError(f"Dimensão inválida ou duplicada: {table}")
        seen.add(code)
        conn.execute(
            f"INSERT INTO {table} ({identifier}, {name}) VALUES (?, ?) "
            f"ON CONFLICT({identifier}) DO UPDATE SET {name}=excluded.{name}",
            (code, row[name]),
        )
    return len(seen)


def validate_quality(conn, total, accepted, rejected):
    """Validate accounting and referential integrity before publishing a snapshot."""
    if total != accepted + rejected:
        raise ValueError("Reconciliação de volume falhou")
    if conn.execute("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Integridade referencial falhou")


def run_etl(data_dir: Path, db_path: Path):
    """Carrega snapshot de fatos/rejeições com rollback total em falha.

    Dimensões SCD1 mantêm chaves e histórico de cadastro; fatos representam
    exclusivamente o último snapshot bem-sucedido.
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript((ROOT / "sql/schema.sql").read_text(encoding="utf-8"))
        run_id = conn.execute(
            "INSERT INTO etl_run(started_at, status) VALUES (?, 'RUNNING')",
            (now(),),
        ).lastrowid
        conn.commit()
        steps = []
        active = "dimensions"
        try:
            conn.execute("BEGIN")
            students = load_dimension(
                conn, read_csv(data_dir / "students.csv", ["student_id", "student_name"]),
                "dim_student", "student_id", "student_name",
            )
            courses = load_dimension(
                conn, read_csv(data_dir / "courses.csv", ["course_id", "course_name"]),
                "dim_course", "course_id", "course_name",
            )
            steps.append(("dimensions", students + courses, "SCD1 / chaves estáveis"))
            active = "facts"
            conn.execute("DELETE FROM fact_assessment")
            conn.execute("DELETE FROM reject_assessment")
            student_keys = dict(conn.execute("SELECT student_id, student_key FROM dim_student"))
            course_keys = dict(conn.execute("SELECT course_id, course_key FROM dim_course"))
            seen = set()
            accepted = rejected = total = 0
            for row_no, row in enumerate(read_csv(
                data_dir / "assessments.csv", ["assessment_id", "student_id", "course_id", "score"]
            ), 2):
                total += 1
                code = row["assessment_id"]
                reason = None
                score = None
                if not code:
                    reason = "MISSING_ID"
                elif code in seen:
                    reason = "DUPLICATE_ID"
                else:
                    seen.add(code)
                    try:
                        score = int(row["score"])
                    except ValueError:
                        reason = "INVALID_SCORE"
                    if reason is None and not 0 <= score <= 100:
                        reason = "INVALID_SCORE"
                    if reason is None and row["student_id"] not in student_keys:
                        reason = "UNKNOWN_STUDENT"
                    if reason is None and row["course_id"] not in course_keys:
                        reason = "UNKNOWN_COURSE"
                if reason:
                    conn.execute("INSERT INTO reject_assessment VALUES (?, ?, ?)",
                                 (row_no, code, reason))
                    rejected += 1
                    continue
                conn.execute(
                    "INSERT INTO fact_assessment VALUES (?, ?, ?, ?, ?)",
                    (code, student_keys[row["student_id"]], course_keys[row["course_id"]],
                     score, "APPROVED" if score >= 60 else "REVIEW"),
                )
                accepted += 1
            steps.append(("facts", accepted, f"{rejected} rejeições"))
            active = "quality"
            validate_quality(conn, total, accepted, rejected)
            steps.append(("quality", total, "reconciliação e integridade OK"))
            for step, count, detail in steps:
                conn.execute("INSERT INTO etl_step VALUES (?, ?, 'SUCCESS', ?, ?)",
                             (run_id, step, count, detail))
            conn.execute("UPDATE etl_run SET status='SUCCESS', ended_at=? WHERE run_id=?",
                         (now(), run_id))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            with conn:
                conn.execute("UPDATE etl_run SET status='FAILED', ended_at=? WHERE run_id=?",
                             (now(), run_id))
                for step, count, _ in steps:
                    conn.execute("INSERT INTO etl_step VALUES (?, ?, 'ROLLED_BACK', ?, ?)",
                                 (run_id, step, count, "transação revertida"))
                conn.execute("INSERT INTO etl_step VALUES (?, ?, 'FAILED', NULL, ?)",
                             (run_id, active, type(exc).__name__))
            raise
        return {
            "run_id": run_id,
            "input_rows": total,
            "accepted": accepted,
            "rejected": rejected,
            "metrics": [dict(row) for row in conn.execute(
                "SELECT * FROM vw_course_metrics ORDER BY course_id"
            )],
        }
    finally:
        conn.close()
