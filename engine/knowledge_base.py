"""Loader for structured engineering reference JSON files in /data/engineering/."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


DATA_ENGINEERING_DIR = Path(__file__).resolve().parent.parent / "data" / "engineering"


@lru_cache(maxsize=16)
def load_engineering_json(filename: str) -> dict[str, Any]:
    """Load and cache a JSON file from data/engineering/."""
    path = DATA_ENGINEERING_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Engineering reference file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_strength_data() -> dict[str, Any]:
    return load_engineering_json("strength_parameters.json")


def get_durability_data() -> dict[str, Any]:
    return load_engineering_json("durability_requirements.json")


def get_water_data() -> dict[str, Any]:
    return load_engineering_json("water_content.json")


def get_aggregate_data() -> dict[str, Any]:
    return load_engineering_json("aggregate_proportions.json")


def get_admixture_data() -> dict[str, Any]:
    return load_engineering_json("admixture_rules.json")


def get_scm_data() -> dict[str, Any]:
    return load_engineering_json("supplementary_material_rules.json")


def get_validation_cases() -> dict[str, Any]:
    return load_engineering_json("validation_cases.json")
