"""Runtime configuration loader.

Reads config/config.yaml into a typed Config dataclass. All modules import
from here — nothing reads config.yaml directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import yaml

# Project root is one directory above this file (src/)
_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class ColorConfig:
    """Color tokens used across all outputs."""

    highlight: str
    new_sequence: str
    background: str
    accent: str
    text_primary: str
    text_secondary: str


@dataclass(frozen=True)
class PathConfig:
    """Resolved absolute paths derived from config.yaml path entries."""

    raw_metadata: Path
    clean_metadata: Path
    auspice_tree: Path
    lineage_colors: Path
    report_output: str    # template string — use Config.get_report_path()
    figures_output: Path


@dataclass(frozen=True)
class KeyVariant:
    """A named variant with its emergence annotation date."""

    name: str
    annotation_date: str    # "YYYY-MM"


@dataclass(frozen=True)
class Config:
    """Typed representation of config/config.yaml."""

    report_title: str
    institution: str
    report_date: date
    virus_types: list[str]
    default_year: int
    default_month_range: list[int]
    min_lineage_frequency: float
    key_variants: list[KeyVariant]
    colors: ColorConfig
    paths: PathConfig
    random_seed: int

    def get_report_path(self, year: int, month: int) -> Path:
        """Resolve the report output path for a given year/month.

        Args:
            year: Four-digit calendar year.
            month: Month integer (1–12).

        Returns:
            Absolute path to the rendered report file.
        """
        return Path(self.paths.report_output.format(year=year, month=month))


def load_config(path: Path | str | None = None) -> Config:
    """Load and parse config/config.yaml into a typed Config object.

    Args:
        path: Path to config.yaml. Defaults to <project_root>/config/config.yaml.

    Returns:
        Populated Config dataclass (frozen, safe to share across modules).

    Raises:
        FileNotFoundError: If the config file does not exist at the given path.
        KeyError: If a required top-level key is absent from the config file.
    """
    if path is None:
        path = _ROOT / "config" / "config.yaml"
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    raw: dict[str, Any] = yaml.safe_load(path.read_text())

    report_date_raw = raw.get("report_date")
    if report_date_raw is None:
        report_date = date.today()
    elif isinstance(report_date_raw, str):
        report_date = date.fromisoformat(report_date_raw)
    else:
        report_date = report_date_raw

    colors = ColorConfig(**raw["colors"])

    p = raw["paths"]
    paths = PathConfig(
        raw_metadata=_ROOT / p["raw_metadata"],
        clean_metadata=_ROOT / p["clean_metadata"],
        auspice_tree=_ROOT / p["auspice_tree"],
        lineage_colors=_ROOT / p["lineage_colors"],
        report_output=str(_ROOT / p["report_output"]),
        figures_output=_ROOT / p["figures_output"],
    )

    key_variants = [KeyVariant(**kv) for kv in raw.get("key_variants", [])]

    return Config(
        report_title=raw["report_title"],
        institution=raw.get("institution", ""),
        report_date=report_date,
        virus_types=raw["virus_types"],
        default_year=int(raw["default_year"]),
        default_month_range=raw["default_month_range"],
        min_lineage_frequency=float(raw["min_lineage_frequency"]),
        key_variants=key_variants,
        colors=colors,
        paths=paths,
        random_seed=int(raw.get("random_seed", 42)),
    )


def load_lineage_colors(path: Path | str | None = None) -> dict[str, str]:
    """Load the lineage → hex color mapping from lineage_colors.yaml.

    Args:
        path: Path to lineage_colors.yaml. Defaults to the path in config.yaml.

    Returns:
        Dict mapping lineage name to hex color string.
    """
    if path is None:
        cfg = load_config()
        path = cfg.paths.lineage_colors
    path = Path(path)
    raw: dict[str, Any] = yaml.safe_load(path.read_text())
    return dict(raw.get("lineages", {}))
