from nltk.tokenize import sent_tokenize

from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)


test_cases = [
    (
        "Question with dialogue attribution",
        '"How are you?" she asked.',
        1
    ),
    (
        "Exclamation with dialogue attribution",
        '"Stop!" he shouted.',
        1
    ),
    (
        "Independent sentences",
        '"Are you ready?" He opened the door.',
        2
    ),
    (
        "Inverted dialogue attribution",
        '"What happened?" asked he.',
        1
    ),
    (
        "Curly quotation marks",
        '“Where are you going?” she asked.',
        1
    ),
    (
        "Abbreviation",
        "Mr. Darcy entered the room. Elizabeth smiled.",
        2
    ),
    (
        "Decimal number",
        "The price was £10.50. He paid immediately.",
        2
    ),
    (
        "Normal sentences",
        "Python is powerful. Cloud computing is scalable.",
        2
    ),
    (
        "Question without quotation marks",
        "Are you ready? She opened the door.",
        2
    ),
    (
        "Empty text",
        "",
        0
    ),
    (
        "Mixed dialogue and normal sentences",
        '"Where are you going?" she asked. He looked at her.',
        2
    ),
    (
        "Lowercase independent sentence",
        '"Stop!" she walked away.',
        2
    )
]


original_passed = 0
corrected_passed = 0

for index, (name, text, expected) in enumerate(
    test_cases,
    start=1
):

    original = sent_tokenize(text)

    corrected = corrected_sentence_tokenize(text)

    original_status = (
        "PASS" if len(original) == expected else "FAIL"
    )

    corrected_status = (
        "PASS" if len(corrected) == expected else "FAIL"
    )

    original_passed += len(original) == expected
    corrected_passed += len(corrected) == expected

    print("=" * 70)
    print(f"Test {index}: {name}")
    print(f"Input: {text}")
    print(f"Expected sentence count: {expected}")

    print(f"\nOriginal NLTK: {original_status}")

    for i, sentence in enumerate(original, start=1):
        print(f"  {i}. {sentence}")

    print(f"\nCorrected NLTK: {corrected_status}")

    for i, sentence in enumerate(corrected, start=1):
        print(f"  {i}. {sentence}")


print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)

total = len(test_cases)

print(f"Total test cases: {total}")

print(
    f"Original NLTK: "
    f"{original_passed}/{total} passed "
    f"({original_passed / total * 100:.2f}%)"
)

print(
    f"Corrected NLTK: "
    f"{corrected_passed}/{total} passed "
    f"({corrected_passed / total * 100:.2f}%)"
)

print(
    f"Improvement: "
    f"{corrected_passed - original_passed} test cases"
)