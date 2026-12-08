"""The P0 reseed driver (scripts/p0_reseed.py): the queue, the keys and the table merge.

The driver itself only calls the frozen generator, runner and evaluator; what is tested
here is the bookkeeping that decides which cell runs next and which never runs again.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p0_reseed", REPO / "scripts" / "p0_reseed.py")
reseed = importlib.util.module_from_spec(spec)
sys.modules["p0_reseed"] = reseed
spec.loader.exec_module(reseed)


def test_the_queue_is_the_78_cells_per_replicate_in_the_asked_order():
    cells = reseed.queue()
    assert len(cells) == 3 * 78
    reps = [c.replicate for c in cells]
    assert reps == sorted(reps) and set(reps) == {300, 301, 302}
    first = cells[:78]
    assert len({reseed.cell_key(c) for c in cells}) == len(cells)
    # the bake-off's cells come first, in the order B/B, C/B, B/C, B/A; then Plant A
    blocks = [(c.plant, c.tier) for c in first]
    assert blocks[:11] == [("B", "B")] * 11
    assert blocks[11:22] == [("C", "B")] * 11
    assert blocks[22:33] == [("B", "C")] * 11
    assert blocks[33:44] == [("B", "A")] * 11
    assert all(p == "A" for p, _ in blocks[44:56])
    assert sorted(blocks[56:]) == [("C", "A")] * 11 + [("C", "C")] * 11
    # replicate 301 is the same 78 cells again
    assert [reseed.cell_key(c)[:3] for c in cells[78:156]] == [
        reseed.cell_key(c)[:3] for c in first
    ]


def test_keys_name_a_cell_and_survive_a_table_round_trip():
    row = {"scenario_id": "S2-01", "plant": "B", "tier": "B", "replicate": "300"}
    key = reseed.key_of(row)
    assert key == ("S2-01", "B", "B", 300)
    assert reseed.key_name(key) == "S2-01_B_B_r300"


def test_a_committed_cell_is_never_run_again(tmp_path: Path, monkeypatch):
    scored = tmp_path / "p0_reseed_scored.csv"
    monkeypatch.setattr(reseed, "SCORED", scored)
    assert reseed.committed_keys() == set()
    scored.with_suffix(".json").write_text(
        '[{"scenario_id": "S0-01", "plant": "B", "tier": "A", "replicate": 300}]'
    )
    assert reseed.committed_keys() == {("S0-01", "B", "A", 300)}


def test_the_sort_puts_replicates_then_cells_in_order():
    rows = [
        {"replicate": 301, "scenario_id": "S0-01", "plant": "B", "tier": "A"},
        {"replicate": 300, "scenario_id": "S5-02", "plant": "C", "tier": "C"},
        {"replicate": 300, "scenario_id": "S0-01", "plant": "C", "tier": "A"},
    ]
    assert [r["replicate"] for r in sorted(rows, key=reseed._sort_key)] == [300, 300, 301]
    assert sorted(rows, key=reseed._sort_key)[0]["scenario_id"] == "S0-01"
