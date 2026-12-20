# Kokoro-82M on ONNX Runtime's CUDA provider

Status: current. Measured on 2026-12-18 and 2026-12-19.

**Question.** Why does the stock ONNX export of Kokoro-82M take so long on a GPU, and how fast can the same model run once the graph is rebuilt?

Article: [Kokoro-82M on ONNX Runtime CUDA](https://www.benashby.com/kokoro-onnxruntime-cuda-graph-split/)

## Headline result

Time per streamed chunk (2, 4, 8 or 16 words) on an RTX 3090, over 400 chunks: the first chunk of each of 253 texts and a seeded sample of 147 more from a pool of 1,193. Each value is the median of five trials' p50, and each trial is its own process.

| Build | ONNX Runtime | p50 per chunk |
|---|---|---|
| Stock export | 1.24.4 | 124.0 ms |
| First version's 19-If split | 1.24.4 | 25.6 ms |
| Flat decoder, one CUDA graph per length bucket | 1.32.0 | 19.9 ms |

The flat decoder is 104.2 ms faster per chunk than the stock export (95% interval 102.9 to 105.5, bootstrap over the five paired trials). The comparison was registered before the run, in [results/raw/prereg.md](results/raw/prereg.md).

## Does it sound the same?

Compared with the PyTorch model on 653 clips, against marks written beforehand ([prereg-r15.md](results/raw/r15-audio/prereg-r15.md)): loudness, timbre, pitch, word errors and predicted naturalness passed. Length failed: 24 clips were 25 ms off. Turning TF32 off in the encoder brought all 653 back to the reference length at no measurable cost ([prereg-r16.md](results/raw/r16-enc-tf32/prereg-r16.md)). One listener answered "same" to ten of ten blind pairs.

## Reproduce the table

From this folder, with Python 3 and NumPy. It reads the released trials and needs no GPU.

```
mkdir -p /tmp/r7 && cp results/raw/r7-headline/*.json.gz /tmp/r7/ && gunzip /tmp/r7/*.gz
python3 -I probes/kbench/analyze_r7.py /tmp/r7
```

The benchmark texts are in [probes/corpus/](probes/corpus/README.md).

## What is here

| Path | What it holds |
|---|---|
| [results/raw/](results/raw/README.md) | one folder per experiment: every trial behind the article's numbers |
| `probes/kbench/analyze_*.py` | the analysis that turns the trials into the reported numbers |
| [probes/corpus/](probes/corpus/README.md) | the public benchmark texts |
| [study.yaml](study.yaml) | model revision, runtimes and hardware, for machines |

The hardware is described in [rtx-3090-i7-9700.json](../../hardware/rtx-3090-i7-9700.json) and [rtx-pro-6000-blackwell.json](../../hardware/rtx-pro-6000-blackwell.json).

## Not released

The rebuilt model, the code that builds it and the benchmark harness are not public. You can check every number in the article against the trials here, but you cannot rebuild the fast decoder from this folder.

The first version measured a private 200-sentence corpus. Its runs appear only as aggregates, with no text and no item ids. The raw ONNX Runtime profiles (912 MB) and the Nsight Systems reports are left out, and the summaries made from them are here.

## Limits

- The headline is from one RTX 3090 and one driver. The `b1-headline` and `b1r-headline` folders hold the same runs on an RTX PRO 6000 Blackwell; other cards will differ.
- The machine was shared, so some trials overlapped other GPU work. The analysis reports all trials and a clean subset, and calls a result established only when both agree.
- Timings are for one request at a time.

## Corrections

None.

## Licences

The analysis scripts are MIT. The benchmark texts written for this study are CC BY 4.0, and the Project Gutenberg paragraphs are public domain in the United States. Kokoro-82M's weights and the ONNX export are Apache 2.0.
