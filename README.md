# MICS Stunting Risk Calculator

Streamlit web calculator for the manuscript:

**Development and Multicountry Temporal Validation of a Machine Learning Model for Child Stunting Risk Based on Food Poverty Indicators**

This app estimates prevalent stunting risk among children aged 6-23 months using the locked XGBoost model developed from UNICEF MICS6/MICS7 microdata.

## Files

- `app.py`: Streamlit user interface.
- `calculator_core.py`: model loading, preprocessing, and prediction functions.
- `model/mics_xgboost_stunting_model_v0.6.json`: exported XGBoost model.
- `model/preprocess_design_v0.6.json`: preprocessing rules and model matrix columns.
- `model/model_metadata_v0.6.json`: model performance, thresholds, and disclaimer.
- `model/sample_inputs_with_expected_predictions_v0.6.csv`: test inputs with R-generated expected predictions.
- `smoke_test.py`: verifies Python predictions against R-exported expected predictions.
- `requirements.txt`: packages for Streamlit Cloud.
- `runtime.txt`: Python runtime pin for Streamlit Cloud.

## Local Test

```bash
pip install -r requirements.txt
python smoke_test.py
streamlit run app.py
```

## Deploy on Streamlit Cloud

1. Create a GitHub repository.
2. Upload all files in this folder to the repository root.
3. Open Streamlit Community Cloud and choose **New app**.
4. Select the GitHub repository, branch, and `app.py` as the main file.
5. Deploy. Streamlit Cloud will install packages from `requirements.txt`.

## Important Disclaimer

This calculator is for research demonstration and triage prioritization only. It does not diagnose stunting and does not replace anthropometric measurement or clinical judgement. Local validation and recalibration are required before operational use in a specific country or programme.
