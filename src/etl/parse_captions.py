"""
Parse YouTube srv3 (timedtext format=3) caption XML into a clean,
timestamped commentary transcript.

srv3 structure: <p t="ms" d="ms">  with child <s> word tokens carrying
relative offsets. We collapse each <p> into a line with an absolute
start time. Blank/duplicate continuation <p> blocks are skipped.

Output: list of {t_ms, t_clock, mmss, text}.
"""
import re
import sys
import html
from xml.etree import ElementTree as ET


def parse_srv3(path: str) -> list[dict]:
    tree = ET.parse(path)
    root = tree.getroot()
    body = root.find("body")
    if body is None:
        raise ValueError(f"No <body> element in caption file: {path}")
    out = []
    for p in body.findall("p"):
        t_ms = int(p.get("t", "0"))
        # Gather text: direct text + all <s> children
        parts = []
        if p.text:
            parts.append(p.text)
        for s in p.findall("s"):
            if s.text:
                parts.append(s.text)
            if s.tail:
                parts.append(s.tail)
        text = "".join(parts).strip()
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text)
        if not text:
            continue
        out.append({"t_ms": t_ms, "text": text})
    return out


def fmt_clock(ms: int) -> str:
    s = ms // 1000
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    if h:
        return f"{h:d}:{m:02d}:{sec:02d}"
    return f"{m:02d}:{sec:02d}"


def merge_lines(segs: list[dict], gap_ms: int = 4000) -> list[dict]:
    """Merge consecutive caption fragments into fuller sentences for
    readability and better downstream NLP, breaking on large time gaps."""
    merged = []
    cur = None
    for s in segs:
        if cur is None:
            cur = {"t_ms": s["t_ms"], "text": s["text"]}
            continue
        if s["t_ms"] - cur["t_ms"] <= gap_ms and len(cur["text"]) < 220:
            cur["text"] += " " + s["text"]
        else:
            merged.append(cur)
            cur = {"t_ms": s["t_ms"], "text": s["text"]}
    if cur:
        merged.append(cur)
    for m in merged:
        m["mmss"] = fmt_clock(m["t_ms"])
    return merged


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/raw/FRAvRSA_RWC2023.en-orig.srv3"
    segs = parse_srv3(path)
    merged = merge_lines(segs)
    print(f"# raw segments: {len(segs)} | merged lines: {len(merged)}")
    for m in merged:
        print(f"[{m['mmss']}] {m['text']}")
