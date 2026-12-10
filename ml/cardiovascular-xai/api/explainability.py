
import numpy as np
import pandas as pd
import shap

from lime.lime_tabular import LimeTabularExplainer


class ExplainabilityEngine:

    def __init__(self, pipeline, feature_names, dataset_path):

        self.pipeline = pipeline
        self.feature_names = list(feature_names)

        # Extract fitted components
        self.scaler = pipeline.named_steps["scaler"]
        self.model = pipeline.named_steps["model"]

        # Load reference dataset
        df = pd.read_csv(dataset_path)

        # Recreate the same engineered features
        df["rate_pressure_product"] = (
            df["trestbps"] * df["thalach"]
        )

        df["age_chol_ratio"] = (
            df["chol"] / (df["age"] + 1)
        )

        df["ischemic_index"] = (
            df["oldpeak"] * df["exang"]
        )

        # Preserve exact model feature order
        df = df[self.feature_names].dropna()

        if len(df) == 0:
            raise ValueError("Reference dataset is empty")

        # Use a reproducible reference sample
        self.background = df.sample(
            n=min(100, len(df)),
            random_state=42
        )

        # SHAP operates on the scaled features
        scaled_background = self.scaler.transform(
            self.background
        )

        self.shap_explainer = shap.TreeExplainer(
            self.model,
            data=scaled_background,
            feature_perturbation="interventional"
        )

        # LIME operates on original feature values
        self.lime_explainer = LimeTabularExplainer(
            training_data=self.background.to_numpy(),
            feature_names=self.feature_names,
            class_names=["No Disease", "Disease"],
            mode="classification",
            discretize_continuous=True
        )

        print("SHAP and LIME explainers initialized")

    def _predict_proba(self, values):

        # LIME passes NumPy arrays.
        # Convert them into the format expected by the pipeline.

        frame = pd.DataFrame(
            values,
            columns=self.feature_names
        )

        return self.pipeline.predict_proba(frame)

    def explain(self, input_data):

        # Ensure correct feature order
        input_data = input_data[self.feature_names]

        # -----------------------------
        # SHAP EXPLANATION
        # -----------------------------

        scaled_input = self.scaler.transform(input_data)

        shap_result = self.shap_explainer(scaled_input)

        shap_values = np.asarray(shap_result.values)

        # Binary classification: select class 1
        if shap_values.ndim == 3:
            contributions = shap_values[0, :, 1]
        else:
            contributions = shap_values[0]

        shap_explanation = [
            {
                "feature": feature,
                "value": float(input_data.iloc[0][feature]),
                "contribution": float(contribution)
            }
            for feature, contribution in zip(
                self.feature_names,
                contributions
            )
        ]

        shap_explanation.sort(
            key=lambda item: abs(item["contribution"]),
            reverse=True
        )

        # -----------------------------
        # LIME EXPLANATION
        # -----------------------------

        lime_result = self.lime_explainer.explain_instance(
            data_row=input_data.iloc[0].to_numpy(dtype=float),
            predict_fn=self._predict_proba,
            num_features=len(self.feature_names),
            num_samples=1000
        )

        lime_explanation = [
            {
                "feature": feature,
                "weight": float(weight)
            }
            for feature, weight in lime_result.as_list()
        ]

        return {
            "shap": {
                "method": "TreeExplainer",
                "explanations": shap_explanation
            },
            "lime": {
                "method": "LimeTabularExplainer",
                "explanations": lime_explanation
            }
        }
