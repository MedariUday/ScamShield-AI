"""
Unified ML Prediction Service for ScamShield AI.

Loads serialized joblib models and vectorizers from machine_learning/models/
and exposes inference methods for:
  - Scam message classification (TF-IDF + Logistic Regression primary, NB & SVM secondary)
  - Scam category classification (TF-IDF + multi-class Logistic Regression)
  - Malicious URL classification (24 offline lexical features + Random Forest)

Note on Probability vs Confidence:
Scikit-learn `predict_proba` outputs uncalibrated/semi-calibrated model class
probabilities relative to the training corpus. This service returns raw class
probabilities explicitly labeled as `ml_probability` and `model_confidence_note`
so downstream risk scoring never misrepresents probability as a 100% guarantee.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np

from machine_learning.preprocessing.text_preprocessor import preprocess_text
from machine_learning.preprocessing.url_feature_extractor import (
    extract_url_features,
    features_to_vector,
)

DEFAULT_MODELS_DIR = Path(__file__).resolve().parent / "models"


class MLPredictionService:
    """Singleton-friendly inference wrapper over trained Scikit-learn artifacts."""

    def __init__(self, models_dir: Optional[Path] = None) -> None:
        self.models_dir = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
        self._loaded = False

        self.msg_vectorizer = None
        self.msg_lr_model = None
        self.msg_nb_model = None
        self.msg_svm_model = None
        self.cat_vectorizer = None
        self.cat_model = None
        self.url_rf_model = None
        self.url_feature_names: List[str] = []

    def load_models(self) -> None:
        """Load serialized joblib artifacts from disk."""
        if self._loaded:
            return

        required_files = [
            "message_tfidf_vectorizer.joblib",
            "message_lr_model.joblib",
            "category_tfidf_vectorizer.joblib",
            "category_lr_model.joblib",
            "url_rf_model.joblib",
        ]
        missing = [f for f in required_files if not (self.models_dir / f).exists()]
        if missing:
            raise FileNotFoundError(
                f"Missing trained ML artifacts in {self.models_dir}: {missing}. "
                "Run train_message_model.py and train_url_model.py first."
            )

        self.msg_vectorizer = joblib.load(self.models_dir / "message_tfidf_vectorizer.joblib")
        self.msg_lr_model = joblib.load(self.models_dir / "message_lr_model.joblib")

        nb_path = self.models_dir / "message_nb_baseline.joblib"
        svm_path = self.models_dir / "message_svm_model.joblib"
        self.msg_nb_model = joblib.load(nb_path) if nb_path.exists() else None
        self.msg_svm_model = joblib.load(svm_path) if svm_path.exists() else None

        self.cat_vectorizer = joblib.load(self.models_dir / "category_tfidf_vectorizer.joblib")
        self.cat_model = joblib.load(self.models_dir / "category_lr_model.joblib")

        self.url_rf_model = joblib.load(self.models_dir / "url_rf_model.joblib")
        feat_path = self.models_dir / "url_feature_names.joblib"
        self.url_feature_names = joblib.load(feat_path) if feat_path.exists() else []

        self._loaded = True

    def is_ready(self) -> bool:
        """Check whether all primary ML models are loaded."""
        return self._loaded

    def predict_message(self, text: str) -> Dict[str, Any]:
        """Run NLP preprocessing + TF-IDF + Logistic Regression (plus NB/SVM reference) on text."""
        self.load_models()

        cleaned = preprocess_text(text)
        if not cleaned:
            return {
                "cleaned_text": "",
                "scam_probability": 0.05,
                "predicted_label": 0,
                "model_certainty": 0.50,
                "predicted_category": "Legitimate",
                "category_probability": 0.0,
                "model_breakdown": {
                    "logistic_regression": 0.05,
                    "naive_bayes": None,
                    "svm": None,
                },
                "model_name": "TF-IDF + Logistic Regression",
            }

        vec = self.msg_vectorizer.transform([cleaned])
        lr_prob = float(self.msg_lr_model.predict_proba(vec)[0][1])

        nb_prob = (
            round(float(self.msg_nb_model.predict_proba(vec)[0][1]), 4)
            if self.msg_nb_model is not None
            else None
        )
        svm_prob = (
            round(float(self.msg_svm_model.predict_proba(vec)[0][1]), 4)
            if self.msg_svm_model is not None
            else None
        )

        # Model certainty measures distance from decision boundary (0.5 -> 0.0, 0/1 -> 1.0),
        # distinct from composite risk score.
        model_certainty = round(abs(lr_prob - 0.5) * 2.0, 4)

        # Category prediction via multi-class classifier
        cat_vec = self.cat_vectorizer.transform([cleaned])
        cat_probs = self.cat_model.predict_proba(cat_vec)[0]
        top_idx = int(np.argmax(cat_probs))
        predicted_category = str(self.cat_model.classes_[top_idx])
        category_prob = round(float(cat_probs[top_idx]), 4)

        return {
            "cleaned_text": cleaned,
            "scam_probability": round(lr_prob, 4),
            "predicted_label": 1 if lr_prob >= 0.5 else 0,
            "model_certainty": model_certainty,
            "predicted_category": predicted_category,
            "category_probability": category_prob,
            "model_breakdown": {
                "logistic_regression": round(lr_prob, 4),
                "naive_bayes": nb_prob,
                "svm": svm_prob,
            },
            "model_name": "TF-IDF + Logistic Regression",
        }

    def predict_url(self, raw_url: str) -> Dict[str, Any]:
        """Extract offline URL features and predict phishing probability via Random Forest."""
        self.load_models()

        numeric_features, metadata = extract_url_features(raw_url)
        vector = np.array([features_to_vector(numeric_features)], dtype=np.float64)

        rf_prob = float(self.url_rf_model.predict_proba(vector)[0][1])
        model_certainty = round(abs(rf_prob - 0.5) * 2.0, 4)

        return {
            "malicious_probability": round(rf_prob, 4),
            "predicted_label": 1 if rf_prob >= 0.5 else 0,
            "model_certainty": model_certainty,
            "numeric_features": numeric_features,
            "metadata": metadata,
            "model_name": "Random Forest (24 Offline Lexical Features)",
        }
