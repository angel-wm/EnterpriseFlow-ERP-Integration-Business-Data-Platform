"""Check reproducible fixture generation, local documentation links and Power BI bindings."""

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BI = ROOT / "bi"
LINK = re.compile(r"!?(?<!\\)\[[^\]\n]+\]\((<[^>]+>|[^)\s]+)\)")
TMDL_NAME = r"'(?:[^']|'')+'|[^\s.'=]+"
TMDL_FIELD = re.compile(rf"^\t(column|measure) ({TMDL_NAME})(?:\s|$)", re.MULTILINE)
TMDL_ENDPOINT = re.compile(rf"^\t(?:from|to)Column: ({TMDL_NAME})\.({TMDL_NAME})$", re.MULTILINE)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def tmdl_name(name):
    return name[1:-1].replace("''", "'") if name.startswith("'") else name


def model_fields(definition):
    fields = {"column": {}, "measure": {}}
    for table in sorted((definition / "tables").glob("*.tmdl")):
        for kind, name in TMDL_FIELD.findall(table.read_text(encoding="utf-8-sig")):
            fields[kind].setdefault(table.stem, set()).add(tmdl_name(name))
    relationships = (definition / "relationships.tmdl").read_text(encoding="utf-8-sig")
    for table, column in TMDL_ENDPOINT.findall(relationships):
        if tmdl_name(column) not in fields["column"].get(tmdl_name(table), set()):
            raise ValueError(f"Invalid relationship endpoint: {table}.{column}")
    return fields


def fixture(seed):
    return subprocess.check_output(
        [sys.executable, ROOT / "simulation/generate_master_data.py", "--seed", str(seed)]
    ).strip()


def check_docs():
    docs = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").rglob("*.md"))
    docs += [ROOT / folder / "README.md" for folder in ("bi", "infrastructure", "integration", "warehouse")]
    for doc in docs:
        for target in LINK.findall(doc.read_text(encoding="utf-8-sig")):
            link = urlsplit(target.strip("<>"))
            if link.scheme or link.netloc or not link.path:
                continue
            path = (doc.parent / unquote(link.path)).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                raise ValueError(f"{doc.relative_to(ROOT)} has an invalid local link: {target}")
    return len(docs)


def check_report():
    project = read_json(BI / "EnterpriseFlow.pbip")
    report = BI / project["artifacts"][0]["report"]["path"]
    definition = read_json(report / "definition.pbir")
    model_dir = (report / definition["datasetReference"]["byPath"]["path"]).resolve()
    read_json(model_dir / "definition.pbism")
    fields = model_fields(model_dir / "definition")

    report_root = report / "definition"
    read_json(report_root / "version.json")
    read_json(report_root / "report.json")
    pages = read_json(report_root / "pages/pages.json")
    if pages["activePageName"] not in pages["pageOrder"]:
        raise ValueError("The report's active page is absent from page order.")
    visual_count = 0
    for page in pages["pageOrder"]:
        folder = report_root / "pages" / page
        page_definition = read_json(folder / "page.json")
        if page_definition["name"] != page:
            raise ValueError(f"Page name differs from its folder: {page}")
        for path in sorted(folder.glob("visuals/*/visual.json")):
            visual = read_json(path)
            if visual["name"] != path.parent.name:
                raise ValueError(f"Visual name differs from its folder: {path.relative_to(ROOT)}")
            for role in visual["visual"].get("query", {}).get("queryState", {}).values():
                for projection in role["projections"]:
                    for kind, expression in projection["field"].items():
                        table = expression["Expression"]["SourceRef"]["Entity"]
                        field = expression["Property"]
                        if field not in fields[kind.lower()].get(table, set()):
                            raise ValueError(f"{path.relative_to(ROOT)} refers to missing {table}.{field}")
            position = visual["position"]
            for coordinate, size in (("x", "width"), ("y", "height")):
                if not 0 <= position[coordinate] < position[coordinate] + position[size] <= page_definition[size]:
                    raise ValueError(f"{path.relative_to(ROOT)} extends beyond its page.")
            links = visual["visual"].get("visualContainerObjects", {}).get("visualLink", [])
            for link in links:
                target = link["properties"].get("navigationSection")
                if target and target["expr"]["Literal"]["Value"].strip("'") not in pages["pageOrder"]:
                    raise ValueError(f"{path.relative_to(ROOT)} refers to an unknown page.")
            visual_count += 1
    return len(pages["pageOrder"]), visual_count


def main():
    baseline = fixture(20261203)
    if baseline != fixture(20261203) or baseline == fixture(20261204):
        raise ValueError("Same-seed fixtures must match and different seeds must differ.")
    json.loads(baseline)
    docs = check_docs()
    pages, visuals = check_report()
    print(f"PASS reproducible fixture, {docs} documentation files, {pages} pages and {visuals} visual bindings")


if __name__ == "__main__":
    main()
