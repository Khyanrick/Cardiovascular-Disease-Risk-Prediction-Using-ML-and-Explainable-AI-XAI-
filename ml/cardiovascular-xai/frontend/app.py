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
    st.write("Understand how machine learning models arrive at their predictions.")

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
        "Compare the performance of the machine learning "
        "algorithms used in this research."
    )

    st.markdown("### Planned evaluation metrics")

    c1, c2, c3 = st.columns(3)
    c1.metric("Accuracy", "Pending")
    c2.metric("Precision", "Pending")
    c3.metric("Recall", "Pending")

    c1, c2, _ = st.columns(3)
    c1.metric("F1-Score", "Pending")
    c2.metric("ROC-AUC", "Pending")

    st.info(
        "Actual performance results will be displayed "
        "after model training and evaluation."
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