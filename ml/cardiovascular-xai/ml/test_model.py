import pandas as pd
import joblib

# Load the trained model
bundle = joblib.load(r"C:\Users\rivle\OneDrive\Desktop\cardiovascular-xai\ml\models\heart_model.pkl")

pipeline = bundle["pipeline"]
threshold = bundle["calibrated_threshold"]
features = bundle["feature_names"]

print("FEATURES REQUIRED BY MODEL:")
print(features)

print("CALIBRATED THRESHOLD:")
print(threshold)

# Load dataset
df = pd.read_csv(r"C:\Users\rivle\OneDrive\Desktop\cardiovascular-xai\ml\data\heart_cleaned.csv")

# Create the three additional features
df["rate_pressure_product"] = df["trestbps"] * df["thalach"]
df["age_chol_ratio"] = df["chol"] / (df["age"] + 1)
df["ischemic_index"] = df["oldpeak"] * df["exang"]

print("\nUNIQUE VALUES IN CATEGORICAL FEATURES:")

categorical_features = [
    "sex",
    "cp",
    "fbs",
    "restecg",
    "exang",
    "slope",
    "ca",
    "thal"
]

for feature in categorical_features:
    print(feature, ":", sorted(df[feature].dropna().unique().tolist()))

# Select one sample
sample = df[features].iloc[[0]]

# Make prediction
probability = pipeline.predict_proba(sample)[0][1]
prediction = int(probability >= threshold)

print("Model loaded successfully!")
print("Features expected:", len(features))
print("Probability:", round(probability * 100, 2), "%")
print("Classification:", prediction)