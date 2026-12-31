"""Named Word styles used by the tender renderers."""
from typeast import StyleSet, StyleSpec

NOTICE_INK = "8C1D22"
FONTS = {"font-east-asian": "宋体", "font-latin": "Times New Roman", "font-color": "000000"}


def para(key, label, size, line, align="left", before=0, after=0, **extra):
    return StyleSpec(key, "paragraph", label, {
        **FONTS, "size-pt": size, "line-spacing-pt": line, "alignment": align,
        "space-before-pt": before, "space-after-pt": after,
        "first-line-chars": 0, "widow-control": True, **extra,
    })


HEADING = {"keep-with-next": True, "bold": True}
BODY = StyleSet("bid.text", (
    para("BidChapter", "投标章标题", 18, 31, "center", after=10, **HEADING, **{"outline-level": 1}),
    para("BidClause", "投标条款标题", 14, 23, before=8, after=4, **HEADING, **{"outline-level": 2}),
    para("BidItem", "投标分项标题", 12, 21, before=5, after=2, **HEADING, **{"outline-level": 3}),
    para("BidBody", "投标正文", 12, 22, "justify", after=4, **{"first-line-chars": 2}),
    para("BidAddress", "投标函称谓", 12, 24, after=6, **{"keep-with-next": True}),
    para("BidNote", "投标表注", 10.5, 18, "justify", before=4),
    StyleSpec("BidFigure", "paragraph", "投标插图", {
        **FONTS, "alignment": "center", "line-spacing": 1.0, "first-line-chars": 0,
        "space-before-pt": 6, "space-after-pt": 0, "keep-with-next": True,
    }),
    para("BidFigureCaption", "投标图题", 11, 19, "center", before=3, after=6, bold=True),
    para("BidCaption", "投标表题", 11, 19, "center", before=6, after=3, **HEADING),
    para("BidSignature", "投标签署栏", 12, 28),
    para("BidField", "投标表单项", 12, 26, before=3, after=3),
    para("BidUnit", "投标计量单位", 10.5, 20, "right", after=4),
))

FRONT = StyleSet("bid.front", (
    para("BidProject", "投标项目名称", 22, 40, "center", 108, 14, bold=True),
    para("BidTitle", "投标文件名称", 30, 52, "center", after=6, bold=True),
    para("BidEdition", "投标分册名称", 16, 30, "center", after=145),
    para("BidDetails", "投标封面信息", 14, 34, **{"left-indent-pt": 60}),
    para("BidDisclaimer", "投标声明", 12, 22, "center", before=66, bold=True,
         **{"font-color": NOTICE_INK}),
    para("BidContents", "投标目录标题", 18, 32, "center", after=10, bold=True),
    para("BidEntry", "投标目录一级", 12, 22, bold=True),
    para("BidSubentry", "投标目录二级", 11, 20, **{"left-indent-pt": 22}),
))

TABLES = StyleSet("bid.forms", (
    StyleSpec("BidGrid", "table", "投标表格", {"table": {
        "borders": {k: 0.5 for k in ("top", "left", "bottom", "right", "insideH", "insideV")},
        "alignment": "center", "allow-row-split": False, "vertical-alignment": "center",
    }}),
    para("BidColumn", "投标表头", 10.5, 17, "center", 4, 4, **HEADING),
    para("BidCell", "投标表文", 10.5, 17, before=4, after=4),
    para("BidAmount", "投标金额", 10.5, 17, "right", 4, 4),
    para("BidMatrix", "投标横表", 10.5, 15, before=2, after=2),
))
