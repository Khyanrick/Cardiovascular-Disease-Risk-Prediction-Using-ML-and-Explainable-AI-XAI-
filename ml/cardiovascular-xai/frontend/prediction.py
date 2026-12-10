import pandas as pd
import streamlit as st

from api_client import APIError, submit_prediction


def show_prediction() -> None:
    st.title("🫀 Cardiovascular Risk Prediction")
    st.write(
        "Enter the 13 input features required by the trained model. "
        "The request is sent through the authenticated Express backend."
    )

    st.info(
        "Research use only: this model output is not a medical diagnosis, "
        "does not determine an individual's actual clinical risk, and must "
        "not be used to make healthcare decisions."
    )

    with st.form("cardiovascular_prediction_form"):
        st.subheader("1. Demographic information")
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age (years)", min_value=1, max_value=120, value=40)
        with col2:
            sex = st.selectbox("Sex encoding", ["Female", "Male"])

        st.divider()
        st.subheader("2. Chest pain and cardiac measurements")
        cp = st.selectbox(
            "Chest pain category",
            ["Typical angina", "Atypical angina", "Non-anginal pain", "No chest pain"],
            help="Category labels are mapped to the integer encoding expected by the trained model.",
        )
        col1, col2 = st.columns(2)
        with col1:
            trestbps = st.number_input(
                "Resting blood pressure (mmHg)", min_value=50, max_value=250, value=120
            )
        with col2:
            chol = st.number_input(
                "Serum cholesterol (mg/dL)", min_value=50, max_value=600, value=200
            )

        fbs = st.selectbox(
            "Fasting blood sugar greater than 120 mg/dL?",
            ["No", "Yes"],
        )
        restecg = st.selectbox(
            "Resting ECG category",
            ["Normal", "ST-T wave abnormality", "Left ventricular hypertrophy"],
        )

        col1, col2 = st.columns(2)
        with col1:
            thalach = st.number_input(
                "Maximum heart rate achieved (bpm)",
                min_value=50, max_value=250, value=150,
            )
        with col2:
            exang = st.selectbox("Exercise-induced angina?", ["No", "Yes"])

        st.divider()
        st.subheader("3. Additional exercise and imaging features")
        col1, col2 = st.columns(2)
        with col1:
            oldpeak = st.number_input(
                "Oldpeak (ST depression)",
                min_value=0.0, max_value=10.0, value=1.0, step=0.1,
                help="ST depression value recorded during exercise testing.",
            )
        with col2:
            slope = st.selectbox("ST-segment slope", ["Upsloping", "Flat", "Downsloping"])

        col1, col2 = st.columns(2)
        with col1:
            ca = st.selectbox(
                "Number of major vessels (ca)",
                [0, 1, 2, 3],
                help="Number of major vessels represented in the source dataset.",
            )
        with col2:
            thal = st.selectbox(
                "Thal category",
                ["Normal", "Fixed defect", "Reversible defect"],
                help="Categorical value encoded to match the trained model's input format.",
            )

        submitted = st.form_submit_button(
            "Calculate prediction",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    token = st.session_state.get("token")
    if not token:
        st.error("Your session is missing or expired. Please sign in again.")
        return

    # Preserve the categorical encodings used by the current model pipeline.
    input_data = {
        "age": int(age),
        "sex": 0 if sex == "Female" else 1,
        "cp": {
            "Typical angina": 1,
            "Atypical angina": 2,
            "Non-anginal pain": 3,
            "No chest pain": 4,
        }[cp],
        "trestbps": int(trestbps),
        "chol": int(chol),
        "fbs": 0 if fbs == "No" else 1,
        "restecg": {
            "Normal": 0,
            "ST-T wave abnormality": 1,
            "Left ventricular hypertrophy": 2,
        }[restecg],
        "thalach": int(thalach),
        "exang": 0 if exang == "No" else 1,
        "oldpeak": float(oldpeak),
        "slope": {"Upsloping": 1, "Flat": 2, "Downsloping": 3}[slope],
        "ca": int(ca),
        "thal": {"Normal": 3, "Fixed defect": 6, "Reversible defect": 7}[thal],
    }

    try:
        with st.spinner("Running the model and saving the result..."):
            response = submit_prediction(input_data=input_data, token=token)

        if not isinstance(response, dict):
            st.error("The backend returned an invalid response.")
            return
        if response.get("success") is False:
            st.error(response.get("message", "The prediction request was not successful."))
            return

        result = response.get("data")
        if not isinstance(result, dict):
            st.error("The backend response did not contain prediction data.")
            return
        if isinstance(result.get("prediction"), dict):
            result = result["prediction"]

        probability = result.get("probability")
        risk_percentage = result.get("riskPercentage")
        if risk_percentage is None and probability is not None:
            risk_percentage = float(probability) * 100

        risk_level = str(result.get("riskLevel", "UNAVAILABLE")).upper()
        prediction_id = result.get("id")

        st.success("Prediction completed and submitted to the backend.")
        st.divider()
        st.subheader("Prediction result")

        col1, col2, col3 = st.columns(3)
        col1.metric(
            "Model probability",
            f"{float(risk_percentage):.2f}%" if risk_percentage is not None else "N/A",
        )
        col2.metric("Model output label", risk_level)
        col3.metric("Prediction ID", str(prediction_id) if prediction_id is not None else "N/A")

        if risk_level == "HIGH":
            st.warning("The model assigned the HIGH output label.")
        elif risk_level == "LOW":
            st.success("The model assigned the LOW output label.")
        else:
            st.info("The backend did not return a recognized output label.")

        st.caption(
            "The displayed probability is the model's estimated output for this input. "
            "It is not a calibrated clinical risk estimate."
        )

        st.subheader("Submitted input summary")
        summary = pd.DataFrame({
            "Parameter": [
                "Age", "Sex", "Chest pain category", "Resting blood pressure",
                "Cholesterol", "Fasting blood sugar > 120", "Resting ECG",
                "Maximum heart rate", "Exercise-induced angina", "Oldpeak",
                "ST slope", "Major vessels (ca)", "Thal category",
            ],
            "Value": [
                age, sex, cp, f"{trestbps} mmHg", f"{chol} mg/dL", fbs,
                restecg, thalach, exang, oldpeak, slope, ca, thal,
            ],
        })
        st.dataframe(summary, use_container_width=True, hide_index=True)

        if prediction_id is None:
            st.warning(
                "The response did not include a prediction ID. "
                "Confirm the API response and database record."
            )

        st.info(
            "This is an academic machine-learning demonstration. "
            "Do not use this result to diagnose, rule out, or treat a condition."
        )

    except APIError as error:
        st.error(f"Prediction service error: {error}")
    except (TypeError, ValueError, KeyError) as error:
        st.error(f"The backend response could not be interpreted: {error}")