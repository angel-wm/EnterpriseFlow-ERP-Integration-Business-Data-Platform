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


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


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
    model = read_json(model_dir / "model.bim")["model"]
    columns = {table["name"]: {column["name"] for column in table["columns"]} for table in model["tables"]}
    measures = {table["name"]: {measure["name"] for measure in table.get("measures", [])} for table in model["tables"]}
    for relationship in model["relationships"]:
        for end in ("from", "to"):
            table, column = relationship[f"{end}Table"], relationship[f"{end}Column"]
            if column not in columns.get(table, set()):
                raise ValueError(f"Invalid relationship endpoint: {table}.{column}")

    report_root = report / "definition"
    read_json(report_root / "version.json")
    read_json(report_root / "report.json")
    pages = read_json(report_root / "pages/pages.json")
    if pages["activePageName"] not in pages["pageOrder"]:
        raise ValueError("The report's active page is absent from page order.")
    visual_count = 0
    for page in pages["pageOrder"]:
        folder = report_root / "pages" / page
        if read_json(folder / "page.json")["name"] != page:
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
                        fields = {"Column": columns, "Measure": measures}[kind]
                        if field not in fields.get(table, set()):
                            raise ValueError(f"{path.relative_to(ROOT)} refers to missing {table}.{field}")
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
