# Title-and-abstract screening: instructions, pass 2

You are screening records for a systematic review. Decide each record **only from the
title, the abstract and the bibliographic details given to you**. Do not search the web,
do not open the paper, do not use what you may remember about the paper beyond what the
record says. Your decisions are compared with those of an independent first screener.

**How to decide, in this pass.** For each record, first make the strongest honest case
that it is eligible: what in the title or abstract could make it meet the inclusion
criteria? Exclude only if that case fails on a criterion you can name from the record's
own words. Work through the exclusion criteria **before** the inclusion criteria, as
they are listed below.

Each record has an `arm`: `core` or `arm`. Apply the criteria for that arm.

## Core records (`arm` = `core`)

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
- **E9** (full-text stage only; do not use here.)
- **E10** Duplicate report (do not use here; duplicates are handled separately).

Include a record if it appears to meet **all** of I1 to I4 and **none** of E1 to E10.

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

For S3: exclude with X3 only when the abstract says what data and what kind of model
were used and nothing in it indicates (a), (b) or (c). If the abstract does not say
enough to tell, the decision is `unclear`.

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

## Decisions

- `include`: the record appears to meet the inclusion criteria and no exclusion applies.
- `exclude`: an exclusion criterion **clearly** applies from what the record says. Give
  its code.
- `unclear`: you cannot tell from the title and abstract. This includes a record with no
  abstract whose title does not settle the matter. Unclear records go to full-text
  screening; **when in real doubt, do not exclude**.

A record with no abstract may be excluded only if its title alone clearly meets an
exclusion criterion.

For a core record that you exclude under E1 but that looks as if it might meet the arm
criteria S1 to S4, set `arm_candidate` to true.

## Output

One JSON object per record, one per line, nothing else in the file:

```
{"record_id": "R…", "decision": "include|exclude|unclear", "criterion": "I|E1…E8|X1…X5|-", "reason": "one sentence, at most 30 words, naming what in the record decides it", "arm_candidate": false}
```

Use `criterion` "I" for an include and "-" for an unclear. Every record in the batch must
have exactly one line.
