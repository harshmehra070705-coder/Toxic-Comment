"""
predict.py
==========
Inference wrapper that loads the saved model and exposes
a simple  predict(text) → dict  interface.
"""

import os
import sys
import joblib
import numpy as np

# ── Fix Python path ──
PROJECT_ROOT = os.environ.get(
    "TOXIC_PROJECT_ROOT",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from model.preprocess import preprocess_text

# ──── rest of the file stays EXACTLY the same ────
# (everything from the ToxicCommentPredictor class onward is unchanged)
from model.preprocess import preprocess_text  # noqa: E402


class ToxicCommentPredictor:
    """
    Load saved TF-IDF vectorizer + classifier and predict toxicity.

    Usage
    -----
    >>> predictor = ToxicCommentPredictor()
    >>> result = predictor.predict("You are an idiot!")
    >>> print(result["is_toxic"])   # True
    """

    # ── categories in the training data ──
    TOXIC_CATEGORIES = {"toxic", "abusive", "insult", "hate_speech"}

    def __init__(self, model_dir=None):
        if model_dir is None:
            model_dir = os.path.join(PROJECT_ROOT, "saved_model")

        model_path = os.path.join(model_dir, "model.joblib")
        tfidf_path = os.path.join(model_dir, "tfidf_vectorizer.joblib")

        if not os.path.exists(model_path) or not os.path.exists(tfidf_path):
            raise FileNotFoundError(
                f"Model files not found in {model_dir}. "
                "Run  train.py  first."
            )

        self.model = joblib.load(model_path)
        self.tfidf = joblib.load(tfidf_path)
        self.classes = list(self.model.classes_)
        print(f"✅ Model loaded  (classes: {self.classes})")

    # ──────────────────────────────────────────
    def predict(self, text: str) -> dict:
        """
        Classify a single comment.

        Returns
        -------
        dict with keys:
            is_toxic      : bool
            category      : str   (e.g. "insult", "non_toxic")
            confidence    : float (0-1)
            probabilities : dict  {category: prob}
            clean_text    : str   (preprocessed text)
        """

        clean = preprocess_text(text)

        # edge case – empty after preprocessing
        if not clean.strip():
            return {
                "is_toxic": False,
                "category": "non_toxic",
                "confidence": 1.0,
                "probabilities": {c: 0.0 for c in self.classes},
                "clean_text": clean,
            }

        vec = self.tfidf.transform([clean])
        probs = self.model.predict_proba(vec)[0]
        pred_idx = int(np.argmax(probs))
        category = self.classes[pred_idx]
        confidence = float(probs[pred_idx])

        return {
            "is_toxic": category in self.TOXIC_CATEGORIES,
            "category": category,
            "confidence": round(confidence, 4),
            "probabilities": {
                c: round(float(p), 4)
                for c, p in zip(self.classes, probs)
            },
            "clean_text": clean,
        }


# ── quick demo ──
if __name__ == "__main__":
    predictor = ToxicCommentPredictor()

    samples = [
        "You are such an idiot",
        "Great video, thanks for sharing!",
        "Go back to your country",
        "I hope you have a wonderful day",
        "Shut up you moron",
        "This is a really helpful tutorial",
    ]

    for s in samples:
        r = predictor.predict(s)
        flag = "🚫 TOXIC" if r["is_toxic"] else "✅ SAFE"
        print(f"{flag}  [{r['category']:12s}] ({r['confidence']:.2f})  →  {s}")