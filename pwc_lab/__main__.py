"""CLI executável via python -m pwc_lab."""
import argparse
import json
from pathlib import Path

from .etl import ROOT, run_etl
from .metadata import inspect_path
from .monitor import evaluate
from .report import render_report


def dump(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    demo = subs.add_parser("demo", help="executar ETL, inventário e simulação")
    demo.add_argument("--output", type=Path, default=Path("output"))
    etl = subs.add_parser("etl", help="carregar snapshot local")
    etl.add_argument("--data", type=Path, default=ROOT / "data")
    etl.add_argument("--db", type=Path, default=Path("output/lab.db"))
    inspect = subs.add_parser("inspect", help="ler metadados, sem executar XML")
    inspect.add_argument("path", type=Path)
    inspect.add_argument("--output", type=Path, default=Path("output/metadata.json"))
    monitor = subs.add_parser("monitor", help="avaliar snapshot operacional")
    monitor.add_argument("snapshot", type=Path)
    monitor.add_argument("--output", type=Path, default=Path("output/alerts.json"))
    args = parser.parse_args()
    if args.command == "etl":
        print(json.dumps(run_etl(args.data, args.db), ensure_ascii=False, indent=2))
    elif args.command == "inspect":
        data = inspect_path(args.path)
        dump(args.output, data)
        print(f"{len(data)} XML(s) analisado(s).")
    elif args.command == "monitor":
        data = evaluate(json.loads(args.snapshot.read_text(encoding="utf-8")))
        dump(args.output, data)
        print(f"{len(data)} workflow(s) avaliado(s).")
    else:
        dest = args.output
        result = run_etl(ROOT / "data", dest / "lab.db")
        metadata = inspect_path(ROOT / "fixtures/powermart_example.xml")
        alerts = evaluate(json.loads((ROOT / "fixtures/monitor_snapshot.json").read_text(encoding="utf-8")))
        dump(dest / "etl.json", result)
        dump(dest / "metadata.json", metadata)
        dump(dest / "alerts.json", alerts)
        (dest / "alerts.jsonl").write_text(
            "".join(json.dumps(a, ensure_ascii=False) + "\n" for a in alerts),
            encoding="utf-8",
        )
        (dest / "report.html").write_text(render_report(result, alerts, metadata), encoding="utf-8")
        print(f"ETL: {result['accepted']} aceitos, {result['rejected']} rejeitados. Relatório: {dest / 'report.html'}")


if __name__ == "__main__":
    cli()
