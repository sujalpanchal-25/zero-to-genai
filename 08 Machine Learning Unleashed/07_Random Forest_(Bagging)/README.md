# 🛵 BiteClock (`BiteClock-ML`) — *No Cap, Just Accurate Delivery ETAs*

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://biteclock.streamlit.app/)

**🌐 Live App:** [Food Delivery Time Predictor · Streamlit](https://biteclock.streamlit.app/)

> **TL;DR:** Ever wondered when your food's actually gonna pull up? **BiteClock** trains a **781-tree Random Forest Bagging Regressor** on real delivery data (`Food_Delivery_Times.csv`) and wraps it in a sleek **dark-mode Streamlit app** so you get instant ETA predictions without the guesswork. ✨

---

## 📸 App Sneak Peek

### 📝 1. Drop the Order Details
Clean dark-mode form — plug in distance, weather, traffic, time of day, vehicle, prep time, and courier experience.
![Order Input Form](Assests/1.png)

### 🧠 2. Peek Inside the Brain (Sidebar)
Shows the live model specs (`781` trees, `max_depth=11`, `max_features=3`) plus every `LabelEncoder` class mapping.
![Sidebar Model Details and Label Encoders](Assests/2.png)

### ⚡ 3. Instant ETA Breakdown
Hits you with total **Estimated Delivery Time**, **Preparation Time**, **Estimated Transit Time**, and an expandable input summary — and only shows results when you actually hit **Predict Delivery Time** (no stale past predictions cluttering the screen).
![Prediction Result and Input Summary](Assests/3.png)

---

## 🏗️ System Architecture

Here is how raw CSV data turns into live predictions in the app:

```mermaid
flowchart LR
    subgraph Training ["1 · Offline Training (Random_Forest_Practice.ipynb)"]
        CSV["Food_Delivery_Times.csv (1,000 rows)"] --> CLEAN["Drop Order_ID & Impute Nulls (Mode / Median)"]
        CLEAN --> ENC["Fit LabelEncoders (4 Categorical Cols)"]
        ENC --> SPLIT["80/20 Train-Test Split (random_state=42)"]
        SPLIT --> TUNE["RandomizedSearchCV (100 iters, 5-fold CV)"]
        TUNE --> MODEL["Optimized RandomForestRegressor (781 Trees)"]
    end

    subgraph Artifacts ["2 · Saved Artifacts"]
        ENC -.-> LE_PKL["label_encoders.pkl"]
        MODEL -.-> RF_PKL["optimized_rf_model.pkl"]
    end

    subgraph App ["3 · Live Streamlit App (app.py + model_utils.py)"]
        USER["User Form Input"] --> VALIDATE["preprocess_features() + LabelEncoder Transform"]
        LE_PKL --> VALIDATE
        VALIDATE --> PREDICT["predict_single()"]
        RF_PKL --> PREDICT
        PREDICT --> UI["ETA + Prep/Transit Split UI"]
    end
```

---

## 📈 The Model Glow-Up

Going from a single Decision Tree to a tuned 781-tree Bagging ensemble gave the accuracy a serious upgrade on the 200-order test split:

| Stage | MAE (min) | MSE | RMSE (min) | R² Score | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Decision Tree (Single) | 10.56 | 226.82 | 15.06 | 0.49 | Mid — overfits easily |
| Random Forest (Default) | 7.06 | 100.12 | 10.01 | 0.78 | Solid upgrade |
| **Optimized Random Forest (781 Trees)** | **6.88** | **92.53** | **9.62** | **0.79** | **Main Character Energy** |

### Locked-In Hyperparameters (`optimized_rf_model.pkl`)
- `n_estimators`: `781`
- `max_depth`: `11`
- `max_features`: `3`
- `min_samples_split`: `3`
- `min_samples_leaf`: `3`
- `random_state`: `42`

---

## 🗂️ Dataset Cheat Sheet (`Food_Delivery_Times.csv`)

`1,000` orders total (`800` train / `200` test), `8` input features (`Order_ID` dropped), predicting `Delivery_Time_min` (`8` – `153` min):

- **Numeric:** `Distance_km` (`0.59–19.99`), `Preparation_Time_min` (`5–29`), `Courier_Experience_yrs` (`0.0–9.0`, `30` nulls filled with median)
- **Categorical (encoded in `label_encoders.pkl`):**
  - `Weather`: `Clear`, `Foggy`, `Rainy`, `Snowy`, `Windy` (`30` nulls filled with mode)
  - `Traffic_Level`: `High`, `Low`, `Medium` (`30` nulls filled with mode)
  - `Time_of_Day`: `Afternoon`, `Evening`, `Morning`, `Night` (`30` nulls filled with mode)
  - `Vehicle_Type`: `Bike`, `Car`, `Scooter`

---

## 🧰 Repo Layout (`BiteClock-ML`)

```text
BiteClock-ML/
├── .streamlit/
│   └── config.toml                # Dark theme settings
├── Assests/
│   ├── 1.png                      # Order input form screenshot
│   ├── 2.png                      # Sidebar specs & LabelEncoders screenshot
│   └── 3.png                      # Live ETA result screenshot
├── app.py                         # Streamlit frontend UI
├── model_utils.py                 # Model loading, validation & inference helpers
├── optimized_rf_model.pkl         # Tuned 781-tree Random Forest model
├── label_encoders.pkl             # Saved LabelEncoder dictionary
├── Food_Delivery_Times.csv        # Raw dataset (1,000 deliveries)
├── Random_Forest_Practice.ipynb   # Main EDA, tuning & model export notebook
├── model.ipynb                    # Supporting modeling notebook
├── requirements.txt               # Required Python packages
└── README.md                      # You are here
```

---

## 🚀 Run It Locally

### 1. Clone the Repo
```bash
git clone https://github.com/sujalpanchal-25/BiteClock-ML.git
cd BiteClock-ML
```

### 2. Install the Dependencies
```bash
pip install -r requirements.txt
```

### 3. Fire Up the App
```bash
streamlit run app.py
```

Pop open `http://localhost:8501` in your browser, punch in an order, and hit **Predict Delivery Time**. 🛵💨
