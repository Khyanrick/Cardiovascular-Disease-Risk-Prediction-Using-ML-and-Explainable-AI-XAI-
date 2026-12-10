import streamlit as st
import pandas as pd
import joblib
from pathlib import Path


def show_prediction():

    st.title("🫀 Cardiovascular Risk Assessment")

    st.write(
        "Answer the questions below to estimate your cardiovascular "
        "disease risk using our machine learning model."
    )

    st.info(
        "This tool provides an ML-based risk estimate and is not "
        "a medical diagnosis."
    )

    # -------------------------------
    # LOAD TRAINED MODEL
    # -------------------------------

    MODEL_PATH = (
        Path(__file__).resolve().parent.parent
        / "ml"
        / "models"
        / "heart_model.pkl"
    )

    bundle = joblib.load(MODEL_PATH)

    pipeline = bundle["pipeline"]
    threshold = bundle["calibrated_threshold"]
    features = bundle["feature_names"]

    # -------------------------------
    # PERSONAL INFORMATION
    # -------------------------------

    st.header("👤 Personal Information")

    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input(
            "Age",
            min_value=1,
            max_value=120,
            value=40
        )

    with col2:
        sex = st.selectbox(
            "Sex",
            ["Female", "Male"]
        )

    sex_value = 0 if sex == "Female" else 1

    # -------------------------------
    # CHEST PAIN
    # -------------------------------

    st.header("🫀 Chest & Heart Information")

    cp = st.selectbox(
        "What type of chest pain do you experience?",
        [
            "Typical angina",
            "Atypical angina",
            "Non-anginal pain",
            "No chest pain"
        ]
    )

    cp_mapping = {
        "Typical angina": 1,
        "Atypical angina": 2,
        "Non-anginal pain": 3,
        "No chest pain": 4
    }

    cp_value = cp_mapping[cp]

    # -------------------------------
    # BLOOD PRESSURE & CHOLESTEROL
    # -------------------------------

    st.header("🩸 Blood Pressure & Cholesterol")

    col1, col2 = st.columns(2)

    with col1:
        trestbps = st.number_input(
            "Resting Blood Pressure (mmHg)",
            min_value=50,
            max_value=250,
            value=120
        )

    with col2:
        chol = st.number_input(
            "Cholesterol (mg/dL)",
            min_value=50,
            max_value=600,
            value=200
        )

    # -------------------------------
    # FASTING BLOOD SUGAR
    # -------------------------------

    fbs = st.selectbox(
        "Is your fasting blood sugar greater than 120 mg/dL?",
        ["No", "Yes"]
    )

    fbs_value = 0 if fbs == "No" else 1

    # -------------------------------
    # RESTING ECG
    # -------------------------------

    restecg = st.selectbox(
        "Resting ECG result",
        [
            "Normal",
            "ST-T wave abnormality",
            "Left ventricular hypertrophy"
        ]
    )

    restecg_mapping = {
        "Normal": 0,
        "ST-T wave abnormality": 1,
        "Left ventricular hypertrophy": 2
    }

    restecg_value = restecg_mapping[restecg]

    # -------------------------------
    # MAXIMUM HEART RATE
    # -------------------------------

    thalach = st.number_input(
        "Maximum Heart Rate Achieved",
        min_value=50,
        max_value=250,
        value=150
    )

    # -------------------------------
    # EXERCISE-INDUCED ANGINA
    # -------------------------------

    exang = st.selectbox(
        "Do you experience chest pain during exercise?",
        ["No", "Yes"]
    )

    exang_value = 0 if exang == "No" else 1

    # -------------------------------
    # ST DEPRESSION
    # -------------------------------

    oldpeak = st.number_input(
        "ST Depression (Oldpeak)",
        min_value=0.0,
        max_value=10.0,
        value=1.0,
        step=0.1
    )

    # -------------------------------
    # ST SLOPE
    # -------------------------------

    slope = st.selectbox(
        "Slope of the ST segment",
        [
            "Upsloping",
            "Flat",
            "Downsloping"
        ]
    )

    slope_mapping = {
        "Upsloping": 1,
        "Flat": 2,
        "Downsloping": 3
    }

    slope_value = slope_mapping[slope]

    # -------------------------------
    # MAJOR VESSELS
    # -------------------------------

    ca = st.selectbox(
        "Number of major vessels detected by fluoroscopy",
        [0, 1, 2, 3]
    )

    # -------------------------------
    # THALASSEMIA
    # -------------------------------

    thal = st.selectbox(
        "Thalassemia result",
        [
            "Normal",
            "Fixed defect",
            "Reversible defect"
        ]
    )

    thal_mapping = {
        "Normal": 3,
        "Fixed defect": 6,
        "Reversible defect": 7
    }

    thal_value = thal_mapping[thal]

    # -------------------------------
    # PREDICT
    # -------------------------------

    st.divider()

    if st.button(
        "🔍 Calculate My Cardiovascular Risk",
        use_container_width=True
    ):

        rate_pressure_product = trestbps * thalach

        age_chol_ratio = chol / (age + 1)

        ischemic_index = oldpeak * exang_value

        input_data = pd.DataFrame([{
            "age": age,
            "sex": sex_value,
            "cp": cp_value,
            "trestbps": trestbps,
            "chol": chol,
            "fbs": fbs_value,
            "restecg": restecg_value,
            "thalach": thalach,
            "exang": exang_value,
            "oldpeak": oldpeak,
            "slope": slope_value,
            "ca": float(ca),
            "thal": float(thal_value),
            "rate_pressure_product": rate_pressure_product,
            "age_chol_ratio": age_chol_ratio,
            "ischemic_index": ischemic_index
        }])

        input_data = input_data[features]

        probability = pipeline.predict_proba(input_data)[0][1]

        prediction = int(probability >= threshold)

        risk_percentage = probability * 100

        # -------------------------------
        # RESULT
        # -------------------------------

        st.header("❤️ Your Cardiovascular Risk")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Estimated Risk",
                f"{risk_percentage:.1f}%"
            )

        with col2:
            if prediction == 1:
                st.error("Higher Predicted Risk")
            else:
                st.success("Lower Predicted Risk")

        st.subheader("📊 Assessment Summary")

        summary = pd.DataFrame({
            "Parameter": [
                "Age",
                "Sex",
                "Resting Blood Pressure",
                "Cholesterol",
                "Maximum Heart Rate",
                "Chest Pain",
                "Exercise-Induced Angina"
            ],
            "Value": [
                age,
                sex,
                f"{trestbps} mmHg",
                f"{chol} mg/dL",
                thalach,
                cp,
                exang
            ]
        })

        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True
        )

        st.warning(
            "This result is an ML-based risk estimate and is not "
            "a medical diagnosis."
        )