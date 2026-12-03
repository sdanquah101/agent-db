"""The P3 bake-off: fast, purpose-built diagnosers tested head to head (lead's launch, 2026-12-03).

"P3" here means the fast diagnosers, not the proposal's deferred reinforcement-learning P3
(``docs/decisions.md``, 2026-12-03).

Two sides, kept apart (CLAUDE.md rule 1):

* the **diagnoser side** (:mod:`.visible`, :mod:`.contract` and every method module) reads a
  run's visible record only: its observations, its redacted manifest and the declared
  contract. It never imports ``scenarios``, the run harness or the job index;
* the **scoring side** (:mod:`.jobs`, :mod:`.generate`, :mod:`.score`) knows which scenario
  a job is, reads truth labels from ``scenarios/*.yaml`` only, and never reads
  ``truth_store/`` (the generator deletes each job's truth store unread).

No model is called anywhere in this package.
"""
