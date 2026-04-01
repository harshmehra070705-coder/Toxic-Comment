"""
app.py
======
Flask REST API that serves:
    - the frontend UI  (static HTML / CSS / JS)
    - POST /api/predict   — classify a comment
    - GET  /api/comments  — stored comment history
    - GET  /api/stats     — aggregate statistics
"""

import os
import sys

# ══════════════════════════════════════════════════════════
#  CRITICAL: Ensure project root is on Python path
#  This must happen BEFORE any project imports
# ══════════════════════════════════════════════════════════

# Method 1: Use environment variable set by run.py
PROJECT_ROOT = os.environ.get("TOXIC_PROJECT_ROOT", None)

# Method 2: Calculate from this file's location (fallback)
if PROJECT_ROOT is None:
    # backend/app.py  →  go up one level to get project root
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Add to Python path if not already there
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Debug: print to verify path is correct
print(f"   [app.py] Project root: {PROJECT_ROOT}")
print(f"   [app.py] Python path[0]: {sys.path[0]}")

# Verify the model package is findable
_model_init = os.path.join(PROJECT_ROOT, "model", "__init__.py")
if not os.path.isfile(_model_init):
    print(f"   ⚠️  Creating missing model/__init__.py")
    with open(_model_init, "w") as f:
        f.write("# auto-created\n")

# ──────────────────────────────────────────────
#  NOW we can safely import project modules
# ──────────────────────────────────────────────

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from model.predict import ToxicCommentPredictor
from backend.bad_words_filter import BadWordsFilter
from backend.database import Database

# ── paths ──
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

# ── Flask app ──
app = Flask(__name__)
CORS(app)

# ── singletons (created once at startup) ──
predictor = None
db = Database()


def init_app():
    """Load the ML model. Call once before first request."""
    global predictor
    try:
        predictor = ToxicCommentPredictor()
        print("   ✅ ML model loaded successfully")
    except FileNotFoundError as exc:
        print(f"   ⚠️  {exc}")
        print("   ⚠️  Running with bad-words filter only (no ML)")
        predictor = None


# ──────────────────────────────────────────────
#  FRONTEND  (serve static files)
# ──────────────────────────────────────────────
@app.route("/")
def index():
    """Serve the main HTML page."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:path>")
def static_files(path):
    """Serve CSS / JS / images from the frontend folder."""
    return send_from_directory(FRONTEND_DIR, path)


# ──────────────────────────────────────────────
#  API  POST /api/predict
# ──────────────────────────────────────────────
@app.route("/api/predict", methods=["POST"])
def predict():
    """
    Analyse a comment and return toxicity info.

    Request  JSON:  { "comment": "some text" }
    Response JSON:  {
        "is_toxic": true/false,
        "category": "...",
        "confidence": 0.95,
        "probabilities": {...},
        "message": "...",
        "bad_words_flagged": [...],
        "comment_id": 123
    }
    """

    data = request.get_json(force=True)
    comment = data.get("comment", "").strip()

    # ── validation ──
    if not comment:
        return jsonify({"error": "Comment text is required."}), 400

    if len(comment) > 5000:
        return jsonify({"error": "Comment too long (max 5000 chars)."}), 400

    # ── ML prediction ──
    if predictor is not None:
        ml_result = predictor.predict(comment)
    else:
        # model not loaded — fall back entirely to bad-words filter
        ml_result = {
            "is_toxic": False,
            "category": "non_toxic",
            "confidence": 0.5,
            "probabilities": {},
            "clean_text": comment,
        }

       # ── bad-words fallback filter ──
    bw = BadWordsFilter.check(comment)

    # ── FINAL DECISION: toxic if EITHER method flags it ──
    is_toxic = ml_result["is_toxic"] or bw["flagged"]
    category = ml_result["category"]
    confidence = ml_result["confidence"]

    # If bad-words filter caught something the ML model missed
    if bw["flagged"] and not ml_result["is_toxic"]:
        # Override the ML result
        severity = bw.get("severity", "mild")
        if severity == "extreme":
            category = "abusive"
            confidence = 0.99
        elif severity == "severe":
            category = "abusive"
            confidence = 0.95
        else:
            category = "toxic"
            confidence = 0.90

    # If bad-words filter caught something AND ML also flagged
    elif bw["flagged"] and ml_result["is_toxic"]:
        # Boost confidence
        confidence = min(confidence + 0.1, 1.0)

    # ── message for the UI ──
    if is_toxic:
        message = (
            "⚠️ Comment removed — violates community guidelines "
            f"(detected: {category.replace('_', ' ')})"
        )
    else:
        message = "✅ Comment posted successfully!"

    # ── persist to database ──
    comment_id = db.add_comment(comment, is_toxic, category, confidence)

    return jsonify({
        "is_toxic":          is_toxic,
        "category":          category,
        "confidence":        confidence,
        "probabilities":     ml_result.get("probabilities", {}),
        "message":           message,
        "bad_words_flagged": bw["matched"],
        "comment_id":        comment_id,
    })


# ──────────────────────────────────────────────
#  API  GET /api/comments
# ──────────────────────────────────────────────
@app.route("/api/comments", methods=["GET"])
def get_comments():
    """Return recent stored comments."""
    limit = request.args.get("limit", 50, type=int)
    return jsonify({"comments": db.get_comments(limit)})


# ──────────────────────────────────────────────
#  API  GET /api/stats
# ──────────────────────────────────────────────
@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Return aggregate statistics."""
    return jsonify(db.get_stats())


# ──────────────────────────────────────────────
#  ENTRY POINT
# ──────────────────────────────────────────────
def start_server(host="0.0.0.0", port=5000, debug=True):
    """Initialise and run the Flask dev server."""
    init_app()
    print(f"\n{'=' * 50}")
    print(f"  🚀 Server running!")
    print(f"{'=' * 50}")
    print(f"  Frontend  : http://localhost:{port}/")
    print(f"  API predict : POST http://localhost:{port}/api/predict")
    print(f"  API comments: GET  http://localhost:{port}/api/comments")
    print(f"  API stats   : GET  http://localhost:{port}/api/stats")
    print(f"{'=' * 50}\n")
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    """Allow running this file directly: python backend/app.py"""
    start_server()