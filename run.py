#!/usr/bin/env python3
"""
run.py
======
One-click launcher for the Toxic Comment Classification System.

What it does:
    1. Sets up Python path correctly
    2. Creates __init__.py files if missing
    3. Creates the sample dataset  (if missing)
    4. Trains the ML model          (if missing)
    5. Starts the Flask web server

Usage:
    python run.py
"""

import os
import sys

# ══════════════════════════════════════════════════════════
#  CRITICAL: Set up Python path FIRST, before ANY imports
# ══════════════════════════════════════════════════════════
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Remove any existing entries that might conflict, then add project root
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Also set as environment variable so child processes can find it
os.environ["TOXIC_PROJECT_ROOT"] = PROJECT_ROOT

DATASET_PATH = os.path.join(PROJECT_ROOT, "data", "dataset.csv")
MODEL_PATH   = os.path.join(PROJECT_ROOT, "saved_model", "model.joblib")


def ensure_init_files():
    """
    Create __init__.py in model/ and backend/ if they do not exist.
    Without these files, Python cannot treat the folders as packages.
    """
    for folder in ["model", "backend"]:
        init_path = os.path.join(PROJECT_ROOT, folder, "__init__.py")
        folder_path = os.path.join(PROJECT_ROOT, folder)

        # Make sure the folder exists
        if not os.path.isdir(folder_path):
            print(f"   ❌ ERROR: Folder '{folder}/' not found at {folder_path}")
            print(f"      Please create the folder and add your .py files.")
            sys.exit(1)

        # Create __init__.py if missing
        if not os.path.isfile(init_path):
            with open(init_path, "w") as f:
                f.write(f"# This file makes '{folder}' a Python package\n")
            print(f"   📄 Created {folder}/__init__.py")
        else:
            print(f"   ✅ {folder}/__init__.py exists")


def verify_files():
    """Check that all required source files are present."""
    required = [
        "model/create_dataset.py",
        "model/preprocess.py",
        "model/train.py",
        "model/predict.py",
        "backend/app.py",
        "backend/bad_words_filter.py",
        "backend/database.py",
        "frontend/index.html",
        "frontend/style.css",
        "frontend/script.js",
    ]
    missing = []
    for f in required:
        full_path = os.path.join(PROJECT_ROOT, f)
        if not os.path.isfile(full_path):
            missing.append(f)

    if missing:
        print("\n   ❌ Missing files:")
        for m in missing:
            print(f"      - {m}")
        print("\n   Please create these files and try again.")
        sys.exit(1)
    else:
        print("   ✅ All source files present")


def main():
    print("=" * 60)
    print("  🛡️  TOXIC COMMENT CLASSIFICATION SYSTEM")
    print("=" * 60)

    # ── Step 0: Verify project structure ──
    print("\n🔍 Step 0/4 — Verifying project structure …")
    print(f"   Project root: {PROJECT_ROOT}")
    print(f"   Python path:  {sys.path[0]}")
    ensure_init_files()
    verify_files()

    # ── Step 1: Dataset ──
    if not os.path.exists(DATASET_PATH):
        print("\n📦 Step 1/3 — Creating sample dataset …")
        from model.create_dataset import create_dataset
        create_dataset(DATASET_PATH)
    else:
        print(f"\n✅ Step 1/3 — Dataset already exists: {DATASET_PATH}")

    # ── Step 2: Model ──
    if not os.path.exists(MODEL_PATH):
        print("\n🧠 Step 2/3 — Training ML model …")
        from model.train import train_model
        train_model(DATASET_PATH)
    else:
        print(f"✅ Step 2/3 — Trained model already exists: {MODEL_PATH}")

    # ── Step 3: Server ──
    print("\n🚀 Step 3/3 — Starting web server …")
    from backend.app import start_server
    start_server(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    main()