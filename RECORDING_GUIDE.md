# Three-minute recording guide

Use your own voice and show the raw CSV rows, not slides. Do not show or upload the data pack publicly.

**0:00–0:25 — Set context**
- Open the repository and `README.md`.
- Say the checker reads a folder of station CSVs and writes `flags.csv`; the data pack is kept out of GitHub.

**0:25–1:35 — Strongest flag: S05 humidity**
- Open `data/S05.csv` locally.
- Filter `rh_pct > 100` and show representative timestamps/values (for example, 101%).
- Open `maintenance_log.md` and show the 10 March note about humidity reading 100% all week.
- Open `flags.csv` and explain why persistent values above the physical 100% limit are excluded from the humidity summary, while other channels are not automatically discarded.

**1:35–2:35 — Least certain flag: S06 near-saturated humidity OR another flag you choose**
- Choose the flag you genuinely feel least certain about.
- Show the relevant raw rows and the maintenance note (if any).
- Explain what supports the flag, what could make it a false positive, and what one independent measurement or record would settle it.
- If you choose S06 humidity, be explicit that the log note is about battery/reboot, not a humidity probe repair.

**2:35–3:00 — Close**
- Show the one-hour S05 technician plan in `report.html`.
- State one limitation honestly: GPS NMEA clock validation is not implemented yet.

Keep the recording near three minutes. Replace the example uncertain choice with your own judgement before recording.
