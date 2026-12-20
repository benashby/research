"""r6c: CPU samples (Nsight Systems, process-tree sampling with DWARF backtraces) by module and
by function, ORT 1.24.4 vs 1.32.0, stock export, 10 calls after warm-up.

Reads each <name>.sqlite: COMPOSITE_EVENTS (one row per sample: id, globalTid, start) and
SAMPLING_CALLCHAINS (id, symbol, module, stackDepth; depth 0 = the leaf), with StringIds for
names. Reports, per profile: samples, then leaf samples per module, the top leaf functions, and
inclusive samples per module (a sample counts once per module anywhere on its stack).
Usage: analyze_r6c.py <dir> [top N]
"""
import collections, os, sqlite3, sys

d = sys.argv[1]
top = int(sys.argv[2]) if len(sys.argv) > 2 else 12


def short(s):
    return os.path.basename(s) if s else "?"


for name in ("stock-1.24.4-new", "stock-1.32.0-new", "stock-1.24.4-repeat", "stock-1.32.0-repeat"):
    db = os.path.join(d, name + ".sqlite")
    if not os.path.exists(db):
        print(name, "missing"); continue
    con = sqlite3.connect(db)
    s = {i: v for i, v in con.execute("select id, value from StringIds")}
    rows = con.execute("select id, symbol, module, stackDepth from SAMPLING_CALLCHAINS").fetchall()
    stacks = collections.defaultdict(list)
    for sid, sym, mod, depth in rows:
        stacks[sid].append((depth, s.get(sym, "?"), short(s.get(mod, "?"))))
    n = len(stacks)
    leaf_mod, leaf_fn, incl_mod = collections.Counter(), collections.Counter(), collections.Counter()
    for frames in stacks.values():
        frames.sort()
        _, fn, mod = frames[0]
        leaf_mod[mod] += 1
        leaf_fn[(mod, fn[:70])] += 1
        for m in {m for _, _, m in frames}:
            incl_mod[m] += 1
    print(f"== {name}: {n} samples")
    print("   leaf by module: " + ", ".join(f"{m} {c}" for m, c in leaf_mod.most_common(8)))
    print("   inclusive by module: " + ", ".join(f"{m} {c}" for m, c in incl_mod.most_common(8)))
    for (m, f), c in leaf_fn.most_common(top):
        print(f"      {c:6d}  {m[:28]:28s} {f}")
