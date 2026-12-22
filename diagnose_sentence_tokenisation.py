import re
import statistics
from pathlib import Path

from analysis.text_analysis import tokenize_sentences


filename = Path("sample_texts/Ulysses.txt")

text = filename.read_text(encoding="utf-8-sig")

sentences = tokenize_sentences(text)

sentence_records = []

for index, sentence in enumerate(sentences, start=1):

    words = re.findall(r"[^\W\d_]+", sentence)

    if words:
        sentence_records.append({
            "sentence_number": index,
            "word_count": len(words),
            "sentence": sentence
        })


# Extract sentence lengths
lengths = [
    record["word_count"]
    for record in sentence_records
]


# Sort sentences by length
sorted_sentences = sorted(
    sentence_records,
    key=lambda record: record["word_count"],
    reverse=True
)


print(f"File: {filename.name}")
print("=" * 70)

print(f"Total sentences: {len(lengths)}")
print(f"Shortest sentence: {min(lengths)} words")
print(f"Longest sentence: {max(lengths)} words")
print(f"Mean: {statistics.mean(lengths):.4f}")
print(f"Median: {statistics.median(lengths):.4f}")
print(f"Standard deviation: {statistics.pstdev(lengths):.4f}")


# Count unusually long sentences
print("\nSENTENCE LENGTH DISTRIBUTION")
print("-" * 70)

for threshold in [50, 100, 200, 500, 1000, 5000]:

    count = sum(
        length > threshold
        for length in lengths
    )

    percentage = count / len(lengths) * 100

    print(
        f"Over {threshold:5} words: "
        f"{count:6} sentences "
        f"({percentage:.4f}%)"
    )


# Inspect the ten longest sentences
print("\nTOP 10 LONGEST SENTENCES")
print("=" * 70)

for rank, record in enumerate(sorted_sentences[:10], start=1):

    sentence = record["sentence"]

    print(f"\nRank: {rank}")
    print(f"Sentence number: {record['sentence_number']}")
    print(f"Word count: {record['word_count']}")

    print("\nBeginning of sentence:")
    print(sentence[:300])

    print("\nEnd of sentence:")
    print(sentence[-300:])

    print("-" * 70)


# Save full sentences for manual inspection
output_dir = Path("docs")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "ulysses_longest_sentences.txt"

with output_file.open("w", encoding="utf-8") as file:

    for rank, record in enumerate(
        sorted_sentences[:10], start=1
    ):

        file.write(f"Rank: {rank}\n")
        file.write(
            f"Sentence number: {record['sentence_number']}\n"
        )
        file.write(
            f"Word count: {record['word_count']}\n\n"
        )

        file.write(record["sentence"])

        file.write("\n\n" + "=" * 70 + "\n\n")


print(f"\nFull sentences saved to: {output_file}")