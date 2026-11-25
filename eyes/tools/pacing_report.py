#!/usr/bin/env python3
"""pacing_report.py LOG.csv - summarize a SAWGOD_FRAME_LOG run per scene.

Per scene (field, world map, battle, menu/other):
  pictures, refresh, interval median/p99/max, late intervals (> 1.5 and > 2 refreshes),
  what each picture was: NEW game frame / IN-BETWEEN (repeated id, interpolated) / HELD copy,
  how many pictures each game frame got (3,3,3,4... pattern), GPU ms median/max,
  and for moving field pictures: camera step per picture and its changes (unevenness).
Standard library only.
"""
import csv, statistics, sys
from collections import Counter, defaultdict

def f(r, k, d=0.0):
    try:
        return float(r[k])
    except (KeyError, ValueError, TypeError):
        return d

def scene_of(r):
    if f(r, "battle") or f(r, "scene") == 2:
        return "battle"
    if f(r, "mode7_drawn"):
        return "world map"
    if f(r, "full_ui"):
        return "menu"
    if f(r, "scene") == 1:
        return "field"
    return "other"

def pct(xs, p):
    if not xs:
        return float("nan")
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p / 100 * len(xs)))]

def main(path):
    rows = list(csv.DictReader(open(path, newline="")))
    rows = [r for r in rows if not f(r, "accelerated")]
    if not rows:
        print("no rows"); return
    hz = statistics.median(f(r, "refresh_hz") for r in rows) or 240
    budget = 1000 / hz
    print(f"{path}: {len(rows)} pictures, {rows[-1]['t_ms'] and f(rows[-1],'t_ms')/1000:.1f} s, "
          f"refresh {hz:g} Hz (budget {budget:.2f} ms), vsync {rows[-1].get('vsync')}, "
          f"pacing {'smooth' if f(rows[-1],'pacing') == 1 else 'exact'}, screen {rows[-1].get('screen')}, "
          f"size {rows[-1].get('width')}x{rows[-1].get('height')}")
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[scene_of(r)].append(i)
    for name in ("field", "world map", "battle", "menu", "other"):
        idx = groups.get(name)
        if not idx:
            continue
        iv = [f(rows[i], "frame_ms") for i in idx if i > 0 and scene_of(rows[i - 1]) == name]
        kinds = Counter()
        runs = Counter()
        run = 0
        prev_id = None
        for i in idx:
            r = rows[i]
            rep = f(r, "repeated") == 1
            if not rep:
                kinds["new"] += 1
            elif f(r, "snapped") == 0 and f(r, "interpolation") < 1:
                kinds["in-between"] += 1
            else:
                kinds["held copy"] += 1
            pid = r["picture_frame"]
            if pid != prev_id:
                if prev_id is not None and run:
                    runs[run] += 1
                run = 0
                prev_id = pid
            run += 1
        gpu = [f(rows[i], "gpu_ms") for i in idx if f(rows[i], "gpu_valid") == 1]
        n = len(idx)
        print(f"\n== {name}: {n} pictures ({n / hz:.1f} s at {hz:g} Hz)")
        if iv:
            print(f"  interval ms: median {statistics.median(iv):.3f}  p99 {pct(iv, 99):.3f}  max {max(iv):.3f}  "
                  f"> 1.5 refreshes: {sum(x > 1.5 * budget for x in iv)}  > 2 refreshes: {sum(x > 2 * budget for x in iv)}")
        print("  pictures: " + ", ".join(f"{k} {v} ({100 * v / n:.1f}%)" for k, v in kinds.most_common()))
        top = ", ".join(f"{k}x: {v}" for k, v in sorted(runs.items()) if k <= 8)
        print(f"  pictures per game frame: {top}" + (f", 9+: {sum(v for k, v in runs.items() if k > 8)}" if any(k > 8 for k in runs) else ""))
        if gpu:
            print(f"  GPU ms: median {statistics.median(gpu):.3f}  p99 {pct(gpu, 99):.3f}  max {max(gpu):.3f}  "
                  f"over budget: {sum(g > budget for g in gpu)}")
        cpu = [f(rows[i], "draw_ms") + f(rows[i], "upload_ms") + f(rows[i], "tick_ms") for i in idx]
        print(f"  CPU tick+upload+draw ms: median {statistics.median(cpu):.3f}  max {max(cpu):.3f}")
        # camera motion per picture while moving (field / world map scroll)
        steps, changes, still_in_motion = [], [], 0
        prev_step = None
        for a, b in zip(idx, idx[1:]):
            if b != a + 1 or rows[a]["map"] != rows[b]["map"]:
                prev_step = None; continue
            dx = f(rows[b], "scroll_x") - f(rows[a], "scroll_x")
            dy = f(rows[b], "scroll_y") - f(rows[a], "scroll_y")
            s = (dx * dx + dy * dy) ** 0.5
            if s > 8:  # cut / map change
                prev_step = None; continue
            if prev_step is not None and (s > 0 or prev_step > 0):
                steps.append(s)
                changes.append(abs(s - prev_step))
                if s == 0 and prev_step > 0:
                    still_in_motion += 1
            prev_step = s
        moving = [s for s in steps if s > 0]
        if moving:
            print(f"  camera while moving: {len(moving)} moving pictures, step px median {statistics.median(moving):.3f} "
                  f"max {max(moving):.3f}; speed change per picture median {statistics.median(changes):.3f} "
                  f"p99 {pct(changes, 99):.3f} max {max(changes):.3f}; stops inside motion: {still_in_motion}")

if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
