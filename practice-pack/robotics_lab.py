"""Chapter 37. A deterministic, offline, one-dimensional stopping exercise.
Python 3.10+, standard library only. All distances and thresholds are fictional.
"""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

STEP_MS = 50
STEP_S = STEP_MS / 1000
END_MS = 6000
START_DISTANCE = 1.50
SPEED = 0.40
BRAKE_AT = 0.32
MIN_CLEARANCE = 0.20
MAX_AGE_MS = 150
CASES = ("clear", "obstacle", "delayed", "dropout", "weak_brake", "missed_detection")

@dataclass(frozen=True)
class Frame:
    captured: int
    delivery: int
    distance: float | None

def run(case, policy):
    obstacle = case != "clear"
    decel = 0.40 if case == "weak_brake" else 0.80
    pending = []
    latest = None
    x, v = 0.0, SPEED
    braking = False
    reason, brake_time, stopped = "-", None, None
    rows = []
    for t in range(0, END_MS, STEP_MS):
        gap = START_DISTANCE - x if obstacle else None
        estimate = None if case == "missed_detection" else gap
        delay = 300 if case == "delayed" and t >= 1000 else 0
        if not (case == "dropout" and t >= 1000):
            pending.append(Frame(t, t+delay, estimate))
        arrived = [f for f in pending if f.delivery <= t]
        pending = [f for f in pending if f.delivery > t]
        if arrived:
            latest = max(arrived, key=lambda f:f.captured)
        age = t-latest.captured if latest else None
        stale = age is None or age > MAX_AGE_MS
        close = latest is not None and latest.distance is not None and latest.distance <= BRAKE_AT + 1e-9
        if not braking and (close or (policy == "guarded" and stale)):
            braking = True
            brake_time = t
            reason = "stale frame" if stale and policy == "guarded" else "range"
        after = max(0.0,round(v-decel*STEP_S,8)) if braking else v
        x += (v+after)*STEP_S/2
        if after == 0 and stopped is None:
            stopped = t+STEP_MS
        v = after
        rows.append((t,latest.captured if latest else None,age,latest.distance if latest else None,
                     reason if braking else "continue",round(x,4),round(v,4),
                     round(START_DISTANCE-x,4) if obstacle else None))
    clearance = round(START_DISTANCE-x,4) if obstacle else None
    passed = (stopped is not None and clearance >= MIN_CLEARANCE) if obstacle else (x>=1.2 and not braking)
    return (passed,brake_time,stopped,clearance), rows

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy",choices=("range-only","guarded"),default="guarded")
    parser.add_argument("--case",choices=CASES)
    parser.add_argument("--trace",type=Path,help="Write detailed trace CSV for one selected case.")
    parser.add_argument("--gate",action="store_true",help="Exit with status 1 if any selected scenario fails.")
    args=parser.parse_args()
    if args.trace and not args.case:parser.error("--trace needs one --case")
    print("case | result | brake ms | stopped ms | final signed clearance, m")
    failures = 0
    for case in ([args.case] if args.case else CASES):
        (passed,start,stop,gap),rows=run(case,args.policy)
        failures += int(not passed)
        print(case, "PASS" if passed else "FAIL", start, stop, gap,sep=" | ")
        if args.trace:
            with args.trace.open("w",newline="",encoding="utf-8") as f:
                w=csv.writer(f)
                w.writerow(("tick_start_ms","exposure_ms","age_ms","estimated_gap_start_m","action",
                            "position_end_m","speed_end_m_s","true_gap_end_m"))
                w.writerows(rows)
    if args.gate and failures:
        raise SystemExit(1)

if __name__=="__main__":main()
