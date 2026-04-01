# 🛡️ Toxic Comment Classification System

AI-powered comment moderation system that detects and removes toxic
comments automatically — similar to how Instagram and Facebook
moderate user content.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![scikit-learn](https://img.shields.io/badge/sklearn-1.3-orange)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🤖 ML Classification | Logistic Regression + TF-IDF multi-class model |
| 🏷️ 5 Categories | non_toxic · toxic · abusive · insult · hate_speech |
| 🔒 Bad-words Filter | Rule-based fallback safety net |
| 📊 Probability Scores | Per-category confidence display |
| 💾 SQLite History | Every comment stored with metadata |
| 📈 Live Statistics | Total / safe / toxic counts |
| 🎨 Modern UI | Responsive card-based interface |

---

## 🚀 Quick Start (3 commands)

```bash
# 1. Clone / download the project
cd toxic-comment-classifier

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run everything
python run.py