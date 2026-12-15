"""
Message & Email Phishing Classifier Training Pipeline for ScamShield AI.

Trains and evaluates:
1. Logistic Regression (primary production model - well-calibrated probabilities)
2. Multinomial Naive Bayes (baseline comparison model)
3. Linear Support Vector Machine with Platt calibration (comparison model)
4. Multi-class Scam Category Classifier (Logistic Regression on scam messages)

Serializes trained models and TF-IDF vectorizers via joblib and writes actual
held-out test evaluation metrics to machine_learning/evaluation/.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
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
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

# Allow direct script execution from any working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.preprocessing.text_preprocessor import preprocess_text
from machine_learning.training.dataset_builder import build_messages_dataset

ML_ROOT = Path(__file__).resolve().parent
DATASETS_DIR = ML_ROOT / "datasets"
MODELS_DIR = ML_ROOT / "models"
EVAL_DIR = ML_ROOT / "evaluation"


def evaluate_binary_model(name: str, model, X_test, y_test) -> dict:
    """Compute real test metrics for a binary scam classifier."""
    y_pred = model.predict(X_test)
    if hasattr(model, "predict_proba"):
        y_prob = model.predict_proba(X_test)[:, 1]
        roc_auc = round(float(roc_auc_score(y_test, y_prob)), 4)
    else:
        roc_auc = None

    cm = confusion_matrix(y_test, y_pred).tolist()
    return {
        "model_name": name,
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": roc_auc,
        "confusion_matrix": {
            "labels": ["Legitimate (0)", "Scam (1)"],
            "matrix": cm,
        },
        "classification_report": classification_report(
            y_test, y_pred, target_names=["Legitimate", "Scam"], output_dict=True
        ),
    }


def train_message_models() -> dict:
    """Run full message dataset loading, preprocessing, training, evaluation, and serialization."""
    dataset_path = DATASETS_DIR / "messages_dataset.csv"
    if not dataset_path.exists():
        build_messages_dataset(dataset_path)

    df = pd.read_csv(dataset_path).dropna(subset=["text", "label"]).drop_duplicates(subset=["text"])
    df["clean_text"] = df["text"].astype(str).apply(preprocess_text)

    X_train_text, X_test_text, y_train, y_test = train_test_split(
        df["clean_text"],
        df["label"].astype(int),
        test_size=0.20,
        random_state=42,
        stratify=df["label"].astype(int),
    )

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=6000,
        min_df=2,
        sublinear_tf=True,
    )
    X_train_tfidf = vectorizer.fit_transform(X_train_text)
    X_test_tfidf = vectorizer.transform(X_test_text)

    # 1. Logistic Regression (Primary Model)
    lr_model = LogisticRegression(
        C=2.0,
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )
    lr_model.fit(X_train_tfidf, y_train)
    lr_metrics = evaluate_binary_model("Logistic Regression", lr_model, X_test_tfidf, y_test)

    # 5-fold stratified CV on training split for Logistic Regression
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_f1 = cross_val_score(lr_model, X_train_tfidf, y_train, cv=cv, scoring="f1")
    lr_metrics["cv_5fold_f1_mean"] = round(float(cv_f1.mean()), 4)
    lr_metrics["cv_5fold_f1_std"] = round(float(cv_f1.std()), 4)

    # 2. Multinomial Naive Bayes (Baseline)
    nb_model = MultinomialNB(alpha=0.5)
    nb_model.fit(X_train_tfidf, y_train)
    nb_metrics = evaluate_binary_model("Multinomial Naive Bayes (Baseline)", nb_model, X_test_tfidf, y_test)

    # 3. Support Vector Machine (Calibrated LinearSVC comparison)
    svm_base = LinearSVC(C=1.0, class_weight="balanced", random_state=42)
    svm_model = CalibratedClassifierCV(svm_base, cv=3)
    svm_model.fit(X_train_tfidf, y_train)
    svm_metrics = evaluate_binary_model("Support Vector Machine (Calibrated LinearSVC)", svm_model, X_test_tfidf, y_test)

    # 4. Scam Category Multi-class Classifier (trained on scam subset)
    scam_df = df[df["label"] == 1].copy()
    cat_X_train, cat_X_test, cat_y_train, cat_y_test = train_test_split(
        scam_df["clean_text"],
        scam_df["category"].astype(str),
        test_size=0.20,
        random_state=42,
        stratify=scam_df["category"].astype(str),
    )
    cat_vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=4000, sublinear_tf=True)
    cat_X_train_vec = cat_vectorizer.fit_transform(cat_X_train)
    cat_X_test_vec = cat_vectorizer.transform(cat_X_test)

    cat_model = LogisticRegression(C=3.0, max_iter=1000, random_state=42)
    cat_model.fit(cat_X_train_vec, cat_y_train)
    cat_preds = cat_model.predict(cat_X_test_vec)
    cat_metrics = {
        "model_name": "Scam Category Classifier (Logistic Regression)",
        "num_categories": int(scam_df["category"].nunique()),
        "categories": sorted(scam_df["category"].unique().tolist()),
        "accuracy": round(float(accuracy_score(cat_y_test, cat_preds)), 4),
        "macro_f1": round(float(f1_score(cat_y_test, cat_preds, average="macro", zero_division=0)), 4),
    }

    # Save serialized models and vectorizers
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, MODELS_DIR / "message_tfidf_vectorizer.joblib")
    joblib.dump(lr_model, MODELS_DIR / "message_lr_model.joblib")
    joblib.dump(nb_model, MODELS_DIR / "message_nb_baseline.joblib")
    joblib.dump(svm_model, MODELS_DIR / "message_svm_model.joblib")
    joblib.dump(cat_vectorizer, MODELS_DIR / "category_tfidf_vectorizer.joblib")
    joblib.dump(cat_model, MODELS_DIR / "category_lr_model.joblib")

    evaluation_summary = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": {
            "source": str(dataset_path.name),
            "type": "Curated academic demonstration dataset (Indian & global scam corpus)",
            "total_samples": int(len(df)),
            "train_samples": int(len(X_train_text)),
            "test_samples": int(len(X_test_text)),
            "vocabulary_size": int(len(vectorizer.vocabulary_)),
            "limitation_note": (
                "Metrics are computed on a held-out 20% stratified split of the curated "
                "demonstration corpus. Real-world production accuracy requires continual "
                "retraining on large, live threat feeds."
            ),
        },
        "primary_model": "Logistic Regression",
        "models": {
            "logistic_regression": lr_metrics,
            "naive_bayes_baseline": nb_metrics,
            "svm_comparison": svm_metrics,
        },
        "category_classifier": cat_metrics,
    }

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    eval_path = EVAL_DIR / "message_model_evaluation.json"
    with eval_path.open("w", encoding="utf-8") as f:
        json.dump(evaluation_summary, f, indent=2)

    print("=== Message Classification Model Evaluation ===")
    for key, m in evaluation_summary["models"].items():
        print(
            f"- {m['model_name']}: "
            f"Acc={m['accuracy']:.4f}, Prec={m['precision']:.4f}, "
            f"Rec={m['recall']:.4f}, F1={m['f1_score']:.4f}, AUC={m['roc_auc']}"
        )
    print(
        f"- {cat_metrics['model_name']}: "
        f"Acc={cat_metrics['accuracy']:.4f}, Macro-F1={cat_metrics['macro_f1']:.4f}"
    )
    print(f"Models saved to {MODELS_DIR}")
    print(f"Evaluation report saved to {eval_path}")
    return evaluation_summary


if __name__ == "__main__":
    train_message_models()
