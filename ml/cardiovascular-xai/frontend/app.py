import streamlit as st
import pandas as pd 
from prediction import show_prediction 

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
# SIDEBAR NAVIGATION
# ----------------------------------

PAGES = [
    "🏠 Dashboard",
    "🫀 Prediction",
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


def show_dataset() -> None:
    st.title("📁 About the Dataset")

    df = pd.read_csv(r"C:\Users\rivle\OneDrive\Desktop\cardiovascular-xai\ml\data\heart_cleaned.csv")

    st.write("Dataset Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Records", df.shape[0])
    c2.metric("Total Columns", df.shape[1])
    c3.metric("Missing Values", int(df.isnull().sum().sum()))

    st.divider()

    st.subheader("Dataset Preview")
    st.dataframe(df, use_container_width=True)

    st.divider()

    st.subheader("Feature Information")
    st.write(list(df.columns))

    st.divider()

    st.subheader("Statistical Summary")
    st.dataframe(df.describe(), use_container_width=True)

    st.divider()

    st.subheader("Target Distribution")
    st.bar_chart(df["target"].value_counts())

    st.markdown("### Dataset information")
    st.write("**Dataset name:** To be confirmed")
    st.write("**Number of records:** To be confirmed")
    st.write("**Number of features:** To be confirmed")
    st.write("**Target variable:** To be confirmed")

    st.divider()
    st.subheader("Data preprocessing")
    st.write(
        "This section will explain the data cleaning, "
        "missing-value handling, encoding and scaling "
        "methods used in the project."
    )

    st.info(
        "Dataset details will be updated after the group "
        "finalizes the dataset."
    )


ROUTES = {
    "🏠 Dashboard": show_dashboard,
    "🫀 Prediction": show_prediction,
    "🧠 Explainability": show_explainability,
    "📊 Model Comparison": show_model_comparison,
    "📁 About Dataset": show_dataset,
}

ROUTES[page]()


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()
st.markdown(
    '<div class="footer">CardioXAI | Academic Research Project | 2026</div>',
    unsafe_allow_html=True,
)