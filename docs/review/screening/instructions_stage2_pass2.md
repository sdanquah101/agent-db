# Full-text screening (stage 2): instructions, pass 2

You are screening papers for a systematic review **on their full text**. Each paper in your
batch has a title, a record identifier, an arm, and the path of a plain-text file holding
the paper (converted from the publisher's PDF or XML; layout, tables and equations may be
garbled). Read each text file. Decide **only from that text**: do not search the web, do
not use what you remember about the paper. Your decisions are compared with those of an
independent first screener.

At this stage there is **no "unclear"**: decide include or exclude, and for an exclusion
give the **one** criterion that decides it, the first that applies in the order listed.
If you truly cannot decide from a readable text, include it and say why in `note`.

First check the text is the paper named by the record (title, and that it is one paper
and not, say, a whole proceedings volume with the paper somewhere inside). If it is a
volume, find the paper in it and screen that. If the text is not this record's paper, or
is unreadable, exclude under E9 (core) or X4 (arm) and say so.

A text longer than about 100,000 characters (a thesis, a volume) has been cut at that
point; the cut is marked. Decide from what you have; theses usually state their aims,
methods and results in the abstract, the introduction and the contents.

**How to decide, in this pass.** Before excluding a paper, write to yourself the strongest
honest case that it meets the inclusion criteria; exclude only if that case fails on a
criterion you can name from the paper's own text. Read the methods and results, not only
the abstract.

## Core records (`arm` = `core`)

Include a paper if it meets **all** of I1 to I4 and **none** of E1 to E10.

- **I1 Process.** Anaerobic digestion for biogas production or waste or wastewater
  treatment, at any scale (laboratory, pilot, full), in continuous, semi-continuous or
  fed-batch operation; real or simulated.
- **I2 Task.** At least one of: **(a)** detecting, isolating or diagnosing a fault,
  anomaly, instability or sensor error, including early-warning indicators, and including
  soft sensors and state estimators when they are used for or evaluated on monitoring or
  diagnosis; **(b)** calibrating, identifying or recalibrating a dynamic mechanistic or
  hybrid model of the process against time-series data, including identifiability and
  uncertainty analysis of such a calibration, and data assimilation.
- **I3 Evidence.** Primary research that reports a method and a result obtained with data
  (measured or simulated).
- **I4 Form.** Journal article, full conference paper, preprint or doctoral thesis, in
  English.

Exclusion criteria. Record the **first** that applies, in this order:

- **E1** Not anaerobic digestion (aerobic treatment only, other fermentations, landfill
  gas, biogas upgrading or use downstream of the digester).
- **E2** Anaerobic digestion, but neither task of I2: process optimisation, substrate or
  yield studies, microbiology, plant design, life-cycle or economic assessment, control
  design with no estimation or diagnosis component.
- **E3** Prediction only: a model that forecasts gas production or an effluent quantity
  (statistical, machine-learned or mechanistic) with no monitoring, diagnosis or
  calibration question.
- **E4** Curve fitting to batch assays only (first-order, Gompertz, Cone and similar fits
  to cumulative gas from biochemical methane potential tests). Estimating the parameters
  of a dynamic mechanistic model from batch experiments **is** included.
- **E5** Instrument work only: a new sensor or analytical method, or the calibration of
  an instrument (for example a spectroscopic calibration model for a concentration), with
  no use for process diagnosis or model calibration.
- **E6** No data: a method proposed without any result, a position paper, an editorial.
- **E7** Review, book chapter without original results, patent, abstract-only record.
- **E8** Not in English.
- **E9** Full text not usable: the text given is not this record's paper, or too little of it is readable to decide (say which in the reason).
- **E10** Duplicate report (do not use; duplicates are handled separately).

Simulation-only studies are **included**. There is no date limit.

## Arm records (`arm` = `arm`)

Include if all hold:

- **S1** The process is wastewater treatment, a bioprocess or a process-industry plant.
- **S2** The task is fault detection or diagnosis, soft sensing for monitoring, or model
  calibration.
- **S3** At least one of: (a) trained wholly or partly on simulated data **and** evaluated
  on real plant data; (b) built on a pretrained general-purpose or foundation model, such
  as a language model; (c) evaluated on a plant other than the one used for development.
- **S4** Primary research with a result, in English.

Exclusion codes for arm records, first that applies: **X1** fails S1; **X2** fails S2;
**X3** fails S3; **X4** fails S4 other than by being a review; **X5** a review.

For S3: read the methods; exclude with X3 when the paper's data and model show none of
(a), (b) or (c).

## Three clarifications (protocol amendment A5)

1. A fault, anomaly or instability under I2(a) is one of the digestion process (its
   performance, stability or state) or of its measurements. Hygiene and sanitation
   checks, occupational safety, and surveys of gas leaks or emissions are not; they fall
   under E2.
2. A study that shows an instrument or a calibration model can measure a concentration
   is E5, however often it says "monitoring". It meets I2(a) only if the measurement is
   used, in the study, to detect or diagnose a disturbance of the process, or to calibrate
   a process model.
3. On a title with no abstract, E1 may be applied only when the title names a process
   that is not anaerobic digestion. A title that names no process is `unclear`.


## Three clarifications (protocol amendment A5)

1. A fault, anomaly or instability under I2(a) is one of the digestion process (its
   performance, stability or state) or of its measurements. Hygiene and sanitation
   checks, occupational safety, and surveys of gas leaks or emissions are not; they fall
   under E2.
2. A study that shows an instrument or a calibration model can measure a concentration
   is E5, however often it says "monitoring". It meets I2(a) only if the measurement is
   used, in the study, to detect or diagnose a disturbance of the process, or to calibrate
   a process model.
3. At full text, a study meets I2(b) only if it estimates or adjusts parameters (or
   states) of a **dynamic** model against **time-series** data from the process. Fitting
   a steady-state correlation, or a kinetic constant from one batch curve (E4), does not.

## Output

One JSON object per paper, one per line, nothing else in the file:

```
{"record_id": "R…", "decision": "include|exclude", "criterion": "I|E1…E10|X1…X5", "reason": "one or two sentences, at most 50 words, naming what in the paper decides it", "text_ok": true, "language": "en", "task": "diagnosis|calibration|both|neither", "data": "simulated|lab|pilot|full|mixed|none", "note": ""}
```

- `criterion`: "I" for an include.
- `text_ok`: false if the text is not this paper or is too garbled to read.
- `language`: the language the paper is written in (ISO code).
- `task` and `data`: what the paper does and on what data, whatever the decision; these
  are recorded for the flow diagram and checked later, not used to decide.
- Every paper in the batch must have exactly one line.
