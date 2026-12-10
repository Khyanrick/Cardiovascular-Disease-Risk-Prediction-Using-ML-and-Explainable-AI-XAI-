import streamlit as st
import pandas as pd 
from prediction import show_prediction 
from pathlib import Path

from api_client import (
    APIError,
    login as api_login,
    register as api_register,
    get_prediction_history,
    get_prediction_details
)

# ----------------------------------
# PAGE CONFIGURATION (must be the first Streamlit call)
# ----------------------------------

st.set_page_config(
    page_title="CardioXAI | Heart Health Research",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------
# SESSION STATE
# ----------------------------------

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "Login"

# ----------------------------------
# CUSTOM DARK CLINICAL DESIGN
# ----------------------------------

st.markdown(
    """
<style>

/* Main background */
.stApp {
    background-color: #0B1220;
    color: #E5E7EB;
}

/* Top header bar */
[data-testid="stHeader"] {
    background-color: transparent;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111C2E;
    border-right: 1px solid #24344D;
}

/* Headings */
h1, h2, h3, h4 {
    color: #F1F5F9 !important;
}

/* Paragraphs, labels, lists */
p, label, li, span {
    color: #CBD5E1;
}

/* Captions */
[data-testid="stCaptionContainer"] {
    color: #94A3B8;
}

/* Dashboard cards */
.card {
    background-color: #152238;
    border: 1px solid #263B59;
    border-radius: 12px;
    padding: 20px;
    min-height: 140px;
    margin-bottom: 12px;
}

.card h3 {
    margin-top: 0;
}

.card-title {
    color: #94A3B8;
    font-size: 14px;
    margin-bottom: 10px;
    letter-spacing: 0.05em;
}

.card-value {
    color: #38BDF8;
    font-size: 25px;
    font-weight: bold;
}

/* Metrics (default text is dark and unreadable on a dark background) */
[data-testid="stMetricLabel"] p {
    color: #94A3B8 !important;
}
[data-testid="stMetricValue"] {
    color: #38BDF8 !important;
}

/* Divider */
hr {
    border-color: #263B59 !important;
}

/* Buttons */
.stButton > button {
    background-color: #087E9B;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 18px;
}
.stButton > button:hover {
    background-color: #0E9FBA;
    color: white;
}

/* Info / warning messages */
[data-testid="stAlert"] {
    background-color: #152238;
    border: 1px solid #263B59;
}
[data-testid="stAlert"] p {
    color: #CBD5E1;
}

/* Footer */
.footer {
    text-align: center;
    color: #64748B;
    font-size: 14px;
}

</style>
""",
    unsafe_allow_html=True,
)


# ----------------------------------
# HELPER FUNCTIONS
# ----------------------------------
# HTML is built on single lines (no indentation) so Markdown never
# mistakes it for a code block.

def stat_card(title: str, value: str, text: str) -> None:
    st.markdown(
        f'<div class="card">'
        f'<div class="card-title">{title}</div>'
        f'<div class="card-value">{value}</div>'
        f"<p>{text}</p>"
        f"</div>",
        unsafe_allow_html=True,
    )


def info_card(heading: str, text: str) -> None:
    st.markdown(
        f'<div class="card"><h3>{heading}</h3><p>{text}</p></div>',
        unsafe_allow_html=True,
    )



# ----------------------------------
# AUTHENTICATION
# ----------------------------------

def show_auth_page():

    st.title("💙 CardioXAI")
    st.subheader("Welcome")

    st.write("Sign in to access the cardiovascular research platform.")

    mode = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True,
        key="auth_mode"
    )

    if mode == "Login":

        with st.form("login_form"):

            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Login",
                use_container_width=True
            )

            if submitted:

                if not email.strip() or not password:
                    st.warning("Please enter your email and password.")

                else:
                    try:
                        response = api_login(
                            email.strip(),
                            password
                        )

                        # Extract the actual backend response
                        data = response["data"]

                        st.session_state.token = data["token"]
                        st.session_state.user = data["user"]

                        st.success("Login successful!")
                        st.rerun()

                    except APIError as error:
                        st.error(str(error))

                    except (KeyError, TypeError):
                        st.error("Unexpected response from the backend.")

    else:

        with st.form("register_form"):

            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input(
                "Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            submitted = st.form_submit_button(
                "Create Account",
                use_container_width=True
            )

            if submitted:

                if not name.strip() or not email.strip() or not password:
                    st.warning("Please fill in all fields.")

                elif password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    try:
                        api_register(
                            name.strip(),
                            email.strip(),
                            password
                        )

                        st.success(
                        "Registration successful! Please select Login above."
                    )

                    except APIError as error:
                        st.error(str(error))


# Require authentication before showing application pages
if not st.session_state.token:
    show_auth_page()
    st.stop()


# ----------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------

PAGES = [
    "🏠 Dashboard",
    "🫀 Prediction",
    "📜 Prediction History",
    "🧠 Explainability",
    "📊 Model Comparison",
    "📁 About Dataset",
]

with st.sidebar:
    st.markdown("# 💙 CardioXAI")
    st.caption("Cardiovascular Disease Prediction")
    st.caption("Using Machine Learning & Explainable AI")

    st.divider()

    page = st.radio("NAVIGATION", PAGES)

    st.divider()

    st.markdown("### Project Status")
    st.caption("Frontend development in progress")
    st.progress(0.2)

    st.caption("Research Prototype | 2026")


# ----------------------------------
# PAGES
# ----------------------------------

def show_dashboard() -> None:
    st.title("Welcome to CardioXAI 💙")
    st.markdown(
        "### An Explainable Machine Learning Approach "
        "to Cardiovascular Disease Research"
    )
    st.write(
        "CardioXAI is a research prototype designed to explore "
        "cardiovascular disease classification using Machine "
        "Learning and Explainable Artificial Intelligence."
    )

    st.divider()
    st.subheader("Project Overview")

    c1, c2, c3 = st.columns(3)
    with c1:
        stat_card("ML MODELS", "3 Planned", "Classification algorithms")
    with c2:
        stat_card("EXPLAINABLE AI", "SHAP + LIME", "Prediction interpretation")
    with c3:
        stat_card("MODEL STATUS", "In Progress", "Training and evaluation pending")

    st.divider()
    st.subheader("What does CardioXAI do?")

    c1, c2 = st.columns(2)
    with c1:
        info_card(
            "🫀 Prediction",
            "Uses trained machine learning models to classify input data "
            "according to the selected dataset's target.",
        )
    with c2:
        info_card(
            "🧠 Explainability",
            "Uses SHAP and LIME to help explain how input features "
            "contribute to individual model predictions.",
        )

    c1, c2 = st.columns(2)
    with c1:
        info_card(
            "📊 Model Comparison",
            "Compares trained models using evaluation metrics such as "
            "accuracy, precision, recall, F1-score and ROC-AUC.",
        )
    with c2:
        info_card(
            "📁 Dataset Analysis",
            "Provides information about the dataset, its features "
            "and the data preprocessing process.",
        )

    st.divider()
    st.info(
        "Important: This is an academic research prototype. "
        "Its outputs are not medical diagnoses or substitutes "
        "for professional medical advice."
    )



def show_explainability() -> None:

    st.title("🧠 Explainable AI")
    st.write(
        "Understand how individual input features influence "
        "the cardiovascular disease prediction."
    )

    token = st.session_state.token

    # ----------------------------------
    # FETCH PREDICTION HISTORY
    # ----------------------------------

    try:
        response = get_prediction_history(
            token,
            page=1,
            limit=50
        )

        payload = response.get("data", {})

        if isinstance(payload, list):
            records = payload
        elif isinstance(payload, dict):
            records = (
                payload.get("predictions")
                or payload.get("history")
                or payload.get("items")
                or []
            )
        else:
            records = []

    except APIError as error:
        st.error(f"Unable to retrieve prediction history: {error}")
        return

    if not records:
        st.info("You haven't generated any predictions yet.")
        return

    # ----------------------------------
    # PREDICTION SELECTION
    # ----------------------------------

    st.subheader("Select a Prediction")

    prediction_ids = [
        record["id"]
        for record in records
        if record.get("id") is not None
    ]

    selected_id = st.selectbox(
        "Choose prediction ID",
        prediction_ids
    )

    if not st.button("Load Explanation", use_container_width=True):
        st.info("Select a prediction and click Load Explanation.")
        return

    # ----------------------------------
    # FETCH PREDICTION DETAILS
    # ----------------------------------

    try:
        details_response = get_prediction_details(
            selected_id,
            token
        )

        details = details_response.get(
            "data",
            details_response
        )

    except APIError as error:
        st.error(f"Unable to retrieve prediction details: {error}")
        return

    # ----------------------------------
    # DISPLAY PREDICTION SUMMARY
    # ----------------------------------

    st.divider()
    st.subheader("Prediction Summary")

    probability = details.get("probability", 0)
    risk_percentage = details.get(
        "riskPercentage",
        float(probability) * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Risk Percentage",
        f"{float(risk_percentage):.2f}%"
    )

    col2.metric(
        "Risk Classification",
        details.get("riskLevel", "N/A")
    )

    col3.metric(
        "Prediction ID",
        details.get("id", "N/A")
    )

    # ----------------------------------
    # EXTRACT EXPLANATIONS
    # ----------------------------------

    explanations = details.get("explanations", [])

    shap_data = None
    lime_data = None

    for item in explanations:

        method = str(item.get("method", "")).upper()

        if method == "SHAP":
            shap_data = item.get("explanationData", {})

        elif method == "LIME":
            lime_data = item.get("explanationData", {})

    if not shap_data or not lime_data:
        st.warning(
            "SHAP or LIME explanation data is missing "
            "for this prediction."
        )
        return

    # ----------------------------------
    # SHAP EXPLANATION
    # ----------------------------------

    st.divider()
    st.subheader("1. SHAP — Feature Contributions")

    st.write(
        "SHAP estimates how each feature contributes to "
        "the model's output for this prediction."
    )

    shap_results = shap_data.get("explanations", [])

    if shap_results:

        shap_df = pd.DataFrame(shap_results)

        shap_df = shap_df.sort_values(
            by="contribution",
            key=lambda column: column.abs(),
            ascending=False
        )

        st.caption(
            "Positive values push the model output toward the "
            "Disease class; negative values push it away."
        )

        st.bar_chart(
            shap_df.head(10).set_index("feature")[
                ["contribution"]
            ]
        )

        st.markdown("#### SHAP Feature Details")

        st.dataframe(
            shap_df.rename(columns={
                "feature": "Feature",
                "value": "Input Value",
                "contribution": "SHAP Contribution"
            }),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No SHAP feature contributions available.")

    # ----------------------------------
    # LIME EXPLANATION
    # ----------------------------------

    st.divider()
    st.subheader("2. LIME — Local Feature Explanation")

    st.write(
        "LIME approximates the model's behaviour around "
        "this particular input to explain its prediction."
    )

    lime_results = lime_data.get("explanations", [])

    if lime_results:

        lime_df = pd.DataFrame(lime_results)

        lime_df = lime_df.sort_values(
            by="weight",
            key=lambda column: column.abs(),
            ascending=False
        )

        st.caption(
            "Positive weights support the Disease class; "
            "negative weights support the No Disease class."
        )

        st.bar_chart(
            lime_df.head(10).set_index("feature")[["weight"]]
        )

        st.markdown("#### LIME Feature Details")

        st.dataframe(
            lime_df.rename(columns={
                "feature": "Feature Condition",
                "weight": "LIME Weight"
            }),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No LIME feature weights available.")

    # ----------------------------------
    # IMPORTANT DISCLAIMER
    # ----------------------------------

    st.divider()

    st.info(
        "Interpretation note: SHAP and LIME describe model "
        "behaviour, not causal relationships. These explanations "
        "are intended for academic research and are not medical "
        "diagnoses."
    )



    c1, c2 = st.columns(2)
    with c1:
        info_card(
            "SHAP",
            "SHAP helps explain the contribution of individual "
            "features to a model prediction.",
        )
    with c2:
        info_card(
            "LIME",
            "LIME explains an individual prediction by approximating "
            "the model's behaviour around that particular input.",
        )

    st.info(
        "SHAP and LIME visualizations will appear here "
        "after model training and integration."
    )




def show_model_comparison() -> None:

    st.title("📊 Model Performance Comparison")

    st.write(
        "Evaluation of candidate machine learning classifiers "
        "using stratified 5-fold cross-validation."
    )

    # --------------------------------------
    # CROSS VALIDATION RESULTS
    # --------------------------------------

    st.subheader("1. Cross-Validation Results")

    st.caption(
        "10 classifiers evaluated using 5-fold stratified "
        "cross-validation with StandardScaler and SMOTE-Tomek."
    )

    cv_data = {
        "Model": [
            "Logistic Regression",
            "Extra Trees",
            "Naive Bayes",
            "SVM",
            "KNN",
            "Random Forest",
            "Gradient Boosting",
            "XGBoost",
            "AdaBoost",
            "Decision Tree"
        ],
        "Accuracy (%)": [
            81.82, 80.97, 81.82, 81.80, 80.17,
            80.56, 76.02, 76.02, 78.91, 72.32
        ],
        "Recall (%)": [
            79.25, 80.08, 75.65, 77.39, 80.12,
            76.52, 74.70, 74.70, 73.83, 72.02
        ],
        "F1-Score (%)": [
            80.02, 79.31, 79.25, 79.37, 78.60,
            78.35, 74.07, 74.09, 76.19, 70.43
        ],
        "ROC-AUC": [
            0.8900, 0.8864, 0.8824, 0.8765, 0.8754,
            0.8673, 0.8584, 0.8539, 0.8497, 0.7228
        ]
    }

    cv_df = pd.DataFrame(cv_data)

    st.dataframe(
        cv_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("#### ROC-AUC Comparison")

    roc_chart = cv_df.set_index("Model")[["ROC-AUC"]]
    st.bar_chart(roc_chart)

    st.info(
        "Logistic Regression achieved the highest cross-validation "
        "ROC-AUC of 0.8900. Extra Trees achieved 0.8864."
    )

    # --------------------------------------
    # FINAL MODEL
    # --------------------------------------

    st.divider()
    st.subheader("2. Final Selected Prediction Model")

    st.markdown("### Extra Trees Classifier")

    st.write(
        "The final prediction pipeline deployed in this project "
        "uses an Extra Trees classifier."
    )

    model_details = {
        "Component": [
            "Preprocessing",
            "Resampling",
            "Classifier",
            "Number of estimators",
            "Random state",
            "Decision threshold"
        ],
        "Configuration": [
            "StandardScaler",
            "SMOTE-Tomek",
            "ExtraTreesClassifier",
            "100",
            "42",
            "0.520"
        ]
    }

    st.table(pd.DataFrame(model_details))

    st.markdown("#### Final Pipeline Architecture")

    st.code(
        "Input Features\n"
        "      ↓\n"
        "StandardScaler\n"
        "      ↓\n"
        "SMOTE-Tomek\n"
        "      ↓\n"
        "ExtraTreesClassifier (100 estimators)\n"
        "      ↓\n"
        "Prediction Probability\n"
        "      ↓\n"
        "Decision Threshold (0.520)\n"
        "      ↓\n"
        "Final Classification",
        language="text"
    )

    # --------------------------------------
    # FINAL TEST PERFORMANCE
    # --------------------------------------

    st.divider()
    st.subheader("3. Final Model Test Evaluation")

    st.caption(
        "Extra Trees test-set results reported in the notebook."
    )

    c1, c2 = st.columns(2)

    c1.metric("Precision", "86.21%")
    c2.metric("Recall", "89.29%")

    st.caption(
        "These are test-set metrics, not cross-validation averages. "
        "The notebook reports these results at the default 0.50 "
        "threshold and Youden cutoff of 0.520."
    )

    # --------------------------------------
    # RESAMPLING COMPARISON
    # --------------------------------------

    with st.expander("View Resampling Strategy Comparison"):

        resampling_df = pd.DataFrame({
            "Strategy": [
                "Baseline (No Resampling)",
                "Standard SMOTE",
                "SMOTE-Tomek"
            ],
            "Accuracy (%)": [80.17, 79.74, 80.97],
            "Recall (%)": [77.39, 77.39, 80.08],
            "ROC-AUC": [0.8822, 0.8812, 0.8864]
        })

        st.dataframe(
            resampling_df,
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------
    # METHODOLOGY
    # --------------------------------------

    st.divider()
    st.subheader("4. Evaluation Methodology")

    st.markdown("""
    - Stratified 5-fold cross-validation.
    - StandardScaler for feature scaling.
    - SMOTE-Tomek for class balancing.
    - Accuracy, Recall, F1-score and ROC-AUC
      used for classifier comparison.
    - Final Extra Trees pipeline fitted on the
      training dataset and evaluated on unseen test data.
    """)

    st.warning(
        "CardioXAI is an academic research prototype. "
        "Its predictions are not medical diagnoses."
    )


    # ----------------------------------
    # THRESHOLD-SPECIFIC TEST RESULTS
    # ----------------------------------

    st.subheader("Extra Trees — Threshold-Specific Test Results")

    st.caption(
        "These are test-set results, not cross-validation averages. "
        "The notebook reports the same precision and recall at both "
        "the default 0.50 threshold and the Youden cutoff of 0.520."
    )

    result_col1, result_col2 = st.columns(2)

    result_col1.metric("Test Precision", "86.21%")
    result_col2.metric("Test Recall", "89.29%")

    test_results = pd.DataFrame({
        "Metric": ["Precision", "Recall"],
        "Score (%)": [86.21, 89.29],
    })

    st.bar_chart(
        test_results.set_index("Metric"),
        y="Score (%)",
        y_label="Percentage (%)",
    )

    st.dataframe(
        pd.DataFrame({
            "Threshold": ["0.50 (Default)", "0.520 (Youden cutoff)"],
            "Precision": ["86.21%", "86.21%"],
            "Recall": ["89.29%", "89.29%"],
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "The notebook's test-set ROC curves cover Logistic Regression, "
        "SVM, Random Forest, and Extra Trees. Numerical ROC-AUC values "
        "from those curves are not available here."
    )

    st.divider()

    st.info(
        "Research note: Model performance metrics describe behaviour "
        "on the evaluated dataset. They do not establish clinical "
        "diagnostic accuracy or replace medical evaluation."
    )




def show_dataset():

    st.title("Dataset Overview")
    st.write(
        "Explore the cardiovascular dataset used in the "
        "machine learning pipeline."
    )

    # Resolve dataset path relative to the project root
    project_root = Path(__file__).resolve().parent.parent
    dataset_path = project_root / "ml" / "data" / "heart_cleaned.csv"

    # Check whether the dataset exists
    if not dataset_path.exists():
        st.error("Dataset file not found.")
        st.code(str(dataset_path))
        st.info("Check the dataset location in your project.")
        return

    try:
        df = pd.read_csv(dataset_path)

        # Dataset summary
        st.subheader("Dataset Summary")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Records", df.shape[0])

        with col2:
            st.metric("Total Features", df.shape[1])

        with col3:
            st.metric(
                "Missing Values",
                int(df.isnull().sum().sum())
            )

        # Dataset preview
        st.subheader("Dataset Preview")
        st.dataframe(df.head(20), use_container_width=True)

        # Statistical information
        st.subheader("Statistical Description")
        st.dataframe(
            df.describe().T,
            use_container_width=True
        )

        # Missing value analysis
        st.subheader("Missing Value Analysis")

        missing = df.isnull().sum()
        missing = missing[missing > 0]

        if missing.empty:
            st.success("No missing values found.")
        else:
            st.dataframe(
                missing.rename("Missing Count"),
                use_container_width=True
            )

        # Feature selection and distribution
        st.subheader("Feature Distribution")

        selected_column = st.selectbox(
            "Select a feature",
            df.select_dtypes(include="number").columns
        )

        st.bar_chart(df[selected_column].value_counts().sort_index())

    except Exception as error:
        st.error(f"Unable to load dataset: {error}")


# ----------------------------------
# PREDICTION HISTORY
# ----------------------------------

def show_prediction_history():

    st.title("📜 Prediction History")
    st.write("View your previously submitted cardiovascular risk predictions.")

    token = st.session_state.token

    if st.button("🔄 Refresh History"):
        st.rerun()

    try:
        response = get_prediction_history(
            token,
            page=1,
            limit=50
        )


        payload = response.get("data", {})

        # Handle different possible response structures
        if isinstance(payload, list):
            records = payload

        elif isinstance(payload, dict):
            records = (
                payload.get("predictions")
                or payload.get("history")
                or payload.get("items")
                or payload.get("records")
                or []
            )

            if not records and "id" in payload:
                records = [payload]

        else:
            records = []

        if not records:
            st.info("No prediction history found.")
            return

        st.subheader("Your Predictions")

        # Prepare records for display
        display_records = []

        for record in records:

            probability = record.get("probability")

            risk_percentage = record.get("riskPercentage")

            if risk_percentage is None and probability is not None:
                risk_percentage = float(probability) * 100

            display_records.append({
                "Prediction ID": record.get("id"),
                "Risk Level": record.get("riskLevel", "N/A"),
                "Risk (%)": (
                    round(float(risk_percentage), 2)
                    if risk_percentage is not None
                    else None
                ),
                "Model Version": record.get("modelVersion", "N/A"),
                "Created At": record.get("createdAt", "N/A")
            })

        df = pd.DataFrame(display_records)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Summary metrics
        st.subheader("History Summary")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Predictions Loaded", len(records))

        with col2:
            risk_count = sum(
                1 for r in records
                if str(r.get("riskLevel", "")).upper() == "HIGH"
            )

            st.metric("High-Risk Results", risk_count)

        # Individual prediction details
        st.divider()
        st.subheader("View Prediction Details")

        prediction_ids = [
            r.get("id") for r in records
            if r.get("id") is not None
        ]

        if prediction_ids:

            selected_id = st.selectbox(
                "Select a prediction",
                prediction_ids
            )

            if st.button("View Details"):

                try:
                    details_response = get_prediction_details(
                        selected_id,
                        token
                    )

                    details = details_response.get(
                        "data",
                        details_response
                    )

                    st.json(details)

                except APIError as error:
                    st.error(str(error))

    except APIError as error:
        st.error(f"Unable to load prediction history: {error}")



# ----------------------------------
# PAGE ROUTING
# ----------------------------------

if page == "🏠 Dashboard":
    show_dashboard()

elif page == "🫀 Prediction":
    show_prediction()

elif page == "🧠 Explainability":
    show_explainability()

elif page == "📊 Model Comparison":
    show_model_comparison()

elif page == "📁 About Dataset":
    show_dataset()

elif page == "📜 Prediction History":
    show_prediction_history()


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()
st.markdown(
    '<div class="footer">CardioXAI | Academic Research Project | 2026</div>',
    unsafe_allow_html=True,
)