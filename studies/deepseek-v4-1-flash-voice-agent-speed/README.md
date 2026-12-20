# How fast must a voice agent's model be? DeepSeek-V4.1-Flash on two H100s

Status: current. Measured from 2026-12-17 to 2026-12-19.

**Question.** Can DeepSeek-V4.1-Flash, on two H100s, decide what a live voice agent says and does, fast enough for a conversation?

Article: [How fast must a voice agent's model be?](https://www.benashby.com/deepseek-v4-1-flash-voice-agent-speed/)

## Result

A live agent needs a whole tool call in about 1 s at the median. The model took 3.74 s with its experts in system memory, or 1.88 s after tuning, 1.12 s at 2 bits with every expert on the GPUs, and 0.67 s with speculative drafting added. No setup met every mark.

## Reproduce the tables

From this folder, with Python 3 alone:

```
python3 probes/analyze_speed.py
```

## What is here

| Path | What it holds |
|---|---|
| `results/raw/setups.csv` | the 15 setups: model file, every server flag, container image |
| `results/raw/turns.csv` | one row per timed turn: time to the first token, the first speakable words and the end, and whether the turn passed its check |
| `results/raw/model-calls.csv` | one row per request to the model: tokens, times, and whether it was a tool call |
| `results/raw/concurrency.csv` | first words per turn with 1 to 16 callers, warm-up turns included |
| `probes/analyze_speed.py` | the tables of the article |

## Not released

The conversations, the prompts, the tools and the harness. Dialogues appear as numbers. You can check the article's figures here, but you cannot rerun the test.

## Limits

- One machine, one set of eight conversations, three runs per setup, and one run per level of the concurrency test.
- Plain replies are only 27 to 30 of each setup's 144 turns.

## Corrections

None.

## Licences

The analysis script is MIT. The timings are CC BY 4.0.
