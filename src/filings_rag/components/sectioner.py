import html
import json
import re
from pathlib import Path

RAW = Path("data/raw")
OUT = Path("data/processed/sections")
MIN_SIZE = {"1": 2000, "1A": 2000, "7": 2000, "7A": 500, "8": 2000}
FS_START = "report of independent registered public accounting firm"
MIN_CHARS = 500

HIDDEN = re.compile(r"<(ix:header|script|style)\b.*?</\1>", re.IGNORECASE | re.DOTALL)
LINE_END = re.compile(r"</(p|div|tr|li|h[1-6])>|<br\s*/?>", re.IGNORECASE)
CELL_END = re.compile(r"</t[dh]>", re.IGNORECASE)
TAG = re.compile(r"<[^>]+>")
HEADING = re.compile(
    r"^items?\s*(\d{1,2}[a-c]?)\b(?=\s*(?:[.:|\-\u2013\u2014]|and\b|&|$))",
    re.IGNORECASE,
)


def to_lines(raw):
    text = HIDDEN.sub(" ", raw)
    text = " ".join(text.split())
    text = LINE_END.sub("\n", text)
    text = CELL_END.sub(" ", text)
    text = html.unescape(TAG.sub("", text))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return [line for line in lines if line]


def split_items(lines):
    starts = []
    for index, line in enumerate(lines):
        match = HEADING.match(line)
        if match:
            starts.append((index, match.group(1).upper()))

    sections = {}
    ends = [index for index, _ in starts[1:]] + [len(lines)]
    for (start, item), end in zip(starts, ends, strict=False):
        body = "\n".join(lines[start:end])
        if len(body) >= MIN_CHARS:
            sections[item] = f"{sections.get(item, '')}\n{body}".strip()
    return sections


def move_statements(sections):
    text = sections.get("16", "")
    position = text.lower().find(FS_START)
    if "8" not in sections and position != -1:
        sections["8"] = text[position:]
        sections["16"] = text[:position].strip()
    return sections


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(RAW.rglob("*.htm"))
    for path in files:
        ticker = path.parent.name
        year = path.name.split("_")[0]
        lines = to_lines(path.read_text("utf-8", errors="ignore"))
        sections = move_statements(split_items(lines))
        target = OUT / f"{ticker}_{year}.json"
        target.write_text(json.dumps(sections), encoding="utf-8")

        sizes = {item: len(sections.get(item, "")) for item in MIN_SIZE}
        weak = [item for item, size in sizes.items() if size < MIN_SIZE[item]]
        status = f"CHECK {','.join(weak)}" if weak else "OK"
        print(f"{ticker} {year} {sizes} {status}")
    print(f"\nProcessed {len(files)} filings into {OUT}")


if __name__ == "__main__":
    main()