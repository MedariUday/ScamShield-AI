"""
Exploratory Data Analysis (EDA) module for ScamShield AI datasets.
Computes class distributions, token length statistics, category counts,
and URL feature summaries, saving results to evaluation/eda_report.json.
"""

import json
from pathlib import Path

import pandas as pd

from machine_learning.preprocessing.text_preprocessor import preprocess_text
from machine_learning.preprocessing.url_feature_extractor import extract_url_features

ML_ROOT = Path(__file__).resolve().parent.parent
DATASETS_DIR = ML_ROOT / "datasets"
EVAL_DIR = ML_ROOT / "evaluation"


def run_eda() -> dict:
    """Perform EDA on both message and URL datasets and persist report."""
    msg_df = pd.read_csv(DATASETS_DIR / "messages_dataset.csv")
    url_df = pd.read_csv(DATASETS_DIR / "urls_dataset.csv")

    msg_df["char_len"] = msg_df["text"].astype(str).str.len()
    msg_df["word_count"] = msg_df["text"].astype(str).str.split().str.len()
    msg_df["cleaned_word_count"] = msg_df["text"].astype(str).apply(
        lambda t: len(preprocess_text(t).split())
    )

    url_features = [extract_url_features(u)[0] for u in url_df["url"].astype(str)]
    url_feat_df = pd.DataFrame(url_features)
    url_feat_df["label"] = url_df["label"].values

    report = {
        "dataset_notice": (
            "Curated demonstration corpus for B.Tech major project evaluation. "
            "Metrics reflect performance on this dataset and should be validated on "
            "external production datasets prior to real-world deployment."
        ),
        "messages_dataset": {
            "total_samples": int(len(msg_df)),
            "missing_values": int(msg_df.isna().sum().sum()),
            "class_distribution": {
                "legitimate_0": int((msg_df["label"] == 0).sum()),
                "scam_1": int((msg_df["label"] == 1).sum()),
            },
            "category_distribution": {
                str(k): int(v) for k, v in msg_df["category"].value_counts().items()
            },
            "avg_char_length_by_class": {
                "legitimate": round(float(msg_df[msg_df["label"] == 0]["char_len"].mean()), 2),
                "scam": round(float(msg_df[msg_df["label"] == 1]["char_len"].mean()), 2),
            },
            "avg_word_count_by_class": {
                "legitimate": round(float(msg_df[msg_df["label"] == 0]["word_count"].mean()), 2),
                "scam": round(float(msg_df[msg_df["label"] == 1]["word_count"].mean()), 2),
            },
        },
        "urls_dataset": {
            "total_samples": int(len(url_df)),
            "missing_values": int(url_df.isna().sum().sum()),
            "class_distribution": {
                "benign_0": int((url_df["label"] == 0).sum()),
                "malicious_1": int((url_df["label"] == 1).sum()),
            },
            "feature_means_by_class": {
                "benign": {
                    k: round(float(v), 3)
                    for k, v in url_feat_df[url_feat_df["label"] == 0]
                    .drop(columns=["label"])
                    .mean()
                    .items()
                },
                "malicious": {
                    k: round(float(v), 3)
                    for k, v in url_feat_df[url_feat_df["label"] == 1]
                    .drop(columns=["label"])
                    .mean()
                    .items()
                },
            },
        },
    }

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    with (EVAL_DIR / "eda_report.json").open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return report


if __name__ == "__main__":
    res = run_eda()
    print(json.dumps(res, indent=2))
