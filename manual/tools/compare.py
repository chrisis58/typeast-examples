"""Compare a generated DOCX against a reference, optionally with two Word exports."""
from argparse import ArgumentParser
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from docx import Document


def media(path):
    with ZipFile(path) as archive:
        return Counter(sha256(archive.read(n)).digest()
                       for n in archive.namelist() if n.startswith("word/media/") and not n.endswith("/"))


def page_settings(doc):
    return [(s.page_width, s.page_height, s.top_margin, s.bottom_margin, s.left_margin,
             s.right_margin, s.header_distance, s.footer_distance) for s in doc.sections]


def tables(doc):
    return [[tuple(c.text for c in row.cells) for row in t.rows] for t in doc.tables]


def text_differences(expected, actual):
    if len(expected) != len(actual):
        raise ValueError(f"Different lengths: {len(expected)} and {len(actual)}")
    return sum(x != y for x, y in zip(expected, actual))


def compare_docx(reference, result):
    a, b = Document(reference), Document(result)

    def shapes(d):
        return [(s.width, s.height) for s in d.inline_shapes]

    left, right = tables(a), tables(b)

    def geometry(ts):
        return [[len(r) for r in t] for t in ts]

    for key, x, y in (
        ("sections and page geometry", page_settings(a), page_settings(b)),
        ("table geometry", geometry(left), geometry(right)),
        ("embedded media", media(reference), media(result)),
        ("inline picture dimensions", shapes(a), shapes(b)),
    ):
        if x != y:
            raise ValueError(f"Mismatch in {key}")
    print(f"{len(b.tables)} tables and {len(b.inline_shapes)} pictures. Page and grid checks passed.")
    for name, x, y in (
        ("paragraphs", [p.text for p in a.paragraphs], [p.text for p in b.paragraphs]),
        ("cells", [c for t in left for r in t for c in r], [c for t in right for r in t for c in r]),
    ):
        count = text_differences(x, y)
        print(f"{name}: {count} of {len(x)} differ before removing literal Markdown delimiters")
        if any(l.replace("`", "").replace("*", "") != r for l, r in zip(x, y) if l != r):
            raise ValueError(f"Unexpected text difference in {name}")


def check_steps(lines):
    """Check this edition's continuous Word numbering, including section changes."""
    numbers = [int(m[1]) for line in lines if (m := re.match(r"^\s*(\d+)\.\s+", line))]
    for expected, actual in enumerate(numbers, 1):
        if actual != expected:
            raise ValueError(f"Expected step {expected}, found {actual}. Check pagination before export.")
    if len(numbers) != 42:
        raise ValueError(f"Expected 42 numbered steps, found {len(numbers)}")


def compare_pdf(reference, result):
    import pypdfium2 as pdfium
    from PIL import ImageChops

    with pdfium.PdfDocument(reference) as a, pdfium.PdfDocument(result) as b:
        if len(a) != len(b):
            raise ValueError(f"{len(a)} versus {len(b)} pages. Use two exports from the same Word.")
        generated_lines = []
        pixels = changed = same = 0
        for index in range(len(a)):
            x, y = a[index], b[index]
            if x.get_size() != y.get_size():
                raise ValueError(f"Different page sizes on page {index + 1}")
            left = x.get_textpage().get_text_bounded().splitlines()
            right = y.get_textpage().get_text_bounded().splitlines()
            generated_lines.extend(right)
            if len(left) != len(right):
                raise ValueError(f"Page {index + 1} has {len(left)} versus {len(right)} extracted lines")
            images = [p.render(scale=96 / 72).to_pil().convert("RGB") for p in (x, y)]
            difference = ImageChops.difference(*images)
            # A pixel counts once if any colour channel differs by more than 16.
            red, green, blue = difference.split()
            hist = ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()
            count = sum(hist[17:])
            if count:
                print(f"Page {index + 1:2d}: {count / sum(hist):.3%} changed")
            else:
                same += 1
            pixels += sum(hist)
            changed += count
            x.close()
            y.close()
        check_steps(generated_lines)
        print(f"{len(b)} pages. {same} below threshold throughout. Changed pixels: {changed / pixels:.4%}")


def compare_print(upstream, generated):
    """Check this edition's page boundaries across LibreOffice and Word."""
    import pypdfium2 as pdfium

    def body(page, number):
        lines = page.get_textpage().get_text_bounded().splitlines()
        # PDF text order puts the running folio second in Word and last in Writer.
        if lines[1].strip() == str(number):
            return lines[2:]
        if lines[-1].strip() == str(number):
            return lines[1:-1]
        raise ValueError(f"Cannot identify folio on page {number}")

    def normalize(lines):
        return re.sub(r"[\s`*\u00ad]", "", "".join(lines))

    with pdfium.PdfDocument(upstream) as a, pdfium.PdfDocument(generated) as b:
        if len(a) != len(b):
            raise ValueError(f"Print page count: {len(a)} versus {len(b)}")
        generated_lines = []
        for i in range(len(a)):
            original, result = body(a[i], i + 1), body(b[i], i + 1)
            generated_lines.extend(result)
            for line in (0, -1):
                if normalize([original[line]])[:10] != normalize([result[line]])[:10]:
                    raise ValueError(f"Check the page boundary on page {i + 1}")
            if normalize(original) != normalize(result):
                print(f"Review extracted text order or line breaks on page {i + 1}")
        check_steps(generated_lines)
        print(f"Print first/last line prefixes match on {len(b)} pages.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("generated", type=Path)
    parser.add_argument("--pdf", type=Path, nargs=2, metavar=("ORIGINAL_WORD", "GENERATED_WORD"))
    parser.add_argument("--print-pdf", type=Path, nargs=2, metavar=("UPSTREAM", "PRINT"))
    args = parser.parse_args()
    compare_docx(args.original, args.generated)
    if args.pdf:
        compare_pdf(*args.pdf)
    if args.print_pdf:
        compare_print(*args.print_pdf)
