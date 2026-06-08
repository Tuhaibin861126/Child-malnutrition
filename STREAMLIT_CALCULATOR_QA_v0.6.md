# Streamlit Calculator QA Record v0.6

Project: MICS stunting risk calculator based on the locked XGBoost model from manuscript package v0.6.

## Files Included

- `app.py`: Streamlit user interface.
- `calculator_core.py`: locked preprocessing and prediction functions.
- `model/mics_xgboost_stunting_model_v0.6.json`: exported XGBoost model.
- `model/preprocess_design_v0.6.json`: training medians, categorical levels, binary coding, and model-matrix column order.
- `model/model_metadata_v0.6.json`: model version, cohort metadata, variable list, validation metrics, and XGBoost best iteration.
- `model/sample_inputs_with_expected_predictions_v0.6.csv`: locked R-exported examples for regression testing.
- `requirements.txt`, `runtime.txt`, `.streamlit/config.toml`: Streamlit Cloud deployment settings.

## Validation

Smoke test command:

```bash
python smoke_test.py
```

Result:

- Lower-risk example: expected 0.11753830, predicted 0.11753830.
- Intermediate-risk example: expected 0.31804898, predicted 0.31804898.
- Higher-risk example: expected 0.49797547, predicted 0.49797547.
- Maximum absolute error: 4.44e-16.

Interpretation: the Python Streamlit calculator reproduces the R-exported locked model predictions exactly within floating-point precision.

## Local Runtime Check

Local command:

```bash
python -m streamlit run app.py --server.port 8501
```

Local URL:

```text
http://127.0.0.1:8501
```

HTTP status during final QA: 200.

## Deployment Note

For GitHub and Streamlit Cloud, upload the contents of this folder or the GitHub-ready zip package. Set the Streamlit main file path to:

```text
app.py
```

