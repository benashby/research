# Kokoro-82M benchmark corpus, v1

English texts in four length strata, each phonemized twice (American and
British misaki G2P) and mapped to Kokoro token ids, plus a fixed benchmark
schedule over five voices and three speeds. Built 2026-12-18 on CPU only.

| File | What it is |
|---|---|
| `corpus-v1.json` | `about` block and 512 `items` |
| `schedule-v1.json` | `about` block and 2752 benchmark `rows` |
| `chunks-v1.json` | every item cut into streaming chunks, per accent: `about`, 512 `items`, 4802 `rows` |
| `texts/` | the self-written texts (`micro.txt`, `short.txt`, `medium.txt` one per line; `paragraphs.txt` separated by blank lines) |
| `sources.lock.json` | URL and SHA-256 of each Gutenberg file, revisions of the two fallback networks |
| `scripts/fetch.py` | downloads the Gutenberg files and checks them against the lock; downloads the fallback networks at their pinned revisions |
| `scripts/build.py` | builds `corpus-v1.json` and `schedule-v1.json` |
| `scripts/chunks.py` | the streaming chunk schedule (`chunk_words`), copied unchanged from the benchmark harness (the version whose sentence end accepts curly closing quotes) |
| `scripts/build_chunks.py` | builds `chunks-v1.json` from `corpus-v1.json` |
| `build.sh` | creates the venv from `requirements-lock.txt` if missing, then runs the three scripts |
| `requirements-lock.txt` | every Python package version in the venv |

SHA-256 of the outputs:

```
2b63a2dbc674b415d8a77cbbde58f614552098451becb77e26a127c5b45e1934  corpus-v1.json
d37e4f09a97e118385a2d457becb0e0d4d5b76908c4fc3ad583807dec2b961af  schedule-v1.json
4a62335f7a8cf241c2c4909555ee8e95acb44d3c149b1c248121a3ea22c0383e  chunks-v1.json
```

The files here are the ones the trials used. The build scripts are not released.

## G2P and token ids

- misaki at commit `fba1236595f2d2bf21d414ba6e57d25256afada3` (version 0.9.4),
  spaCy 3.8.7 with `en_core_web_sm` 3.8.0, torch 2.8.0+cpu, transformers
  4.56.0, num2words 0.5.14.
- American: `misaki.en.G2P(trf=False, british=False)`, used for af_heart,
  af_bella and am_adam. British: `misaki.en.G2P(trf=False, british=True)`,
  used for bf_emma and bm_george.
- At this commit, misaki's default fallback for words missing from its gold and
  silver dictionaries is a BART grapheme-to-phoneme network loaded from Hugging
  Face with no revision (`PeterReid/graphemes_to_phonemes_en_us` and `_en_gb`).
  `build.py` pins them to `a5631b285d18d59483c32c0c3379cb9fac924f4b` (us) and
  `d8357d5067fa26a5c34134d6bbcf4bbf000c0ac8` (gb), and runs torch with one
  thread. Words that went through the network (misaki rating 1) are listed per
  item in `oov_us` and `oov_gb`, with the phonemes it produced.
- Vocabulary: `models/onnx-dd4401a9/tokenizer.json`, `model.vocab`, 115
  entries, SHA-256
  `77a02c8e164413299b4b4c403b14f8e0e1c1b727db4d46a09d6327b861060a34`. Each
  phoneme character maps to its id; characters not in the vocabulary are
  dropped (none were). `ids_*` exclude the two 0 pad tokens the model adds.
- An item is valid if it has 1 to 510 ids in both accents.

## Texts and licences

Relabelled 2026-12-18, after every run: the self-written texts were first marked CC0-1.0 and are released under CC BY 4.0 (Ben's decision). Only the licence strings in the JSON files and this table changed; every text, id and token is as the runs used it.

| Stratum | Items | Source | Licence |
|---|---|---|---|
| micro | 63 | self-written backchannels and micro-turns, 1 to 5 words | CC BY 4.0 |
| short | 152 | self-written clauses, 3 to 15 words | CC BY 4.0 |
| medium | 154 | self-written single-sentence replies, 15 to 45 words | CC BY 4.0 |
| long | 123 | 79 Project Gutenberg paragraphs, 40 of them split | public domain in the United States |
| long | 20 | self-written assistant paragraphs, 60 to 150 words | CC BY 4.0 |

The self-written texts are about a home voice assistant and everyday help:
weather, timers, recipes, music, calendar, directions, trivia, unit
conversion, reminders and smart lights. Numbers are written out as words. No
company or product is named. `build.py` checks the word range of every
self-written text and rejects any text containing an em dash, en dash or
double hyphen.

Gutenberg books, 10 paragraphs each: #11 Alice's Adventures in Wonderland,
#84 Frankenstein, #98 A Tale of Two Cities, #174 The Picture of Dorian Gray,
#345 Dracula, #1342 Pride and Prejudice, #1400 Great Expectations, #1661 The
Adventures of Sherlock Holmes. Files are
`https://www.gutenberg.org/cache/epub/<n>/pg<n>.txt`; their SHA-256 are in
`sources.lock.json` and in each item's `source`. The licence header and footer
are removed by cutting at the `*** START OF` and `*** END OF` marker lines.
Paragraphs are the blank-line-separated blocks between the markers;
`paragraph_index` is the 0-based index among the non-empty blocks. Lines are
joined with single spaces and underscores (italics markers) are removed.
A paragraph is eligible if it has 60 to 200 words, is not indented, has no
em, en or double-hyphen dash, has none of `[ ] * { } | # < >`, and is not
mostly capitals. Ten are drawn per book with
`random.Random('20261218-pg<n>').sample`. The dash rule rejects many
paragraphs (Alice: 38 of the 126 in the word range); the per-book counts are
in `about.gutenberg.per_book_counts`.

## Splitting and drops

At about 5.3 ids per word, a paragraph over roughly 95 words does not fit in
510 ids. A text over 510 ids in either accent is split at sentence boundaries
into the fewest pieces that each fit, choosing the split whose largest piece
is smallest. Pieces get a letter suffix (`long-pg11-p020a`, `...b`) and their
`source` records `piece` and the whole text's id count. The sentence splitter
ignores `Mr.`, `Mrs.`, `Dr.`, `St.` and similar abbreviations and single
capital initials.

- 40 Gutenberg paragraphs were split, into 84 pieces. No self-written text
  needed splitting.
- 1 paragraph was dropped: `long-pg11-p815` has a single sentence of 538 ids,
  so it cannot be split to fit.

Split pieces can be short for the long stratum: the smallest has 163 ids
(us), which overlaps the top of the medium stratum (max 140 us, 144 gb).

## Id-length distribution

Ids per item, after vocabulary mapping. Median is `statistics.median`; p90 is
nearest-rank.

| Stratum | Accent | n | min | median | p90 | max |
|---|---|---|---|---|---|---|
| micro | us | 63 | 3 | 10 | 15 | 22 |
| micro | gb | 63 | 3 | 10 | 15 | 22 |
| short | us | 152 | 18 | 35 | 48 | 70 |
| short | gb | 152 | 20 | 36 | 49 | 70 |
| medium | us | 154 | 78 | 109 | 125 | 140 |
| medium | gb | 154 | 77 | 111 | 126 | 144 |
| long | us | 143 | 163 | 365 | 469 | 509 |
| long | gb | 143 | 164 | 369 | 476 | 506 |

Frame counts are not in the corpus. The benchmark harness records them.

## Schedule

`schedule-v1.json` has 2752 rows. Seed 20261218.

- Every item (512) runs once with af_heart at speed 1.0.
- A stratified subsample of 40 items per stratum runs in all 15 voice and
  speed combinations (af_heart, af_bella, am_adam, bf_emma, bm_george at
  0.75, 1.0 and 1.25). Within a stratum, items are sorted by `(n_ids_us, id)`
  and cut into 40 near-equal bins, and `random.Random('20261218-subsample')`
  picks one item per bin, so the subsample spans the length range.
- 512 + 160 x 14 = 2752 rows. By stratum: micro 623, short 712, medium 714,
  long 703.
- Rows are shuffled with `random.Random('20261218-order')` so run order does
  not follow stratum or length. Each row has `row`, `item`, `stratum`,
  `voice`, `speed`, `accent`, `subsample`, `n_ids` and `ids` (for the row's
  accent).

## Streaming chunks

A real-time engine synthesises chunks, not whole sentences. `chunks-v1.json`
applies the schedule in `scripts/chunks.py` to every item: the first chunk is
2 words, the target doubles after each chunk up to 16 words, a chunk ends
early at a sentence end, and it is cut before the word that would take it
past 64 characters. Each chunk is phonemized with the sentence so far in
front of it (`context`), and only the chunk's own phonemes are kept.

How the chunk's phonemes are taken: `build_chunks.py` phonemizes `context`
with the same pinned G2P objects as `corpus-v1.json`, then groups misaki's
tokens into words, closing a word at each token whose trailing whitespace is
not empty. Punctuation, hyphens and clitics are separate tokens with empty
whitespace, so they stay inside their word. The chunk's phonemes are the last
`len(chunk.split())` groups, each token's phonemes followed by its whitespace
as misaki renders it. For every chunk the script checks that the groups
rebuild misaki's whole string, that there is one group per context word, and
that the kept groups' token text equals the chunk's words. All 4802 chunks
passed; `about.mismatches` is empty.

Each row has `item_id`, `stratum`, `accent`, `chunk_index`, `n_chunks`,
`chunk_text`, `context`, `phonemes`, `n_ids` and `ids`. Each entry in `items`
has the whole-item id count, the summed chunk id count, and their difference,
per accent.

Chunks per accent (2401 in all) and ids per chunk:

| Stratum | Chunks | First-chunk share | All chunks us (min / median / p90 / max) | All chunks gb | First chunks us | First chunks gb |
|---|---|---|---|---|---|---|
| micro | 76 | 0.83 | 3 / 7.5 / 13 / 16 | 3 / 8 / 13 / 16 | 3 / 8 / 13 / 16 | 3 / 9 / 13 / 16 |
| short | 379 | 0.40 | 3 / 12 / 23 / 35 | 4 / 13 / 23 / 34 | 5 / 10 / 13 / 17 | 5 / 10 / 13 / 17 |
| medium | 618 | 0.25 | 5 / 24 / 46 / 61 | 5 / 24 / 47 / 62 | 6 / 9 / 13 / 20 | 6 / 9 / 13 / 20 |
| long | 1328 | 0.11 | 4 / 39 / 63 / 92 | 4 / 40 / 64 / 92 | 5 / 9 / 13 / 19 | 5 / 9 / 13 / 19 |
| all | 2401 | 0.21 | 3 / 24 / 61 / 92 | 3 / 24 / 62 / 92 | 3 / 9 / 13 / 20 | 3 / 9.5 / 13 / 20 |

Chunking never adds ids. The summed chunk ids are 0 to 14 below the whole
item (median: micro 0, short 1, medium 3, long 8 fewer). Most of the gap is
the space between chunks, which neither chunk carries: for 430 of 512 items
(us) the gap is exactly `n_chunks - 1`. The rest is stress that depends on
position, for example `by` is `bˈI` at the end of a context and `bI` in the
middle of a sentence.

`chunks.py` treats a word as a sentence end if it ends in `.`, `!` or `?`
followed by any of `"`, `'`, `”`, `’`, `)`, `]`. An earlier version accepted
only the ASCII closers, so Gutenberg dialogue such as `behind?”` ran on into
the next sentence. Fixing it changed 9 long items (in both accents): their 36
chunks per accent became 39, and the file hash changed from
`844165821a5c...` to the one above.

## Misaki behaviour worth knowing

- 74 distinct words (us) and 78 (gb) went to the fallback network, nearly all
  proper nouns from the novels. Items affected: us 63, gb 67, mostly long.
- Clock times in digits are mangled: `10:18`, `10:30`, `2:35` and `6:25` (in
  Dracula) come out as `ˈæksˌæk` or `ˈæksˌiz`. The self-written texts spell
  times out to avoid this.
- `St.` and `Esq` go to the fallback and come out wrong (`stˈɛktəɹ` us,
  `stˈɛst` gb; `ˈɛskwˌA`).
- The British G2P misses several curly-apostrophe forms the American one
  handles: `That’ll` becomes `θˈatl`, `Elizabeth’s` becomes `ɪlɪzˈabɪθɒs`,
  `Paul’s` becomes `pˈɔːlɒs`. It also sends common words to the fallback:
  `dimmed`, `busier`, `happier`, `worthier`, `Oops`, `Elizabeth`.
- `Mm-hmm.` becomes `mhmm.`, with no vowel or stress mark.
- ASCII double quotes are turned into curly quotes, which are in the
  vocabulary (ids 14 and 15).
- No text produced misaki's unknown marker, and no phoneme character fell
  outside the vocabulary.
- Kokoro's own `KPipeline` (kokoro `pipeline.py`, main branch) passes misaki
  an espeak-ng fallback and `unk=''` rather than the defaults used here, so
  out-of-dictionary words may get different phonemes, and different id
  counts, there.
