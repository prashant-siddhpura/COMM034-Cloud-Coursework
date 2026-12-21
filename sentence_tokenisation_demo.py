import re
from nltk.tokenize import sent_tokenize

text = (
    'Mr. Darcy entered the room. '
    'Elizabeth smiled. '
    'The price was £10.50. '
    '"How are you?" she asked. '
    'He replied, "I am fine!"'
)

# Method 1: Basic splitting
basic_sentences = [
    sentence.strip()
    for sentence in text.split(".")
    if sentence.strip()
]

# Method 2: Regular expression
regex_sentences = [
    sentence.strip()
    for sentence in re.split(r"[.!?]+", text)
    if sentence.strip()
]

# Method 3: NLTK Punkt
nltk_sentences = sent_tokenize(text)

# Display results
methods = {
    "Basic splitting": basic_sentences,
    "Regex splitting": regex_sentences,
    "NLTK Punkt": nltk_sentences
}

for method, sentences in methods.items():
    print(f"\n{method}")
    print(f"Total sentences: {len(sentences)}")
    print("-" * 50)

    for index, sentence in enumerate(sentences, start=1):
        print(f"{index}. {sentence}")