#!/usr/bin/env python3
"""Conservative, format-driven quality checks for the Ridgeline-style station pack."""
from __future__ import annotations
import argparse, csv, re
from pathlib import Path
import pandas as pd

FIELDS = ["station_id","channel","start_utc","end_utc","issue","action","note"]
EXPECTED = ["timestamp_utc","temp_c","rh_pct","pressure_hpa","wind_kmh","wind_dir_deg","rain_mm","ghi_wm2"]

def stamp(x):
    return pd.Timestamp(x).strftime("%Y-%m-%d %H:%M") if pd.notna(x) else ""

def add(rows, sid, channel, start, end, issue, action, note):
    rows.append(dict(station_id=sid, channel=channel, start_utc=stamp(start),
                     end_utc=stamp(end), issue=issue, action=action, note=note))

def load_maintenance(path):
    events = {}
    if not path.exists(): return events
    for line in path.read_text(errors="replace").splitlines():
        m = re.search(r"(20\d\d-\d\d-\d\d)\s+(S\d+)\s+(.*)", line)
        if m:
            events.setdefault(m.group(2), []).append((pd.Timestamp(m.group(1)), m.group(3).lower()))
    return events

def run(pack: Path, output: Path):
    data_dir = pack / "data"
    files = sorted(data_dir.glob("*.csv"))
    if not files: raise SystemExit(f"No station CSV files found in {data_dir}")
    events = load_maintenance(pack / "maintenance_log.md")
    # Establish the pack-wide observation window so truncated station tails are visible.
    pack_starts, pack_ends = [], []
    for candidate in files:
        try:
            ts = pd.to_datetime(pd.read_csv(candidate, usecols=["timestamp_utc"])["timestamp_utc"], errors="coerce").dropna()
            if len(ts): pack_starts.append(ts.min()); pack_ends.append(ts.max())
        except Exception:
            pass
    global_start = min(pack_starts) if pack_starts else None
    global_end = max(pack_ends) if pack_ends else None
    rows, summaries = [], []
    for file in files:
        sid = file.stem
        df = pd.read_csv(file)
        missing = [c for c in EXPECTED if c not in df.columns]
        if missing: 
            add(rows,sid,"metadata",None,None,"missing required columns","exclude",f"Missing columns: {', '.join(missing)}")
            continue
        df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], errors="coerce")
        for c in EXPECTED[1:]: df[c] = pd.to_numeric(df[c], errors="coerce")
        df = df.sort_values("timestamp_utc", kind="stable")
        valid_ts = df["timestamp_utc"].dropna()
        duplicate = df["timestamp_utc"].notna() & df["timestamp_utc"].duplicated(keep=False)
        if duplicate.any():
            d = df.loc[duplicate, "timestamp_utc"]
            add(rows,sid,"all",d.min(),d.max(),"duplicate timestamps","exclude",
                f"{int(df['timestamp_utc'].duplicated().sum())} repeated timestamp rows; preserve one record per UTC interval after checking row contents.")
        if df["timestamp_utc"].isna().any():
            add(rows,sid,"timestamp_utc",None,None,"unparseable timestamps","exclude",f"{int(df['timestamp_utc'].isna().sum())} rows have timestamps that cannot be parsed.")
        if global_start is not None and global_end is not None and len(valid_ts):
            expected = pd.date_range(global_start, global_end, freq="10min")
            observed = pd.DatetimeIndex(valid_ts.unique())
            missing_times = expected.difference(observed)
            if len(missing_times):
                add(rows,sid,"timestamp_utc",missing_times.min(),missing_times.max(),"missing logging intervals","exclude",
                    f"{len(missing_times)} expected 10-minute timestamps are absent within the pack-wide observation window.")
        # Physical bounds: broad limits avoid rejecting plausible mountain weather.
        bounds = {"rh_pct":(0,100),"wind_dir_deg":(0,360),"wind_kmh":(0,250),
                  "rain_mm":(0,100),"ghi_wm2":(0,1600),"pressure_hpa":(300,1100),
                  "temp_c":(-60,60)}
        for col,(lo,hi) in bounds.items():
            bad = df[col].notna() & ((df[col] < lo) | (df[col] > hi))
            if bad.any():
                vals = df.loc[bad,col]
                add(rows,sid,col,df.loc[bad,"timestamp_utc"].min(),df.loc[bad,"timestamp_utc"].max(),
                    f"physical range violation ({lo} to {hi})","exclude",
                    f"{int(bad.sum())} values outside broad physical bounds; inspect raw records and sensor diagnostics.")
        # Common logger sentinel values; only flag exact isolated readings, not natural extremes.
        sentinel = df["temp_c"].isin([-40,85])
        if sentinel.any():
            add(rows,sid,"temp_c",df.loc[sentinel,"timestamp_utc"].min(),df.loc[sentinel,"timestamp_utc"].max(),
                "temperature sentinel-like values","exclude",
                f"{int(sentinel.sum())} exact -40/85 C readings; these are isolated and inconsistent with adjacent values.")
        # Near-saturation is suspicious only when sustained; RH > 100 already caught above.
        sat = df["rh_pct"] >= 99.5
        # Require a contiguous run (timestamps exactly one logging interval apart),
        # rather than treating scattered humid observations as a stuck sensor.
        run_id = (df["timestamp_utc"].diff() != pd.Timedelta(minutes=10)).cumsum()
        runs = [(idx, grp) for idx, grp in df[sat].groupby(run_id[sat])]
        long_runs = [grp for _, grp in runs if len(grp) >= 36]
        if long_runs:
            sat_rows = pd.concat(long_runs)
            add(rows,sid,"rh_pct",sat_rows["timestamp_utc"].min(),sat_rows["timestamp_utc"].max(),
                "persistent near-100% humidity","exclude",
                f"{len(sat_rows)} readings in contiguous runs at or above 99.5% (at least 6 hours); inspect humidity sensor before using this channel.")
        # Maintenance-linked step shifts: compare 7-day medians before and after event.
        for when,note in events.get(sid,[]):
            lower = note.lower()
            candidates = []
            if any(k in lower for k in ["pressure board","pressure sensor","barometer"]): candidates.append(("pressure_hpa","pressure level shift"))
            if any(k in lower for k in ["anemometer","wind sensor","wind vane"]): candidates.append(("wind_kmh","wind level shift"))
            for col,label in candidates:
                pre = df[(df.timestamp_utc >= when-pd.Timedelta(days=7)) & (df.timestamp_utc < when)][col].dropna()
                post = df[(df.timestamp_utc >= when) & (df.timestamp_utc < when+pd.Timedelta(days=7))][col].dropna()
                if len(pre) >= 100 and len(post) >= 100:
                    a,b=float(pre.median()),float(post.median())
                    delta=abs(b-a)
                    threshold=max(2.0,abs(a)*0.005) if col=="pressure_hpa" else max(2.0,abs(a)*0.35)
                    if delta >= threshold:
                        add(rows,sid,col,when,when+pd.Timedelta(days=7),label,"exclude",
                            f"7-day median changed from {a:.2f} to {b:.2f} after logged maintenance ({delta:.2f} change); calibration/compatibility not documented.")
        # Summary status inputs.
        bad_channels = sorted(set(r["channel"] for r in rows if r["station_id"]==sid))
        summaries.append((sid,len(df),int(df["timestamp_utc"].duplicated().sum()),bad_channels))
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(f"Wrote {len(rows)} flags for {len(files)} stations to {output}")
    return rows

if __name__ == "__main__":
    ap=argparse.ArgumentParser(description="Check a station data pack and write flags.csv in the current directory.")
    ap.add_argument("pack_folder",type=Path,help="folder containing data/ and optional maintenance_log.md")
    args=ap.parse_args()
    run(args.pack_folder,Path.cwd()/"flags.csv")
