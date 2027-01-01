"""Compare each Word PDF to the corresponding unmodified BLS release (offline)."""
from argparse import ArgumentParser
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path
import re

import pdfplumber

ORIGINALS = {
    "2025-05": ("06112025", "a47015259b0943593039057d5cc708fbaaa244158006363395ed4eeed77009a8"),
    "2025-06": ("07152025", "65f843c897f2eae7fa76604ccfb22b280732144b2ef9f5e78c313c45cb1f8513"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(text):
    # Ignore soft line breaks, straight vs curly quotes and typeface differences.
    return re.sub(r"\s+", "", text).translate(str.maketrans("‘’“”", "''\"\"")).casefold()


def match(expected, actual, region):
    a, b = normalized(expected), normalized(actual)
    if a != b:
        changes = [f"{a[i-12:i+24]!r} <> {b[j-12:j+24]!r}"
                   for op, i, _, j, _ in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if op != "equal"]
        raise ValueError(f"{region} differs: {changes[:3]}")


def chart(page, index):
    top, bottom = [(460, 625), (240, 400)][index]
    values = sorted(page.crop((80, top, 570, bottom)).extract_words(), key=lambda item: item["x0"])
    axis = (80, 627, 600, 662) if not index else (80, 412, 600, 446)
    dates = normalized(page.crop(axis).extract_text())
    # Both PDFs may paint a rectangle twice for fill and outline. Compare visible bars once.
    bars = sorted({tuple(round(rect[k], 2) for k in ("x0", "top", "x1", "bottom"))
                   for rect in page.rects if rect["non_stroking_color"] == (0.6, 0.8, 1.0)
                   and top < rect["top"] < bottom})
    numbers = [item["text"] for item in values]
    require(len(numbers) == 13 and len(bars) == sum(float(v) != 0 for v in numbers),
            f"Chart {index+1}: expected a column for every nonzero label")
    return dates, numbers, bars


def story(page, index):
    start, stop, resume = [(133, 443, 665), (20, 227, 450)][index]
    lead = page.crop((0, start, 612, stop)).extract_text()
    end = page.crop((0, resume, 612, 792)).extract_text()
    return lead + end


def compare(period, references, output):
    release, digest = ORIGINALS[period]
    original = references / f"realer_{release}.pdf"
    require(sha256(original.read_bytes()).hexdigest() == digest, f"Unexpected reference: {original}")
    with pdfplumber.open(original) as src, pdfplumber.open(output / f"Real-Earnings-{period}.pdf") as dest:
        require(len(src.pages) == len(dest.pages) == 5, "Expected five pages")
        shifts, heights = [], []
        for i, (a, b) in enumerate(zip(src.pages, dest.pages, strict=True)):
            require((a.width, a.height) == (b.width, b.height) == (612, 792), "Expected Letter")
            if i < 2:
                match(story(a, i), story(b, i), f"Story {i+1}")
                dates, values, bars = chart(a, i)
                labels, printed, marks = chart(b, i)
                require(dates and dates == labels, f"Chart {i+1}: date labels changed")
                require(values == printed, f"Chart {i+1}: {values} <> {printed}")
                for old, new in zip(bars, marks, strict=True):
                    require(max(abs(x-y) for x, y in zip(old, new, strict=True)) < 4,
                            f"Chart {i+1}: moved or inverted column {old} <> {new}")
                    heights.append(abs((old[3]-old[1]) - (new[3]-new[1])))
            elif i < 4:
                match(*(p.crop((320, 56, 580, 80)).extract_text() for p in (a, b)),
                      f"Table {i-1} dates and preliminary flags")
                box = (324.8, 79, 575, 318)
                expected = a.crop(box).extract_words(x_tolerance=0.7)
                actual = b.crop(box).extract_words(x_tolerance=0.7)
                require(len(expected) == len(actual) == 72, f"Table {i-1} has missing or wrapped values")
                for row, (x, y) in enumerate(zip(expected, actual, strict=True)):
                    require(x["text"] == y["text"], f"Table {i-1} cell {row+1}: {x} <> {y}")
                    shifts.append(abs(x["top"] - y["top"]))
                for name, area in (("title", (0, 15, 612, 56)), ("labels", (0, 80, 323, 316)),
                                   ("notes", (0, 319, 612, 455))):
                    match(*(p.crop(area).extract_text(x_tolerance=1).replace(".", "") for p in (a, b)),
                          f"Table {i-1} {name}")
            else:
                for left in (0, 306):
                    area = (left, 0, left+306, 792)
                    match(*(p.crop(area).extract_text() for p in (a, b)), f"Technical Note at x={left}")
        print(f"{period}: 5 Letter pages, prose, 26 chart labels, 144 data cells and both technical columns match. "
              f"Maximum column height difference: {max(heights):.2f} pt. "
              f"Maximum table text vertical shift: {max(shifts):.2f} pt.")


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("references", type=Path, help="Directory containing both original BLS PDFs")
    cli.add_argument("--output", type=Path, default=Path("output"))
    args = cli.parse_args()
    for month in ORIGINALS:
        compare(month, args.references, args.output)
