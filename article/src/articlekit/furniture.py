"""Article typography, optional metadata and running furniture."""
from docx.text.paragraph import Paragraph
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Pt, RGBColor

TEXT = "MEP Sans"
SMALL = "MEP Small"
BLUE = "0080FF"
CITATION = "0000FF"
BLACK = "000000"
ORCID_ICON = "orcid.png"
LINK_ICON = "link.png"


def theme_images(issue, authors):
    """Files used by the masthead, byline and publication sidebar."""
    if issue.get("logo"):
        yield issue["logo"]
    if issue.get("links"):
        yield LINK_ICON
    if (issue.get("editor") and issue.get("editor-orcid")) or any(a.get("orcid") for a in authors):
        yield ORCID_ICON


def node(tag, **values):
    e = OxmlElement("w:" + tag)
    for key, value in values.items():
        e.set(qn("w:" + key), str(value))
    return e


def face(run, size, family=TEXT, bold=False, italic=False, color=BLACK):
    font = run.font
    font.name, font.size = family, Pt(size)
    font.bold, font.italic = bold, italic
    font.color.rgb = RGBColor.from_string(color)
    font.underline = False
    return run


def fit(p, percent):
    for r in p._p.xpath("./w:r|./w:hyperlink/w:r"):
        if r.find(qn("w:t")) is not None:
            r.get_or_add_rPr().append(node("w", val=percent))


def para(p, leading=11, before=0, after=0, left=0):
    f = p.paragraph_format
    f.space_before, f.space_after = Pt(before), Pt(after)
    f.line_spacing, f.left_indent, f.right_indent = Pt(leading), Pt(left), Pt(0)
    f.first_line_indent = Pt(0)
    f.widow_control = True
    p.alignment = 0
    prop = p._p.get_or_add_pPr()
    if prop.find(qn("w:snapToGrid")) is None:
        prop.append(node("snapToGrid", val=0))
    return p


def runlink(p, run, address):
    rel = p.part.relate_to(address, RT.HYPERLINK, is_external=True)
    x = node("hyperlink")
    x.set(qn("r:id"), rel)
    x.append(run._r)
    p._p.append(x)


def label(p, value, size=9, bold=False, link=None, font=TEXT, italic=False):
    r = face(p.add_run(value), size, font, bold, italic, BLUE if link else BLACK)
    if link:
        runlink(p, r, link)
    return r


def icon(p, img, width, alt, link=None):
    r = p.add_run()
    picture = r.add_picture(str(img), width=Pt(width))
    picture._inline.docPr.set("descr", alt)
    if link:
        # Word uses the drawing click action when exporting a linked picture.
        action = OxmlElement("a:hlinkClick")
        action.set(qn("r:id"), p.part.relate_to(link, RT.HYPERLINK, is_external=True))
        picture._inline.docPr.append(action)
        runlink(p, r, link)


def rule(p, *, above=True, space=1):
    b = node("pBdr")
    b.append(node("top" if above else "bottom", val="single", sz=3,
                  space=space, color=BLACK))
    p._p.get_or_add_pPr().insert_element_before(b, "w:spacing", "w:ind", "w:jc")


def after(p):
    element = node("p")
    p._p.addnext(element)
    return Paragraph(element, p._parent)


def author_block(title, authors, units, src):
    p = para(after(title), 14, 12)
    for i, author in enumerate(authors):
        if i:
            label(p, ", " if i < len(authors)-1 else " and ", 11.5, True)
        label(p, author["name"].replace("'", "’"), 11.5, True)
        if author.get("orcid"):
            label(p, " ")
            url = "https://orcid.org/" + author["orcid"]
            icon(p, src / ORCID_ICON, 8, "ORCID " + author["orcid"], url)
        suffix = ",".join(map(str, author["numbers"]))
        if author.get("corresponding"):
            suffix += "¶"
        if suffix:
            r = label(p, " " + suffix, 8, True)
            r.font.superscript = True
    correspondence = any(a.get("corresponding") for a in authors)
    if not (units or correspondence):
        return p, None
    q = para(after(p), 11, 9)
    for index, name in enumerate(units, 1):
        label(q, str(index) + " ", bold=True)
        label(q, name + "  ")
    if correspondence:
        label(q, "¶ ", bold=True)
        label(q, "Corresponding author")
    return p, q


def masthead(section, src, article, issue):
    section.header_distance = Pt(12 if issue else 32)
    section.footer_distance = Pt(38)
    left = min(0, 36 - section.left_margin.pt) if issue else 0
    hp = para(section.header.paragraphs[0], 11, left=left)
    title = article.get("short-title") or article["title"]
    if issue.get("logo"):
        hp.paragraph_format.line_spacing = 1.0
        icon(hp, src / issue["logo"], 156, issue.get("journal", "Journal"))
    else:
        label(hp, title, 9, bold=True)
    foot = section.footer
    fp = para(foot.paragraphs[0], 10.5, left=left)
    width = section.page_width.pt - section.left_margin.pt - section.right_margin.pt
    fp.paragraph_format.tab_stops.add_tab_stop(Pt(width), WD_TAB_ALIGNMENT.RIGHT)
    rule(fp, space=4)
    authors = article.get("authors", [])
    if authors:
        lead = authors[0]["name"]
        if len(authors) > 1:
            lead = authors[0].get("family", lead.split()[-1]) + " et al."
        label(fp, lead + "  ·  ", 8, font=SMALL)
    label(fp, title, 8, font=SMALL)
    if issue:
        info = [str(issue[k]) for k in ("journal", "issue", "year") if issue.get(k)]
        if info:
            label(fp, "  ·  " + ", ".join(info), 8, font=SMALL)
    face(fp.add_run("\t"), 8, SMALL)
    field = node("fldSimple", instr=" PAGE ")
    fp._p.append(field)
    r = node("r")
    field.append(r)
    t = node("t")
    t.text = "1"
    r.append(t)


def sidebar(doc, src, issue, title, width):
    """A floating table in the reserved margin, excluded from body table styling."""
    table = doc.add_table(rows=1, cols=1)
    title._p.addnext(table._tbl)
    table.autofit = False
    table.columns[0].width = Pt(width)
    cell = table.cell(0, 0)
    cell.width = Pt(width)
    cell_rules = node("tcBorders")
    for side in ("top", "left", "bottom", "right"):
        cell_rules.append(node(side, val="nil"))
    cell._tc.get_or_add_tcPr().append(cell_rules)
    pr = table._tbl.tblPr
    pr.find(qn("w:tblW")).set(qn("w:type"), "dxa")
    pr.find(qn("w:tblW")).set(qn("w:w"), str(round(20 * width)))
    pr.insert(0, node("tblpPr", horzAnchor="page", vertAnchor="page",
                      tblpX=567, tblpY=2780, leftFromText=0, rightFromText=0,
                      topFromText=0, bottomFromText=0))
    mar = node("tblCellMar")
    border = node("tblBorders")
    for side in ("top", "left", "bottom", "right"):
        mar.append(node(side, w=0, type="dxa"))
        border.append(node(side, val="nil"))
    pr.insert_element_before(border, "w:tblLayout", "w:tblLook")
    pr.insert_element_before(mar, "w:tblLook")

    def row(before=0, bullet=False):
        line = para(cell.add_paragraph(), before=before, left=13 if bullet else 0)
        if bullet:
            line.paragraph_format.tab_stops.add_tab_stop(Pt(24.9))
            label(line, "▪\t")
        return line

    first = cell.paragraphs[0]
    if issue.get("doi"):
        p = para(first)
        label(p, "DOI: ", bold=True)
        label(p, issue["doi"], link="https://doi.org/" + issue["doi"])
    if issue.get("links"):
        label(row(10), issue.get("links-title", "Resources"), bold=True)
        for name, url in issue["links"].items():
            p = row(3, True)
            label(p, name, link=url)
            label(p, " ")
            icon(p, src / LINK_ICON, 6, name, url)
    if issue.get("editor"):
        p = row(16)
        rule(p, space=7)
        label(p, "Editor: ", bold=True)
        label(p, issue["editor"], link=issue.get("editor-link"))
        if issue.get("editor-orcid"):
            label(p, " ")
            icon(p, src / ORCID_ICON, 7, "Editor ORCID",
                 "https://orcid.org/" + issue["editor-orcid"])
    if issue.get("reviewers"):
        label(row(6), "Reviewers", bold=True)
        for reviewer in issue["reviewers"]:
            p = row(3, True)
            if isinstance(reviewer, str):
                label(p, reviewer)
            else:
                label(p, reviewer["name"], link=reviewer.get("url"))
    for key in ("submitted", "published"):
        if issue.get(key):
            p = row(9 if key == "submitted" else 1)
            label(p, key.title() + ": ", bold=True)
            label(p, str(issue[key]))
    if issue.get("license"):
        label(row(10), "License", bold=True)
        if issue.get("license-text"):
            label(row(3), issue["license-text"])
        label(row(3), issue.get("license-name", "License"), link=issue["license"])
