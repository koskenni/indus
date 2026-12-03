# Digitized corpus: Koskenniemi & Parpola 1979, *Corpus of Texts in the Indus Script*

Machine-read from the scanned Helda reprint (`../indus_corpus_1979.pdf`),
pages [19]–[77] (PDF pp. 20–78): the sign list and the basic corpus.
The two sorted lists (PDF pp. 79–180) were machine-read too and used as a cross-check (see Quality).

## Files

| File | Content |
|---|---|
| `corpus_inscriptions.tsv` | one row per inscription (4066); `crosscheck` = result of the comparison with the sorted lists, `review_note` = reviewer's comment |
| `corpus_signs_long.tsv` | one row per sign occurrence (18067); `source` = where the reading comes from (`corpus`, `end`, `begin`, `manual`) |
| `v2_before_review/` | the two tables before the review corrections |
| `sign_list.tsv` | the 687 sign-list entries (401 ranks): sign, 1965 variant code, underlined flag, position |
| `proofsheets/pXXX_colN.png` | for every list line: the scan, the recognized signs re-plotted beneath, labels; low-confidence signs boxed |
| `pipeline/` | the Python scripts used (paths inside point to a temporary working directory) |

## Conventions

- **Sign numbers** are the *rank numbers* of the 1979 sign list (upper number in the list).
  `variant_code` is the 1965 code (lower number), which also identifies the graphic variant.
- **Reading order** is right to left (as in the script): the first token in `text` is the rightmost sign.
- `/` = boundary (a blank in the plotted line, i.e. line/side boundary per §6.5, or a wrap to the next list line).
- `*` after a sign = underlined in the corpus (uncertain reading, §6.6).
- Auxiliary signs are ordinary ranks: 395 hatched "?", 396 hatched box, 397–399 narrow hatchings, 400 empty box, 401 uninscribed seal (≡).
- `type_code`, `lines_code` (blank = one line; 2, 3, 6, 7, 9), `icon_code` are the lower code line of the code group (§6.3–6.5).

## Quality

- Inscription numbers were checked for strictly increasing order; 38 misreads were repaired from
  the sequence (`number_corrected=1`), the doubtful ones verified visually.
- Signs were matched against templates cut from the sign list (same plotter font) in two passes:
  a coarse pass on blurred quarter-resolution images proposes up to 12 candidates, and a
  half-resolution pass picks the one leaving the fewest unexplained ink pixels on either side
  (`fine_mismatch`). The second pass (added after proofreading feedback, v2) distinguishes small
  interior marks, e.g. 324 vs 325, 50 vs 56, 51 vs 57, 355 vs 366, and joins stroke pairs such
  as `||` that the first pass had split into two signs.
- `low_confidence=1` (144 tokens, boxed in the proof sheets): coarse distance > 0.3 or more than
  10 % of the ink unexplained.
- Some sign-list entries of different rank are drawn identically. Long strokes are always
  assigned to 144, 145, 147, 150 (one to four long strokes), never to the long variants
  121/764, 122/765, 123/766, 124/767 (decision of the user). The sign list has 150 only in its
  underlined form (150/294), so non-underlined occurrences of 150 have an empty `variant_code`.
  The identically drawn narrow hatchings are assigned by position (decision of the user):
  397 when the hatching begins a text, or a line/side of it (rightmost), 398 when it ends one
  (leftmost). One occurrence standing alone between boundaries in the middle of inscription
  2667 could not be assigned and is listed in `ambiguous_with`.
- Visual spot checks of several pages showed the readings correct, but the result has not been
  proofread in full. The proof sheets are designed for that.
- Known weak spots: underline detection (needs ≥30 % dash coverage under a sign); boundary
  threshold (gap > 115 px); signs that are absent from the sign list in the exact plotted form.

## Cross-check with the sorted lists (v3)

Both sorted lists were read with the same recognizer and compared with the corpus reading.
`crosscheck` values: `all agree` (3289), `incomplete` (532: the inscription is missing from one or
both lists, mostly auxiliary-only items), and for the 245 conflicts the reviewer's verdict
`verdict:corpus` (148), `verdict:end` (61), `verdict:begin` (22) or `verdict:manual` (14, reading typed
by the reviewer). 95 inscriptions changed; signs taken over from a sorted list or typed in have
`source` ≠ `corpus` and no geometry/distance values.

Note: agreement of all three copies is not proof — the same recognizer read all three, so a systematic
confusion can repeat. Confusions seen in the review: 121→119 (10×), 57→55 (6×), 230→224 (3×),
underline false positives caused by the sign in the row below, and a "/" inserted (and sometimes a
sign lost) at a list-line wrap.

## Suspect-readings review (v4)

Readings where all copies agreed but that contained a sign the recognizer is known to confuse
(121/119, 55/57, 224/230), a `/` in a one-line inscription, or a difference from the only sorted copy,
were reviewed by eye against the scans (all 274 decided).
New column `suspect_review` in `corpus_inscriptions.tsv`: `ok` (reading confirmed) or `corrected`.
35 inscriptions changed, among them:
- 1531 and 3323 each held two texts; they are now split into 1531 + 1532 (81 _ 99) and 3323 + 3324 (67 6 70).
- Sign 401 (uninscribed seal) is never underlined (reviewer's rule); all 401* are now 401.
- Spurious `/` removed in one-line texts, and stray signs removed in 2462, 4038 and 4196.
Corrected signs keep their scan position, with `source` = `manual`. The tables before this step are in
`v3_before_suspects/`; the script is `pipeline/apply_suspects.py`.

## Concordance with Parpola 1994 and cross-check with the 1995 coded corpus

`concordance_1979_1994.tsv` maps each 1979 sign number to the sign number of Parpola, *Deciphering the
Indus Script* (1994), which is also the H-number of Everson's Unicode proposal (WG2 N1959, 1999; never
encoded). It was derived by aligning our readings with the 1995 machine-readable corpus
(`~/Corpus/Indus-2010/CODING and FONT, SCRIPT/Indus Corpus`, signs in 1994 numbering): 4049 of 4068
inscriptions were paired, 2866 by number and 1183 by content (later copies of identical texts carry no
1979 number there). Columns: `parpola_1994` (majority), `share`, `other_1994` (regular alternatives),
`noise`, and `shares_1994_with` (other 1979 signs with the same 1994 number). The 1994 list distinguishes
short and long strokes, which the 1979 plotter list draws identically, so 121, 145 and 147 have two regular
1994 equivalents. 399, 400 and 401 correspond to the 1995 class codes 005, 006 and 007.

`crosscheck_1995.tsv` lists the remaining disagreements (one row each), after regular correspondences are
accounted for: `sign` (a different sign), `delete` (a sign we have that the 1995 coding lacks), `insert` (the
reverse), `replace` (unequal stretches). The `match` column says whether the pair was found by number
(`key`) or by content (`content`; less certain). Scripts: `pipeline/concordance/`.

## Parpola 1994 sign list glyphs (signlist_1994/)

Scanned at 600 dpi from Parpola 1994, *Deciphering the Indus Script*, Fig. 5.1 (nine pages; originals in `~/ai/indus/signs/`, page 4 was scanned upside down and is rotated in processing).

- `signlist_1994/glyphs/` — one cleaned PNG per variant cell: 1839 cells, signs 1–386 and 1\*–12\* (files `NNNx.png`, e.g. `311j.png`; signs without variants have no letter, e.g. `342.png`; starred signs are `1x.png`…`12x.png`).
- `signlist_1994/variants.tsv` — sign, variant letter, file, scan page, row, x position.
- `signlist_1994/glyphs/code_map.json` — every sign+variant code used in the 1995 coded corpus mapped to its glyph file. Codes with a letter use that variant; `_`, `*`, `1`, `2` use the sign's only or most common variant. The class codes `001:`–`007:` have no glyph.
- Labels were assigned by detecting the cells and caption lines, clustering the label characters, decoding the number/letter sequence, and checking every row visually; corrections are in `pipeline/signlist_1994/overrides.txt`. Every sign's letters run a, b, c… without gaps, and every code in the 1995 corpus has a glyph.
- Principal (circled) variants: the 1995 coding almost always gives a sign one fixed variant letter, and that letter is the circled principal variant of the sign list (checked by eye for frequent signs). So the 1995 corpus records each sign's standard form, not the shape on the individual object; only about ten occurrences carry a different letter.
- The first cleanup erased anything circle-shaped in a cell's label corner and so damaged 107 glyphs; these were recut without that step on 2026-12-03, and `crop.py` now erases a label only in the 7 cells where one had survived (`LABEL_LEFT`).
- Glyphs can be cleaned by hand on a private editing page built by `pipeline/gedit/` (`prep.py` packs the glyphs and scan pages; `apply.py` copies saved edits into `glyphs/` and rebuilds the sprite and the corpus browser). 101g has been cleaned this way. On 2026-12-03 eleven more were cleaned (001q, 003b, 015a, 038h, 047a–d, 101c, 296e, 381f), and 13 cells the grid had clipped or mis-assigned were recut from hand-picked page boxes with `pipeline/signlist_1994/recut.py`: 271, 272a, 312a–c, 315b, 373c–e, 373h, and 355c, 366b, 370b, which had picked up the number of the next sign; the real signs sit in the blurred column by the spine and stay faint. Later the same day `pipeline/signlist_1994/crop.py` was changed to cut each glyph down to its row's caption line instead of a fixed 52 px above the row bottom, which had clipped the bottoms of about 1100 tall signs; ruled and dotted lines and caption numbers are removed, and the glyphs named in `protected.txt` (hand-edited or hand-recut) are never overwritten. Rows of short dashes above or below a sign are kept: they are dotted lines showing the sign's vertical place in the text line (e.g. 272e, 272f, 272j and the stroke numerals 125–153). A second round of editor fixes recut 272b, 272d and 315a, whose cells had been matched to the wrong grid or label, and cleaned 278c.

## 1995 corpus browser

`pipeline/browse95/` builds a browsing page for the whole 1995 coded corpus (4122 texts), drawn with the 1994 sign-list glyphs (`data.py` → `data.json`; `body.html` is the page with the data inserted as a JSON block; the glyph sprite is `glyphs95.png` from `pipeline/signlist_1994/sprite.py`). Search by text number or sign sequence in reading order, filter by collection or sign, sign index with frequencies, and links between identical copies (from the 1995 group id).
Sign codes are shown as in the printed list (`311j`); a search term with a letter matches only that variant. Build: `python3 data.py && python3 build.py`.

## Review page for the 165 cross-check inscriptions

`pipeline/xreview/` builds the page that shows, for each inscription where our reading and the 1995 coding differ, the scan crop, our reading and the 1995 coding drawn with the 1994 glyphs (`items.py` → `items.json` and `scans/`; `build.py` inserts the data into `body.html`).

