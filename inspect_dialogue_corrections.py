import random
from pathlib import Path

from nltk.tokenize import sent_tokenize

from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)


files = sorted(Path("sample_texts").glob("*.txt"))

all_corrections = []


for file in files:

    text = file.read_text(encoding="utf-8-sig")

    original = sent_tokenize(text)

    corrected = corrected_sentence_tokenize(text)

    original_index = 0

    for sentence in corrected:

        parts = []

        while original_index < len(original):

            parts.append(
                original[original_index].strip()
            )

            original_index += 1

            reconstructed = " ".join(parts)

            if reconstructed == sentence:
                break

            if not sentence.startswith(reconstructed):
                raise ValueError(
                    f"Alignment failed in {file.name}"
                )

        if " ".join(parts) != sentence:
            raise ValueError(
                f"Sentence mismatch in {file.name}"
            )

        if len(parts) > 1:

            all_corrections.append({
                "filename": file.name,
                "original": parts,
                "corrected": sentence
            })

    if original_index != len(original):
        raise ValueError(
            f"Unmatched sentences in {file.name}"
        )


print(f"Total merged groups: {len(all_corrections)}")

print(
    "Total removed boundaries:",
    sum(
        len(item["original"]) - 1
        for item in all_corrections
    )
)


# Save all corrections for inspection
output_dir = Path("docs")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "dialogue_corrections.txt"


def format_correction(index, record):

    lines = [
        "=" * 70,
        f"Correction: {index}",
        f"Book: {record['filename']}",
        "",
        "ORIGINAL NLTK:"
    ]

    for i, sentence in enumerate(
        record["original"],
        start=1
    ):

        lines.append(f"Sentence {i}: {sentence}")

    lines.extend([
        "",
        "CORRECTED NLTK:",
        record["corrected"],
        ""
    ])

    return "\n".join(lines)


with output_file.open("w", encoding="utf-8") as file:

    for index, record in enumerate(
        all_corrections,
        start=1
    ):

        file.write(
            format_correction(index, record)
        )

        file.write("\n")


# Select a reproducible random sample
random.seed(42)

sample = random.sample(
    all_corrections,
    min(20, len(all_corrections))
)


print("\nRANDOM SAMPLE OF CORRECTIONS")


for index, record in enumerate(sample, start=1):

    print(format_correction(index, record))


print(f"\nAll corrections saved to: {output_file}")