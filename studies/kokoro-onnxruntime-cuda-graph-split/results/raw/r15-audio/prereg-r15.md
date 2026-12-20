# r15: does the timed Kokoro build sound like the original? (registered 2026-12-19, before any r15 audio exists)

**Question.** Part 1 timed a flat decoder, padded to length buckets and replayed from CUDA graphs, with the corrected
inverse STFT. Its audio was never compared with the reference. Is it the same voice, at the same level, as clear?

**Builds**, all voice and speed as listed, random phase and noise set to zero as in the export:
- T, timed build: `flat-gpu-fixnorm`, ORT 1.32.0, CUDA, `--cuda-graph`, the buckets of r7 (chunks 16, texts 19).
- U: the same, no graphs and no buckets (exact length), CUDA. T against U is what padding and replay change.
- C: the same as U on the CPU provider. U against C is the floor: the same graph on other arithmetic.
- S: the stock export, CUDA, EXHAUSTIVE, ORT 1.32.0. For scale only.
- P: PyTorch (hexgrad/kokoro), end to end, CPU, fp32. The reference.

**Material.** The public odd half: 253 whole texts and 400 chunks, af_heart, speed 1. Plus the 76 short texts of that
half (or as many as it holds) in am_adam, bf_emma and am_michael at speed 1, and in af_heart at speeds 0.8 and 1.25.
None was used to fit the buckets.

**Measures.** Length; integrated loudness difference; mel cepstral distortion (MCD) after alignment; F0 median error in
cents; waveform SNR (reported, decides nothing: phase drift ruins it without being heard); Whisper large-v3 WER and
UTMOS22 on whole texts, paired by item.

**Pass marks, T against P, on items of equal length:**
1. Length: T and P differ on at most 2% of items, and no item by more than 2 frames (50 ms).
2. Loudness: median within 0.1 dB of zero, and 95% of items within 0.5 dB.
3. Timbre: median MCD of T against P at most 0.5 dB above that of C against P.
4. Pitch: median over items of the F0 median error at most 10 cents.
5. Words: paired mean WER difference, T minus P, with the 95% bootstrap interval's upper end below +0.5 points.
6. Naturalness: paired mean UTMOS difference with the whole 95% interval inside -0.05 to +0.05.

All six, for af_heart speed 1, or the article does not say "the same voice". Each voice and speed is reported on its
own for 1 to 4. A failed mark is published as failed.

**Listening (Ben).** Level-matched blind pairs, P against T: the 5 items with the worst MCD, and 5 drawn with seed 15.
Until he has listened, the article claims only the numbers.

**Not covered.** Other cards (this runs on an RTX PRO 6000 Blackwell; part 1 timed an RTX 3090), joins between chunks,
languages other than English.
