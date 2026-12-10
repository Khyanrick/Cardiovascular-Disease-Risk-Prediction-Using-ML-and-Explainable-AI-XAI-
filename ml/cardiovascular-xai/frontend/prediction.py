
import streamlit as st
import pandas as pd

from api_client import submit_prediction, APIError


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
    # PREDICTION THROUGH EXPRESS
    # -------------------------------

    st.divider()

    if st.button(
        "🔍 Calculate My Cardiovascular Risk",
        use_container_width=True
    ):

        # Check authentication
        token = st.session_state.get("token")

        if not token:
            st.error("Your session has expired. Please log in again.")
            return

        # Prepare raw model input
        input_data = {
            "age": int(age),
            "sex": int(sex_value),
            "cp": int(cp_value),
            "trestbps": int(trestbps),
            "chol": int(chol),
            "fbs": int(fbs_value),
            "restecg": int(restecg_value),
            "thalach": int(thalach),
            "exang": int(exang_value),
            "oldpeak": float(oldpeak),
            "slope": int(slope_value),
            "ca": int(ca),
            "thal": int(thal_value)
        }

        try:

            with st.spinner(
                "Calculating and saving your prediction..."
            ):

                # Send request to Express
                response = submit_prediction(
                    input_data=input_data,
                    token=token
                )

            # -------------------------------
            # VALIDATE RESPONSE
            # -------------------------------

            if not isinstance(response, dict):
                st.error("Invalid response received from backend.")
                return

            if not response.get("success"):
                st.error(
                    response.get(
                        "message",
                        "Prediction request failed."
                    )
                )
                return

            result = response.get("data")

            if not isinstance(result, dict):
                st.error("Backend returned an unexpected result format.")
                st.json(response)
                return

            # Support nested prediction responses
            if isinstance(result.get("prediction"), dict):
                result = result["prediction"]

            # -------------------------------
            # EXTRACT PREDICTION RESULTS
            # -------------------------------

            probability = result.get("probability")
            risk_percentage = result.get("riskPercentage")

            if risk_percentage is None and probability is not None:
                risk_percentage = float(probability) * 100

            risk_level = result.get("riskLevel", "UNKNOWN")

            # -------------------------------
            # DISPLAY RESULT
            # -------------------------------

            st.success("Prediction submitted successfully!")

            st.header("❤️ Your Cardiovascular Risk")

            col1, col2 = st.columns(2)

            with col1:

                if risk_percentage is not None:

                    st.metric(
                        "Estimated Risk",
                        f"{float(risk_percentage):.1f}%"
                    )

                else:
                    st.write("Risk percentage unavailable.")

            with col2:

                if risk_level == "HIGH":
                    st.error("Higher Predicted Risk")

                elif risk_level == "LOW":
                    st.success("Lower Predicted Risk")

                else:
                    st.info(f"Risk Level: {risk_level}")

            # -------------------------------
            # ASSESSMENT SUMMARY
            # -------------------------------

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

            # -------------------------------
            # PREDICTION ID
            # -------------------------------

            prediction_id = result.get("id")

            if prediction_id is not None:

                st.info(
                    f"Prediction ID: {prediction_id}"
                )

            else:

                st.warning(
                    "Prediction response did not contain a prediction ID. "
                    "Check the backend response and database."
                )

            # -------------------------------
            # DISCLAIMER
            # -------------------------------

            st.warning(
                "This result is an ML-based risk estimate and is not "
                "a medical diagnosis."
            )

        # -------------------------------
        # ERROR HANDLING
        # -------------------------------

        except APIError as error:

            st.error(f"Backend API error: {error}")

        except Exception as error:

            st.error(f"Unexpected error: {error}")
