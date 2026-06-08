from __future__ import annotations

from pathlib import Path

import pandas as pd

from calculator_core import load_assets, predict_risk


def main() -> None:
    model, design, metadata = load_assets()
    sample_path = Path(__file__).resolve().parent / "model" / "sample_inputs_with_expected_predictions_v0.6.csv"
    samples = pd.read_csv(sample_path, keep_default_na=False)
    max_abs_error = 0.0
    for _, row in samples.iterrows():
        expected = float(row["expected_risk"])
        predicted = predict_risk(row.to_dict(), model, design, metadata)["risk"]
        max_abs_error = max(max_abs_error, abs(expected - predicted))
        print(row["scenario"], f"expected={expected:.8f}", f"predicted={predicted:.8f}")
    if max_abs_error > 1e-6:
        raise SystemExit(f"Prediction mismatch: max_abs_error={max_abs_error}")
    print(f"SMOKE_TEST_PASS max_abs_error={max_abs_error:.8g}")


if __name__ == "__main__":
    main()
