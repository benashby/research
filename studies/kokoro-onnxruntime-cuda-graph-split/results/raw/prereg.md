# Pre-registration: the headline comparisons and their tests

Written 2026-12-18 09:25 MST, after r7 started (09:08) and before any r7 result was read.
r3/r4/r5 results (exploratory, ungated) were seen; they motivated these choices.

## Headline 1: layout (RTX 3090, r7, gated)
Question: on the same card and corpus, is the flat all-GPU decoder with CUDA graphs on ORT 1.32.0
faster per call than (a) the Dec 17 post's design (19-If split on ORT 1.24.4) and (b) the stock
export on ORT 1.24.4 (the post's baseline), in both regimes (whole items, engine chunks)?
Metric: per-call latency p50 and p95 over protocol p1 of the held-out odd half.
Unit of replication: the trial (a fresh process); 5 trials per configuration, interleaved.
Test: for each trial t, the paired difference d_t = metric(config) - metric(reference) uses the
trial-t runs of both. Report the mean of d over 5 trials with a 95% interval from a bootstrap over
trials (10,000 resamples) and every trial's value. Claim "faster" only if the interval excludes 0.
Contamination: every trial records host.other_share; the analysis reports (i) all trials and
(ii) trials with other_share < 0.25 and foreign GPU samples below the median; a conclusion that
differs between (i) and (ii) is reported as not established.

## Headline 2: the level fix (r4-dec, done before this note; listed for completeness)
Comparison: decoder-only level vs PyTorch on identical inputs, stock-equivalent vs fixnorm.
Test: median per-item level difference with p5/p95; "fixed" if |median| < 0.1 dB. (Result was
seen before this note; it is reported as observed, not as a pre-registered test.)

## Headline 3: real-time capacity (rt_sim, after r7)
Question: how many concurrent sessions can one RTX 3090 serve with p99 time-to-first-audio under
100 ms and no underrun, for (a) the post's design and (b) the flat CUDA-graph build?
Sessions 1, 2, 4, 8, 12, 16 (and up until the limit fails); 3 seeds each; capacity is the largest
N where every seed meets both conditions.

## Not pre-registered (reported as exploratory)
Bucket geometry, TF32 speed effect, native C++ vs Python, trim-before-decode, co-tenancy,
batching, and everything on the Blackwell card.

## Amendment 1 (2026-12-18 09:40 MST)
The "clean" view's GPU criterion changed from "foreign GPU samples below the median" to "share of
GPU samples with another process busy at or below the median". Reason: the count grows with run
length, so the long stock runs could never qualify, which biases the view toward the fast
configurations. Changed after seeing partial r7 output (18 of 80 trials, one or two per config);
the paired test itself, the metrics and the 0.25 host threshold are unchanged.
