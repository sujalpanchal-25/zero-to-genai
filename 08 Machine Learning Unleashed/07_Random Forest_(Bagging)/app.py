import pandas as pd
import streamlit as st

from model_utils import (
    CATEGORICAL_FEATURES,
    load_model_and_encoders,
    predict_single,
)

st.set_page_config(page_title="Food Delivery Time Predictor", layout="wide")


@st.cache_resource
def get_artifacts():
    return load_model_and_encoders()


try:
    model, label_encoders = get_artifacts()
except Exception as exc:
    st.error(f"Could not load model or encoder files: {exc}")
    st.stop()


# Header
st.title("Food Delivery Time Prediction")
st.write(
    "Predict food delivery times using the trained `Random Forest Regressor` "
    " and `label encoders`."
)

# Sidebar with model details
with st.sidebar:
    st.header("Model Info")
    st.write(f"**Model:** `{type(model).__name__}`")
    st.write(f"**Trees (`n_estimators`):** {model.n_estimators}")
    st.write(f"**Max Depth:** {model.max_depth}")
    st.write(f"**Max Features:** {model.max_features}")

    st.divider()
    with st.expander("Label Encoders"):
        for col in CATEGORICAL_FEATURES:
            classes = list(label_encoders[col].classes_)
            st.write(f"**{col}:** {', '.join(classes)}")

# Single Order Prediction UI
st.subheader("Enter Order Details")

with st.form("prediction_form"):
    col1, col2 = st.columns(2)

    with col1:
        distance_km = st.number_input(
            "Distance (km)",
            min_value=0.5,
            max_value=25.0,
            value=8.5,
            step=0.1,
        )
        weather = st.selectbox(
            "Weather",
            options=list(label_encoders["Weather"].classes_),
            index=0,
        )
        traffic_level = st.selectbox(
            "Traffic Level",
            options=["Low", "Medium", "High"],
            index=1,
        )
        time_of_day = st.selectbox(
            "Time of Day",
            options=["Morning", "Afternoon", "Evening", "Night"],
            index=2,
        )

    with col2:
        vehicle_type = st.selectbox(
            "Vehicle Type",
            options=list(label_encoders["Vehicle_Type"].classes_),
            index=0,
        )
        prep_time = st.number_input(
            "Preparation Time (min)",
            min_value=1,
            max_value=60,
            value=10,
            step=1,
        )
        courier_exp = st.number_input(
            "Courier Experience (years)",
            min_value=0.0,
            max_value=20.0,
            value=5.0,
            step=0.5,
        )

    submitted = st.form_submit_button("Predict Delivery Time", type="primary")

order_input = {
    "Distance_km": float(distance_km),
    "Weather": weather,
    "Traffic_Level": traffic_level,
    "Time_of_Day": time_of_day,
    "Vehicle_Type": vehicle_type,
    "Preparation_Time_min": float(prep_time),
    "Courier_Experience_yrs": float(courier_exp),
}

if submitted:
    try:
        pred_min = predict_single(model, label_encoders, order_input)

        st.divider()
        st.subheader("Prediction Result")

        m1, m2, m3 = st.columns(3)
        m1.metric("Estimated Delivery Time", f"{pred_min:.1f} min")
        m2.metric("Preparation Time", f"{int(prep_time)} min")
        transit_min = max(0.0, pred_min - prep_time)
        m3.metric("Estimated Transit Time", f"{transit_min:.1f} min")

        with st.expander("View Input Summary"):
            st.dataframe(
                pd.DataFrame([order_input]),
                hide_index=True,
                width="stretch",
            )
    except ValueError as exc:
        st.error(f"Invalid input: {exc}")
