# DECISIONS

> **Personalize before submitting.** The assignment explicitly asks for this document in your own words and says it will be discussed in interview. Replace every `[WRITE... ]` prompt with your own honest account. Do not claim an AI mistake that did not happen.

## 1. The visit

I would send the technician to **S05 (Eastside Rec Centre)**. The humidity channel has 451 values above 100% and long runs at or above 99.5%; the volunteer also raised the issue in the 10 March note. My first check would be a side-by-side comparison with a trusted handheld hygrometer, followed by inspection of the probe, cable and shield for moisture or contamination. I would not apply a mathematical correction until the sensor has been checked.

S02 is my second choice: its pressure-board replacement was not calibrated and the seven-day median changed by 13.1 hPa. I rank S05 first because the humidity fault is repeatedly physically impossible over multiple days and is independently corroborated by the volunteer's observation. The S02 issue is serious but isolated to one channel and begins after a clearly dated intervention.

## 2. Least certain call

**[WRITE IN YOUR OWN WORDS: choose one specific flag, likely the S06 near-saturated humidity run or the S07 wind shift. Explain evidence for and against the flag, and name the single piece of evidence that would settle it—for example, an independent reference measurement or the replacement sensor's calibration/specification.]**

## 3. Where the AI was wrong

**[WRITE IN YOUR OWN WORDS: quote one or two actual suggestions from your AI chat that you checked and found wrong. Explain the check that exposed the error. If you did not catch an AI error, say so honestly and describe one suggestion you independently verified rather than inventing a failure.]**

## 4. Next year: 500 stations, unattended

I would keep cheap deterministic checks for schema errors, impossible physical ranges, duplicate timestamps, missing intervals and sustained sensor plateaus. I would add a station/channel baseline, alert severity, confidence and a review queue so repeated low-value flags can be grouped. I would monitor false-positive rates and version thresholds rather than silently changing them. I would drop rules that treat a single extreme weather value as proof of sensor failure. I would refuse to automatically “correct” readings or declare a station scientifically valid without reference measurements and a human review path for consequential decisions.

## 5. By hand: solar noon at S04, 20 March 2025

S04 is at longitude **105.146° W**. Earth rotates 15° per hour, so the longitude offset from Greenwich is:

- 105.146 ÷ 15 = **7.01 hours** west of UTC.
- Local mean solar noon is therefore approximately **12:00 + 7.01 = 19:00.6 UTC**.
- The equation of time on 20 March shifts apparent solar noon by only several minutes, so a reasonable estimate is **about 19:08 UTC** (roughly 19:00–19:10 UTC).

This is useful as an independent sanity check on the station clock and the timing of the sunlight curve. It is not proof that the largest recorded irradiance value must occur at that exact instant: clouds, sensor exposure and measurement noise can move the observed peak.
