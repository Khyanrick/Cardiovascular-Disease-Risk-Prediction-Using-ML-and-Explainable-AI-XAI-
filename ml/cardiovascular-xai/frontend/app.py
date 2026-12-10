from pathlib import Path
import html

import pandas as pd
import streamlit as st

from prediction import show_prediction
from api_client import (
    APIError,
    login as api_login,
    register as api_register,
    get_prediction_history,
    get_prediction_details,
)

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="CardioXAI | Cardiovascular Research",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_VERSION = "0.1.0"
PAGES = [
    "🏠 Dashboard",
    "🫀 Prediction",
    "📜 Prediction History",
    "🧠 Explainability",
    "📊 Model Comparison",
    "📁 About Dataset",
]

# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------
for key, default in {
    "token": None,
    "user": None,
    "auth_mode": "Login",
    "selected_prediction_id": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ---------------------------------------------------------
# VISUAL THEME
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --bg: #0b1220;
        --panel: #111c2e;
        --panel-2: #152238;
        --border: #263b59;
        --text: #e5edf7;
        --muted: #9aabc1;
        --accent: #38bdf8;
        --accent-dark: #087e9b;
    }

    .stApp {
        background:
            radial-gradient(circle at 10% 0%, rgba(14, 116, 144, .13), transparent 28%),
            var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] { background: rgba(11, 18, 32, .85); }
    [data-testid="stSidebar"] {
        background: #0e192a;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.2rem; }

    h1, h2, h3, h4, h5 { color: #f1f5f9 !important; }
    p, label, li, .stMarkdown { color: #d1dbea; }
    [data-testid="stCaptionContainer"] { color: var(--muted); }

    [data-testid="stMetric"] {
        background: var(--panel-2);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 14px 16px;
    }
    [data-testid="stMetricLabel"] p { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { color: var(--accent) !important; }

    .hero {
        background: linear-gradient(120deg, #132b43, #102033 70%);
        border: 1px solid #28506a;
        border-radius: 18px;
        padding: 28px 30px;
        margin: 4px 0 22px 0;
    }
    .hero-kicker {
        color: #7dd3fc;
        text-transform: uppercase;
        letter-spacing: .12em;
        font-size: .76rem;
        font-weight: 700;
    }
    .hero h1 { margin: 8px 0 8px 0; font-size: 2.15rem; }
    .hero p { color: #c4d5e7; margin-bottom: 0; max-width: 850px; }

    .panel-card {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 18px 20px;
        min-height: 145px;
        margin-bottom: 10px;
    }
    .panel-card h3 { margin: 0 0 8px 0; font-size: 1.05rem; }
    .panel-card p { color: #b9c8da; margin: 0; font-size: .94rem; }
    .eyebrow {
        color: var(--muted);
        font-size: .75rem;
        letter-spacing: .08em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .alpha-pill {
        display: inline-block;
        border: 1px solid #25627a;
        background: rgba(8, 126, 155, .18);
        color: #7dd3fc;
        border-radius: 999px;
        padding: 4px 10px;
        font-size: .75rem;
        font-weight: 700;
    }
    .footer {
        color: #71839b;
        text-align: center;
        font-size: .82rem;
        padding: 12px 0 4px 0;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 9px;
        border: 1px solid #1685a2;
        background: #087e9b;
        color: white;
        font-weight: 600;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        border-color: #38bdf8;
        background: #0b91ad;
        color: white;
    }
    [data-testid="stAlert"] {
        background: #152238;
        border: 1px solid var(--border);
    }
    hr { border-color: var(--border) !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SMALL UI HELPERS
# ---------------------------------------------------------
def panel_card(title: str, description: str, icon: str = "") -> None:
    safe_title = html.escape(title)
    safe_description = html.escape(description)
    st.markdown(
        f"""
        <div class="panel-card">
            <h3>{icon} {safe_title}</h3>
            <p>{safe_description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_user_label() -> str:
    user = st.session_state.get("user") or {}
    if isinstance(user, dict):
        return str(user.get("name") or user.get("email") or "Signed-in user")
    return "Signed-in user"


def logout() -> None:
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.selected_prediction_id = None
    st.rerun()


# ---------------------------------------------------------
# AUTHENTICATION
# ---------------------------------------------------------
def show_auth_page() -> None:
    left, center, right = st.columns([1, 1.35, 1])
    with center:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-kicker">Cardiovascular research platform</div>
                <h1>💙 CardioXAI</h1>
                <p>Machine-learning-based cardiovascular risk estimation
                with local explanations using SHAP and LIME.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<span class="alpha-pill">VERSION 0.1.0 · ALPHA</span>',
                    unsafe_allow_html=True)
        st.write("")
        st.subheader("Welcome")
        st.caption("Sign in to access your research workspace.")

        mode = st.radio(
            "Account",
            ["Login", "Register"],
            horizontal=True,
            key="auth_mode",
        )

        if mode == "Login":
            with st.form("login_form"):
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", use_container_width=True)

            if submitted:
                if not email.strip() or not password:
                    st.warning("Enter both your email address and password.")
                else:
                    try:
                        response = api_login(email.strip(), password)
                        data = response.get("data") if isinstance(response, dict) else None
                        if not isinstance(data, dict) or not data.get("token"):
                            st.error("The backend response did not contain a valid login token.")
                        else:
                            st.session_state.token = data["token"]
                            st.session_state.user = data.get("user") or {}
                            st.success("Signed in successfully.")
                            st.rerun()
                    except APIError as error:
                        st.error(str(error))
        else:
            with st.form("register_form"):
                name = st.text_input("Full name")
                email = st.text_input("Email address")
                password = st.text_input("Password", type="password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", use_container_width=True)

            if submitted:
                if not name.strip() or not email.strip() or not password:
                    st.warning("Complete all fields before registering.")
                elif password != confirm:
                    st.error("The passwords do not match.")
                else:
                    try:
                        api_register(name.strip(), email.strip(), password)
                        st.success("Account created. Select Login to sign in.")
                    except APIError as error:
                        st.error(str(error))

        st.divider()
        st.caption(
            "Academic research prototype only. It is not a medical device "
            "and must not be used to make healthcare decisions."
        )


if not st.session_state.token:
    show_auth_page()
    st.stop()


# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("# 💙 CardioXAI")
    st.caption("Cardiovascular Disease Research")
    st.markdown('<span class="alpha-pill">v0.1.0 · ALPHA</span>',
                unsafe_allow_html=True)
    st.divider()

    page = st.radio("WORKSPACE", PAGES, label_visibility="visible")

    st.divider()
    st.caption("SIGNED IN AS")
    st.markdown(f"**{html.escape(get_user_label())}**")

    if st.button("Log out", use_container_width=True):
        logout()

    st.divider()
    st.caption("Research prototype · 2026")


# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------
def show_dashboard() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">Explainable machine learning</div>
            <h1>CardioXAI Research Workspace</h1>
            <p>An academic prototype for cardiovascular disease classification,
            prediction history, and local model interpretation.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_cols = st.columns(4)
    metric_cols[0].metric("Classifiers evaluated", "10")
    metric_cols[1].metric("Cross-validation", "5-fold")
    metric_cols[2].metric("XAI methods", "2", "SHAP + LIME")
    metric_cols[3].metric("Deployed classifier", "Extra Trees")

    st.subheader("Platform modules")
    c1, c2, c3 = st.columns(3)
    with c1:
        panel_card("Risk prediction", "Submit the supported clinical feature inputs and receive a model-generated estimate.", "🫀")
    with c2:
        panel_card("Prediction history", "Review saved predictions associated with your authenticated account.", "📜")
    with c3:
        panel_card("Explainable AI", "Inspect local SHAP contributions and LIME feature weights for saved predictions.", "🧠")

    c1, c2, c3 = st.columns(3)
    with c1:
        panel_card("Model evaluation", "Review the 10-classifier cross-validation benchmark and final pipeline configuration.", "📊")
    with c2:
        panel_card("Dataset overview", "Inspect the cleaned dataset, descriptive statistics, missing values, and feature distributions.", "📁")
    with c3:
        panel_card("Research architecture", "Streamlit interface, Express API, FastAPI inference service, and PostgreSQL persistence.", "⚙️")

    st.divider()
    st.subheader("Current model pipeline")
    st.code(
        "Input features → StandardScaler → SMOTE-Tomek → "
        "ExtraTreesClassifier (100 estimators) → probability → "
        "decision threshold (0.520)",
        language="text",
    )
    st.info(
        "Research limitation: CardioXAI is an academic prototype. "
        "Its outputs are model estimates, not diagnoses, clinical risk scores, "
        "or recommendations for treatment."
    )


# ---------------------------------------------------------
# EXPLAINABILITY
# ---------------------------------------------------------
def _unwrap_data(response):
    if isinstance(response, dict):
        data = response.get("data", response)
        return data
    return {}


def show_explainability() -> None:
    st.title("🧠 Explainable AI")
    st.write("Inspect how the model's input features contributed to a saved prediction.")

    try:
        response = get_prediction_history(st.session_state.token, page=1, limit=50)
    except APIError as error:
        st.error(f"Unable to retrieve prediction history: {error}")
        return

    payload = _unwrap_data(response)
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict):
        records = (payload.get("predictions") or payload.get("history")
                   or payload.get("items") or payload.get("records") or [])
    else:
        records = []

    records = [r for r in records if isinstance(r, dict) and r.get("id") is not None]
    if not records:
        st.info("No saved predictions are available yet. Submit a prediction first.")
        return

    options = {str(r["id"]): r for r in records}
    selected = st.selectbox("Select a saved prediction", list(options.keys()))
    if not st.button("Load explanation", type="primary"):
        st.caption("Choose a prediction and load its explanation.")
        return

    try:
        details_response = get_prediction_details(options[selected]["id"], st.session_state.token)
        details = _unwrap_data(details_response)
        if isinstance(details, dict) and isinstance(details.get("prediction"), dict):
            details = details["prediction"]
    except APIError as error:
        st.error(f"Unable to retrieve prediction details: {error}")
        return

    if not isinstance(details, dict):
        st.error("The backend returned an unexpected prediction detail format.")
        return

    probability = details.get("probability")
    risk_percentage = details.get("riskPercentage")
    if risk_percentage is None and probability is not None:
        try:
            risk_percentage = float(probability) * 100
        except (TypeError, ValueError):
            risk_percentage = None

    cols = st.columns(3)
    cols[0].metric("Estimated model probability", f"{float(risk_percentage):.2f}%" if risk_percentage is not None else "N/A")
    cols[1].metric("Model output label", str(details.get("riskLevel", "N/A")))
    cols[2].metric("Prediction ID", str(details.get("id", selected)))

    explanations = details.get("explanations") or []
    shap_data, lime_data = None, None
    for item in explanations:
        if not isinstance(item, dict):
            continue
        method = str(item.get("method", "")).upper()
        if method == "SHAP":
            shap_data = item.get("explanationData") or {}
        elif method == "LIME":
            lime_data = item.get("explanationData") or {}

    st.divider()
    shap_col, lime_col = st.columns(2)

    with shap_col:
        st.subheader("SHAP contributions")
        st.caption("Feature contribution values for this individual model output.")
        shap_results = shap_data.get("explanations", []) if isinstance(shap_data, dict) else []
        if shap_results:
            shap_df = pd.DataFrame(shap_results)
            if {"feature", "contribution"}.issubset(shap_df.columns):
                shap_df["contribution"] = pd.to_numeric(shap_df["contribution"], errors="coerce")
                shap_df = shap_df.dropna(subset=["contribution"])
                shap_df = shap_df.sort_values("contribution", key=lambda s: s.abs(), ascending=False)
                st.bar_chart(shap_df.head(10).set_index("feature")[["contribution"]])
                st.dataframe(shap_df.rename(columns={
                    "feature": "Feature", "value": "Input value",
                    "contribution": "SHAP contribution"
                }), use_container_width=True, hide_index=True)
            else:
                st.warning("The stored SHAP data does not contain the expected feature/contribution fields.")
        else:
            st.info("No SHAP explanation data was stored for this prediction.")

    with lime_col:
        st.subheader("LIME weights")
        st.caption("Local surrogate-model weights for this individual prediction.")
        lime_results = lime_data.get("explanations", []) if isinstance(lime_data, dict) else []
        if lime_results:
            lime_df = pd.DataFrame(lime_results)
            if {"feature", "weight"}.issubset(lime_df.columns):
                lime_df["weight"] = pd.to_numeric(lime_df["weight"], errors="coerce")
                lime_df = lime_df.dropna(subset=["weight"])
                lime_df = lime_df.sort_values("weight", key=lambda s: s.abs(), ascending=False)
                st.bar_chart(lime_df.head(10).set_index("feature")[["weight"]])
                st.dataframe(lime_df.rename(columns={
                    "feature": "Feature / condition", "weight": "LIME weight"
                }), use_container_width=True, hide_index=True)
            else:
                st.warning("The stored LIME data does not contain the expected feature/weight fields.")
        else:
            st.info("No LIME explanation data was stored for this prediction.")

    st.divider()
    st.caption(
        "Interpretation: SHAP and LIME describe model behaviour for a prediction. "
        "They do not establish causation, and their values should not be read as "
        "percentage-point changes in a person's clinical risk."
    )


# ---------------------------------------------------------
# MODEL COMPARISON
# ---------------------------------------------------------
def show_model_comparison() -> None:
    st.title("📊 Model Performance")
    st.write("Candidate classifiers evaluated with stratified 5-fold cross-validation.")

    cv_df = pd.DataFrame({
        "Model": [
            "Logistic Regression", "Extra Trees", "Naive Bayes", "SVM", "KNN",
            "Random Forest", "Gradient Boosting", "XGBoost", "AdaBoost", "Decision Tree"
        ],
        "Accuracy (%)": [81.82, 80.97, 81.82, 81.80, 80.17, 80.56, 76.02, 76.02, 78.91, 72.32],
        "Recall (%)": [79.25, 80.08, 75.65, 77.39, 80.12, 76.52, 74.70, 74.70, 73.83, 72.02],
        "F1-score (%)": [80.02, 79.31, 79.25, 79.37, 78.60, 78.35, 74.07, 74.09, 76.19, 70.43],
        "ROC-AUC": [0.8900, 0.8864, 0.8824, 0.8765, 0.8754, 0.8673, 0.8584, 0.8539, 0.8497, 0.7228],
    })

    st.subheader("5-fold cross-validation benchmark")
    st.dataframe(cv_df, use_container_width=True, hide_index=True)
    st.caption("Each classifier used StandardScaler and SMOTE-Tomek within the cross-validation pipeline.")

    chart_tab1, chart_tab2 = st.tabs(["ROC-AUC", "Accuracy"])
    with chart_tab1:
        st.bar_chart(cv_df.set_index("Model")[["ROC-AUC"]])
    with chart_tab2:
        st.bar_chart(cv_df.set_index("Model")[["Accuracy (%)"]])

    st.info(
        "Logistic Regression achieved the highest cross-validation ROC-AUC (0.8900). "
        "The deployed prediction artifact uses the Extra Trees pipeline (ROC-AUC 0.8864 "
        "in this benchmark). The deployed model is not the top-ranked model by ROC-AUC."
    )

    st.divider()
    st.subheader("Deployed prediction pipeline")
    config = pd.DataFrame({
        "Stage": ["Scaling", "Resampling", "Classifier", "Estimators", "Random state", "Decision threshold"],
        "Configuration": ["StandardScaler", "SMOTE-Tomek", "ExtraTreesClassifier", "100", "42", "0.520"],
    })
    st.table(config)
    st.code(
        "Input features\n"
        "    ↓\n"
        "StandardScaler\n"
        "    ↓\n"
        "SMOTE-Tomek (training pipeline)\n"
        "    ↓\n"
        "ExtraTreesClassifier (100 estimators)\n"
        "    ↓\n"
        "Predicted probability\n"
        "    ↓\n"
        "Decision threshold = 0.520\n"
        "    ↓\n"
        "Predicted class",
        language="text",
    )

    st.divider()
    st.subheader("Final model test-set metrics")
    metric_cols = st.columns(2)
    metric_cols[0].metric("Precision", "86.21%")
    metric_cols[1].metric("Recall", "89.29%")
    st.caption(
        "These are test-set results reported by the notebook, not 5-fold CV averages. "
        "The notebook reports these values at the default 0.50 threshold and the "
        "Youden cutoff of 0.520."
    )

    with st.expander("Compare resampling strategies"):
        resampling_df = pd.DataFrame({
            "Strategy": ["Baseline (no resampling)", "Standard SMOTE", "SMOTE-Tomek"],
            "Accuracy (%)": [80.17, 79.74, 80.97],
            "Recall (%)": [77.39, 77.39, 80.08],
            "ROC-AUC": [0.8822, 0.8812, 0.8864],
        })
        st.dataframe(resampling_df, use_container_width=True, hide_index=True)

    # Optional original notebook chart: user can copy it into frontend/.
    chart_path = Path(__file__).resolve().parent / "model_comparison_charts.png"
    if chart_path.exists():
        st.divider()
        st.subheader("Notebook evaluation figures")
        st.image(
            str(chart_path),
            caption="Cross-validation AUC stability and test-set ROC curves from the notebook.",
            use_container_width=True,
        )
    else:
        st.caption(
            "Optional: place model_comparison_charts.png in the frontend folder "
            "to display the original notebook ROC/stability figure here."
        )

    st.warning(
        "Metrics describe performance on the evaluated dataset. They do not "
        "establish clinical diagnostic accuracy or replace medical assessment."
    )


# ---------------------------------------------------------
# DATASET OVERVIEW
# ---------------------------------------------------------
def show_dataset() -> None:
    st.title("📁 Dataset Overview")
    st.write("Explore the cleaned dataset used by the machine-learning pipeline.")

    # app.py is located in ml/cardiovascular-xai/frontend/
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "ml" / "data" / "heart_cleaned.csv"

    if not dataset_path.exists():
        st.error("The cleaned dataset file could not be found.")
        st.caption(f"Expected location: {dataset_path}")
        return

    try:
        df = pd.read_csv(dataset_path)
    except Exception as error:
        st.error(f"Unable to read the dataset: {error}")
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Records", f"{df.shape[0]:,}")
    c2.metric("Columns", f"{df.shape[1]:,}")
    c3.metric("Missing values", f"{int(df.isna().sum().sum()):,}")

    st.divider()
    st.subheader("Dataset preview")
    st.dataframe(df.head(20), use_container_width=True, hide_index=True)

    st.subheader("Descriptive statistics")
    numeric_df = df.select_dtypes(include="number")
    if not numeric_df.empty:
        st.dataframe(numeric_df.describe().T, use_container_width=True)

    st.subheader("Missing-value analysis")
    missing = df.isna().sum()
    missing = missing[missing > 0]
    if missing.empty:
        st.success("No missing values were found in this cleaned dataset.")
    else:
        st.dataframe(missing.rename("Missing count"), use_container_width=True)

    st.subheader("Feature distribution")
    if numeric_df.empty:
        st.info("No numeric columns are available for distribution charts.")
    else:
        selected_column = st.selectbox("Choose a numeric feature", list(numeric_df.columns))
        st.bar_chart(numeric_df[selected_column].value_counts().sort_index())


# ---------------------------------------------------------
# PREDICTION HISTORY
# ---------------------------------------------------------
def show_prediction_history() -> None:
    st.title("📜 Prediction History")
    st.write("Review predictions saved to your account.")

    if st.button("↻ Refresh history"):
        st.rerun()

    try:
        response = get_prediction_history(st.session_state.token, page=1, limit=50)
    except APIError as error:
        st.error(f"Unable to load prediction history: {error}")
        return

    payload = _unwrap_data(response)
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict):
        records = (payload.get("predictions") or payload.get("history")
                   or payload.get("items") or payload.get("records") or [])
        if not records and payload.get("id") is not None:
            records = [payload]
    else:
        records = []

    records = [r for r in records if isinstance(r, dict)]
    if not records:
        st.info("No predictions have been saved to this account yet.")
        return

    display_records = []
    for record in records:
        probability = record.get("probability")
        risk_percentage = record.get("riskPercentage")
        if risk_percentage is None and probability is not None:
            try:
                risk_percentage = float(probability) * 100
            except (TypeError, ValueError):
                risk_percentage = None
        display_records.append({
            "Prediction ID": record.get("id", "N/A"),
            "Model output": record.get("riskLevel", "N/A"),
            "Estimated probability (%)": round(float(risk_percentage), 2) if risk_percentage is not None else "N/A",
            "Model version": record.get("modelVersion", "N/A"),
            "Created at": record.get("createdAt", "N/A"),
        })

    st.dataframe(pd.DataFrame(display_records), use_container_width=True, hide_index=True)

    high_count = sum(str(r.get("riskLevel", "")).upper() == "HIGH" for r in records)
    c1, c2 = st.columns(2)
    c1.metric("Predictions loaded", len(records))
    c2.metric("Results labelled HIGH", high_count)

    ids = [r.get("id") for r in records if r.get("id") is not None]
    if ids:
        st.divider()
        st.subheader("Prediction details")
        selected_id = st.selectbox("Choose a prediction ID", ids)
        if st.button("View selected prediction"):
            try:
                detail_response = get_prediction_details(selected_id, st.session_state.token)
                details = _unwrap_data(detail_response)
                st.json(details)
            except APIError as error:
                st.error(f"Unable to load prediction details: {error}")


# ---------------------------------------------------------
# ROUTING
# ---------------------------------------------------------
if page == "🏠 Dashboard":
    show_dashboard()
elif page == "🫀 Prediction":
    show_prediction()
elif page == "📜 Prediction History":
    show_prediction_history()
elif page == "🧠 Explainability":
    show_explainability()
elif page == "📊 Model Comparison":
    show_model_comparison()
elif page == "📁 About Dataset":
    show_dataset()

st.divider()
st.markdown(
    f'<div class="footer">CardioXAI · Academic research prototype · v{APP_VERSION} Alpha · 2026</div>',
    unsafe_allow_html=True,
)