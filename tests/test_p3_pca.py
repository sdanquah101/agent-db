"""The standard baseline: PCA monitoring (``scripts/p3_bakeoff/pca.py``, ``pca_baseline.py``).

1. The day matrix holds each gap at the last reading and a leading gap at the first.
2. T2 and the SPE measure what they are meant to: a sample far along a retained component
   has a large T2 and no SPE, one off the model plane has a large SPE; a clean sample has
   neither. The largest contribution names the variable that was moved.
3. A cell's detector scores each clean run with a model fitted without it, takes the
   second-largest of those scores as its threshold, flags a run with a fault on one
   channel and names that channel; held-out clean runs are rarely flagged. Control: the
   same fault on a channel the model leaves out is not seen.
4. ``final`` refuses to score without the settings file written on the development seeds.
"""

from __future__ import annotations

import numpy as np
import pytest

from scripts.p3_bakeoff import pca, pca_baseline


def test_a_gap_holds_the_last_reading():
    y = np.array([np.nan, np.nan, 3.0, np.nan, 5.0, np.nan, np.nan])
    assert pca.hold(y).tolist() == [3.0, 3.0, 3.0, 3.0, 5.0, 5.0, 5.0]
    assert np.isnan(pca.hold(np.full(4, np.nan))).all()  # nothing to hold
    assert pca.hold(np.array([1.0, 2.0])).tolist() == [1.0, 2.0]


def _plane(rng, n):
    """Samples of six variables driven by two factors, with a little noise off the plane."""
    load = np.array([[1, 0], [0.8, 0.3], [0.6, -0.5], [0, 1], [-0.4, 0.9], [0.2, 0.7]])
    return rng.normal(size=(n, 2)) @ load.T + 0.05 * rng.normal(size=(n, 6))


def test_t2_and_spe_measure_what_they_are_meant_to():
    rng = np.random.default_rng(0)
    model = pca.Model(_plane(rng, 4000), variance=0.9)
    assert model.k == 2
    clean = model.statistics(_plane(rng, 500))
    assert np.median(clean["t2"]) < 3 and np.median(clean["spe"]) < 0.1
    along = model.mean + 20.0 * (model.loadings[:, 0] * model.sd)  # far, inside the plane
    got = model.statistics(along[None, :])
    assert got["t2"][0] > 20 * np.median(clean["t2"]) and got["spe"][0] < 1e-9
    off = model.mean.copy()
    off[3] += 5.0 * model.sd[3]  # one variable moved alone: off the plane
    got = model.statistics(off[None, :])
    assert got["spe"][0] > 50 * np.median(clean["spe"])
    assert int(np.argmax(got["spe_contribution"][0])) == 3
    # the control: the centre of the clean data has neither
    centre = model.statistics(model.mean[None, :])
    assert centre["t2"][0] == pytest.approx(0.0, abs=1e-12)
    assert centre["spe"][0] == pytest.approx(0.0, abs=1e-12)


def _rows(rng, n_runs, truth, days=120, shift=None):
    names = [f"sensor:s{i}" for i in range(6)]
    out = []
    for k in range(n_runs):
        x = _plane(rng, days)
        if shift is not None:
            x[60:, shift] += 1.5
        out.append({"job": f"{'-'.join(truth)}-{k}", "scenario": "S2-03" if shift is not None
                    else "S0-01", "truth": truth, "names": names, "x": x})  # fmt: skip
    return out


def test_a_cells_detector_is_leave_one_out_and_names_the_moved_channel():
    rng = np.random.default_rng(1)
    dev = _rows(rng, 40, ["none"])
    det = pca_baseline.Detector(dev, variance=0.9, smooth_d=7, feeds=True)
    scores = sorted(det.calibration["scores"], reverse=True)
    assert det.threshold == scores[1]
    # leave-one-out: a clean run's own statistics come from a model that never saw it
    without = pca.Model(np.concatenate([r["x"] for r in dev[1:]]), 0.9)
    own = pca.run_statistics(without, det.names, dev[0]["x"], 7)
    assert det.clean_stats[0]["pca.spe"]["value"] == pytest.approx(own["pca.spe"]["value"])
    # held-out clean runs are rarely flagged. The rule's expected rate is 2 / 41, but a
    # threshold that is an order statistic of 40 runs makes the realised rate itself vary
    # (Beta(2, 39): sd 3 %), so this checks an order of magnitude and not a calibration
    fresh = _rows(rng, 200, ["none"])
    assert sum(det.judge(r)["flagged"] for r in fresh) <= 50
    # a step on one channel is flagged and that channel is the sensor answer
    faulted = _rows(rng, 20, ["sensor"], shift=3)
    got = [det.judge(r) for r in faulted]
    assert sum(g["flagged"] for g in got) == 20
    assert all(g["sensor_answer"] == "s3" for g in got)
    table = pca_baseline.tabulate(det, [*fresh[:20], *faulted])
    assert table["by_scenario"]["S2-03"] == {"runs": 20, "flagged": 20, "sensor_answers": 20,
                                             "sensor_right": 20, "channel_right": 0}  # fmt: skip
    assert table["clean_runs"] == 20 and table["faulted_runs"] == 20
    # the control: with that channel taken out of every row, the fault is not there to see
    drop = [{**r, "names": [n for i, n in enumerate(r["names"]) if i != 3],
             "x": np.delete(r["x"], 3, axis=1)} for r in (*dev, *faulted)]  # fmt: skip
    blind = pca_baseline.Detector(drop[:40], variance=0.9, smooth_d=7, feeds=True)
    assert sum(blind.judge(r)["flagged"] for r in drop[40:]) <= 4


def test_final_refuses_to_score_without_the_frozen_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(pca_baseline, "OUT", tmp_path / "nothing_here")
    with pytest.raises(FileNotFoundError):
        pca_baseline.final(tmp_path)
    assert pca_baseline.wilson(0, 80)[0] == 0.0 and 0.04 < pca_baseline.wilson(0, 80)[1] < 0.05
    assert pca_baseline.wilson(5, 10) == pytest.approx((0.2366, 0.7634), abs=1e-3)
