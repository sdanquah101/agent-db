"""The real-data exam's scoring module (``scripts/p3_bakeoff/exam_score.py``).

Nothing here reads an exam value: the windows are made up or simulated.

1. The exam cannot be scored before the layout is frozen, nor after the layout has
   changed: ``final`` refuses in both cases and accepts once the freeze names the layout's
   checksum. Control: the same call goes through with a matching freeze (on an empty
   layout, so no window is read).
2. A simulated run cut to a dataset has that dataset's channels, feeds, assays and window
   and nothing else, and the detectors run on it.
3. A window's place in its record is the row of its date, or the reading number.
"""

from __future__ import annotations

import datetime as dt
import json

import numpy as np
import pytest

from scripts.p3_bakeoff import exam, exam_score, features, visible
from scripts.p3_bakeoff import exam_layout as layout
from tests.conftest import REPO_ROOT


def test_the_exam_cannot_be_scored_before_the_freeze_or_after_a_change(tmp_path, monkeypatch):
    empty = {"records": [], "injections": []}
    (tmp_path / "layout.json").write_text(json.dumps(empty))
    monkeypatch.setattr(exam_score, "LAYOUT", tmp_path / "layout.json")
    monkeypatch.setattr(exam_score, "FROZEN", tmp_path / "FROZEN")
    monkeypatch.setattr(exam_score, "arm_s", lambda store, dataset: None)
    monkeypatch.setattr(exam_score, "arm_h", lambda detector, history: None)
    monkeypatch.setattr(exam_score, "records", dict)
    with pytest.raises(SystemExit, match="not frozen"):
        exam_score.final(tmp_path)
    exam_score.freeze("made-up reply")
    assert json.loads((tmp_path / "FROZEN").read_text())["layout_sha256"] == exam_score.checksum()
    assert exam_score.final(tmp_path) == 0  # the control: frozen and unchanged, it runs
    (tmp_path / "layout.json").write_text(json.dumps({**empty, "moved": True}))
    with pytest.raises(SystemExit, match="changed after it was frozen"):
        exam_score.final(tmp_path)


@pytest.fixture(scope="module")
def simulated(tmp_path_factory) -> visible.VisibleRun:
    """One simulated plant-B run at tier B, 130 days."""
    from scenarios.schema import load_scenario
    from sim.plants import load_plant_config
    from sim.run.harness import generate_run

    root = tmp_path_factory.mktemp("exam") / "runs"
    scenario = load_scenario(REPO_ROOT / "scenarios" / "S0-01.yaml").model_copy(
        update={"duration_days": 130.0}
    )
    art = generate_run(scenario, "B", plant=load_plant_config("B"), replicate=400,
                       runs_root=root)  # fmt: skip
    return visible.load_run(art.paths.root)


def test_a_simulated_run_cut_to_a_dataset_has_its_contract_and_nothing_else(simulated):
    m = exam_score.like_dataset(simulated, "muscatine")
    assert set(m.sensors) == set(layout.SENSORS["muscatine"])
    assert m.duration_days == 119.0 and all(s.t.max() < 120 for s in m.sensors.values())
    assert set(m.feed_log) == set(layout.FEEDS["muscatine"])
    assert all(mass.size == 120 for mass in m.feed_log.values())
    assert {a for _, a in m.assays} == {"ts", "vs"}  # no COD, TKN or TAN assay survives
    fog = m.assays[("fog", "ts")]
    assert np.all(fog[2] == fog[2][0]) and fog[0].tolist() == list(range(0, 120, 7))
    assert len(set(m.assays[("primary_sludge", "ts")][2])) > 5  # a real assay still varies
    got = set(features.compute(m)["statistics"])
    assert {"sensor.saw:ph", "sensor.gas_step", "influent.ts_trend:primary_sludge"} <= got
    assert not any(
        "ch4_fraction" in k or "cod_total" in k or k.startswith("sensor.vph") for k in got
    )

    i = exam_score.like_dataset(simulated, "ilri")
    assert set(i.sensors) == {"gas_flow", "temperature"} and i.duration_days == 59.0
    assert list(i.feed_log) == [exam.ILRI_FEED]
    total = sum(np.nan_to_num(v[:60]) for v in simulated.feed_log.values())
    assert np.allclose(i.feed_log[exam.ILRI_FEED], total)
    assert "sensor.gas_step" in features.compute(i)["statistics"]
    # the control: the uncut run does carry what was cut away
    assert "ch4_fraction" in simulated.sensors and ("fog", "cod") in simulated.assays


def test_a_windows_place_is_its_dates_row_or_its_reading_number():
    dates = [dt.date(2022, 3, 17) + dt.timedelta(days=k) for k in range(5)]
    assert exam_score.position(dates, "2022-03-18") == 1
    assert exam_score.position(None, 140) == 140
    with pytest.raises(ValueError):
        exam_score.position(dates, "2021-05-01")  # a day the record does not have


def _row(dataset, record, start, fault, size, s, h, truth="sensor"):
    def arm(label, ratio):
        return {"flagged": ratio > 1.0, "label": label, "suspect": None, "statistic": "x",
                "ratio": ratio}  # fmt: skip

    return {"dataset": dataset, "record": record, "window_start": start, "fault": fault,
            "onset": None if fault is None else 40, "size": size,
            "truth": "none" if fault is None else truth, "arm_S": arm(*s),
            "arm_H": arm(*h)}  # fmt: skip


def test_the_report_reads_the_criteria_off_made_up_results():
    from scripts.p3_bakeoff import exam_report

    A, B = "2022-03-18", "2022-04-07"  # two real window starts of the layout

    rows = [
        _row("muscatine", "M1", A, None, None, ("none", 0.5), ("none", 0.4)),
        _row("muscatine", "M1", B, None, None, ("none", 1.2), ("none", 0.4)),  # flagged clean
        _row("muscatine", "M1", A, "gas_meter_scale", 1.0, ("sensor", 3.0), ("none", 0.9)),
        _row("muscatine", "M1", B, "gas_meter_scale", 1.0, ("influent", 2.5), ("none", 0.9)),
        _row("muscatine", "M1", A, "gas_meter_scale", 2.0, ("sensor", 6.0), ("sensor", 2.0)),
    ]
    s = exam_report.summarise(rows, "muscatine", "S")
    assert (s["clean"], s["clean_flagged"], s["clean_named"]) == (2, 1, 0)
    assert s["sizes"]["all"]["1.0"] == {"windows": 2, "flagged": 2, "named": 2, "right": 1}
    # the window that was flagged untouched is left out of the "silent" table
    assert s["sizes"]["silent"]["1.0"] == {"windows": 1, "flagged": 1, "named": 1, "right": 1}
    v = exam_report.verdicts(s)
    assert v["C-T1"].startswith("C-T1 FAILED") and v["C-T2"].startswith("C-T2 FAILED")
    h = exam_report.verdicts(exam_report.summarise(rows, "muscatine", "H"))
    assert h["C-T2"].startswith("C-T2 met") and "cannot be read" in h["C-T1"]  # nothing named
    assert exam_report.wilson(0, 26)[1] == pytest.approx(0.129, abs=2e-3)
    spec = json.loads((REPO_ROOT / "reports/p3_bakeoff/real_exam/layout.json").read_text())
    assert exam_report.non_overlapping(spec, "muscatine") == 6  # 3 per digester
    assert exam_report.non_overlapping(spec, "ilri") == 10  # 3, 3, 2, 2
    text = exam_report.markdown(rows, spec)
    assert "C-T1 FAILED" in text
    assert "| `gas_meter_scale` | - | - | 1 / 2 / 2 | 1 / 1 / 1 |" in text
    assert exam_report.runs_csv(rows).count("\n") == 6
    # ILRI gets words, not numbers (ruling 2); the flagged untouched window is listed
    assert "no namings; abstains by construction" in text and "not supportable" in text
    assert "| M1 | 2022-04-07 to 2022-08-04 | `x` | 1.20 |" in text
    # a plant window is named once, and rightly only if every record that names it is right
    both = [*rows, _row("muscatine", "M2", A, "gas_meter_scale", 1.0, ("influent", 2.0),
                        ("sensor", 3.0))]  # fmt: skip
    units = exam_report.plant_windows(both)
    assert sum(r["fault"] == "gas_meter_scale" and r["size"] == 1.0 for r in units) == 2
    s_plant = exam_report.summarise(units, "muscatine", "S")
    assert s_plant["sizes"]["all"]["1.0"] == {"windows": 2, "flagged": 2, "named": 2, "right": 0}
    h_plant = exam_report.summarise(units, "muscatine", "H")
    assert h_plant["sizes"]["all"]["1.0"] == {"windows": 2, "flagged": 1, "named": 1, "right": 1}
    # the control: per record, the same rows are three windows, not two
    assert exam_report.summarise(both, "muscatine", "S")["sizes"]["all"]["1.0"]["windows"] == 3
    # a pH fault stays per digester
    ph = [_row("muscatine", m, A, "ph_drift", 1.0, ("sensor", 3.0), ("none", 0.5))
          for m in ("M1", "M2")]  # fmt: skip
    assert len(exam_report.plant_windows(ph)) == 2


def test_a_detector_with_no_statistic_abstains_and_flags_nothing():
    from scripts.p3_bakeoff import combiner

    clean = [{"job": k, "scenario": "S0-01", "truth": ["none"],
              "statistics": {"sensor.x": {"value": float(k % 7)}}} for k in range(20)]  # fmt: skip
    empty = combiner.fit(clean, [])
    got = exam_score.judge(empty, {"sensor.x": {"value": 1e9}})
    assert got == {"flagged": False, "label": "none", "suspect": None, "statistic": None,
                   "ratio": 0.0}  # fmt: skip
    # the control: with the statistic entered, the same window is flagged and named
    full = combiner.fit(clean, ["sensor.x"])
    got = exam_score.judge(full, {"sensor.x": {"value": 1e9}})
    assert got["flagged"] and got["label"] == "sensor"
