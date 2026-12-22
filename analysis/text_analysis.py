import re
import statistics
from collections import Counter
from pathlib import Path
from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)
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


def tokenize_sentences(text):
    """Split English text using NLTK with dialogue corrections."""
    return corrected_sentence_tokenize(text)


def sentence_start_frequency(filename):
    """Return the 30 most frequent sentence-start words."""

    # Read the contents of the file
    text = Path(filename).read_text(encoding="utf-8-sig")

    # Split text into sentences
    sentences = tokenize_sentences(text)

    # Store the first word of each sentence
    start_words = []

    for sentence in sentences:

        # Find the first word
        match = re.search(r"[^\W\d_]+", sentence)

        if match:
            first_word = match.group().lower()
            start_words.append(first_word)

    # Count sentence-start frequencies
    frequencies = Counter(start_words)

    # Return the top 30 words
    return frequencies.most_common(30)


def sentence_length_statistics(filename):
    """Calculate mean, median and population SD of sentence lengths."""

    # Read the contents of the file
    text = Path(filename).read_text(encoding="utf-8-sig")

    # Split text into sentences
    sentences = tokenize_sentences(text)

    # Store sentence lengths
    sentence_lengths = []

    for sentence in sentences:

        # Extract words from the sentence
        words = re.findall(r"[^\W\d_]+", sentence)

        # Exclude sentences containing no valid words
        if words:
            sentence_lengths.append(len(words))

    # Handle empty files or files without valid sentences
    if not sentence_lengths:
        return {
            "sentence_count": 0,
            "total_words": 0,
            "mean": None,
            "median": None,
            "standard_deviation": None
        }

    # Calculate statistical measures
    return {
        "sentence_count": len(sentence_lengths),
        "total_words": sum(sentence_lengths),
        "mean": statistics.mean(sentence_lengths),
        "median": statistics.median(sentence_lengths),
        "standard_deviation": statistics.pstdev(sentence_lengths)
    }