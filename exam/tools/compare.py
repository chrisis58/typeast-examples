"""Compare two Word exports to the released papers, without reading the manuscript."""
import argparse
from hashlib import sha256
from pathlib import Path
import re

import pdfplumber

HASHES = {
    "standard": "8cc46d7b6d38447b3e0aa45e662da3153b2cb05e1df2d6e3de74722c0c4d8382",
    "large": "29f92b58f2f4f64a5f876c1d3939377a251ff376425de36d0f28c08c1f102d25",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def labels(p):
    result = {}
    for word in p.extract_words(return_chars=True):
        c = word["chars"][0]
        if (word["x0"] < 82 and c["size"] >= 17 and re.fullmatch(r"\d{1,2}\.?", word["text"])):
            index = int(word["text"].rstrip("."))
            require(index not in result, f"Question {index} appears twice on page {p.page_number}")
            result[index] = (word["x0"], p.height - c["matrix"][5])
    return result


def prompt(p, y, large, source):
    """Compare glyphs by baseline, keeping the order of stacked digits and superscripts."""
    tokens = []
    for c in p.chars:
        baseline = p.height - c["matrix"][5]
        if not y - 40 <= baseline < y + (100 if large else 31) or c["x0"] < (95 if large else 85):
            continue
        if c["size"] < (16 if large else 9):
            continue
        s = c["text"].translate(str.maketrans({"{": "×", "}": "÷", "-": "−", "•": ".", "·": "."}))
        if s and (s in "0123456789×÷−+=%.," or s in ("o", "f") and any(ch["text"] == "%" for ch in p.chars)):
            tokens.append((baseline, c["x0"], s))
    # The modified paper draws the division sign as a bar and two dots.
    if large and source:
        for bar in p.rects:
            if 27 < bar["width"] < 30 and 4 < bar["height"] < 5 and y-30 < bar["top"] < y+90:
                tokens.append((bar["top"] + 14, bar["x0"], "÷"))
    lines = []
    for y, x, s in sorted(tokens):
        if not lines or y - lines[-1][0] > 5:
            lines.append((y, []))
        lines[-1][1].append((x, s))
    return ["".join(s for x, s in sorted(chars)) for _, chars in lines]


def answer_area(page, y, large, source):
    if large:
        # Workings on the four long operations each occupy a full page.
        bottom = 785 if len(labels(page)) == 1 else y + 160
        lines = [r for r in (page.lines if source else page.rects)
                 if y-63 <= r["top"] <= bottom and r["width"] > 130 and r["height"] < 5]
        boxes = [r for r in page.rects if y-63 <= r["top"] <= bottom and r["width"] > 130 and r["height"] > 40]
        edges = boxes + lines
    elif source:
        edges = [r for r in page.lines if y-41 <= r["top"] < y+198
                 and r["stroking_color"] == 1 and 1.9 <= r["linewidth"] <= 2.1]
        edges += [r for r in page.rects if y-41 <= r["top"] < y+198 and 97 < r["width"] < 101]
    else:
        edges = [r for r in page.rects if y-41 <= r["top"] < y+198 and
                 isinstance(colour := r["non_stroking_color"], tuple) and len(colour) == 3
                 and colour[0] < 0.1 and colour[-1] > 0.55]
    require(edges, f"No response area on page {page.page_number} near {y:.1f}")
    return (min(r["x0"] for r in edges), min(r["top"] for r in edges),
            max(r["x1"] for r in edges), max(r["bottom"] for r in edges))


def page_text(original, printed, large, questions):
    """Check the wording outside the question areas and the live page fields."""
    i = original.page_number
    a, b = original.extract_text(), printed.extract_text()
    if i > 1:
        footer = f"Page {i}" + ("" if large else " of 20")
        require(footer in b.splitlines()[-1], f"Page {i}: check footer")
    if not questions:
        def content(text):
            compact = re.sub(r"\s+", "", text).casefold()
            # The official print code is replaced by a practice notice.
            return re.sub(r"(?:m00060a0?\d{1,2}20|sta/24/8817/mle|typeast/practice(?:edition)?)$", "", compact)
        require(content(a) == content(b), f"Page {i}: cover, instructions or end matter changed")
    elif large:
        for text in ("Work out", "Show your method."):
            require(a.count(text) == b.count(text), f"Page {i}: {text}")
    else:
        # The original PDF prints the two-mark label on question 25 twice in place.
        marks = re.compile(r"\b[12] marks?\b")
        require(marks.findall(original.dedupe_chars().extract_text()) == marks.findall(b),
                f"Page {i}: scoring strip changed")


def check(reference, output, edition):
    large = edition == "large"
    path = reference / (edition + ".pdf")
    require(sha256(path.read_bytes()).hexdigest() == HASHES[edition], f"Check original PDF: {path}")
    expected = output / ("KS2-Arithmetic-2024" + ("-Large" if large else "") + ".pdf")
    ids, positions, areas = [], [], []
    with pdfplumber.open(path) as ref, pdfplumber.open(expected) as actual:
        require(len(ref.pages) == len(actual.pages), f"{edition}: changed page count")
        for original, printed in zip(ref.pages, actual.pages, strict=True):
            i = original.page_number
            require(abs(original.width - printed.width) < 0.2 and abs(original.height - printed.height) < 0.2,
                    f"{edition}, page {i}: paper size changed")
            questions = 4 <= i <= (20 if large else 17)
            if i < len(ref.pages):
                page_text(original, printed, large, questions)
            if not questions:
                continue
            old, new = labels(original), labels(printed)
            require(list(old) == list(new), f"{edition}, page {i}: questions {list(old)} vs {list(new)}")
            for q, (x, y) in old.items():
                ids.append(q)
                left, baseline = new[q]
                a = prompt(original, y, large, True)
                b = prompt(printed, baseline, large, False)
                require(a == b and a, f"{edition}, q{q}: expected {a}, saw {b}")
                positions.append(max(abs(x-left), abs(y-baseline)))
                rect = answer_area(original, y, large, True)
                observed = answer_area(printed, baseline, large, False)
                diff = [abs(a-b) for a, b in zip(rect, observed, strict=True)]
                require(max(diff) < (14 if large else 9), f"q{q}: check answer area {rect} vs {observed}")
                areas.append(max(diff))
        require(ids == list(range(1, 37)), f"Expected 36 ordered questions, got {ids}")
        require(max(positions) < 7, f"Check question positions: {positions}")
        require("Open Government" in actual.pages[-1].extract_text(), "Missing Crown attribution")
        print(f"{edition}: {len(actual.pages)} A4 pages, 36 matching questions and response areas. "
              f"Maximum label shift {max(positions):.2f} pt, response edge shift {max(areas):.2f} pt.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path, help="Directory with standard.pdf and large.pdf")
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()
    for name in HASHES:
        check(args.originals, args.output, name)
