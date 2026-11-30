Full name: [YOUR FULL NAME]
Email: [YOUR EMAIL]
Video: [UNLISTED VIDEO LINK — ADD AFTER RECORDING]
Run: `python checker.py /path/to/unzipped_data_pack`

# Ridgeline weather-network quality review

A conservative station-data checker and coordinator-facing health brief for the supplied six-week, eight-station format.

## Contents

- `checker.py` — command-line quality checks; writes `flags.csv` to the current working directory.
- `flags.csv` — generated findings for the supplied pack (the data pack itself is intentionally not included).
- `report.html` — A4-printable network health report.
- `DECISIONS.md` — decision rationale; personal sections must be completed and checked by the author.
- `ai_logs/` — add the complete, unedited AI chat exports required by the brief.

## Run

Requires Python 3.10+ and pandas.

```bash
python -m pip install pandas
python checker.py /path/to/unzipped_data_pack
```

Run from the repository root. The input folder must contain `data/Sxx.csv`; `maintenance_log.md` is optional. The checker creates/overwrites `flags.csv` in the repository root. It does not modify the input pack.

## Checks

- Required columns and timestamp parsing.
- Duplicate timestamps and missing 10-minute intervals across the pack-wide observed window.
- Broad physical bounds for temperature, humidity, pressure, wind, rain and irradiance.
- Exact temperature sentinel-like values (-40°C and 85°C).
- Sustained near-saturated humidity (contiguous runs, not scattered isolated observations).
- Maintenance-linked pressure or wind step changes, comparing seven-day medians before and after the logged event.

The checks are deliberately conservative. A flag is a review/exclusion recommendation, not proof of the physical cause. The checker does not interpolate missing records, deduplicate rows automatically, or fabricate corrected sensor values.

## Known limitations / not completed

- NMEA GPS sentences are not yet parsed for receiver validity or logger-clock offsets.
- The maintenance parser recognizes a small set of pressure/anemometer keywords; different wording may not trigger a comparison.
- A pack-wide window is used to identify missing intervals; deployments with intentionally different start/end dates need an explicit station schedule.
- The current rule set is a practical baseline, not a validated production quality-control standard. Thresholds should be tested on independent packs and false positives reviewed.

## Before submitting

1. Rename the GitHub repository to `firstname-lastname` using your actual name.
2. Replace the first four README lines with your real name, email and recording link.
3. Complete the personal sections of `DECISIONS.md` in your own words and verify the solar-noon arithmetic by hand.
4. Add complete AI chat exports to `ai_logs/`; do not claim this folder is complete until you add them.
5. Keep the supplied data pack out of the public repository. The assignment says it must not be committed or shared.
6. Test the one-command run from a clean clone and check the generated `flags.csv`.
7. Record the required three-minute walkthrough and submit the form linked in the assignment PDF.
