"""Tests for src/auspice_utils.py — Auspice JSON loading, filtering, highlighting."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.auspice_utils import (
    filter_auspice_by_date,
    highlight_new_sequences,
    load_auspice_json,
    save_auspice_json,
)

FIXTURE = Path(__file__).parent / "fixtures" / "sample_tree.json"


# ── load_auspice_json ─────────────────────────────────────────────────────────

def test_load_auspice_json_returns_dict():
    tree = load_auspice_json(FIXTURE)
    assert isinstance(tree, dict)


def test_load_auspice_json_has_meta_and_tree():
    tree = load_auspice_json(FIXTURE)
    assert "meta" in tree
    assert "tree" in tree


def test_load_auspice_json_raises_on_missing_file():
    with pytest.raises(FileNotFoundError):
        load_auspice_json(Path("no_such_file.json"))


def test_load_auspice_json_raises_on_invalid_format(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"not_auspice": true}')
    with pytest.raises(ValueError, match="Auspice v2"):
        load_auspice_json(bad)


# ── filter_auspice_by_date ────────────────────────────────────────────────────

def test_filter_keeps_matching_tips():
    tree = load_auspice_json(FIXTURE)
    # SYNTH_001, SYNTH_002, SYNTH_007 have num_date ~2023.04–2023.19 → months 1–3
    filtered = filter_auspice_by_date(tree, years=[2023], months=[1, 2, 3])
    from src.auspice_utils import _collect_tips
    tips = _collect_tips(filtered["tree"])
    tip_names = {t["name"] for t in tips}
    assert "SYNTH_001" in tip_names
    assert "SYNTH_002" in tip_names


def test_filter_excludes_wrong_year():
    tree = load_auspice_json(FIXTURE)
    filtered = filter_auspice_by_date(tree, years=[2022], months=list(range(1, 13)))
    from src.auspice_utils import _collect_tips
    tips = _collect_tips(filtered["tree"])
    assert len(tips) == 0 or filtered["tree"] == {}


def test_filter_excludes_wrong_month():
    tree = load_auspice_json(FIXTURE)
    # SYNTH_026 has num_date 2024.01 → January 2024
    filtered_jan = filter_auspice_by_date(tree, years=[2024], months=[1])
    filtered_feb = filter_auspice_by_date(tree, years=[2024], months=[2])
    from src.auspice_utils import _collect_tips
    jan_names = {t["name"] for t in _collect_tips(filtered_jan["tree"])}
    feb_names = {t["name"] for t in _collect_tips(filtered_feb["tree"])}
    assert "SYNTH_026" in jan_names
    assert "SYNTH_026" not in feb_names


def test_filter_preserves_meta():
    tree = load_auspice_json(FIXTURE)
    filtered = filter_auspice_by_date(tree, years=[2023], months=[1])
    assert filtered["meta"] == tree["meta"]


# ── highlight_new_sequences ───────────────────────────────────────────────────

def test_highlight_marks_current_month_tips():
    tree = load_auspice_json(FIXTURE)
    highlighted = highlight_new_sequences(tree, current_month="2023-01", color="#ff0000")
    from src.auspice_utils import _collect_tips
    tips = _collect_tips(highlighted["tree"])
    marked = [
        t for t in tips
        if t.get("node_attrs", {}).get("highlight_color", {}).get("value") == "#ff0000"
    ]
    # SYNTH_001 (num_date 2023.04 → Jan) should be marked
    marked_names = {t["name"] for t in marked}
    assert "SYNTH_001" in marked_names


def test_highlight_does_not_mutate_input():
    tree = load_auspice_json(FIXTURE)
    original_str = str(tree)
    highlight_new_sequences(tree, current_month="2023-01")
    assert str(tree) == original_str


# ── save_auspice_json ─────────────────────────────────────────────────────────

def test_save_and_reload_roundtrip(tmp_path):
    tree = load_auspice_json(FIXTURE)
    out = tmp_path / "out.json"
    save_auspice_json(tree, out)
    reloaded = load_auspice_json(out)
    assert reloaded["meta"]["title"] == tree["meta"]["title"]


def test_save_creates_parent_dirs(tmp_path):
    tree = load_auspice_json(FIXTURE)
    out = tmp_path / "nested" / "dir" / "tree.json"
    save_auspice_json(tree, out)
    assert out.exists()
