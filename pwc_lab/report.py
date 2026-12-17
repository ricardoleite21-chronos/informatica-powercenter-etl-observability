"""Relatório HTML local, sem dependências externas."""
from html import escape


def render_report(etl, monitoring, metadata):
    def esc(value):
        return escape(str(value if value is not None else "—"))

    def table(headers, rows):
        return ("<div class='scroll'><table><thead><tr>" +
                "".join(f"<th>{esc(h)}</th>" for h in headers) +
                "</tr></thead><tbody>" +
                "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>"
                        for row in rows) + "</tbody></table></div>")

    metrics = table(
        ["Curso", "Avaliações", "Média", "Aprovações", "% aprovação"],
        [(r["course_name"], r["assessments"], r["avg_score"], r["approvals"],
          r["approval_pct"]) for r in etl["metrics"]],
    )
    alerts = table(
        ["Workflow", "Status", "Severidade", "Eventos", "Predecessores não concluídos",
         "Duração (min)", "Mediana (min)"],
        [(m["workflow"], m["status"], m["severity"], ", ".join(m["events"]) or "—",
          ", ".join(m["predecessors_not_successful"]) or "—", m["duration_min"],
          m["baseline_median_min"]) for m in monitoring],
    )
    inventory = table(
        ["XML", "Mapeamentos", "Workflows", "Sessões", "Transformações"],
        [(m["file"], len(m["mappings"]), len(m["workflows"]), m["sessions"],
          sum(m["transformations"].values())) for m in metadata],
    )
    n_alerts = sum(m["severity"] != "OK" for m in monitoring)
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PowerCenter ETL Lab | Relatório</title>
<style>
:root{{font-family:system-ui,sans-serif;color:#192a44;background:#f3f6fa}}
body{{margin:0}}main{{max-width:1200px;margin:auto;padding:32px 20px}}
header{{border-bottom:2px solid #1a7694;padding-bottom:18px}}
h1{{font-size:clamp(25px,4vw,40px);margin:0}}h2{{margin-top:34px}}
p{{color:#46596c}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px}}
.kpi{{background:#fff;border:1px solid #d9e3eb;border-radius:8px;padding:16px}}
.kpi b{{display:block;font-size:32px;color:#17617c}}.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:14px}}
th,td{{text-align:left;padding:11px;border-bottom:1px solid #dde5ec;vertical-align:top}}
th{{background:#dcebf1}}footer{{margin-top:32px;color:#46596c}}
</style></head><body><main><header><h1>PowerCenter ETL &amp; Observability Lab</h1>
<p>Relatório local • dados educacionais fictícios • monitoramento simulado</p></header>
<h2>Execução ETL local</h2><div class="cards">
<div class="kpi"><b>{etl['input_rows']}</b>Registros recebidos</div>
<div class="kpi"><b>{etl['accepted']}</b>Aceitos</div>
<div class="kpi"><b>{etl['rejected']}</b>Rejeitados</div>
<div class="kpi"><b>{n_alerts}</b>Workflows com alerta (simulados)</div></div>
<h2>Indicadores acadêmicos</h2>{metrics}
<h2>Quadro operacional simulado</h2><p>Snapshot: {esc(monitoring[0]['as_of'] if monitoring else '—')}.</p>{alerts}
<h2>Inventário de metadados</h2>{inventory}
<footer>Autor: Ricardo Oliveira Junqueira Leite. O ETL local usa SQLite; não há conexão com PowerCenter nem sistemas corporativos. XML ilustrativo, não importável.</footer>
</main></body></html>"""
