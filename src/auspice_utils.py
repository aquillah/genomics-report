"""Nextstrain Auspice v2 JSON loading, filtering, and saving utilities.

The pipeline never modifies tree_latest.json in place. All filter/highlight
operations produce new dicts; callers write them with save_auspice_json().

TODO: Integration with UCSC USHER-generated trees is pending. Once USHER
      outputs an Auspice v2 JSON, these utilities consume it unchanged.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


def load_auspice_json(path: Path | str) -> dict[str, Any]:
    """Load a Nextstrain Auspice v2 JSON file from disk.

    Args:
        path: Path to the Auspice JSON file.

    Returns:
        Parsed JSON as a Python dict.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file lacks the 'meta' or 'tree' top-level keys
            required by Auspice v2 format.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Auspice JSON not found: {path}")
    with path.open() as fh:
        tree = json.load(fh)
    if "meta" not in tree or "tree" not in tree:
        raise ValueError(
            f"File does not appear to be Auspice v2 format (missing 'meta' or 'tree'): {path}"
        )
    return tree


def _collect_tips(node: dict[str, Any]) -> list[dict[str, Any]]:
    """Recursively collect all tip (leaf) nodes from an Auspice tree.

    Args:
        node: A tree node dict that may contain a 'children' list.

    Returns:
        Flat list of all tip node dicts (nodes without 'children').
    """
    if "children" not in node:
        return [node]
    tips: list[dict[str, Any]] = []
    for child in node["children"]:
        tips.extend(_collect_tips(child))
    return tips


def _prune_tree(
    node: dict[str, Any],
    keep_names: set[str],
) -> dict[str, Any] | None:
    """Recursively prune an Auspice tree, retaining only the specified tips.

    Internal nodes with no retained descendants are removed. The root node
    itself is pruned if it becomes empty.

    Args:
        node: Current tree node.
        keep_names: Set of tip `name` values to retain.

    Returns:
        Pruned copy of node, or None if the subtree has no retained tips.
    """
    if "children" not in node:
        return node.copy() if node.get("name") in keep_names else None
    new_children = [
        pruned
        for child in node["children"]
        if (pruned := _prune_tree(child, keep_names)) is not None
    ]
    if not new_children:
        return None
    return {**node, "children": new_children}


def _num_date_to_year_month(num_date: float) -> tuple[int, int]:
    """Convert a decimal year to a (year, month) tuple.

    Args:
        num_date: Decimal year as used by Auspice (e.g. 2023.5 ≈ July 2023).

    Returns:
        Tuple (year, month) where month is 1–12.
    """
    year = int(num_date)
    month = min(int((num_date - year) * 12) + 1, 12)
    return year, month


def filter_auspice_by_date(
    tree: dict[str, Any],
    years: list[int],
    months: list[int],
) -> dict[str, Any]:
    """Prune an Auspice v2 tree to tips within the specified years and months.

    Tips without a `num_date` node attribute are excluded from the output.
    The 'meta' section of the original tree is preserved unchanged.

    Args:
        tree: Parsed Auspice v2 JSON dict (from load_auspice_json).
        years: List of calendar years to include.
        months: List of month integers (1–12) to include.

    Returns:
        New Auspice v2 dict with the tree pruned to matching tips.
    """
    tips = _collect_tips(tree["tree"])
    keep_names: set[str] = set()
    for tip in tips:
        num_date_attr = tip.get("node_attrs", {}).get("num_date", {})
        if isinstance(num_date_attr, dict):
            num_date = num_date_attr.get("value")
        else:
            num_date = num_date_attr
        if num_date is None:
            continue
        tip_year, tip_month = _num_date_to_year_month(float(num_date))
        if tip_year in years and tip_month in months:
            keep_names.add(tip["name"])

    pruned = _prune_tree(tree["tree"], keep_names)
    return {**tree, "tree": pruned or {}}


def highlight_new_sequences(
    tree: dict[str, Any],
    current_month: str,
    color: str = "#00c9b1",
) -> dict[str, Any]:
    """Tag tips from the current month with a highlight color attribute.

    Sets `node_attrs.highlight_color.value` on matching tips so Auspice
    can render them with a distinct color.

    Args:
        tree: Parsed Auspice v2 JSON dict.
        current_month: Target month as "YYYY-MM" (e.g. "2024-03").
        color: Hex color to assign to current-month tips.

    Returns:
        Deep copy of the Auspice dict with highlight_color set on matching tips.
    """
    year_str, month_str = current_month.split("-")
    target_year, target_month = int(year_str), int(month_str)

    def _mark(node: dict[str, Any]) -> dict[str, Any]:
        node = copy.deepcopy(node)
        if "children" in node:
            node["children"] = [_mark(c) for c in node["children"]]
        else:
            num_date_attr = node.get("node_attrs", {}).get("num_date", {})
            if isinstance(num_date_attr, dict):
                num_date = num_date_attr.get("value")
            else:
                num_date = num_date_attr
            if num_date is not None:
                tip_year, tip_month = _num_date_to_year_month(float(num_date))
                if tip_year == target_year and tip_month == target_month:
                    node.setdefault("node_attrs", {})["highlight_color"] = {"value": color}
        return node

    return {**tree, "tree": _mark(tree["tree"])}


def save_auspice_json(tree: dict[str, Any], output_path: Path | str) -> None:
    """Write an Auspice v2 JSON dict to disk.

    Creates parent directories if they do not exist.

    Args:
        tree: Auspice v2 JSON dict to serialise.
        output_path: Destination file path.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as fh:
        json.dump(tree, fh, indent=2)
