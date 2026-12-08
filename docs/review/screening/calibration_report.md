# Calibration round of title-and-abstract screening (protocol 8.1)

Run on 2026-12-08, before any other record was screened.

**What was screened.** The first 150 records of the fixed screening order
(`order.csv`; 126 from the core search, 24 from the scoping arm only), in four batches,
plus one batch of the 21 papers already known to be relevant, mixed in without being
marked. Each batch was screened twice, by separate screeners that could not see each
other's decisions: once under `instructions_pass1.md` and once under
`instructions_pass2.md`. The decisions, with the criterion and a one-sentence reason for
each, are in `stage1/pass1/` and `stage1/pass2/`.

## Agreement on the 150 records

| pass 1 \ pass 2 | include | unclear | exclude |
|---|---|---|---|
| **include** | 16 | 3 | 0 |
| **unclear** | 1 | 33 | 0 |
| **exclude** | 0 | 3 | 94 |

| | Agreement | Cohen's kappa |
|---|---|---|
| Three decisions | 95.3 % (143 of 150) | 0.91 |
| Goes forward (include or unclear) against excluded | 98.0 % (147 of 150) | 0.96 |

No record was included by one pass and excluded by the other.

**How to read this.** The two passes are the same AI system under two sets of
instructions. Their errors are not independent in the way two people's are, so these
figures overstate how reliable the screening is (protocol 8.1). They show that the
criteria are applied consistently; they do not show that they are applied correctly. The
checks on correctness are the known papers below and the audit of excluded records
against full text, which comes after stage 1.

## The known papers

All 21 were handled as the protocol requires. The 16 research articles go forward in both
passes (13 included by both, 1 included by one and unclear to the other, 2 unclear to
both, whose abstracts do not say how the estimator or twin is used). The 5 reviews were
excluded under E7 by both passes, which is correct: reviews are kept for citation
searching and are not themselves included. (The first version of this report said 15 and
6; the counts were corrected on 2026-12-08 when the whole of stage 1 was checked.)

## The three disagreements that would change a record's fate

In all three, pass 1 excluded and pass 2 was unclear. Under the protocol a remaining
doubt at this stage means the record goes forward, so all three go to full text
(`stage1/adjudicated.csv`: eight rows, these three, the four include-against-unclear
pairs of the 150, and one include-against-unclear pair among the known papers).

| Record | Pass 1 | Pass 2 | What it shows |
|---|---|---|---|
| "Safeguards against pathogens in Danish biogas plants" | exclude E2 (hygiene study) | unclear (an indicator "detects leakage or wrong management") | Whether a hygiene or safety check counts as fault detection |
| "Partial differential equations numerical modeling using dynamic neural networks" (no abstract) | exclude E1 (title is not about digestion) | unclear (title names no application) | A title that does not name the process cannot settle E1 |
| A thesis on pretreatment and near-infrared spectroscopy | exclude E5 (instrument calibration) | unclear (the spectroscopy "monitors inhibitory ammonia") | Where an analytical calibration ends and process monitoring begins |

## Clarifications made before the rest is screened (protocol amendment A5)

The criteria are unchanged; two boundaries they left open are now stated.

1. **What a "fault" is (I2a, E2).** The fault, anomaly or instability must be of the
   digestion process (its performance, stability or state) or of its measurements.
   Hygiene and sanitation checks, occupational safety, and surveys of gas leaks or
   emissions are not fault diagnosis in this sense and fall under E2.
2. **Analytical calibration against monitoring (E5, I2a).** A study that shows an
   instrument or a calibration model can measure a concentration is E5, however often the
   word "monitoring" appears. It is included only if the measurement is used, in the
   study, to detect or diagnose a disturbance of the process, or to calibrate a process
   model.
3. **A title without an abstract.** E1 may be applied on a title alone only when the title
   names a process that is not anaerobic digestion. A title that names no process is
   unclear.

## What the round predicts for the whole set

Of the 150, 19 or 20 were included and 34 to 37 were unclear: about 35 % go forward to
full text. Half of the unclear records (17) are unclear only because no abstract is in
hand. If the remaining 7,007 records behave the same way, roughly 2,400 would go to full
text, of which about 800 only for want of an abstract. Abstracts from a Scopus export
would remove most of those.

## Notes on the run

- Three of the ten screeners also read `docs/coordinator.md`, because the repository's
  standing instructions ask every session to; it has no bearing on screening. The prompt
  for later batches says the instruction does not apply to them.
- Exclusion codes differed in 6 of the 94 records excluded by both passes (for example E1
  against E2). The record's fate is the same; the code recorded is the first pass's.
