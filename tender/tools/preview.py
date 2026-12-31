"""Validate the Word builds and prepare public copies. Run after visual review."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
CORE = "docProps/core.xml"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def public_copy(data):
    """Keep the Word document parts intact, clearing the local editor's name."""
    output = BytesIO()
    with ZipFile(BytesIO(data)) as source, ZipFile(output, "w") as target:
        for member in source.infolist():
            content = source.read(member)
            if member.filename == CORE:
                core = ET.fromstring(content)
                for prop in core:
                    if prop.tag.endswith(("}creator", "}lastModifiedBy")):
                        prop.text = ""
                ET.register_namespace("dcterms", "http://purl.org/dc/terms/")
                content = ET.tostring(core, encoding="utf-8", xml_declaration=True)
            require(not re.search(rb"\b[A-Z]:[\\/]|file:/|/Users/|/home/", content, re.I)
                    if member.filename.endswith((".xml", ".rels")) else True, member.filename)
            target.writestr(member, content)
    return output.getvalue()


def validate(path):
    report = json.loads(path.with_suffix(".build.json").read_text(encoding="utf-8"))
    data = path.read_bytes()
    require(report["status"] == "completed" and report["build_profile"] == "pdf"
            and report["output_sha256"] == sha256(data).hexdigest(), f"Rebuild {path} with the pdf profile")
    with ZipFile(BytesIO(data)) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    tables = root.findall(f".//{W}tbl")
    entries = [p for p in root.iter(W + "p") if p.find(f"{W}pPr/{W}pStyle") is not None
               and p.find(f"{W}pPr/{W}pStyle").get(W + "val") in ("BidEntry", "BidSubentry")]
    pdf_path = path.with_suffix(".pdf")
    pdf_bytes = pdf_path.read_bytes()
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as pdf:
        require(not pdf.metadata.get("author"), f"Check PDF author in {path}")
        require(len(pdf) == report["word_export"]["pages"], f"Unexpected PDF pagination in {path}")
        pages = ["".join(p.get_text().split()) for p in pdf]
        links = [p.get_links() for p in pdf]
        require(all(p and "错误!" not in p and "Error!" not in p for p in pages), "Check Word fields")
        require(all(0 <= link.get("page", -1) < len(pdf) for group in links for link in group), "Broken link")
        require("均为虚构" in pages[0] and all("虚构" not in p for p in pages[1:]), "Check disclaimer")
        require(len(entries) > 0, "Missing contents")
        targets = {}
        for entry, link in zip(entries, links[1], strict=True):
            label = "".join(t.text or "" for t in entry.find(W + "hyperlink").iter(W + "t"))
            number, _, title = label.partition("　")
            page = list(entry.iter(W + "t"))[-1].text
            target = link["page"]
            require(page and page.isdecimal() and target + 1 == int(page)
                    and "".join(label.split()) in pages[target], f"Incorrect index for {title}")
            targets[number] = target
        diagrams = {"transfer": "跨馆归还与预约取书时序", "recovery": "故障恢复目标与分段时间预算"}
        if path.stem != "Library-Price":
            for title in diagrams.values():
                matches = [i for i, text in enumerate(pages) if title in text]
                require(len(matches) == 1 and pdf[matches[0]].get_images(), f"Check diagram for {title}")
            responses = [link for group in links[targets["附录 B"]:] for link in group]
            require(len(responses) == 20, "Expected twenty response links")
            for row, link in zip(tables[-1].findall(W + "tr")[1:], responses, strict=True):
                ref = "".join(t.text or "" for t in row.findall(W + "tc")[-1].iter(W + "t"))
                require(targets[ref] == link["page"], f"Incorrect response link to {ref}")
        if path.stem == "Library-Technical":
            require(not any("含税" in p or "151,712" in p for p in pages), "Check separation of prices")
        print(f"{pdf_path.name}  {len(pdf)} pages, {len(tables)} tables, {sum(map(len, links))} links")
        files = {f"docx/{path.name}": public_copy(data), pdf_path.name: pdf_bytes}
        if path.stem == "Library-Bid":
            for name, title in (("cover", "投标文件"), ("prices", "分项报价表"),
                                ("schedule", "项目实施进度计划"), ("matrix", "技术需求逐项响应表"),
                                ("opening", "开标一览表"), ("release", "系统切换放行单"),
                                ("contents", "目录"), *diagrams.items()):
                if name in ("cover", "contents"):
                    page = 0 if name == "cover" else 1
                else:
                    page = next(i for i in range(2, len(pages)) if title in pages[i]
                                and (name == "schedule" or name in diagrams or title in pages[i][:55]))
                files[f"pages/{name}.png"] = pdf[page].get_pixmap(dpi=144).tobytes("png")
        return files


if __name__ == "__main__":
    checked = {}
    for edition in ("Bid", "Price", "Technical"):
        checked.update(validate(ROOT / "output" / f"Library-{edition}.docx"))
    for name, data in checked.items():
        path = ROOT / "preview" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
