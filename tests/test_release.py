"""Tests for the release workflow helpers."""

import json

import pytest

from scripts import release


@pytest.fixture
def changelog(tmp_path, monkeypatch):
    path = tmp_path / "CHANGELOG.md"
    path.write_text(
        "# Changelog\n\n"
        "## 1.3.0-beta - 2027-01-01\n\n### Highlights\n- Beta change\n\n"
        "## 1.2.0 - 2026-05-23\n\n### Highlights\n- Stable change\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(release, "CHANGELOG", path)


def test_resolve_version_defaults_to_latest_entry(changelog):
    assert release.resolve_version("") == "1.3.0-beta"


@pytest.mark.parametrize("version", ["1.3.0", "v1.2.0", "1.2"])
def test_resolve_version_rejects_unknown_or_malformed(changelog, version):
    with pytest.raises(SystemExit):
        release.resolve_version(version)


def test_release_notes_include_only_that_version(changelog):
    notes = release.release_notes("1.3.0-beta", "owner/repo")
    assert "Beta change" in notes
    assert "Stable change" not in notes


def test_stage_mcpb_stamps_version(tmp_path):
    dest = tmp_path / "mcp"
    release.stage_mcpb("1.3.0", dest)
    manifest = json.loads((dest / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "1.3.0"
    assert (dest / manifest["server"]["entry_point"]).is_file()


def test_smoke_api_modules_are_present():
    modules = [
        module
        for module in sorted((release.ROOT / "nigar" / "web" / "api").glob("*.py"))
        if module.name != "__init__.py"
    ]
    assert modules
