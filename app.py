from __future__ import annotations

import pandas as pd
import streamlit as st

from calculator_core import (
    external_temporal_recalibrated_risk,
    food_poverty_label,
    load_assets,
    predict_risk,
)


st.set_page_config(
    page_title="MICS Stunting Risk Calculator",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def cached_assets():
    return load_assets()


model, design, metadata = cached_assets()

st.title("MICS Stunting Risk Calculator")
st.caption(
    "Research-use risk stratification for prevalent stunting among children aged 6-23 months. "
    "This calculator does not diagnose stunting and does not replace anthropometric measurement."
)

with st.sidebar:
    st.header("Model")
    st.metric("External AUC", f"{metadata['external_temporal_validation']['auc']:.3f}")
    st.metric("External Brier", f"{metadata['external_temporal_validation']['brier']:.3f}")
    st.metric("High-priority threshold", f"{metadata['locked_binary_threshold']:.3f}")
    st.info(
        "Use the output to prioritize height measurement, nutrition counselling, and follow-up. "
        "Do not use it to deny care to lower-risk children."
    )


def binary(label: str, value: bool = True, help_text: str | None = None) -> int:
    return 1 if st.checkbox(label, value=value, help=help_text) else 0


def level_options(variable: str) -> list[str]:
    return design["categorical"][variable]["levels"]


child_col, diet_col, household_col = st.columns(3)

with child_col:
    st.subheader("Child")
    age_months = st.slider("Age in months", 6, 23, 14, 1)
    child_sex = st.selectbox("Sex", level_options("child_sex"), index=1)
    breastfed_yesterday = binary("Breastfed yesterday", True)
    birth_registered = binary("Birth registered", True)

with diet_col:
    st.subheader("Diet")
    food_group_count = st.slider("Food groups consumed yesterday", 0, 8, 4, 1)
    animal_source_food = binary("Any animal-source food", True)
    egg_group = binary("Egg consumed", False)
    flesh_food_group = binary("Flesh food consumed", animal_source_food == 1)
    dairy_group = binary("Dairy consumed", animal_source_food == 1)
    sweet_food = binary("Sweet food consumed", False)
    sweet_drink = binary("Sweet drink consumed", False)
    meal_frequency = st.number_input("Meals/solid or semi-solid feeds yesterday", min_value=0.0, max_value=12.0, value=3.0, step=1.0)
    st.caption(food_poverty_label(food_group_count))

with household_col:
    st.subheader("Household and WASH")
    residence = st.selectbox("Residence", level_options("residence"), index=1)
    wealth_quintile = st.selectbox("Wealth quintile", level_options("wealth_quintile"), index=2)
    maternal_education = st.selectbox("Maternal education", level_options("maternal_education"), index=0)
    household_head_education = st.selectbox("Household-head education", level_options("household_head_education"), index=0)
    improved_drinking_water = binary("Improved drinking water", True)
    water_on_premises = binary("Water source on premises", True)
    improved_sanitation = binary("Improved sanitation", True)
    handwashing_water = binary("Water at handwashing place", True)

with st.expander("Advanced household, asset, and WASH inputs", expanded=False):
    a, b, c = st.columns(3)
    with a:
        household_head_age = st.number_input("Household-head age", min_value=10.0, max_value=100.0, value=40.0, step=1.0)
        household_size = st.number_input("Household size", min_value=1.0, max_value=30.0, value=5.0, step=1.0)
        children_under5_household = st.number_input("Children under five in household", min_value=0.0, max_value=15.0, value=2.0, step=1.0)
        crowding_index = st.number_input("Household crowding index", min_value=0.0, max_value=20.0, value=3.0, step=0.5)
    with b:
        water_collection_time = st.number_input("Water collection time, minutes", min_value=0.0, max_value=300.0, value=15.0, step=5.0)
        water_insufficient = binary("Water insufficiency reported", False)
        toilet_shared = binary("Shared toilet", False)
        floor_finished = binary("Finished floor", True)
        roof_finished = binary("Finished roof", True)
        wall_finished = binary("Finished exterior wall", True)
    with c:
        electricity = binary("Electricity", True)
        television = binary("Television", True)
        mobile_phone = binary("Mobile phone", True)
        internet_home = binary("Internet at home", False)
        owns_land = binary("Household owns land", False)
        owns_animals = binary("Household owns animals", False)

row = {
    "age_months": age_months,
    "child_sex": child_sex,
    "residence": residence,
    "wealth_quintile": wealth_quintile,
    "maternal_education": maternal_education,
    "household_head_education": household_head_education,
    "household_head_age": household_head_age,
    "household_size": household_size,
    "children_under5_household": children_under5_household,
    "crowding_index": crowding_index,
    "improved_drinking_water": improved_drinking_water,
    "water_on_premises": water_on_premises,
    "water_collection_time": water_collection_time,
    "water_insufficient": water_insufficient,
    "improved_sanitation": improved_sanitation,
    "toilet_shared": toilet_shared,
    "handwashing_water": handwashing_water,
    "electricity": electricity,
    "television": television,
    "mobile_phone": mobile_phone,
    "internet_home": internet_home,
    "floor_finished": floor_finished,
    "roof_finished": roof_finished,
    "wall_finished": wall_finished,
    "owns_land": owns_land,
    "owns_animals": owns_animals,
    "food_group_count": food_group_count,
    "breastfed_yesterday": breastfed_yesterday,
    "animal_source_food": animal_source_food,
    "egg_group": egg_group,
    "flesh_food_group": flesh_food_group,
    "dairy_group": dairy_group,
    "sweet_food": sweet_food,
    "sweet_drink": sweet_drink,
    "meal_frequency": meal_frequency,
    "birth_registered": birth_registered,
}

prediction = predict_risk(row, model, design, metadata)
recalibrated = external_temporal_recalibrated_risk(prediction["risk"], metadata)

st.divider()
metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Predicted stunting risk", f"{prediction['risk_percent']:.1f}%")
metric_col2.metric("Risk band", prediction["risk_band"])
metric_col3.metric("High-priority flag", "Yes" if prediction["high_priority_at_locked_threshold"] else "No")
metric_col4.metric("Temporal recalibrated estimate", f"{recalibrated * 100:.1f}%")

if prediction["risk_band"] == "High":
    st.error("High risk band: prioritize anthropometric measurement, nutrition assessment, and follow-up.")
elif prediction["risk_band"] == "Intermediate":
    st.warning("Intermediate risk band: consider prioritized assessment depending on local resources.")
else:
    st.success("Low risk band: still measure height when feasible; this model should not be used to withhold services.")

st.caption(
    "The temporal recalibrated estimate applies the 2022-2024 external validation calibration intercept and slope. "
    "For deployment, use local recent data for recalibration whenever available."
)

summary = pd.DataFrame(
    [
        {"Item": "Age", "Value": f"{age_months} months"},
        {"Item": "Sex", "Value": child_sex},
        {"Item": "Food groups", "Value": food_group_count},
        {"Item": "Child food poverty", "Value": food_poverty_label(food_group_count)},
        {"Item": "Residence", "Value": residence},
        {"Item": "Wealth quintile", "Value": wealth_quintile},
        {"Item": "Improved sanitation", "Value": "Yes" if improved_sanitation else "No"},
        {"Item": "Finished floor", "Value": "Yes" if floor_finished else "No"},
    ]
)
st.subheader("Input Summary")
st.dataframe(summary, hide_index=True, use_container_width=True)

download_row = pd.DataFrame([{**row, "predicted_risk": prediction["risk"], "risk_band": prediction["risk_band"]}])
st.download_button(
    "Download current calculation as CSV",
    data=download_row.to_csv(index=False).encode("utf-8-sig"),
    file_name="mics_stunting_risk_calculation.csv",
    mime="text/csv",
)

with st.expander("Model details and limitations", expanded=False):
    st.write(metadata["disclaimer"])
    st.write(
        f"External temporal validation AUC {metadata['external_temporal_validation']['auc']:.3f} "
        f"(95% CI {metadata['external_temporal_validation']['auc_lower']:.3f}-"
        f"{metadata['external_temporal_validation']['auc_upper']:.3f}); "
        f"Brier score {metadata['external_temporal_validation']['brier']:.3f}; "
        f"calibration intercept {metadata['external_temporal_validation']['calibration_intercept']:.2f}; "
        f"calibration slope {metadata['external_temporal_validation']['calibration_slope']:.2f}."
    )
    st.write(
        "Risk bands are based on development-cohort predicted-risk percentiles: "
        f"low < {metadata['risk_band_thresholds']['low_upper']:.3f}, "
        f"intermediate {metadata['risk_band_thresholds']['low_upper']:.3f}-"
        f"{metadata['risk_band_thresholds']['intermediate_upper']:.3f}, "
        f"high >= {metadata['risk_band_thresholds']['high_lower']:.3f}."
    )
