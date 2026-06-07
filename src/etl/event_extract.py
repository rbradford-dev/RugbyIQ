"""
Event extraction from rugby commentary transcript.

Scans the timestamped commentary (parsed from YouTube captions) for rugby
play-by-play events using keyword/regex patterns. Each detected event keeps
its absolute match time and the evidence text, so every row is auditable
back to the commentary that produced it.

DESIGN NOTES / HONEST LIMITS
- This is COMMENTARY-DERIVED event detection, not spatial tracking. It
  captures discrete, verbally-announced events (try, penalty, scrum, kick,
  card, etc.) with the timestamp of the commentary mention.
- Commentary lag: the spoken mention trails the on-pitch action by ~1-4s,
  and a phrase like "that's a penalty" may precede the formal award. Times
  are commentary-time, not officiating-time.
- False positives are possible (a commentator saying "no try" still trips
  the 'try' pattern). We capture evidence text so these are reviewable, and
  we apply light negation filtering.
- Possession %, territory %, meters: NOT derivable here. Out of scope for
  the caption-only path (would need scoreboard OCR + tracking).
"""
import re
import csv
import sys
from parse_captions import parse_srv3, merge_lines, fmt_clock


# Ordered patterns. First match wins per line to avoid double-counting.
# Each: (event_type, compiled regex, optional negation guard)
#
# PRECISION NOTE: ASR commentary is noisy and "try" as a verb is extremely
# common. Scoring-event patterns therefore require explicit scoring CONTEXT
# (e.g. "try for South Africa", "scored a try", "dives over", "touches down")
# rather than the bare word, which collapses verb/noun false positives.
EVENT_PATTERNS = [
    ("PENALTY_TRY",  r"\bpenalty try\b", None),
    ("TRY",          r"(\btry (?:for|to the|under the posts)\b"
                     r"|\b(?:scored?|scores|grabs|gets|has|finishes|finished|dot(?:s|ted)? down|touch(?:es|ed)? down|dives over|crosses(?: the line)?|grounds it)\b[^.]{0,30}\btry\b"
                     r"|\btry\b[^.]{0,20}\bfor (?:south africa|france)\b"
                     r"|\b(?:first|second|third|fourth|fifth|sixth|seventh) (?:test )?try\b"
                     r"|\bover (?:in|for) the corner\b|\bgrounds it\b|\bdives over\b)",
                     r"\b(no try|held up|disallow|knock|forward pass|so close|nearly a try|almost|looking for (?:the|their)|try and|try to(?! the)|try things|try it|to try)\b"),
    ("CONVERSION",   r"\b(conversion|convert(?:s|ed)|adds the (?:two|extras)|extras? are good)\b", None),
    ("PEN_GOAL",     r"\b(penalty goal|kicks? (?:it )?at goal|slots? (?:it|the penalty)|nails the penalty|three points (?:from|for) the (?:tee|boot)|over (?:it goes )?from the tee)\b", None),
    ("CARD_RED",     r"\b(red card|sent off|red for|shown red)\b", None),
    ("CARD_YELLOW",  r"\b(yellow card|sin[ -]?bin(?:ned)?|shown yellow|ten minutes in the bin|off for ten)\b", None),
    ("PENALTY",      r"\b(penalty (?:to|for|against|South Africa|France)|penalis(?:e|ed)|infringe(?:ment|d)?|not releasing|hands in the ruck|offside)\b",
                     r"\b(penalty goal|penalty try)\b"),
    ("KNOCK_ON",     r"\b(knock[- ]?on|knocked it on|knocked on|spills it forward|handling error)\b", None),
    ("TURNOVER",     r"\b(turnover|won it back|stolen at the|counter[- ]?ruck(?:ed)?|jackal(?:s|ed)?(?: turnover)?)\b", None),
    ("LINEOUT",      r"\b(line[- ]?out|overthrow(?:n)?|stolen lineout)\b", None),
    ("SCRUM",        r"\bscrum\b", r"\bscrum half\b"),  # exclude positional 'scrum half'
    ("MAUL",         r"\b(rolling maul|driving maul|maul(?:s|ing)?\b)", None),
    ("KICK_TERRITORIAL", r"\b(box kick|up and under|garry ?owen|kicks? (?:for|to) touch|clearance kick|territorial kick|hacks? (?:it )?(?:ahead|on)|kicks? (?:it )?long)\b", None),
    ("LINE_BREAK",   r"\b(line break|breaks? (?:the line|through|clear)|half[- ]?break|busts? through|sliced? through)\b", None),
]

COMPILED = [
    (etype, re.compile(pat, re.IGNORECASE),
     re.compile(neg, re.IGNORECASE) if neg else None)
    for (etype, pat, neg) in EVENT_PATTERNS
]


def extract_events(lines: list[dict]) -> list[dict]:
    events = []
    for ln in lines:
        text = ln["text"]
        for etype, rx, neg in COMPILED:
            m = rx.search(text)
            if not m:
                continue
            if neg and neg.search(text):
                continue
            events.append({
                "t_ms": ln["t_ms"],
                "clock": fmt_clock(ln["t_ms"]),
                "half": 1 if ln["t_ms"] < 49 * 60 * 1000 else 2,  # rough; refined later w/ OCR
                "event_type": etype,
                "keyword": m.group(0).lower(),
                "evidence": text,
            })
            break  # first/highest-priority pattern only, per line
    return events


def dedupe_events(events: list[dict], window_ms: int = 90_000) -> list[dict]:
    """Collapse repeated detections of the SAME event_type within a time
    window into a single event. Commentary discusses one incident (a try, a
    card review) across many consecutive lines; without this we over-count.
    Keeps the FIRST mention (closest to the actual on-pitch moment) and
    records how many raw mentions supported it (mention_count) as a rough
    confidence signal."""
    events = sorted(events, key=lambda e: (e["event_type"], e["t_ms"]))
    kept = []
    for e in events:
        if kept and e["event_type"] == kept[-1]["event_type"] \
           and e["t_ms"] - kept[-1]["t_ms"] <= window_ms:
            kept[-1]["mention_count"] += 1
            continue
        e = dict(e)
        e["mention_count"] = 1
        kept.append(e)
    return sorted(kept, key=lambda e: e["t_ms"])


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "data/raw/FRAvRSA_RWC2023.en-orig.srv3"
    out_csv = sys.argv[2] if len(sys.argv) > 2 else "data/processed/FRAvRSA_RWC2023_events.csv"

    segs = parse_srv3(src)
    lines = merge_lines(segs)
    events = extract_events(lines)
    events = dedupe_events(events)

    import os
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["t_ms", "clock", "half", "event_type", "keyword", "mention_count", "evidence"])
        w.writeheader()
        w.writerows(events)

    # Summary
    from collections import Counter
    counts = Counter(e["event_type"] for e in events)
    print(f"Parsed {len(lines)} commentary lines -> {len(events)} events")
    print(f"Wrote: {out_csv}\n")
    print("Event type counts:")
    for etype, n in counts.most_common():
        print(f"  {etype:18} {n}")
    return events


if __name__ == "__main__":
    main()
