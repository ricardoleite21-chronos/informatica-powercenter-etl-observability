"""Monitoramento em modo snapshot, somente leitura e com SLA explícito."""
from datetime import datetime
from statistics import median
from math import isfinite

from .metadata import graph_info


def timestamp(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Timestamp precisa de offset")
    return dt


def evaluate(snapshot):
    """Avalia uma execução planejada por workflow, sem inferir causalidade."""
    as_of = timestamp(snapshot["as_of"])
    workflows = snapshot["workflows"]
    by_name = {w["name"]: w for w in workflows}
    if len(by_name) != len(workflows):
        raise ValueError("Workflow duplicado")
    for w in workflows:
        start_due, finish_due = timestamp(w["start_due"]), timestamp(w["finish_due"])
        if finish_due < start_due:
            raise ValueError("SLA inválido")
        start = timestamp(w["started_at"]) if w.get("started_at") else None
        end = timestamp(w["ended_at"]) if w.get("ended_at") else None
        status = w["status"]
        if status not in {"NOT_STARTED", "WAITING", "RUNNING", "SUCCESS", "FAILED", "UNKNOWN"}:
            raise ValueError("Status desconhecido")
        if (start and start > as_of) or (end and (not start or end < start or end > as_of)):
            raise ValueError("Timestamp de execução incoerente")
        if status in {"SUCCESS", "FAILED"} and not end:
            raise ValueError("Execução finalizada sem término")
        if status == "RUNNING" and (not start or end):
            raise ValueError("Execução ativa incoerente")
        if status in {"NOT_STARTED", "WAITING"} and (start or end):
            raise ValueError("Workflow não iniciado contém execução")
        if any(p not in by_name for p in w.get("predecessors", [])):
            raise ValueError("Predecessor não cadastrado")
    dependency_graph = graph_info(by_name, [
        (p, w["name"]) for w in workflows for p in w.get("predecessors", [])
    ])
    if dependency_graph["has_cycle"]:
        raise ValueError("Dependência circular")
    results = []
    for w in workflows:
        status = w["status"]
        start_due, finish_due = timestamp(w["start_due"]), timestamp(w["finish_due"])
        start = timestamp(w["started_at"]) if w.get("started_at") else None
        end = timestamp(w["ended_at"]) if w.get("ended_at") else None
        # Baseline restrito a durações anteriores de execuções bem-sucedidas,
        # declaradas em minutos na entrada. Nunca usa duração em andamento.
        baseline = w.get("successful_history_minutes", [])
        if any(not isinstance(x, (float, int)) or isinstance(x, bool) or not isfinite(x) or x <= 0 for x in baseline):
            raise ValueError("Histórico inválido")
        duration = round(((end or as_of) - start).total_seconds() / 60, 2) if start else None
        blocked = [p for p in w.get("predecessors", []) if by_name[p]["status"] != "SUCCESS"]
        events = []
        if status == "UNKNOWN":
            events.append("UNKNOWN_STATUS")
        else:
            if (start and start > start_due) or (not start and as_of > start_due):
                events.append("LATE_START")
            if (end and end > finish_due) or (not end and as_of > finish_due):
                events.append("LATE_FINISH")
            if status == "FAILED":
                events.append("WORKFLOW_FAILED")
            if status in {"WAITING", "NOT_STARTED"} and blocked:
                events.append("PREDECESSOR_PENDING")
            if duration is not None and len(baseline) >= 3 and duration > 1.5 * median(baseline):
                events.append("DURATION_ANOMALY")
        severity = ("CRITICAL" if "WORKFLOW_FAILED" in events else
                    "WARNING" if events else "OK")
        results.append({
            "workflow": w["name"], "status": status, "severity": severity,
            "events": events, "predecessors_not_successful": blocked,
            "duration_min": duration, "baseline_median_min": median(baseline) if baseline else None,
            "baseline_samples": len(baseline), "as_of": snapshot["as_of"],
            "run_id": w.get("run_id"), "start_due": w["start_due"], "finish_due": w["finish_due"],
        })
    return results
