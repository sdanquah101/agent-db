"""The real-data exam's layout (``scripts/p3_bakeoff/exam_layout.py``) and the ILRI table.

1. The committed layout is what the code builds from the dates and row counts, twice.
2. Nothing of the exam is in the history: Muscatine's history windows end before
   2022-03-18 and its exam windows start on or after it; an ILRI digester's history
   windows lie in its first 100 rows and its exam windows after them. No Muscatine window
   crosses the gap in the daily file. Control: moving the cut moves the windows.
3. One seeded onset per exam window and fault, shared by the four sizes, inside the
   declared span; a fault is injected only where its channel exists.
4. The derived ILRI table is the workbook's dated rows (checked against the archive when
   it and a spreadsheet reader are present) and keeps free-text feed amounts as numbers.
"""

from __future__ import annotations

import datetime as dt
import json

import pytest

from anchor import ingest_ilri
from scripts.p3_bakeoff import exam_layout as layout
from tests.conftest import REPO_ROOT

COMMITTED = REPO_ROOT / "reports" / "p3_bakeoff" / "real_exam" / "layout.json"


@pytest.fixture(scope="module")
def built():
    return layout.build(*layout.load_inputs())


def test_the_committed_layout_is_what_the_code_builds(built):
    again = layout.build(*layout.load_inputs())
    assert json.dumps(built, sort_keys=True) == json.dumps(again, sort_keys=True)
    committed = json.loads(COMMITTED.read_text(encoding="utf-8"))
    assert json.loads(json.dumps(built)) == committed
    assert built["counts"] == {
        "muscatine": {"history_windows": 52, "clean_exam_windows": 26, "injected_windows": 520},
        "ilri": {"history_windows": 20, "clean_exam_windows": 28, "injected_windows": 336},
    }


def test_no_exam_day_is_in_the_history(built):
    cut = layout.MUSCATINE_EXAM_FROM
    dates, rows = layout.load_inputs()
    have = set(dates)
    for rec in built["records"]:
        if rec["dataset"] == "muscatine":
            for w in rec["history"]:
                assert dt.date.fromisoformat(w["end"]) < cut
            for w in rec["exam"]:
                assert dt.date.fromisoformat(w["start"]) >= cut
            for w in (*rec["history"], *rec["exam"]):
                first = dt.date.fromisoformat(w["start"])
                days = [first + dt.timedelta(days=i) for i in range(w["length"])]
                assert days[-1].isoformat() == w["end"] and set(days) <= have  # no gap inside
        else:
            n = rows[rec["record"]]
            assert all(w["end"] < layout.ILRI_HISTORY_ROWS for w in rec["history"])
            assert all(w["start"] >= layout.ILRI_HISTORY_ROWS for w in rec["exam"])
            assert all(w["end"] < n for w in rec["exam"])
            assert rec["exam"], rec["record"]
    # the control: the 2021 gap is real, and a window laid across it would fail the check
    assert dt.date(2021, 5, 1) not in have
    # and the windows follow the record: a shorter record has fewer exam windows, all inside
    shorter = layout.muscatine_windows([d for d in dates if d < dt.date(2022, 10, 1)])["exam"]
    assert 0 < len(shorter) < 13 and shorter[-1]["end"] < "2022-10-01"
    assert not layout.muscatine_windows([d for d in dates if d < dt.date(2022, 6, 1)])["exam"]


def test_one_seeded_onset_per_window_and_fault_shared_by_the_sizes(built):
    seen: dict[tuple, set] = {}
    for inj in built["injections"]:
        key = (inj["dataset"], inj["record"], inj["window_start"], inj["fault"])
        seen.setdefault(key, set()).add((inj["size"], inj["onset"]))
        assert inj["dataset"] in layout.FAULTS[inj["fault"]]["datasets"]
    for key, got in seen.items():
        assert {s for s, _ in got} == set(layout.SIZES), key
        assert len({o for _, o in got}) == 1, key
        length = 120 if key[0] == "muscatine" else 60
        (at,) = {o for _, o in got}
        assert layout.ONSET_SPAN[0] * length <= at <= layout.ONSET_SPAN[1] * length
    # a pH drift and a relabelled feed need a pH probe and a second feed: not at ILRI
    assert not [k for k in seen if k[0] == "ilri" and k[3] in ("ph_drift", "feed_relabelled")]
    # onsets differ between windows (the draw is seeded by the window, not constant)
    assert len({next(iter(v))[1] for k, v in seen.items() if k[3] == "gas_meter_scale"}) > 5


def test_the_ilri_table_is_the_workbooks_dated_rows():
    rows = ingest_ilri.load_rows()
    count: dict[str, int] = {}
    for r in rows:
        assert r.row == count.get(r.digester, 0)  # positions run 0, 1, 2, ... per digester
        count[r.digester] = r.row + 1
    assert count == {"R1": 306, "R2": 306, "R3": 277, "R4": 273}
    assert ingest_ilri._number("20kg") == 20.0 and ingest_ilri._number(30) == 30.0
    assert ingest_ilri._number("") is None and ingest_ilri._number(None) is None
    # the fixed-dome sheets have no digester temperature; the flexible bags do
    assert not any(r.digester_temperature_degC for r in rows if r.digester in ("R3", "R4"))
    assert sum(r.digester_temperature_degC is not None for r in rows if r.digester == "R1") > 290
    if not ingest_ilri.ARCHIVE.is_file():
        pytest.skip("ILRI archive not fetched (python -m anchor.fetch)")
    pytest.importorskip("openpyxl")
    assert ingest_ilri.read_workbook() == rows
