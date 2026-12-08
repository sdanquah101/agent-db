"""Merging the systematic review's search results (docs/review/merge_records.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "merge_records", REPO / "docs" / "review" / "merge_records.py"
)
mr = importlib.util.module_from_spec(spec)
sys.modules["merge_records"] = mr
spec.loader.exec_module(mr)


def raw(source, ident, title, year=2020, doi="", search="C", abstract="", kind="article"):
    return {"source": source, "id": ident, "doi": doi, "title": title, "year": year,
            "type": kind, "venue": "J", "abstract": abstract, "search": search}  # fmt: skip


def test_normalisation():
    assert mr.norm_doi(" https://doi.org/10.1016/J.WatRes.2011.08.059 ") == (
        "10.1016/j.watres.2011.08.059"
    )
    assert mr.norm_doi("doi: 10.1/X") == "10.1/x"
    assert mr.norm_doi(None) == ""
    assert mr.norm_title("On-line  <i>diagnosis</i> — évidence, theory!") == (
        "on line diagnosis evidence theory"
    )


def test_the_same_doi_is_one_record_whatever_its_spelling():
    records, near = mr.merge([
        raw("openalex", "W1", "A study", doi="https://doi.org/10.1/ABC", abstract="short"),
        raw("scopus", "2-s2.0-1", "A Study.", doi="10.1/abc", search="C"),
        raw("pubmed", "77", "A study", doi="10.1/abc", abstract="a longer abstract", search="M1"),
    ])  # fmt: skip
    assert len(records) == 1 and near == []
    (r,) = records
    assert r.sources == {"openalex": "W1", "scopus": "2-s2.0-1", "pubmed": "77"}
    assert r.searches == {"C", "M1"}
    assert r.abstract == "a longer abstract"


def test_a_record_without_a_doi_joins_its_work_by_title_within_a_year():
    records, _ = mr.merge([
        raw("openalex", "W1", "Fault detection in digesters", year=2019, doi="10.1/a"),
        raw("arxiv", "1901.1", "Fault Detection in Digesters", year=2018),
        raw("arxiv", "0901.1", "Fault detection in digesters", year=2009),
    ])  # fmt: skip
    assert len(records) == 2
    joined = next(r for r in records if r.doi)
    assert set(joined.sources) == {"openalex", "arxiv"}
    assert next(r for r in records if not r.doi).year == 2009
    # the order the sources arrive in does not matter
    again, _ = mr.merge([
        raw("arxiv", "1901.1", "Fault Detection in Digesters", year=2018),
        raw("openalex", "W1", "Fault detection in digesters", year=2019, doi="10.1/a"),
    ])  # fmt: skip
    assert len(again) == 1 and set(again[0].sources) == {"openalex", "arxiv"}


def test_different_dois_with_one_title_are_left_apart_and_listed():
    records, near = mr.merge([
        raw("openalex", "W1", "State estimation for digesters", doi="10.1/conf", year=2011),
        raw("openalex", "W2", "State estimation for digesters", doi="10.1/journal", year=2012),
    ])  # fmt: skip
    assert len(records) == 2
    assert [{a.doi, b.doi} for a, b in near] == [{"10.1/conf", "10.1/journal"}]


def test_identifiers_are_stable_and_distinct():
    first, _ = mr.merge([raw("openalex", "W1", "T", doi="10.1/a"), raw("arxiv", "x", "U")])
    second, _ = mr.merge([raw("arxiv", "x", "U"), raw("scopus", "s", "t", doi="10.1/A")])
    assert sorted(r.record_id for r in first) == sorted(r.record_id for r in second)
    assert len({r.record_id for r in first}) == 2
    assert all(r.record_id.startswith("R") and len(r.record_id) == 11 for r in first)


def test_no_record_is_lost_or_invented():
    raws = [raw("openalex", f"W{i}", f"Title {i % 7}", doi=f"10.1/{i % 5}" if i % 3 else "",
                year=2000 + i % 4) for i in range(60)]  # fmt: skip
    records, _ = mr.merge(raws)
    found = {f"{s}:{i}" for r in records for s, i in r.sources.items()}
    # one identifier per source is kept per work, so every work has at least one
    assert all(r.sources for r in records)
    assert found <= {f"openalex:W{i}" for i in range(60)}
    assert {r.doi for r in records if r.doi} == {f"10.1/{k}" for k in range(5)}


def test_things_that_are_not_reports_are_marked(tmp_path, monkeypatch):
    monkeypatch.setattr(mr, "RECORDS", tmp_path)
    records, near = mr.merge([
        raw("openalex", "W1", "Data for a study", doi="10.1/d", kind="dataset"),
        raw("openalex", "W2", "A study", doi="10.1/s", abstract="text"),
    ])  # fmt: skip
    mr.write(records, near, tmp_path / "abstracts.jsonl")
    rows = {r["doi"]: r for r in __import__("csv").DictReader((tmp_path / "records.csv").open())}
    assert rows["10.1/d"]["not_a_report"] == "yes" and rows["10.1/s"]["not_a_report"] == "no"
    assert rows["10.1/s"]["has_abstract"] == "yes" and rows["10.1/d"]["has_abstract"] == "no"
    assert (tmp_path / "abstracts.jsonl").read_text().count("record_id") == 1


# --------------------------------------------------------------------------- #
# Agreement between the two screening passes (docs/review/screening/agreement.py)
# --------------------------------------------------------------------------- #

spec_a = importlib.util.spec_from_file_location(
    "agreement", REPO / "docs" / "review" / "screening" / "agreement.py"
)
ag = importlib.util.module_from_spec(spec_a)
spec_a.loader.exec_module(ag)


def test_kappa_on_cases_with_known_answers():
    same = [("include", "include")] * 5 + [("exclude", "exclude")] * 5
    assert ag.kappa(same) == 1.0
    # 2x2 table 20, 5 / 10, 15: observed 0.70, expected 0.50, kappa 0.40
    table = ([("include", "include")] * 20 + [("include", "exclude")] * 5
             + [("exclude", "include")] * 10 + [("exclude", "exclude")] * 15)  # fmt: skip
    assert abs(ag.kappa(table) - 0.40) < 1e-12
    # agreement no better than chance
    chance = ([("include", "include")] * 25 + [("include", "exclude")] * 25
              + [("exclude", "include")] * 25 + [("exclude", "exclude")] * 25)  # fmt: skip
    assert abs(ag.kappa(chance)) < 1e-12
    assert ag.kappa([("exclude", "exclude")] * 4) == 1.0


def test_unclear_goes_forward_with_include():
    assert [ag.forward(d) for d in ag.DECISIONS] == ["forward", "forward", "exclude"]


def test_a_bad_decision_file_is_refused(tmp_path):
    import json

    import pytest

    def write(name, rows):
        (tmp_path / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n")

    write("a.jsonl", [{"record_id": "R1", "decision": "include"}])
    assert set(ag.load(tmp_path)) == {"R1"}
    write("b.jsonl", [{"record_id": "R1", "decision": "exclude"}])
    with pytest.raises(ValueError, match="decided twice"):
        ag.load(tmp_path)
    write("b.jsonl", [{"record_id": "R2", "decision": "maybe"}])
    with pytest.raises(ValueError, match="decision 'maybe'"):
        ag.load(tmp_path)
