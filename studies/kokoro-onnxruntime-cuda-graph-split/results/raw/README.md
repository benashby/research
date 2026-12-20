# Kokoro-82M on ONNX Runtime's CUDA provider: run results

The raw results behind the Kokoro-82M article. Each folder is one experiment.
Large JSON and log files are gzipped; research paths
are removed.

| Folder | What it holds |
|---|---|
| `prereg.md` | the pre-registration of the headline comparisons, with its amendment, as written during the study |
| `r7-headline/` | the headline matrix on an RTX 3090: 80 trials, one JSON per trial |
| `r6d-cudnn-swap/` | ONNX Runtime 1.24.4 with cuDNN 9.10 and with cuDNN 9.29, the stock export, 15 trials |
| `r6d2-cudnn-swap/` | the same swap rerun with per-trial host load recorded, 15 trials |
| `r6-nsys/` | Nsight Systems summaries (CSV) and per-call times (logs) of the stock export on 1.24.4 and 1.32.0 |
| `r6c-nsys-cpu/` | CPU sample counts by library and function on both versions (`summary.txt`); the reports themselves are not included |
| `r6b-ortprof/` | ONNX Runtime profiler sums per trial by provider and op (`node_sums.csv`, host time inside nodes) and every run's duration (`runs.csv`); the raw profiles, 912 MB, are not included |
| `r2-placement/` | where each node runs: `placement.json`, and the counts and forced-to-CPU node list read from the verbose log |
| `r5b-curves/` | decoder time against padded frame count |
| `r4-dec/` | the decoder alone on identical encoder outputs, against PyTorch and between builds, including the padding test: one `summary.json` of aggregate metrics per comparison (private-corpus run; per-utterance rows not released) |
| `r8-trim/` | trimming the model's silence padding before decoding: frames cut per chunk (`frames.json`) and the fidelity of the trimmed audio (`q/summary.json`, `q/per_utt.jsonl`) |
| `r13-rtsim/` | the real-time test on the RTX 3090 |
| `b1-headline/` | the headline matrix on an RTX PRO 6000 Blackwell |
| `b1r-headline/` | that matrix again, with the host's load recorded in every trial |
| `r15-audio/` | the sound comparison with PyTorch: the marks set beforehand, the scores of every clip, and `verdict.json` |
| `r16-enc-tf32/` | the same clips with TF32 off in the encoder, and five paired timing trials (`T` before, `T2` after) |
| `r16-listen/` | the ten blind pairs and the answers |
| `r0-anchor/`, `r1-search/`, `r3-matrix/` | runs on the first version's private corpus, as aggregates only |

Runs on the private 200-sentence corpus (`r0`, `r1` and `r3`) keep only
aggregate values: per protocol, the count, p50, p95, p99 and maximum, and the
first-call penalty. Their per-call rows are not released, and their logs keep
only lines without item ids. GPU state files keep the number and memory of other
processes on the card, not their names.
