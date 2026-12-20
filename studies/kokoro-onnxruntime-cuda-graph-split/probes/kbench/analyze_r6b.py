"""r6b: sum ONNX Runtime profiler node events by execution provider and op type, per version.

Each profile covers session create, warm-up and 60 timed chunk calls (p1). Only "Node" events
inside model_run spans after warm-up would be cleanest; the profiler does not mark warm-up, so
this sums every node event and also reports the per-run (model_run) wall times, then divides
node time by the number of model_run events. Usage: analyze_r6b.py <dir>
"""
import collections, glob, json, os, statistics as st, sys

d = sys.argv[1]
by_ver = {}
for f in sorted(glob.glob(os.path.join(d, "*-ortprofile_*.json"))):
    ver = "1.32.0" if "1.32.0" in f else "1.24.4"
    ev = json.load(open(f))
    runs = [e["dur"] for e in ev if e.get("cat") == "Session" and e.get("name") == "model_run"]
    agg = collections.Counter()
    for e in ev:
        if e.get("cat") != "Node" or not e.get("name", "").endswith("_kernel_time"):
            continue
        a = e.get("args", {})
        agg[(a.get("provider", "?"), a.get("op_name", "?"))] += e["dur"]
    by_ver.setdefault(ver, []).append((runs, agg))
for ver, trials in sorted(by_ver.items()):
    runs = [r for t in trials for r in t[0]]
    n = len(runs)
    tot = collections.Counter()
    for _, agg in trials:
        tot.update(agg)
    prov = collections.Counter()
    for (p, _), v in tot.items():
        prov[p] += v
    print(f"== ORT {ver}: {len(trials)} trials, {n} model_run events, model_run median {st.median(runs)/1e3:.1f} ms")
    for p, v in prov.most_common():
        print(f"   {p:28s} {v / n / 1e3:7.2f} ms per run")
    for (p, op), v in tot.most_common(12):
        print(f"      {p[:20]:20s} {op:24s} {v / n / 1e3:7.2f} ms per run")
