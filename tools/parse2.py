#!/usr/bin/env python3
"""Bench v2 parser: warmup-excluded bucket statistics with dispersion.

Usage: parse2.py LOG [LOG...]
Warmup = first 120 s after the first qualifying world sample
(draws >= 1000); bucket = samples with 1500 <= draws < 2500 after warmup.
"""
import re, sys, statistics, random
from datetime import datetime, timedelta

ANSI = re.compile(r"\x1b\[[0-9;]*m")
FPS_RE = re.compile(
    r"([0-9.]+) fps, ([0-9.]+) ms/frame \(([0-9.]+) preparing: copies ([0-9.]+) ms"
    r".*?([0-9]+) draws/frame"
)
THIN_RE = re.compile(
    r"list calls translated by threads of ours per frame \(VICTORY_THIN\): "
    r"([0-9.]+) in ([0-9.]+) ms \(all threads\)"
)
PRESENT_RE = re.compile(
    r"times between presents over [0-9]+ frames: shortest [0-9.]+ ms, "
    r"median ([0-9.]+), 95th percentile ([0-9.]+)"
)


def ts_of(s):
    tok = s.split()[0] if s.split() else ""
    try:
        return datetime.fromisoformat(tok.replace("Z", "+00:00"))
    except Exception:
        return None


def med(xs):
    return round(statistics.median(xs), 1) if xs else None


def iqr(xs):
    if len(xs) < 4:
        return None
    q = statistics.quantiles(xs, n=4, method="inclusive")
    return (round(q[0], 1), round(q[2], 1))


def boot_ci(xs, seed=42, iters=1000):
    if len(xs) < 5:
        return None
    rnd = random.Random(seed)
    meds = sorted(statistics.median(rnd.choices(xs, k=len(xs))) for _ in range(iters))
    return (round(meds[int(0.025 * iters)], 1), round(meds[int(0.975 * iters) - 1], 1))


def parse(path):
    samples, thin, present95 = [], [], []
    flips = patched_site = patch_stdout = 0
    with open(path, errors="replace") as f:
        for raw in f:
            s = ANSI.sub("", raw)
            t = ts_of(s)
            m = FPS_RE.search(s)
            if m and t:
                fps, ms, prep, copies, draws = (
                    float(m.group(1)), float(m.group(2)), float(m.group(3)),
                    float(m.group(4)), int(m.group(5)),
                )
                if draws >= 1000:
                    samples.append((t, fps, prep, copies, draws))
            tm = THIN_RE.search(s)
            if tm and t:
                thin.append((t, float(tm.group(2))))
            pm = PRESENT_RE.search(s)
            if pm:
                present95.append(float(pm.group(2)))
            if "changed after its upload" in s:
                flips += 1
            if "patched site=" in s:
                patched_site += 1
            if s.startswith("patch") and "0x" in s:
                patch_stdout += 1
    out = {"path": path, "world": len(samples)}
    if not samples:
        out["bucket"] = 0
        return out
    cutoff = samples[0][0] + timedelta(seconds=60)
    bucket = [x for x in samples if x[0] >= cutoff and 1500 <= x[4] < 2500]
    post = [x for x in samples if x[0] >= cutoff]
    out["bucket"] = len(bucket)
    out["postwarm_n"] = len(post)
    if post:
        out["fps_med_all"] = med([x[1] for x in post])
        out["prep_med_all"] = med([x[2] for x in post])
        out["copies_med_all"] = med([x[3] for x in post])
        out["draws_med_all"] = med([x[4] for x in post])
    out["bucket"] = len(bucket)
    out["warmup_excluded"] = len(samples) - len([x for x in samples if x[0] >= cutoff])
    if bucket:
        fps = [x[1] for x in bucket]
        out["fps_med"] = med(fps)
        out["fps_iqr"] = iqr(fps)
        out["fps_ci95"] = boot_ci(fps)
        out["prep_med"] = med([x[2] for x in bucket])
        out["copies_med"] = med([x[3] for x in bucket])
    thin_after = [v for (t, v) in thin if t >= cutoff]
    out["thin_med"] = med(thin_after) if thin_after else med([v for _, v in thin])
    out["thin_n"] = len(thin_after) if thin_after else len(thin)
    out["flips"] = flips
    out["flips_per_world"] = round(flips / len(samples), 2) if samples else None
    out["present_p95_med"] = med(present95)
    out["patched_site"] = patched_site
    out["patch_stdout"] = patch_stdout
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: parse2.py LOG [LOG...]")
        raise SystemExit(2)
    for p in sys.argv[1:]:
        r = parse(p)
        print(f"=== {p} ===")
        for k, v in r.items():
            if k != "path":
                print(f"{k}: {v}")
