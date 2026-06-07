"""
End-to-end caption-derived play-by-play pipeline runner.

Usage:
    python -m src.etl.run_pipeline <YOUTUBE_URL> <MATCH_TAG> [--cookies PATH]

Stages:
    1. Fetch en-orig auto-captions via yt-dlp (requires cookies for cloud IPs)
    2. Parse srv3 -> timestamped commentary transcript
    3. Extract + dedupe play-by-play events -> CSV
    4. Render timeline + event-distribution figures

This is the COMMENTARY-DERIVED path. See LIMITS in event_extract.py:
discrete announced events only; no possession%/territory%/tracking metrics.
"""
import os
import sys
import subprocess
import argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def fetch_captions(url: str, tag: str, cookies: str | None) -> str:
    out_tmpl = os.path.join(ROOT, "data", "raw", f"{tag}.%(ext)s")
    cmd = [
        "yt-dlp", "--js-runtimes", "deno", "--remote-components", "ejs:github",
        "--skip-download", "--write-auto-subs",
        "--sub-langs", "en-orig", "--sub-format", "srv3/vtt",
        "-o", out_tmpl, url,
    ]
    if cookies:
        cmd[1:1] = ["--cookies", cookies]
    subprocess.run(cmd, check=True)
    path = os.path.join(ROOT, "data", "raw", f"{tag}.en-orig.srv3")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Caption fetch produced no srv3 at {path}")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("tag", help="short match id, e.g. FRAvRSA_RWC2023")
    ap.add_argument("--cookies", default=None, help="Netscape cookies.txt (needed on cloud IPs)")
    ap.add_argument("--skip-fetch", action="store_true", help="reuse existing srv3")
    args = ap.parse_args()

    sys.path.insert(0, HERE)
    from parse_captions import parse_srv3, merge_lines
    from event_extract import extract_events, dedupe_events
    import build_timeline as bt
    import csv

    srv3 = os.path.join(ROOT, "data", "raw", f"{args.tag}.en-orig.srv3")
    if not args.skip_fetch:
        srv3 = fetch_captions(args.url, args.tag, args.cookies)
    print(f"[1/4] captions: {srv3}")

    lines = merge_lines(parse_srv3(srv3))
    print(f"[2/4] commentary lines: {len(lines)}")

    events = dedupe_events(extract_events(lines))
    out_csv = os.path.join(ROOT, "data", "processed", f"{args.tag}_events.csv")
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["t_ms", "clock", "half", "event_type", "keyword", "mention_count", "evidence"])
        w.writeheader()
        w.writerows(events)
    print(f"[3/4] events: {len(events)} -> {out_csv}")

    ev = bt.load_events(out_csv)
    figdir = os.path.join(ROOT, "outputs", "figures")
    os.makedirs(figdir, exist_ok=True)
    bt.build_timeline(ev, os.path.join(figdir, f"{args.tag}_timeline.png"),
                      f"{args.tag} | Commentary-Derived Event Timeline")
    bt.build_summary_bar(ev, os.path.join(figdir, f"{args.tag}_event_counts.png"),
                         f"{args.tag} | Event Type Distribution")
    print(f"[4/4] figures -> {figdir}/{args.tag}_*.png")


if __name__ == "__main__":
    main()
