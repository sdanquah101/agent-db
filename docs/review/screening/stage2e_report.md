# Re-screening of 20 doubtful inclusions on the whole text (amendment A13)

Date: 15 December 2026.

## Why

At extraction of the 59 studies included in the third full-text round (amendment A12),
both extraction passes doubted that 20 of the 54 core studies meet criterion I2: they
found no diagnosis method and no calibration in the sense of the protocol
(`extraction/round3/classification_in_doubt.csv`, doubt "eligibility"). The screening
passes had read at most the first 100,000 characters; the extraction passes read the
whole text. On the lead's word ("go ahead and re-screen the 20 doubtful studies") the 20
were screened again.

## How

- The unchanged stage 2 instructions, pass 1 and pass 2, with one difference: the texts
  were **not cut**, and a thesis or report was judged on its relevant part
  (`stage2e/task_rescreen.md`).
- Two independent passes; a third pass settled each disagreement
  (`stage2e/task_adjudicate.md`), as in A7.
- **Control.** Ten other core studies of the same round, not on the doubt list, were mixed
  in unmarked (fixed pseudo-random draw, `stage2e_prepare.py`). If the passes excluded
  them too, the re-screen would be harsher than the original screening rather than
  better informed.
- 30 studies in 11 batches; 22 screener runs and 1 adjudicator run.

## Result

| Group | Re-screened | Kept | Excluded |
|---|---|---|---|
| Doubtful | 20 | 17 | 3 |
| Control | 10 | 10 | 0 |

The passes agreed on 28 of the 30 (93.3 %); both disagreements were on doubtful studies
and the adjudicator excluded both.

Excluded:

| Record | Criterion | What decides it |
|---|---|---|
| W1991948983 | E2 (both passes) | An experiment on organic loading as a cause of foaming; no detection or diagnosis method or indicator is developed |
| W4413779530 | E2 (adjudicated) | A loading ramp to collapse comparing temperature regimes; rising acids before the collapse are reported as process behaviour, not proposed or tested as an indicator |
| W2969416456 | E3 (adjudicated) | The authors state that no kinetic parameter was adjusted; a model is simulated and compared with lab data, with no estimation |

**Kept, but thin.** The passes kept 17 of the 20, and called most of them borderline in
their notes: induced-failure experiments whose indicators are watched rather than tested,
state estimators shown in simulation with no fault, and models adjusted by hand. The
criteria admit them: I2(a) names early-warning indicators and state estimators evaluated
on monitoring, and I2(b) names adjustment of a dynamic model against time series. The
weakness is recorded in the appraisal of each, which version 2 reports.

**R40b1269d4b** (the thesis built on article R96b66409b5, excluded under E5 in round 1)
was kept by both passes on its whole text: the thesis reports disturbances induced in the
reactor and assesses the sensor gradients as indicators of them, which the article alone
did not. The two decisions now rest on different documents; the conflict stays for the
lead (`extraction/round3/linked_reports.csv`).

## Effect

- The three excluded studies leave the review. Their extraction forms stay in
  `extraction/round3/` and are marked excluded by `stage2e/decisions.csv`; version 2 does
  not count them.
- Included records: 271 before, **268** now (163 of version 1, 49 of Consensus, 56 of
  round 3). Thesis W199291196 and article W2143326070 report one study
  (`extraction/round3/linked_reports.csv`), so version 2 counts 267 studies.
- Extraction forms for included records: 219 (163 and 56); the 49 of Consensus await
  extraction.

## Limits

- The control is small (10); its 95 % interval for the share a re-screen excludes runs
  to 27.8 %, so it shows that the re-screen did not exclude wholesale, not that it was
  exactly as strict as the first screening.
- The studies of version 1 were not re-screened in this way.
