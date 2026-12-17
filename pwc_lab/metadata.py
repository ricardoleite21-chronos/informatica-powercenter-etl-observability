"""Inventário de XMLs exportados; nunca executa SQL ou expressões embutidas."""
from collections import Counter, deque
from pathlib import Path
import xml.etree.ElementTree as ET

MAX_BYTES = 32 * 1024 * 1024


def graph_info(nodes, edges):
    """Grafo de dependências estruturais, sem avaliar condições de links."""
    known = set(nodes)
    adjacency = {node: set() for node in known}
    indegree = dict.fromkeys(known, 0)
    dangling = []
    for source, target in edges:
        if source not in known or target not in known:
            dangling.append([source, target])
            continue
        if target not in adjacency[source]:
            adjacency[source].add(target)
            indegree[target] += 1
    queue = deque(sorted(node for node in known if indegree[node] == 0))
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for target in sorted(adjacency[node]):
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
    cyclic = len(order) != len(known)
    return {"has_cycle": cyclic, "dangling_links": dangling,
            "topological_order": None if cyclic or dangling else order}


def inspect_xml(raw: bytes):
    if len(raw) > MAX_BYTES:
        raise ValueError("XML excede limite de 32 MiB")
    if b"\x00" in raw:
        raise ValueError("Use XML em UTF-8 ou codificação de byte único")
    # DOCTYPE externo comum em exports é permitido apenas na forma literal
    # conhecida; entidades e subconjuntos DTD personalizados são rejeitados.
    import re
    # Aceita somente a declaração de DTD padrão, sem subconjunto interno.
    raw = re.sub(rb'<!DOCTYPE\s+POWERMART\s+SYSTEM\s+["\']powrmart\.dtd["\']\s*>',
                 b"", raw, flags=re.IGNORECASE)
    if b"<!ENTITY" in raw.upper() or b"<!DOCTYPE" in raw.upper():
        raise ValueError("DTD/entidades personalizadas não são aceitas")
    root = ET.fromstring(raw)
    if root.tag != "POWERMART":
        raise ValueError("Raiz POWERMART esperada")
    result = {"mappings": [], "workflows": [], "sessions": 0,
              "transformations": {}, "sources": 0, "targets": 0}
    counts = Counter()
    for folder in root.findall(".//FOLDER"):
        folder_name = folder.get("NAME", "")
        result["sources"] += len(folder.findall("./SOURCE"))
        result["targets"] += len(folder.findall("./TARGET"))
        for mapping in folder.findall("./MAPPING"):
            types = Counter(t.get("TYPE", "Unknown") for t in mapping.findall("./TRANSFORMATION"))
            counts.update(types)
            instances = [x.get("NAME", "") for x in mapping.findall("./INSTANCE")]
            connectors = [[x.get("FROMINSTANCE", ""), x.get("TOINSTANCE", "")]
                          for x in mapping.findall("./CONNECTOR")]
            result["mappings"].append({
                "folder": folder_name, "name": mapping.get("NAME", ""),
                "transformation_types": dict(sorted(types.items())),
                "instances": len(instances), "connectors": len(connectors),
                "graph": graph_info(instances, connectors),
            })
        result["sessions"] += len(folder.findall("./SESSION"))
        for workflow in folder.findall("./WORKFLOW"):
            tasks = [t.get("NAME", "") for t in workflow.findall("./TASKINSTANCE")]
            links = [[x.get("FROMTASK", ""), x.get("TOTASK", "")]
                     for x in workflow.findall("./WORKFLOWLINK")]
            sessions = workflow.findall("./SESSION")
            result["sessions"] += len(sessions)
            result["workflows"].append({
                "folder": folder_name, "name": workflow.get("NAME", ""),
                "tasks": tasks, "links": links,
                "sessions": [{"name": s.get("NAME", ""), "mapping": s.get("MAPPINGNAME", "")}
                             for s in sessions],
                "graph": graph_info(tasks, links),
            })
    result["transformations"] = dict(sorted(counts.items()))
    return result


def inspect_path(path: Path):
    if path.is_file():
        paths = [path]
    elif path.is_dir():
        paths = sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() == ".xml")
    else:
        raise ValueError("Caminho não encontrado")
    if not paths:
        raise ValueError("Nenhum XML encontrado")
    results = []
    for item in paths:
        with item.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        results.append({"file": str(item.relative_to(path)) if path.is_dir() else item.name,
                        **inspect_xml(data)})
    return results
