# r16: TF32 off in the encoder only (registered 2026-12-19, after r15's lengths were read, before any r16 run)

r15 failed its length mark: 24 of 653 clips were one 25 ms frame off the PyTorch reference. An exploratory run with TF32
off in both halves gave 0 of 653. The length comes from the encoder. The decoder is where TF32 buys speed.

**Build T2:** r15's T with `use_tf32=0` on the encoder session alone.

**Fidelity, same clips and reference as r15.** T2 passes when: lengths differ on at most 2% of clips and by at most 2
frames; and r15's marks 2, 3 and 4 hold. (The clips are the ones that showed the fault, so this shows a repair, not a
fresh estimate of how often lengths differ.)

**Cost, RTX PRO 6000 Blackwell:** T and T2 on the 400 chunks, five trials each, interleaved, each its own process, behind
the quiet gate with host load recorded. Paired difference of p50 and p95 over trials, 95% bootstrap interval over trials.
T2 replaces T when the p50 interval's upper end is below +1.0 ms. Both views are reported: all trials, and trials with
other_share under 0.25.

**Not covered:** the RTX 3090, where part 1's headline was measured.
