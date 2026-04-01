"""
preprocess.py
=============
Text preprocessing utilities for the toxic-comment classifier.

Pipeline:
    1. Convert to lowercase
    2. Remove URLs
    3. Remove special characters / numbers
    4. Remove extra whitespace
    5. Remove English stop-words  (via NLTK)
    6. Lemmatize tokens            (via NLTK WordNetLemmatizer)
"""

import re
import nltk
import ssl

# ──────────────────────────────────────────────
# FIX: Handle SSL certificate issues on some machines
# and download ALL required NLTK data safely
# ──────────────────────────────────────────────
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Download everything we need — quiet=True means no output if already present
# Using download() directly is safer than checking paths manually
_NLTK_PACKAGES = ["stopwords", "wordnet", "omw-1.4", "punkt_tab"]

print("📥 Checking NLTK data packages...")
for pkg in _NLTK_PACKAGES:
    try:
        nltk.download(pkg, quiet=True)
    except Exception as e:
        print(f"   ⚠️  Could not download '{pkg}': {e}")
        print(f"   Trying manual download...")
        try:
            nltk.download(pkg)
        except Exception as e2:
            print(f"   ❌ Failed to download '{pkg}': {e2}")
print("✅ NLTK data ready.")

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# ── singletons (created once, reused) ──
_STOP_WORDS = set(stopwords.words("english"))
_LEMMATIZER = WordNetLemmatizer()


def preprocess_text(text: str) -> str:
    """
    Clean a single comment string and return processed text.

    Examples
    --------
    >>> preprocess_text("I REALLY loved this!!! :)")
    'really loved'
    >>> preprocess_text("Check http://spam.com NOW!!!")
    'check'
    """

    if not isinstance(text, str):
        return ""

    # 1. lowercase
    text = text.lower()

    # 2. remove URLs
    text = re.sub(r"http\S+|www\.\S+", "", text)

    # 3. remove special characters and digits
    text = re.sub(r"[^a-z\s]", "", text)

    # 4. tokenize → remove stop-words → lemmatize
    tokens = text.split()
    tokens = [
        _LEMMATIZER.lemmatize(tok)
        for tok in tokens
        if tok not in _STOP_WORDS and len(tok) > 1
    ]

    # 5. collapse whitespace
    return " ".join(tokens)


def preprocess_batch(texts):
    """Apply *preprocess_text* to an iterable and return a list."""
    return [preprocess_text(t) for t in texts]


# ── Quick self-test when run directly ──
if __name__ == "__main__":
    test_cases = [
        "I REALLY loved this!!! :)",
        "Check http://spam.com NOW!!!",
        "You are the WORST person ever!!!",
        "This is a great tutorial, thanks!",
        "",
        None,
    ]
    print("\n🧪 Preprocessing tests:")
    for t in test_cases:
        result = preprocess_text(t)
        print(f"   Input:  {t!r}")
        print(f"   Output: {result!r}\n")