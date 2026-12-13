import math
from numbers import Real
from pathlib import Path
from typing import Any

import yaml


def get_project_root() -> Path:
    """Return the project root for this source-layout package."""
    return Path(__file__).resolve().parents[2]


def read_yaml_config(file_path: str | Path) -> dict[str, Any]:
    """Read a YAML configuration file and return its top-level mapping."""
    config_path = Path(file_path)
    with config_path.open("r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    if not isinstance(config, dict):
        raise ValueError(f"Expected a YAML mapping in {config_path}")

    return config


def get_config_value(file_path: str | Path, key: str) -> Any:
    """Read a YAML config value using a dotted key path, e.g. ``paths.raw_data``."""
    value: Any = read_yaml_config(file_path)
    for part in key.split("."):
        if not isinstance(value, dict) or part not in value:
            raise KeyError(f"Configuration key {key!r} not found in {file_path}")
        value = value[part]
    return value


def parse_damage_value(value: object) -> float | None:
    """Convert a NOAA damage value to dollars; missing values return None."""
    if value is None:
        return None

    if isinstance(value, Real):
        amount = float(value)
        if math.isnan(amount):
            return None
        if not math.isfinite(amount):
            raise ValueError(f"Invalid NOAA damage value: {value!r}")
        return amount

    text = str(value).strip().upper()
    if text in {"", "NA", "N/A", "NAN", "NONE", "<NA>"}:
        return None

    multipliers = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}
    multiplier = multipliers.get(text[-1], 1)
    number = text[:-1] if text[-1] in multipliers else text
    try:
        amount = float(number)
    except ValueError as error:
        raise ValueError(f"Invalid NOAA damage value: {value!r}") from error

    dollars = amount * multiplier
    if not math.isfinite(dollars):
        raise ValueError(f"Invalid NOAA damage value: {value!r}")
    return dollars
