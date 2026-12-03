"""The final-test path (``scripts/p3_bakeoff/final.py``): a detector frozen on development rows.

A small synthetic store is written to ``tmp_path``. The checks: the final-test seeds set
nothing (control: making the *test* set's clean runs wild changes no other run's answer,
while making the *development* clean runs wild does); a band run with an assay book is
sent to the arbiter and a named run is not; the tables count what the rows say.
"""

from __future__ import annotations

import json

import numpy as np

from scripts.p3_bakeoff import final


def _row(job, scenario, truth, tier="B", **stats: float):
    return {"job": job, "scenario": scenario, "base": scenario, "plant": "B", "replicate": 0,
            "set": "x", "truth": truth, "tier": tier, "seconds": {"m": 0.1},
            "statistics": {k: {"value": v} for k, v in stats.items()}}  # fmt: skip


def _book(acetate):
    return {"budget_units": 2, "assays": {"vfa_speciation": {
        "unit_cost": 2, "turnaround_d": 3.0,
        "values": {"vfa_ac": [acetate] * 201, "vfa_pro": [0.01] * 201}}}}  # fmt: skip


def _store(tmp_path, clean_dev_scale=1.0, clean_test_scale=1.0, mix_test=60.0):
    rng = np.random.default_rng(0)
    rows = {"dev": [], "test": []}
    for tag, scale in (("dev", clean_dev_scale), ("test", clean_test_scale)):
        for i in range(40):
            rows[tag].append(_row(f"{tag}-clean{i}", "S0-01", ["none"], **{
                "sensor.saw:ph": scale * float(rng.normal()),
                "structural.level:cod_total": scale * float(rng.normal())}))  # fmt: skip
        for i in range(8):
            rows[tag].append(_row(f"{tag}-drift{i}", "S2-01", ["sensor"], **{
                "sensor.saw:ph": 60.0, "structural.level:cod_total": 0.0}))  # fmt: skip
            rows[tag].append(_row(f"{tag}-mix{i}", "S6-03", ["structural"], **{
                "sensor.saw:ph": 0.0,
                "structural.level:cod_total": 60.0 if tag == "dev" else mix_test}))  # fmt: skip
    for tag, items in rows.items():
        folder = tmp_path / "features" / tag
        folder.mkdir(parents=True)
        for r in items:
            (folder / f"{r['job']}-B.json").write_text(json.dumps(r))
            book = _book(0.25 if "mix" in r["job"] else 0.05 * float(np.exp(0.1 * rng.normal())))
            (tmp_path / "assays").mkdir(exist_ok=True)
            (tmp_path / "assays" / f"{r['job']}.json").write_text(json.dumps(book))
    return tmp_path


def _answers(result):
    return {p["job"]: p["label"] for p in result["cells"]["B/B"]["runs"]}


def test_the_final_test_seeds_set_nothing(tmp_path):
    base = final.evaluate(_store(tmp_path / "a", mix_test=9.0), "dev", "test", ["B/B"])
    table = base["cells"]["B/B"]
    assert table["by_scenario"]["S2-01"]["right"] == 8 and table["precision"] == 1.0
    assert table["by_scenario"]["S6-03"]["right"] == 8
    assert table["n_clean"] == 40 and table["clean_named"] <= 2
    # wild clean runs in the TEST set: every other run's answer is unchanged ...
    wild_test = final.evaluate(_store(tmp_path / "b", clean_test_scale=50.0, mix_test=9.0),
                               "dev", "test", ["B/B"])  # fmt: skip
    same = [j for j in _answers(base) if "clean" not in j]
    assert all(_answers(base)[j] == _answers(wild_test)[j] for j in same)
    assert wild_test["cells"]["B/B"]["clean_named"] > 10  # and they are what gets named
    # ... the control: noisier clean runs in the DEVELOPMENT set do move the bar, and the
    # same test runs that were named are no longer
    loud_dev = final.evaluate(_store(tmp_path / "c", clean_dev_scale=4.0, mix_test=9.0),
                              "dev", "test", ["B/B"])  # fmt: skip
    assert loud_dev["cells"]["B/B"]["by_scenario"]["S6-03"]["right"] == 0


def test_a_band_run_goes_to_the_arbiter_and_one_assay_settles_it(tmp_path):
    from scripts.p3_bakeoff import combiner, score

    # a value between the threshold and the naming margin, read off the frozen detector
    dev = final.cell_rows(score.load(_store(tmp_path / "probe"), "dev"), "B/B")
    det = combiner.fit(dev, combiner.select(dev))
    _two, _centre, med, width = det.reference.params["structural.level:cod_total"]
    inside = med + width * det.threshold * (1.0 + det.margin) / 2.0
    result = final.evaluate(_store(tmp_path / "run", mix_test=inside), "dev", "test", ["B/B"])
    table = result["cells"]["B/B"]
    mix = table["by_scenario"]["S6-03"]
    assert mix["right"] == 0 and mix["band"] == 8  # suspected, inside the margin
    a = table["arbiter"]
    assert a["band"] >= 8 and a["named_right"] == 8 and a["named_wrong"] == 0
    # the control: a run that was named outright never reaches the desk
    asked = {c["job"] for c in a["cases"]}
    assert not any("drift" in j for j in asked)
    lines = "\n".join(final.markdown(result))
    assert "named right 8" in lines and "| S2-01 | sensor | 8 | 8 |" in lines
