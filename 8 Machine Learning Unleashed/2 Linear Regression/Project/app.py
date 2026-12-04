
import streamlit as st
import pandas as pd
import pickle

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Food Delivery Predictor",
    page_icon="🍔",
    layout="wide"
)

# ---------------- LOAD MODEL ----------------
with open("Food_Delivery.pkl", "rb") as file:
    model = pickle.load(file)

FEATURES = list(model.feature_names_in_)

CATEGORICAL = [
    "Weather",
    "Traffic_Level",
    "Time_of_Day",
    "Vehicle_Type"
]

NUMERICAL = [
    "Distance_km",
    "Preparation_Time_min",
    "Courier_Experience_yrs"
]

# Get categories from trained dummy columns
def get_categories(column):
    prefix = column + "_"
    return [
        feature[len(prefix):]
        for feature in FEATURES
        if feature.startswith(prefix)
    ]


# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101827, #17283b);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #ffb347;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #bdc9d8;
    font-size: 17px;
    margin-bottom: 35px;
}

.section {
    font-size: 22px;
    font-weight: 700;
    color: #ffb347;
    margin-top: 15px;
    margin-bottom: 15px;
}

div[data-testid="stForm"] {
    background: #1d2c40;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #34465e;
}

div.stButton > button {
    background: #ff9f43;
    color: #111827;
    font-size: 18px;
    font-weight: bold;
    border-radius: 10px;
    height: 50px;
    width: 100%;
    border: none;
}

div.stButton > button:hover {
    background: #ffb347;
    color: black;
}

.result {
    background: linear-gradient(135deg, #ff9f43, #ff6b35);
    padding: 25px;
    border-radius: 18px;
    text-align: center;
    color: #101827;
    margin-top: 25px;
}

.result h1 {
    font-size: 48px;
    margin: 5px;
}

.footer {
    text-align: center;
    color: #8796a8;
    margin-top: 45px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">🍔 Food Delivery Predictor</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-powered delivery time estimation system</div>',
    unsafe_allow_html=True
)

st.divider()

st.markdown(
    '<div class="section">📦 Enter Delivery Details</div>',
    unsafe_allow_html=True
)


# ---------------- INPUT FORM ----------------
with st.form("delivery_form"):

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📍 Delivery Information")

        distance = st.number_input(
            "Distance (KM)",
            min_value=0.1,
            max_value=1000.0,
            value=5.0,
            step=0.5
        )

        preparation = st.number_input(
            "Preparation Time (Minutes)",
            min_value=0,
            max_value=300,
            value=15
        )

        weather = st.selectbox(
            "Weather",
            get_categories("Weather")
        )

        traffic = st.selectbox(
            "Traffic Level",
            get_categories("Traffic_Level")
        )

    with col2:
        st.subheader("🛵 Courier Information")

        time_of_day = st.selectbox(
            "Time of Day",
            get_categories("Time_of_Day")
        )

        vehicle = st.selectbox(
            "Vehicle Type",
            get_categories("Vehicle_Type")
        )

        experience = st.number_input(
            "Courier Experience (Years)",
            min_value=0.0,
            max_value=50.0,
            value=2.0,
            step=0.5
        )

    st.markdown("---")

    submitted = st.form_submit_button(
        "🚀 Predict Delivery Time"
    )


# ---------------- PREDICTION ----------------
if submitted:

    input_data = pd.DataFrame([{
        "Distance_km": distance,
        "Weather": weather,
        "Traffic_Level": traffic,
        "Time_of_Day": time_of_day,
        "Vehicle_Type": vehicle,
        "Preparation_Time_min": preparation,
        "Courier_Experience_yrs": experience
    }])

    # Apply same dummy encoding as training
    input_dummy = pd.get_dummies(input_data)

    # Match exact training columns and order
    input_dummy = input_dummy.reindex(
        columns=FEATURES,
        fill_value=0
    )

    # Predict
    prediction = model.predict(input_dummy)[0]

    prediction = max(0, prediction)

    st.markdown("---")

    st.markdown(
        '<div class="section">🎯 Prediction Result</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"""
        <div class="result">
            <p style="font-size:20px;">Estimated Delivery Time</p>
            <h1>{prediction:.2f} min</h1>
            <p>Approximately {round(prediction)} minutes</p>
        </div>
    """, unsafe_allow_html=True)

    st.balloons()

    st.success("Delivery time prediction completed successfully!")


# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    Food Delivery Time Prediction | Powered by Machine Learning
</div>
""", unsafe_allow_html=True)
