import re
from collections import Counter
from pathlib import Path

from analysis.stop_words import STOP_WORDS


def word_frequency(filename):
    """Return the 50 most frequent non-stop words in a text file."""

    # Read the contents of the file
    text = Path(filename).read_text(encoding="utf-8-sig")

    # Convert text to lowercase
    text = text.lower()

    # Extract word tokens
    words = re.findall(r"[^\W\d_]+", text)

    # Remove stop words
    filtered_words = (
        word for word in words if word not in STOP_WORDS
    )

    # Count word frequencies
    frequencies = Counter(filtered_words)

    # Return the top 50 words
    return frequencies.most_common(50)