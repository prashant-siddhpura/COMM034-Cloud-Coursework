import re
import nltk

from pathlib import Path
from nltk.tokenize import sent_tokenize


PROJECT_ROOT = Path(__file__).resolve().parent.parent

NLTK_DATA_DIR = PROJECT_ROOT / "nltk_data"

nltk.data.path.insert(0, str(NLTK_DATA_DIR))


# Common dialogue attribution verbs
SPEECH_VERBS = (
    "said|asked|replied|answered|whispered|"
    "shouted|cried|exclaimed|murmured|"
    "remarked|continued|responded|"
    "muttered|added|called"
)


# Detect dialogue ending with punctuation
# followed by a closing quotation mark
DIALOGUE_END = re.compile(
    r"""[!?]["'”’»]\s*$"""
)


# Detect dialogue attribution at the
# beginning of the next sentence
DIALOGUE_ATTRIBUTION = re.compile(
    rf"^(?:(?:he|she|they|i|we|you)\s+"
    rf"(?:{SPEECH_VERBS})|"
    rf"(?:{SPEECH_VERBS})\s+"
    rf"(?:he|she|they|i|we|you))\b"
)


def corrected_sentence_tokenize(text):
    """Apply dialogue boundary corrections to NLTK sentences."""

    original_sentences = sent_tokenize(
        text,
        language="english"
    )

    corrected_sentences = []

    for sentence in original_sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        if (
            corrected_sentences
            and DIALOGUE_END.search(
                corrected_sentences[-1]
            )
            and DIALOGUE_ATTRIBUTION.match(sentence)
        ):

            corrected_sentences[-1] += " " + sentence

        else:

            corrected_sentences.append(sentence)

    return corrected_sentences