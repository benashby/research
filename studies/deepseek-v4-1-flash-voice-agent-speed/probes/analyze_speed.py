#!/usr/bin/env python3
"""The article's tables from results/raw/*.csv.   python3 probes/analyze_speed.py [results/raw]"""
import collections, csv, sys

D = sys.argv[1] if len(sys.argv) > 1 else "results/raw"
rows = lambda n: list(csv.DictReader(open(f"{D}/{n}.csv")))


def pct(x, p):
    x = sorted(x); k = (len(x) - 1) * p; f = int(k)
    return x[f] + (x[min(f + 1, len(x) - 1)] - x[f]) * (k - f)


q = lambda x: f"{pct(x, .5):6.2f} {pct(x, .95):6.2f} n={len(x)}" if x else "-"
T, C = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows("turns"):
    if r["first_speech_s"]:
        T[r["arm"]]["tool" if int(r["calling_segments"]) else "plain"].append(float(r["first_speech_s"]))
        T[r["arm"]]["all"].append(float(r["first_speech_s"]))
for r in rows("model-calls"):
    if r["is_tool_call"] == "1":
        C[r["arm"]]["ready"].append(float(r["done_s"])); C[r["arm"]]["tokens"].append(int(r["completion_tokens"]))
    if r["tokens_per_s"] and int(r["completion_tokens"] or 0) >= 8:
        C[r["arm"]]["tps"].append(float(r["tokens_per_s"]))
    elif not r["tokens_per_s"] and int(r["completion_tokens"] or 0) >= 20 and float(r["done_s"]) > float(r["first_token_s"] or 9e9):
        C[r["arm"]]["tps"].append((int(r["completion_tokens"]) - 1) / (float(r["done_s"]) - float(r["first_token_s"])))
print("arm | first words, plain reply p50 p95 | first words after a tool call p50 p95 | tool call written p50 p95 | call tokens p50 p95 | tokens/s p50")
for a in sorted(T):
    print(f"{a:6}| {q(T[a]['plain'])} | {q(T[a]['tool'])} | {q(C[a]['ready'])} | {q(C[a]['tokens'])} | {pct(C[a]['tps'], .5) if C[a]['tps'] else 0:.0f}")
print("\narm callers | first words, all turns p50 p95")
N = collections.defaultdict(list)
for r in rows("concurrency"):
    N[r["arm"], int(r["callers"])].append(float(r["first_speech_s"]))
for k in sorted(N):
    print(f"{k[0]} {k[1]:2} | {q(N[k])} over 1 s {100 * sum(x > 1 for x in N[k]) / len(N[k]):.0f}%")
print("\nturns that failed their check, by dialogue and turn")
F, A = collections.defaultdict(collections.Counter), collections.Counter()
for r in rows("turns"):
    A[r["arm"]] += 1
    if r["passed"] == "0":
        F[r["arm"]][f"dialogue {r['dialogue']} turn {r['turn']}"] += 1
for a in sorted(A):
    print(f"{a:6} {A[a] - sum(F[a].values())} of {A[a]} passed", dict(F[a]) or "")
