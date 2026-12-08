"""Tests for the anchor manifest and the fetch/verify script.

No test here touches the network: downloads are exercised against a local
HTTP server serving a temporary directory.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import http.server
import json
import shutil
import subprocess
import threading
from pathlib import Path

import pytest

from anchor import fetch
from anchor.manifest import DataKind, Dataset, Licence, Manifest, ManifestFile, Scale

REPO_ROOT = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------- #
# The committed manifest
# --------------------------------------------------------------------------- #


def test_committed_manifest_validates():
    manifest = fetch.load_manifest()
    assert manifest.datasets, "manifest lists no datasets"
    assert manifest.schema_version == 1


def test_downloaded_files_are_redistributable():
    manifest = fetch.load_manifest()
    for dataset in manifest.datasets:
        assert dataset.licence.redistributable, dataset.id
        for file in dataset.files:
            assert str(file.url).startswith("https://"), file.url


# What each committed file under anchor/derived/ was made from. A new derived file must be
# added here, which is what lets the test below see a table made from a dataset whose
# licence forbids sharing adapted material.
DERIVED_PARENTS = {
    "ATTRIBUTION.md": "iowa-muscatine-wrrf",
    "muscatine-scada-window.csv.gz": "iowa-muscatine-wrrf",
    "muscatine-scada-sensor-statistics.json": "iowa-muscatine-wrrf",
    "ilri-digester-readings.csv": "mendeley-gk3f363sfg-ilri-farm-scale",
    "ilri-digester-readings.ATTRIBUTION.md": "mendeley-gk3f363sfg-ilri-farm-scale",
    "hellmann-lab-reactor-online.csv.gz": "zenodo-23730272-hellmann-lab-reactor",
    "hellmann-lab-reactor-feed.csv": "zenodo-23730272-hellmann-lab-reactor",
    "hellmann-lab-reactor-offline.csv": "zenodo-23730272-hellmann-lab-reactor",
    "hellmann-lab-reactor.ATTRIBUTION.md": "zenodo-23730272-hellmann-lab-reactor",
}


def _tracked() -> list[str] | None:
    """Paths under ``anchor/`` in the git index, or ``None`` outside a git checkout."""
    if shutil.which("git") is None or not (REPO_ROOT / ".git").exists():
        return None
    out = subprocess.run(["git", "ls-files", "--", "anchor"], cwd=REPO_ROOT, check=True,
                         capture_output=True, text=True)  # fmt: skip
    return out.stdout.splitlines()


def _no_derivatives_violations(
    manifest: Manifest, derived: dict[str, str], gitignore: str, tracked: list[str] = ()
) -> list[str]:
    """Committed material of a dataset whose licence forbids sharing adapted material.

    Three ways in are checked: a derived table (a file under ``anchor/derived/`` whose
    declared parent is such a dataset), a ``!`` exception line in ``.gitignore`` that
    un-ignores its raw folder, and a path in the git index under its raw folder (which
    is how a file added with ``git add -f`` or through a wildcard exception shows up).
    Text copied into a document or a test is outside what a check like this can see.
    """
    closed = {d.id for d in manifest.datasets if d.licence.no_derivatives}
    known = {d.id for d in manifest.datasets}
    found = [f"derived file {name} has no known parent" for name, parent in derived.items()
             if parent not in known]  # fmt: skip
    found += [f"derived file {name} comes from {parent}" for name, parent in derived.items()
              if parent in closed]  # fmt: skip
    for line in gitignore.splitlines():
        if line.startswith("!anchor/raw/"):
            found += [f".gitignore commits {line[1:]}" for i in closed if f"/{i}/" in line + "/"]
    found += [f"git tracks {path}" for path in tracked
              if any(path.startswith(f"anchor/raw/{i}/") for i in closed)]  # fmt: skip
    return found


def test_nothing_is_committed_from_a_no_derivatives_dataset():
    manifest = fetch.load_manifest()
    assert any(d.licence.no_derivatives for d in manifest.datasets), "the rule has no subject"
    on_disk = {p.name for p in (REPO_ROOT / "anchor" / "derived").iterdir()}
    assert on_disk == set(DERIVED_PARENTS), "declare every derived file's parent dataset"
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    tracked = _tracked()
    if tracked is not None:  # a git checkout, as in CI: the index is the authority
        assert {Path(p).name for p in tracked if p.startswith("anchor/derived/")} == on_disk
    assert _no_derivatives_violations(manifest, DERIVED_PARENTS, gitignore, tracked or []) == []


def test_the_no_derivatives_check_can_fail():
    """Negative control: the check above is not passing by seeing nothing."""
    manifest = fetch.load_manifest()
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    closed = next(d.id for d in manifest.datasets if d.licence.no_derivatives)
    # a derived table of the closed dataset
    found = _no_derivatives_violations(manifest, {"table.csv": closed}, gitignore)
    assert found == [f"derived file table.csv comes from {closed}"]
    # a raw file of it committed through a .gitignore exception
    line = f"!anchor/raw/{closed}/sensor_ad_pilot_merged.csv"
    found = _no_derivatives_violations(manifest, {}, gitignore + "\n" + line + "\n")
    assert found == [f".gitignore commits {line[1:]}"]
    # a raw file of it in the git index, however it got there
    path = f"anchor/raw/{closed}/sensor_ad_pilot_merged.csv"
    found = _no_derivatives_violations(manifest, {}, gitignore, [path, "anchor/fetch.py"])
    assert found == [f"git tracks {path}"]
    # a derived file nobody declared a parent for
    found = _no_derivatives_violations(manifest, {"orphan.csv": "no-such-dataset"}, gitignore)
    assert found == ["derived file orphan.csv has no known parent"]
    # and the datasets that are committed today would be caught if their licence said so
    muscatine = next(d for d in manifest.datasets if d.id == "iowa-muscatine-wrrf")
    relicensed = muscatine.model_copy(
        update={"licence": muscatine.licence.model_copy(update={"no_derivatives": True})}
    )
    closed_manifest = manifest.model_copy(
        update={"datasets": [relicensed if d is muscatine else d for d in manifest.datasets]}
    )
    tracked = ["anchor/raw/iowa-muscatine-wrrf/LABS-raw.csv", "anchor/derived/ATTRIBUTION.md"]
    found = _no_derivatives_violations(closed_manifest, DERIVED_PARENTS, gitignore, tracked)
    assert len([f for f in found if f.startswith("derived file")]) == 3
    assert len([f for f in found if f.startswith(".gitignore commits")]) == 5
    assert [f for f in found if f.startswith("git tracks")] == [f"git tracks {tracked[0]}"]


def test_no_simulated_data_is_anchored():
    manifest = fetch.load_manifest()
    for dataset in manifest.datasets:
        for file in dataset.files:
            assert file.kind != DataKind.SIMULATED, f"{dataset.id}/{file.filename}"


def test_committed_raw_files_verify():
    """Files small enough to be committed must match the manifest byte for byte."""
    manifest = fetch.load_manifest()
    raw_root = REPO_ROOT / manifest.raw_root
    committed = {
        ("iowa-muscatine-wrrf", "README.txt"),
        ("iowa-muscatine-wrrf", "LABS-raw.csv"),
        ("iowa-muscatine-wrrf", "LABS-data-dictionary.csv"),
        ("iowa-muscatine-wrrf", "SCADA-data-dictionary.csv"),
    }
    seen = set()
    for dataset in manifest.datasets:
        for file in dataset.files:
            key = (dataset.id, file.filename)
            if key in committed:
                status = fetch.verify_file(dataset, file, raw_root)
                assert status.ok, status
                seen.add(key)
    assert seen == committed


def test_present_raw_files_verify():
    """Any raw file that happens to be on disk (e.g. after a fetch) must verify."""
    manifest = fetch.load_manifest()
    raw_root = REPO_ROOT / manifest.raw_root
    for dataset in manifest.datasets:
        for file in dataset.files:
            status = fetch.verify_file(dataset, file, raw_root)
            if status.present:
                assert status.ok, status


def test_not_fetched_entries_have_reasons():
    manifest = fetch.load_manifest()
    ids = [n.id for n in manifest.not_fetched]
    assert len(ids) == len(set(ids))
    for entry in manifest.not_fetched:
        assert len(entry.reason) > 20, entry.id


# --------------------------------------------------------------------------- #
# Schema guards
# --------------------------------------------------------------------------- #


def _file(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "filename": "a.csv",
        "url": "https://example.org/a.csv",
        "sha256": "0" * 64,
        "size_bytes": 1,
        "download_date": "2026-09-02",
        "kind": "measured",
        "description": "x",
    }
    base.update(overrides)
    return base


@pytest.mark.parametrize(
    "bad",
    [
        {"sha256": "abc"},
        {"sha256": "A" * 64},
        {"size_bytes": 0},
        {"filename": "sub/dir.csv"},
        {"kind": "guess"},
    ],
)
def test_manifest_file_rejects_bad_values(bad):
    with pytest.raises(ValueError):
        ManifestFile.model_validate(_file(**bad))


def test_manifest_rejects_duplicate_dataset_ids():
    dataset = {
        "id": "dup",
        "title": "t",
        "landing_url": "https://example.org",
        "creators": ["a"],
        "publisher": "p",
        "licence": {"name": "CC BY 4.0", "redistributable": True},
        "scale": "full",
        "plant": "p",
        "period": "p",
        "resolution": "r",
        "citation": "c",
        "files": [_file()],
    }
    with pytest.raises(ValueError, match="unique"):
        Manifest.model_validate(
            {"schema_version": 1, "generated": "2026-09-02", "datasets": [dataset, dataset]}
        )


# --------------------------------------------------------------------------- #
# verify / download against a local server
# --------------------------------------------------------------------------- #


@pytest.fixture
def local_server(tmp_path: Path):
    """Serve ``tmp_path / 'srv'`` over HTTP on an ephemeral port."""
    root = tmp_path / "srv"
    root.mkdir()
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(  # noqa: E731
        *a, directory=str(root), **k
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield root, f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def _dataset(url: str, payload: bytes, sha256: str | None = None) -> Dataset:
    return Dataset(
        id="local-test",
        title="t",
        landing_url="https://example.org",
        creators=["a"],
        publisher="p",
        licence=Licence(name="CC BY 4.0", redistributable=True),
        scale=Scale.LAB,
        plant="p",
        period="p",
        resolution="r",
        citation="c",
        files=[
            ManifestFile(
                filename="payload.bin",
                url=url,
                sha256=sha256 or hashlib.sha256(payload).hexdigest(),
                size_bytes=len(payload),
                download_date=dt.date(2026, 9, 2),
                kind=DataKind.MEASURED,
                description="d",
            )
        ],
    )


def test_download_then_verify_roundtrip(local_server, tmp_path: Path):
    root, base_url = local_server
    payload = b"biogas,ph\n1,7.2\n" * 1000
    (root / "payload.bin").write_bytes(payload)
    dataset = _dataset(f"{base_url}/payload.bin", payload)
    raw_root = tmp_path / "raw"

    before = fetch.verify_file(dataset, dataset.files[0], raw_root)
    assert not before.present

    status = fetch.download_file(dataset, dataset.files[0], raw_root)
    assert status.ok
    assert (raw_root / "local-test" / "payload.bin").read_bytes() == payload
    assert not (raw_root / "local-test" / "payload.bin.part").exists()

    again = fetch.verify_file(dataset, dataset.files[0], raw_root)
    assert again.ok


def test_download_rejects_checksum_mismatch(local_server, tmp_path: Path):
    root, base_url = local_server
    payload = b"hello"
    (root / "payload.bin").write_bytes(payload)
    dataset = _dataset(f"{base_url}/payload.bin", payload, sha256="1" * 64)
    raw_root = tmp_path / "raw"

    status = fetch.download_file(dataset, dataset.files[0], raw_root)
    assert not status.ok
    assert not status.sha256_ok
    assert not (raw_root / "local-test" / "payload.bin").exists(), "corrupt file kept"


def test_verify_detects_size_and_hash_mismatch(tmp_path: Path):
    payload = b"abc"
    dataset = _dataset("https://example.org/payload.bin", payload)
    raw_root = tmp_path / "raw"
    target = raw_root / "local-test" / "payload.bin"
    target.parent.mkdir(parents=True)

    target.write_bytes(b"abcd")
    status = fetch.verify_file(dataset, dataset.files[0], raw_root)
    assert status.present and not status.size_ok and not status.ok

    target.write_bytes(b"abd")
    status = fetch.verify_file(dataset, dataset.files[0], raw_root)
    assert status.present and status.size_ok and not status.sha256_ok


def test_cli_verify_only_never_downloads(local_server, tmp_path: Path):
    root, base_url = local_server
    payload = b"x" * 10
    (root / "payload.bin").write_bytes(payload)
    dataset = _dataset(f"{base_url}/payload.bin", payload)
    manifest = Manifest(
        schema_version=1, generated=dt.date(2026, 9, 2), raw_root="raw", datasets=[dataset]
    )
    manifest_dir = tmp_path / "anchor"
    manifest_dir.mkdir()
    manifest_path = manifest_dir / "MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest.model_dump(mode="json")), encoding="utf-8")

    assert fetch.main(["--manifest", str(manifest_path), "--verify"]) == 1
    assert not (tmp_path / "raw" / "local-test" / "payload.bin").exists()

    assert fetch.main(["--manifest", str(manifest_path)]) == 0
    assert (tmp_path / "raw" / "local-test" / "payload.bin").read_bytes() == payload
    assert fetch.main(["--manifest", str(manifest_path), "--verify"]) == 0
