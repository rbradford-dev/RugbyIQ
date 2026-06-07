# Caption-Derived Play-by-Play Pipeline (prototype)

Status: **working prototype**, validated on one match. This is the
YouTube-commentary path for generating play-by-play event data when no paid
match-data API key is available.

## What it does

```
YouTube match video
   │  yt-dlp  (en-orig auto-captions, srv3 word-level timing)
   ▼
data/raw/<TAG>.en-orig.srv3
   │  parse_captions.py   (srv3 XML → timestamped commentary lines)
   ▼
merged commentary transcript
   │  event_extract.py    (regex event tagging + temporal de-dup)
   ▼
data/processed/<TAG>_events.csv      ← the play-by-play CSV
   │  build_timeline.py
   ▼
outputs/figures/<TAG>_timeline.png + <TAG>_event_counts.png
```

One-shot runner:
```bash
python -m src.etl.run_pipeline "<YOUTUBE_URL>" "<TAG>" --cookies cookies.txt
# reuse already-downloaded captions:
python -m src.etl.run_pipeline "<URL>" "<TAG>" --skip-fetch
```

## Validated run — France v South Africa, RWC 2023 QF

Source: World Rugby official full replay (`RQUy1eyns_Y`, 1h38m).
Output: 1014 commentary lines → **58 deduped events**.
Ground-truth cross-check (final score SA 29–28):
- Correctly detected **Etzebeth's 67th-min match-winning try** ("etth has the try for South Africa").
- Correctly detected France's first-half tries and the foul-play **yellow-card / bunker review** sequence (~42 min).

## What this path CAN and CANNOT produce

CAN (reliably):
- Discrete, announced events with broadcast-clock timing: tries, conversions,
  penalties, scrums, lineouts, cards, knock-ons, turnovers, territorial kicks.
- Event distribution + timeline visualizations.

CANNOT (by design — caption-only):
- Possession % / territory % — would need scoreboard OCR + tracking.
- Meters gained, ruck counts, tackle counts — need spatial tracking.
- Reliable **player attribution** — ASR mangles names ("antoan dupon" =
  Antoine Dupont). Event *types* survive ASR; player *names* do not.

## Known limitations (honest)

1. **Commentary time ≠ officiating time.** Timestamps are when the commentator
   spoke, trailing the on-pitch action by ~1–4s, on the broadcast clock
   (includes pre-match/HT padding), not the 0–80 match clock.
2. **Residual false positives.** Historical references ("scored a try four
   years ago") can slip through. `evidence` + `mention_count` columns are kept
   on every row so each event is auditable back to its source line.
3. **Half assignment is approximate** until scoreboard OCR is added to anchor
   the real match clock.

## Next steps (not yet built)
- Scoreboard OCR (score + game clock) to convert broadcast time → match minute
  and derive a reliable scoring timeline.
- LLM-assisted event tagging pass to cut residual false positives and attempt
  player attribution from context.
- Aggregate per-team event rates → partial `MatchStats` rows for the existing
  `src/features` schema.

## Data-source note
Genuine possession-level/tracking data is paid-tier (Sportradar Gold, DSG).
This caption path is the free fallback and is intentionally scoped to what
commentary can support. Do not present its possession estimates as
tracking-grade truth.
