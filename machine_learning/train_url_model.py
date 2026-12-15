"""
Malicious URL Classifier Training Pipeline for ScamShield AI.

Extracts 24 offline lexical & structural URL features (never visits URLs) and trains:
1. Random Forest Classifier (primary URL model)
2. Logistic Regression with StandardScaler (baseline comparison)
3. Support Vector Machine RBF (comparison model)

Serializes trained models and writes evaluation metrics + feature importances
to machine_learning/evaluation/url_model_evaluation.json.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.preprocessing.url_feature_extractor import (
    URL_FEATURE_NAMES,
    extract_url_features,
    features_to_vector,
)
from machine_learning.training.dataset_builder import build_urls_dataset

ML_ROOT = Path(__file__).resolve().parent
DATASETS_DIR = ML_ROOT / "datasets"
MODELS_DIR = ML_ROOT / "models"
EVAL_DIR = ML_ROOT / "evaluation"


def evaluate_url_model(name: str, model, X_test, y_test) -> dict:
    """Compute held-out test metrics for a URL classification model."""
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred).tolist()
    return {
        "model_name": name,
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix": {
            "labels": ["Benign (0)", "Malicious/Phishing (1)"],
            "matrix": cm,
        },
        "classification_report": classification_report(
            y_test, y_pred, target_names=["Benign", "Malicious"], output_dict=True
        ),
    }


def train_url_models() -> dict:
    """Build URL feature matrix offline, train Random Forest + baselines, evaluate, and save."""
    dataset_path = DATASETS_DIR / "urls_dataset.csv"
    if not dataset_path.exists():
        build_urls_dataset(dataset_path)

    df = pd.read_csv(dataset_path).dropna(subset=["url", "label"]).drop_duplicates(subset=["url"])

    feature_vectors = [
        features_to_vector(extract_url_features(u)[0]) for u in df["url"].astype(str)
    ]
    X = np.array(feature_vectors, dtype=np.float64)
    y = df["label"].astype(int).values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # 1. Random Forest Classifier (Primary Model)
    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=14,
        min_samples_split=3,
        class_weight="balanced",
        random_state=42,
    )
    rf_model.fit(X_train, y_train)
    rf_metrics = evaluate_url_model("Random Forest Classifier", rf_model, X_test, y_test)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_f1 = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="f1")
    rf_metrics["cv_5fold_f1_mean"] = round(float(cv_f1.mean()), 4)
    rf_metrics["cv_5fold_f1_std"] = round(float(cv_f1.std()), 4)

    # Feature importance ranking
    importances = sorted(
        zip(URL_FEATURE_NAMES, rf_model.feature_importances_),
        key=lambda x: x[1],
        reverse=True,
    )
    rf_metrics["top_feature_importances"] = [
        {"feature": feat, "importance": round(float(imp), 4)} for feat, imp in importances[:10]
    ]

    # 2. Logistic Regression Baseline
    lr_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42)),
    ])
    lr_pipe.fit(X_train, y_train)
    lr_metrics = evaluate_url_model("Logistic Regression (Baseline)", lr_pipe, X_test, y_test)

    # 3. SVM Comparison Model
    svm_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", SVC(kernel="rbf", probability=True, random_state=42)),
    ])
    svm_pipe.fit(X_train, y_train)
    svm_metrics = evaluate_url_model("Support Vector Machine (RBF SVC)", svm_pipe, X_test, y_test)

    # Serialize models & feature list
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(rf_model, MODELS_DIR / "url_rf_model.joblib")
    joblib.dump(lr_pipe, MODELS_DIR / "url_lr_baseline.joblib")
    joblib.dump(svm_pipe, MODELS_DIR / "url_svm_model.joblib")
    joblib.dump(URL_FEATURE_NAMES, MODELS_DIR / "url_feature_names.joblib")

    evaluation_summary = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "source": str(dataset_path.name),
            "type": "Curated academic demonstration dataset (offline lexical URL features)",
            "total_samples": int(len(df)),
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "num_features": len(URL_FEATURE_NAMES),
            "feature_names": URL_FEATURE_NAMES,
            "limitation_note": (
                "Evaluated strictly on offline lexical/structural URL features from the "
                "curated demonstration corpus. Does not inspect live page HTML or DNS."
            ),
        },
        "primary_model": "Random Forest Classifier",
        "models": {
            "random_forest": rf_metrics,
            "logistic_regression_baseline": lr_metrics,
            "svm_comparison": svm_metrics,
        },
    }

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    eval_path = EVAL_DIR / "url_model_evaluation.json"
    with eval_path.open("w", encoding="utf-8") as f:
        json.dump(evaluation_summary, f, indent=2)

    print("=== Malicious URL Classification Model Evaluation ===")
    for key, m in evaluation_summary["models"].items():
        print(
            f"- {m['model_name']}: "
            f"Acc={m['accuracy']:.4f}, Prec={m['precision']:.4f}, "
            f"Rec={m['recall']:.4f}, F1={m['f1_score']:.4f}, AUC={m['roc_auc']}"
        )
    print(f"Models saved to {MODELS_DIR}")
    print(f"Evaluation report saved to {eval_path}")
    return evaluation_summary


if __name__ == "__main__":
    train_url_models()
