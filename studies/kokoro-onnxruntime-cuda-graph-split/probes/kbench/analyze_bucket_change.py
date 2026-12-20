"""Where a new length costs time in a bucketed build: encoder or decoder, and what predicts it.

In the pairs protocol each item is called twice back to back (pair_first, pair_repeat). For each
trial this prints two things, both from first call minus repeat:

1. The pairs split by bucket change. A pair counts as a change when its first call's bucket
   differs from the bucket of the call just before it (the previous pair's repeat); the first
   pair has no predecessor in the protocol and counts as same-bucket. Medians of the total, the
   encoder's and the decoder's share.
2. A cache test. Every timed call of the trial, in order, feeds a least-recently-used list of K
   distinct keys. A pair is predicted to be slow when its key is absent from the list, and it is
   slow when the encoder's difference is above 2 ms. Prints how many pairs each key (token
   count, frame count, bucket) and K predict correctly. This shows a match, not a cause.

Usage: python3 kbench/analyze_bucket_change.py <run dir> <config prefix> [...]
e.g.   python3 kbench/analyze_bucket_change.py runs/r7-headline chunks-flat-graph-132 chunks-flat-eager-dp8-132
Reads <config>-t<k>.json or .json.gz.
"""
import glob, gzip, json, os, statistics as st, sys

SLOW_MS = 2.0
SIZES = (1, 2, 4, 6, 7, 8, 9, 10, 12, 16)


def load(f):
    return json.load(gzip.open(f, "rt")) if f.endswith(".gz") else json.load(open(f))


def pairs_of(calls):
    for i, a in enumerate(calls):
        if a["protocol"] == "pair_first":
            b = calls[i + 1]
            assert b["protocol"] == "pair_repeat" and b["id"] == a["id"], "pairs out of order"
            yield i, a, b


def hits(calls, key, k):
    """Pairs whose slow or fast encoder is predicted by `key` being absent from the last k distinct keys."""
    lru, right = [], 0
    slow = {i: a["enc_ms"] - b["enc_ms"] > SLOW_MS for i, a, b in pairs_of(calls)}
    for i, c in enumerate(calls):
        v = c[key]
        if i in slow:
            right += (v not in lru) == slow[i]
        if v in lru:
            lru.remove(v)
        lru.insert(0, v)
        del lru[k:]
    return right


def med(v):
    return f"{st.median(v):.2f}" if v else "n/a"


run = sys.argv[1]
for cfg in sys.argv[2:]:
    for f in sorted(glob.glob(os.path.join(run, cfg + "-t*.json*"))):
        calls = load(f)["calls"]
        change, same, prev, first = [], [], None, True
        for _, a, b in pairs_of(calls):
            d = tuple(a[k] - b[k] for k in ("ms", "enc_ms", "dec_ms"))
            # The released records say only whether the bucket changed, not which bucket it was.
            changed = a["bucket_changed"] if "bucket_changed" in a else a.get("bucket") != prev
            (change if not first and changed else same).append(d)
            prev, first = b.get("bucket"), False
        n = len(change) + len(same)
        print(os.path.basename(f).split(".json")[0])
        for name, g in (("bucket change", change), ("same bucket", same)):
            t, e, dec = ([x[j] for x in g] for j in range(3))
            print(f"  {name:13} n={len(g):2} median total {med(t)} encoder {med(e)} decoder {med(dec)} ms")
        s = [x for x in change + same if x[1] > SLOW_MS]
        print(f"  slow encoder  n={len(s):2} of {n}: encoder median {med([x[1] for x in s])}, "
              f"decoder median {med([x[2] for x in s])}; total {min(x[0] for x in s):.2f} to {max(x[0] for x in s):.2f} ms")
        for key in ("ids", "frames", "bucket"):
            print(f"  {key:6} predicts " + "  ".join(f"K={k}:{hits(calls, key, k)}" for k in SIZES if calls[0].get(key) is not None))
