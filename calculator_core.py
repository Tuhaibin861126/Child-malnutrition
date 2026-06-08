from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import xgboost as xgb


APP_DIR = Path(__file__).resolve().parent
MODEL_DIR = APP_DIR / "model"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_assets() -> tuple[xgb.Booster, dict[str, Any], dict[str, Any]]:
    model = xgb.Booster()
    model.load_model(str(MODEL_DIR / "mics_xgboost_stunting_model_v0.6.json"))
    design = load_json(MODEL_DIR / "preprocess_design_v0.6.json")
    metadata = load_json(MODEL_DIR / "model_metadata_v0.6.json")
    return model, design, metadata


def yes_no(value: Any) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "Missing/Not collected"
    if isinstance(value, str):
        stripped = value.strip()
        if stripped in {"Yes", "No", "Missing/Not collected"}:
            return stripped
        if stripped.lower() in {"true", "1", "yes", "y"}:
            return "Yes"
        if stripped.lower() in {"false", "0", "no", "n"}:
            return "No"
        return stripped
    return "Yes" if bool(value) else "No"


def coerce_category(raw: Any, variable: str, design: dict[str, Any]) -> str:
    spec = design["categorical"][variable]
    levels = spec["levels"]
    if spec.get("binary", False):
        value = yes_no(raw)
    else:
        is_missing = raw is None or (isinstance(raw, float) and np.isnan(raw))
        value = "Missing/Not collected" if is_missing else str(raw)
        if value == "":
            value = "Missing/Not collected"
    if value not in levels:
        value = "Other/rare" if "Other/rare" in levels else "Missing/Not collected"
    return value


def complete_input(row: dict[str, Any], design: dict[str, Any]) -> dict[str, Any]:
    out = dict(row)
    for var in design["vars"]:
        if var in out:
            continue
        if var in design["numeric"]:
            out[var] = design["numeric"][var]["median"]
        elif var in design["categorical"]:
            levels = design["categorical"][var]["levels"]
            out[var] = "Missing/Not collected" if "Missing/Not collected" in levels else levels[0]

    fgc = float(out.get("food_group_count", design["numeric"]["food_group_count"]["median"]))
    out["minimum_dietary_diversity"] = 1 if fgc >= 5 else 0
    out["severe_child_food_poverty"] = 1 if fgc <= 2 else 0
    out["moderate_child_food_poverty"] = 1 if 3 <= fgc <= 4 else 0
    out["any_child_food_poverty"] = 1 if fgc <= 4 else 0
    return out


def preprocess_one(row: dict[str, Any], design: dict[str, Any]) -> pd.DataFrame:
    row = complete_input(row, design)
    numeric_specs = design["numeric"]
    categorical_specs = design["categorical"]

    transformed: dict[str, float | str] = {}
    categorical_values: dict[str, str] = {}

    for var in design["vars"]:
        if var in numeric_specs:
            spec = numeric_specs[var]
            raw = row.get(var)
            try:
                value = float(raw)
            except (TypeError, ValueError):
                value = np.nan
            missing = bool(np.isnan(value))
            if missing:
                value = float(spec["median"])
            transformed[var] = value
            if spec.get("missing_indicator", False):
                transformed[f"{var}_missing"] = 1.0 if missing else 0.0
        elif var in categorical_specs:
            categorical_values[var] = coerce_category(row.get(var), var, design)

    values = []
    original_map = {item["column"]: item["original_variable"] for item in design["original_map"]}
    for column in design["columns"]:
        if column in transformed:
            values.append(float(transformed[column]))
            continue
        original_var = original_map.get(column)
        if original_var in categorical_values:
            level = column[len(original_var) :]
            values.append(1.0 if categorical_values[original_var] == level else 0.0)
        else:
            values.append(0.0)

    return pd.DataFrame([values], columns=design["columns"], dtype=float)


def predict_risk(row: dict[str, Any], model: xgb.Booster, design: dict[str, Any], metadata: dict[str, Any]) -> dict[str, Any]:
    matrix = preprocess_one(row, design)
    dmatrix = xgb.DMatrix(matrix.to_numpy(), feature_names=list(matrix.columns))
    best_iteration = int(metadata.get("xgb_best_iteration", 0) or 0)
    if best_iteration > 0:
        risk = float(model.predict(dmatrix, iteration_range=(0, best_iteration))[0])
    else:
        risk = float(model.predict(dmatrix)[0])
    band_thresholds = metadata["risk_band_thresholds"]
    if risk >= float(band_thresholds["high_lower"]):
        band = "High"
    elif risk >= float(band_thresholds["low_upper"]):
        band = "Intermediate"
    else:
        band = "Low"
    high_priority = risk >= float(metadata["locked_binary_threshold"])
    return {
        "risk": risk,
        "risk_percent": risk * 100,
        "risk_band": band,
        "high_priority_at_locked_threshold": high_priority,
        "locked_binary_threshold": float(metadata["locked_binary_threshold"]),
        "model_matrix": matrix,
    }


def external_temporal_recalibrated_risk(risk: float, metadata: dict[str, Any]) -> float:
    ext = metadata["external_temporal_validation"]
    intercept = float(ext["calibration_intercept"])
    slope = float(ext["calibration_slope"])
    p = min(max(risk, 1e-6), 1 - 1e-6)
    logit = np.log(p / (1 - p))
    recalibrated = 1 / (1 + np.exp(-(intercept + slope * logit)))
    return float(recalibrated)


def food_poverty_label(food_group_count: int | float) -> str:
    if food_group_count <= 2:
        return "Severe child food poverty"
    if food_group_count <= 4:
        return "Moderate child food poverty"
    return "No child food poverty by food-group count"
