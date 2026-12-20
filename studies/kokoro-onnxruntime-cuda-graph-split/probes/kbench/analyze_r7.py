"""The pre-registered r7 analysis (notes/prereg.md, Headline 1).

  python -I kbench/analyze_r7.py runs/r7-headline [--csv OUT.csv] [--json OUT.json]

Per trial file "<regime>-<config>-t<k>.json": p50/p95/p99 of protocol p1, the first-call penalty
(pair_first - pair_repeat, median), thrash p50/p95, session create, peak device memory net of
what was on the GPU before, host.other_share and foreign GPU samples.
Headline test: for each config against each reference (stock-exh-124: the post's baseline;
splitif-v2-124: the post's design), the per-trial paired difference d_k of p50 (and of p95) is
bootstrapped over trials (10,000 resamples, seed 0) for a 95% interval of the mean difference;
"faster" requires the interval to exclude 0. Two views: all trials, and "clean" trials
(host.other_share < 0.25 and the share of GPU samples with another process busy at or below the
median of all trials; a rate, so long runs are not penalised for their length). A
conclusion that differs between the views is reported as not established.
"""
import collections
import glob
import json
import os
import re
import sys

import numpy as np

REFS = ["stock-exh-124", "splitif-v2-124"]


def trial(path):
    r = json.load(open(path))
    by = collections.defaultdict(list)
    for c in r["calls"]:
        by[c["protocol"]].append(c["ms"])
    p1 = np.array(by["p1"])
    pen = np.array(by["pair_first"]) - np.array(by["pair_repeat"])
    return {"p50": float(np.percentile(p1, 50)), "p95": float(np.percentile(p1, 95)),
            "p99": float(np.percentile(p1, 99)), "n": int(len(p1)),
            "penalty": float(np.median(pen)) if len(pen) else None,
            "thrash_p50": float(np.percentile(by["thrash"], 50)) if by["thrash"] else None,
            "thrash_p95": float(np.percentile(by["thrash"], 95)) if by["thrash"] else None,
            "create_s": r["create_ms"] / 1e3, "warm_s": r["warm_total_ms"] / 1e3,
            "peak_mib": r["gpu"]["device_peak_mib"] - r.get("gpu_before_mib", 0),
            "other_share": r.get("host", {}).get("other_share"), "foreign": r["gpu"]["foreign_busy_samples"],
            "foreign_rate": r["gpu"]["foreign_busy_samples"] / max(r["gpu"]["samples"], 1)}


def boot(d, n=10000, seed=0):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, len(d), (n, len(d)))].mean(axis=1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def main():
    root = sys.argv[1]
    runs = collections.defaultdict(dict)  # (regime, config) -> {k: trial}
    for p in glob.glob(os.path.join(root, "*-t*.json")):
        m = re.match(r"(items|chunks)-(.+)-t(\d+)\.json$", os.path.basename(p))
        if m:
            runs[(m.group(1), m.group(2))][int(m.group(3))] = trial(p)
    allf = [t["foreign_rate"] for v in runs.values() for t in v.values()]
    fmed = float(np.median(allf)) if allf else 0

    def clean(t):
        return (t["other_share"] is not None and t["other_share"] < 0.25) and t["foreign_rate"] <= fmed

    out = {"foreign_median": fmed, "configs": {}, "tests": []}
    for (reg, cfg), ts in sorted(runs.items()):
        ks = sorted(ts)
        row = {k: [round(ts[t][k], 3) if ts[t][k] is not None else None for t in ks]
               for k in ("p50", "p95", "p99", "penalty", "thrash_p95", "create_s", "peak_mib", "other_share", "foreign")}
        row["trials"] = ks
        row["clean"] = [t for t in ks if clean(ts[t])]
        out["configs"][f"{reg}/{cfg}"] = row
    for (reg, cfg), ts in sorted(runs.items()):
        for ref in REFS:
            if cfg == ref or (reg, ref) not in runs:
                continue
            rs = runs[(reg, ref)]
            for view in ("all", "clean"):
                ks = [k for k in sorted(set(ts) & set(rs)) if view == "all" or (clean(ts[k]) and clean(rs[k]))]
                if len(ks) < 2:
                    out["tests"].append({"regime": reg, "config": cfg, "ref": ref, "view": view, "n": len(ks)})
                    continue
                rec = {"regime": reg, "config": cfg, "ref": ref, "view": view, "n": len(ks)}
                for metric in ("p50", "p95"):
                    d = [ts[k][metric] - rs[k][metric] for k in ks]
                    mean, lo, hi = boot(d)
                    rec[metric] = {"d_mean": round(mean, 2), "ci95": [round(lo, 2), round(hi, 2)],
                                   "per_trial": [round(x, 2) for x in d],
                                   "faster": hi < 0, "slower": lo > 0}
                out["tests"].append(rec)
    # agreement between views
    for reg, cfg, ref in {(t["regime"], t["config"], t["ref"]) for t in out["tests"]}:
        v = {t["view"]: t for t in out["tests"] if (t["regime"], t["config"], t["ref"]) == (reg, cfg, ref)}
        for metric in ("p50", "p95"):
            a, c = v.get("all", {}).get(metric), v.get("clean", {}).get(metric)
            if a and c and (a["faster"], a["slower"]) != (c["faster"], c["slower"]):
                out.setdefault("not_established", []).append(f"{reg}/{cfg} vs {ref} {metric}")
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    print(f"foreign-rate median {fmed:.4f}")
    for name, row in out["configs"].items():
        print(f"{name:34s} trials {row['trials']} clean {row['clean']}")
        print(f"   p50 {row['p50']}  p95 {row['p95']}  create {row['create_s']}  peak {row['peak_mib']}  other {row['other_share']}")
    for t in out["tests"]:
        if "p50" in t:
            print(f"{t['regime']:6s} {t['config']:22s} vs {t['ref']:15s} {t['view']:5s} n={t['n']} "
                  f"p50 d {t['p50']['d_mean']:+8.2f} {t['p50']['ci95']}  p95 d {t['p95']['d_mean']:+8.2f} {t['p95']['ci95']}")
    print("not established:", out.get("not_established", []))


if __name__ == "__main__":
    main()
