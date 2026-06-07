"""
Build the play-by-play timeline visualization + match summary figure
from the extracted events CSV. This is the visual deliverable for the
caption-derived pipeline prototype.
"""
import csv
import sys
import os
from collections import Counter, defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


EVENT_COLORS = {
    "TRY":              "#1b9e77",
    "PENALTY_TRY":      "#1b9e77",
    "CONVERSION":       "#66c2a5",
    "PEN_GOAL":         "#a6d854",
    "PENALTY":          "#e6ab02",
    "CARD_YELLOW":      "#ffd92f",
    "CARD_RED":         "#d7191c",
    "SCRUM":            "#7570b3",
    "LINEOUT":          "#8da0cb",
    "MAUL":             "#b3b3b3",
    "KNOCK_ON":         "#fc8d62",
    "TURNOVER":         "#e7298a",
    "KICK_TERRITORIAL": "#386cb0",
    "LINE_BREAK":       "#f1a340",
}


def load_events(path):
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            r["t_min"] = int(r["t_ms"]) / 60000.0
            r["mention_count"] = int(r.get("mention_count", 1))
            rows.append(r)
    return rows


def build_timeline(events, out_path, title):
    # Order event types by first appearance for a clean y-axis
    types = list(dict.fromkeys(e["event_type"] for e in sorted(events, key=lambda x: x["t_min"])))
    types = sorted(types, key=lambda t: -sum(1 for e in events if e["event_type"] == t))
    ypos = {t: i for i, t in enumerate(types)}

    fig, ax = plt.subplots(figsize=(15, 7))
    for e in events:
        y = ypos[e["event_type"]]
        size = 60 + 40 * (e["mention_count"] - 1)
        ax.scatter(e["t_min"], y, s=size,
                   color=EVENT_COLORS.get(e["event_type"], "#333333"),
                   edgecolors="black", linewidths=0.6, alpha=0.85, zorder=3)

    # Half-time line (~40 min played; broadcast clock differs, use 49 marker
    # as a rough broadcast midpoint consistent with extraction)
    ax.axvline(49, color="grey", linestyle="--", lw=1, alpha=0.7, zorder=1)
    ax.text(49, len(types) - 0.3, " HT (approx)", color="grey", fontsize=9, va="top")

    ax.set_yticks(range(len(types)))
    ax.set_yticklabels(types, fontsize=10)
    ax.set_xlabel("Broadcast time (minutes)", fontsize=11)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.grid(axis="x", alpha=0.25, zorder=0)
    ax.set_xlim(-2, max(e["t_min"] for e in events) + 3)
    ax.set_ylim(-0.8, len(types) - 0.2)
    ax.invert_yaxis()

    note = ("Marker size ~ commentary mentions (rough confidence). "
            "Times are commentary-derived (broadcast clock), not officiating time.")
    fig.text(0.01, 0.01, note, fontsize=8, color="grey")
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(out_path, dpi=130)
    plt.close()
    return out_path


def build_summary_bar(events, out_path, title):
    counts = Counter(e["event_type"] for e in events)
    items = counts.most_common()
    labels = [k for k, _ in items]
    vals = [v for _, v in items]
    colors = [EVENT_COLORS.get(k, "#333333") for k in labels]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(labels, vals, color=colors, edgecolor="black", linewidth=0.6)
    ax.invert_yaxis()
    for b, v in zip(bars, vals):
        ax.text(v + 0.1, b.get_y() + b.get_height() / 2, str(v),
                va="center", fontsize=10)
    ax.set_xlabel("Event count", fontsize=11)
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.grid(axis="x", alpha=0.25)
    plt.tight_layout()
    plt.savefig(out_path, dpi=130)
    plt.close()
    return out_path


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "data/processed/FRAvRSA_RWC2023_events.csv"
    os.makedirs("outputs/figures", exist_ok=True)
    events = load_events(src)
    t = "France v South Africa — RWC 2023 QF | Commentary-Derived Event Timeline"
    p1 = build_timeline(events, "outputs/figures/FRAvRSA_timeline.png", t)
    p2 = build_summary_bar(events, "outputs/figures/FRAvRSA_event_counts.png",
                           "France v South Africa — RWC 2023 QF | Event Type Distribution")
    print(f"Wrote: {p1}")
    print(f"Wrote: {p2}")
    print(f"Events plotted: {len(events)}")
