"""
train.py
========
Train and evaluate the toxic-comment classification model.

Models trained
    - Logistic Regression  (primary)
    - Multinomial Naive Bayes  (comparison)

The better model is saved to  saved_model/ .
"""

import os
import sys
import json

import numpy as np
import pandas as pd
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)

# ── Fix Python path ──
PROJECT_ROOT = os.environ.get(
    "TOXIC_PROJECT_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from model.preprocess import preprocess_text

# ──── rest of the file stays EXACTLY the same ────
# (everything from the train_model() function onward is unchanged)

# ─────────────────────────────────────────────
#  MAIN TRAINING FUNCTION
# ─────────────────────────────────────────────
def train_model(dataset_path=None, model_dir=None):
    """
    End-to-end training pipeline.

    Returns
    -------
    dict  – evaluation metrics for both models
    """

    # ── defaults ──
    if dataset_path is None:
        dataset_path = os.path.join(PROJECT_ROOT, "data", "dataset.csv")
    if model_dir is None:
        model_dir = os.path.join(PROJECT_ROOT, "saved_model")
    os.makedirs(model_dir, exist_ok=True)

    # ══════════════════════════════════════════
    # 1.  LOAD DATA
    # ══════════════════════════════════════════
    print("\n" + "=" * 60)
    print("   TOXIC COMMENT CLASSIFIER — TRAINING")
    print("=" * 60)

    df = pd.read_csv(dataset_path)
    print(f"\n📂 Loaded {len(df)} samples from {dataset_path}")
    print(f"   Category distribution:\n{df['category'].value_counts().to_string()}")

    # ══════════════════════════════════════════
    # 2.  PREPROCESS
    # ══════════════════════════════════════════
    print("\n⚙️  Preprocessing text …")
    df["clean_text"] = df["comment_text"].apply(preprocess_text)

    # Create binary label  (0 = non_toxic, 1 = toxic)
    df["is_toxic"] = (df["category"] != "non_toxic").astype(int)

    X = df["clean_text"]
    y_category = df["category"]        # multi-class
    y_binary   = df["is_toxic"]        # binary

    # ══════════════════════════════════════════
    # 3.  TRAIN / TEST SPLIT  (stratified)
    # ══════════════════════════════════════════
    X_train, X_test, y_cat_train, y_cat_test, y_bin_train, y_bin_test = \
        train_test_split(
            X, y_category, y_binary,
            test_size=0.20,
            random_state=42,
            stratify=y_category,
        )

    print(f"\n📊 Train size : {len(X_train)}")
    print(f"   Test  size : {len(X_test)}")

    # ══════════════════════════════════════════
    # 4.  TF-IDF VECTORIZATION
    # ══════════════════════════════════════════
    print("\n🔤 Building TF-IDF features …")
    tfidf = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95,
        sublinear_tf=True,
    )

    X_train_vec = tfidf.fit_transform(X_train)
    X_test_vec  = tfidf.transform(X_test)
    print(f"   Vocabulary size : {len(tfidf.vocabulary_)}")

    # ══════════════════════════════════════════
    # 5.  TRAIN — LOGISTIC REGRESSION (multi-class)
    # ══════════════════════════════════════════
    print("\n🤖 Training Logistic Regression …")
    lr = LogisticRegression(
        C=1.0,
        max_iter=1000,
        random_state=42,
        multi_class="multinomial",
        solver="lbfgs",
    )
    lr.fit(X_train_vec, y_cat_train)
    lr_preds = lr.predict(X_test_vec)

    lr_metrics = _evaluate("Logistic Regression", y_cat_test, lr_preds)

    # ══════════════════════════════════════════
    # 6.  TRAIN — NAIVE BAYES (multi-class)
    # ══════════════════════════════════════════
    print("\n🤖 Training Multinomial Naive Bayes …")
    nb = MultinomialNB(alpha=1.0)
    nb.fit(X_train_vec, y_cat_train)
    nb_preds = nb.predict(X_test_vec)

    nb_metrics = _evaluate("Naive Bayes", y_cat_test, nb_preds)

    # ══════════════════════════════════════════
    # 7.  CROSS-VALIDATION (on full data)
    # ══════════════════════════════════════════
    print("\n🔁 Cross-validation (5-fold) …")
    X_full_vec = tfidf.transform(X)
    lr_cv = cross_val_score(lr, X_full_vec, y_category, cv=5, scoring="accuracy")
    nb_cv = cross_val_score(nb, X_full_vec, y_category, cv=5, scoring="accuracy")
    print(f"   LR  mean CV accuracy : {lr_cv.mean():.4f} ± {lr_cv.std():.4f}")
    print(f"   NB  mean CV accuracy : {nb_cv.mean():.4f} ± {nb_cv.std():.4f}")

    # ══════════════════════════════════════════
    # 8.  SELECT & SAVE BEST MODEL
    # ══════════════════════════════════════════
    if lr_metrics["accuracy"] >= nb_metrics["accuracy"]:
        best_name, best_model = "Logistic Regression", lr
        best_metrics = lr_metrics
    else:
        best_name, best_model = "Naive Bayes", nb
        best_metrics = nb_metrics

    print(f"\n🏆 Best model: {best_name}  (accuracy {best_metrics['accuracy']:.4f})")

    # save model + vectorizer
    joblib.dump(best_model, os.path.join(model_dir, "model.joblib"))
    joblib.dump(tfidf,       os.path.join(model_dir, "tfidf_vectorizer.joblib"))

    # save metrics JSON
    results = {
        "best_model": best_name,
        "logistic_regression": lr_metrics,
        "naive_bayes": nb_metrics,
        "lr_cv_mean": float(lr_cv.mean()),
        "nb_cv_mean": float(nb_cv.mean()),
        "dataset_size": len(df),
        "train_size": len(X_train),
        "test_size": len(X_test),
        "vocab_size": len(tfidf.vocabulary_),
    }
    with open(os.path.join(model_dir, "metrics.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n💾 Model saved to {model_dir}/")
    print("   • model.joblib")
    print("   • tfidf_vectorizer.joblib")
    print("   • metrics.json")

    return results


# ─────────────────────────────────────────────
#  EVALUATION HELPER
# ─────────────────────────────────────────────
def _evaluate(name, y_true, y_pred):
    """Print and return classification metrics."""

    acc  = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="weighted", zero_division=0)
    rec  = recall_score(y_true, y_pred, average="weighted", zero_division=0)
    f1   = f1_score(y_true, y_pred, average="weighted", zero_division=0)

    print(f"\n{'─' * 50}")
    print(f"  📈 {name} — Results")
    print(f"{'─' * 50}")
    print(f"  Accuracy  : {acc:.4f}")
    print(f"  Precision : {prec:.4f}")
    print(f"  Recall    : {rec:.4f}")
    print(f"  F1-Score  : {f1:.4f}")
    print(f"\n  Classification Report:\n")
    print(classification_report(y_true, y_pred, zero_division=0))

    return {
        "accuracy":  round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall":    round(float(rec), 4),
        "f1_score":  round(float(f1), 4),
    }


# ── standalone execution ──
if __name__ == "__main__":
    train_model()