"""Inventory the six locked workbook packages and locate the published Audit 005 image targets."""
import argparse
from collections import Counter
import json
from pathlib import Path
import posixpath
import re
import tempfile
from zipfile import ZipFile

from lxml import etree

from cooper_tie.pipeline import publish_noreplace, write_json
from cooper_tie.sources import ROOT, AuditError, sha256_file, verify_file
from cooper_tie.workbooks import DOC_REL, NS, column_index, validate_headers, xml_root


NATIVE_OR_IMAGE = re.compile(r"[\w.-]+\.(?:hdz|pxz|msa|emsa|spc|spx|tiff?|png|jpe?g|bmp|gif|svg|emf|wmf|dm[34])\b", re.I)
URL = re.compile(r"\b(?:https?|ftp|file)://", re.I)
LINK_FUNCTION = re.compile(r"\b(?:HYPERLINK|IMAGE)\s*\(", re.I)
LEGACY = "MA-16-550-675F"
LEGACY_FILE = "ma-16-550-summary02.xlsx"
LANDMARKS = ROOT / "results/audit-005/neighborhood-run/landmarks.json"


def record_text(text, counts, filenames):
    filenames.update(NATIVE_OR_IMAGE.findall(text))
    counts["text_url_occurrences"] += len(URL.findall(text))


def targets():
    """Select rows already reported in Audit 005. The union retains both leading placements."""
    previous = json.loads(LANDMARKS.with_name("manifest.json").read_text())
    verify_file(LANDMARKS, {"name": LANDMARKS.name, "url": None, **previous["outputs"][LANDMARKS.name]})
    placements = json.loads(LANDMARKS.read_text())["placements"]
    wanted = {LEGACY: {3418: 4160}, "data": {}, "Sheet1": {61: 169932}}
    for placement in placements:
        candidate = placement["candidate"]
        wanted["data"][candidate["row"]] = candidate["id"]
        if candidate["id"] in (169931, 169932):
            for pair in placement["pairs_within_0.010"]:
                for sheet, source in [(LEGACY, "legacy"), ("data", "s2")]:
                    point = pair[source]
                    wanted[sheet][point["row"]] = point["id"]
    return wanted


def named_values(row, strings):
    values = {}
    for cell in row.iterchildren(NS + "c"):
        value = cell.findtext(NS + "v")
        kind = cell.get("t")
        if kind == "s":
            value = strings[int(value)]
        elif kind == "inlineStr":
            value = "".join(cell.itertext())
        values[column_index(cell.get("r"))] = value
    return values


def inspect_sheet(stream, name, strings, schema, wanted, counts, filenames):
    fields = []
    if schema:
        if name == "Sheet1":
            fields = ["PART#", "PSEM_CLASS", "VERIFIED_CLASS"]
        else:
            locators = ["X_CG", "Y_CG"] if name == LEGACY else ["X_DAC", "Y_DAC"]
            fields = ["PART#", "FIELD#", "MAGFIELD#", *locators, "X_ABS", "Y_ABS"]
    records = []
    header_seen = False
    tags = ("row", "f", "is", "hyperlink", "oleObject", "picture", "drawing", "legacyDrawing")
    for _, node in etree.iterparse(stream, events=("end",), tag=tuple(NS + x for x in tags),
                                    resolve_entities=False, no_network=True, load_dtd=False):
        tag = etree.QName(node).localname
        if tag != "row":
            counts[tag] += 1
            if tag in {"f", "is"}:
                text = "".join(node.itertext())
                record_text(text, counts, filenames)
                if tag == "f" and LINK_FUNCTION.search(text):
                    counts["link_formulas"] += 1
            continue
        number = int(node.get("r"))
        for cell in node.iterfind(NS + "c[@t='str']"):
            record_text(cell.findtext(NS + "v", ""), counts, filenames)
        if schema and (number == schema["header_row"] or number in wanted):
            cells = named_values(node, strings)
            headers = schema["headers"]
            if number == schema["header_row"]:
                validate_headers([cells.get(i) for i in range(len(headers))], headers)
                header_seen = True
            else:
                record = {key: cells[headers.index(key)] for key in fields}
                if not header_seen or int(record["PART#"]) != wanted[number]:
                    raise AuditError(f"Worksheet row or particle differs: {name} {number}")
                records.append({"worksheet": name, "row": number, **record})
        node.clear()
        while node.getprevious() is not None:
            del node.getparent()[0]
    if wanted and (not header_seen or {r["row"] for r in records} != set(wanted)):
        raise AuditError(f"Missing requested locator in {name}")
    return records


def inspect_book(path, spec, wanted):
    counts = Counter(dict.fromkeys(("f", "is", "hyperlink", "link_formulas", "text_url_occurrences",
                                   "drawing", "legacyDrawing", "picture", "oleObject"), 0))
    filenames = Counter()
    relationships = Counter()
    external = []
    records = []
    objects = {}
    with ZipFile(path) as package:
        parts = sorted(package.namelist())
        types = xml_root(package.read("[Content_Types].xml"))
        defaults = {n.get("Extension"): n.get("ContentType") for n in types if n.get("Extension")}
        overrides = {n.get("PartName").lstrip("/"): n.get("ContentType") for n in types if n.get("PartName")}
        content = {n: overrides.get(n, defaults.get(n.rsplit(".", 1)[-1])) for n in parts}
        media = [n for n in parts if (content[n] or "").startswith("image/") or NATIVE_OR_IMAGE.search(n)
                or "/media/" in n.lower() or "/embeddings/" in n.lower()]
        for part in (n for n in parts if n.endswith(".rels")):
            for link in xml_root(package.read(part)):
                relationships[link.get("Type").rsplit("/", 1)[-1]] += 1
                if link.get("TargetMode", "").lower() == "external":
                    external.append({"part": part, "target": link.get("Target")})
        strings = ["".join(n.itertext(NS + "t")) for n in xml_root(package.read("xl/sharedStrings.xml"))]
        book = xml_root(package.read("xl/workbook.xml"))
        for text in strings + [n.text or "" for n in book.iter(NS + "definedName")]:
            record_text(text, counts, filenames)
        for part in (n for n in parts if "/drawings/" in n or n.startswith("xl/comments")):
            if part.endswith(".rels"):
                continue
            root = xml_root(package.read(part))
            items = Counter()
            for node in root.iter():
                local = etree.QName(node).localname
                if local in {"sp", "pic", "blip", "imagedata", "comment"}:
                    items[local] += 1
                if node.get("txBox") == "1":
                    items["text_box"] += 1
                if local == "ClientData":
                    items["VML_" + node.get("ObjectType", "unknown")] += 1
                if local == "t" and node.text:
                    record_text(node.text, counts, filenames)
            objects[part] = dict(items)
        links = {r.get("Id"): r.get("Target") for r in xml_root(package.read("xl/_rels/workbook.xml.rels"))}
        sheets = {}
        for sheet in book.iter(NS + "sheet"):
            name = sheet.get("name")
            path_in_book = posixpath.normpath(posixpath.join("xl", links[sheet.get(DOC_REL + "id")])).lstrip("/")
            sheets[name] = path_in_book
            schema = spec.get("schema")
            if spec["name"] == LEGACY_FILE and name == LEGACY:
                schema = next(s for s in spec["particle_sheets"] if s["name"] == LEGACY)
            if schema and name != schema.get("worksheet", schema.get("name")):
                raise AuditError(f"Unexpected worksheet for locked schema: {name}")
            with package.open(path_in_book) as stream:
                records.extend(inspect_sheet(stream, name, strings, schema, wanted[name] if schema else {},
                                             counts, filenames))
    return ({"source": {k: spec[k] for k in ("name", "bytes", "sha256", "url")},
             "part_content_types": content, "worksheets": sheets, "media_or_embedding_parts": media,
             "relationship_types": relationships, "external_relationships": external,
             "drawing_and_comment_parts": objects, "xml_counts": counts,
             "native_or_image_text_basenames": filenames}, records)


def run(sources, legacy_sources, output):
    if output.exists() or output.is_symlink():
        raise AuditError("Choose a fresh output directory")
    locks = [ROOT / "source_lock.json", ROOT / "data/legacy/source_lock.json"]
    specs = [(directory / s["name"], s) for directory, lock in zip([sources, legacy_sources], locks)
             for s in json.loads(lock.read_text())["sources"] if s["name"].endswith(".xlsx")]
    wanted = targets()
    books, roster = [], {}
    for path, spec in specs:
        verify_file(path, spec)
        book, records = inspect_book(path, spec, wanted)
        verify_file(path, spec)
        books.append(book)
        if records:
            roster[spec["name"]] = records
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "result"
        stage.mkdir()
        write_json(stage / "packages.json", {"workbooks": books})
        write_json(stage / "field-locators.json", {"values_as_exported": roster})
        deps = locks + [LANDMARKS, LANDMARKS.with_name("manifest.json"), Path(__file__).resolve(),
                        *[ROOT / "src/cooper_tie" / f for f in ("pipeline.py", "sources.py", "workbooks.py")]]
        write_json(stage / "manifest.json", {
            "dependencies_sha256": {str(p.relative_to(ROOT)): sha256_file(p) for p in deps},
            "outputs": {p.name: {"bytes": p.stat().st_size, "sha256": sha256_file(p)} for p in stage.iterdir()}})
        publish_noreplace(stage, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", required=True, type=Path)
    parser.add_argument("--legacy-sources", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.sources, args.legacy_sources, args.output)
