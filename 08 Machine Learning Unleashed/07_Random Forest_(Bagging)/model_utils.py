import pickle
import warnings
from pathlib import Path

import pandas as pd
from sklearn.exceptions import InconsistentVersionWarning


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "optimized_rf_model.pkl"
ENCODERS_PATH = BASE_DIR / "label_encoders.pkl"

FEATURE_ORDER = [
    "Distance_km",
    "Weather",
    "Traffic_Level",
    "Time_of_Day",
    "Vehicle_Type",
    "Preparation_Time_min",
    "Courier_Experience_yrs",
]

NUMERIC_FEATURES = [
    "Distance_km",
    "Preparation_Time_min",
    "Courier_Experience_yrs",
]

CATEGORICAL_FEATURES = [
    "Weather",
    "Traffic_Level",
    "Time_of_Day",
    "Vehicle_Type",
]


def load_model_and_encoders():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InconsistentVersionWarning)

        with open(MODEL_PATH, "rb") as file:
            model = pickle.load(file)

        with open(ENCODERS_PATH, "rb") as file:
            encoders = pickle.load(file)

    return model, encoders


def predict_single(model, encoders, order_data):
    data = pd.DataFrame([order_data])

    # Encode categorical columns
    for column in CATEGORICAL_FEATURES:
        value = str(data.at[0, column]).strip()
        encoder = encoders[column]

        if value not in encoder.classes_:
            allowed = ", ".join(map(str, encoder.classes_))
            raise ValueError(
                f"Invalid value for {column}: {value}. Allowed values: {allowed}"
            )

        data[column] = encoder.transform([value])

    # Keep the same feature order used during training
    feature_order = getattr(model, "feature_names_in_", FEATURE_ORDER)
    data = data[feature_order]

    return float(model.predict(data)[0])
