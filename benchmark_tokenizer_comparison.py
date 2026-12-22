import re
import time
import statistics
from pathlib import Path
from nltk.tokenize import sent_tokenize

from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)


files = sorted(Path("sample_texts").glob("*.txt"))

output_dir = Path("docs")
output_dir.mkdir(exist_ok=True)

report_lines = []

total_original_time = 0
total_corrected_time = 0
total_corrections = 0


def calculate_statistics(sentences):

    lengths = []

    for sentence in sentences:

        words = re.findall(r"[^\W\d_]+", sentence)

        if words:
            lengths.append(len(words))

    return {
        "sentence_count": len(lengths),
        "total_words": sum(lengths),
        "mean": statistics.mean(lengths) if lengths else 0,
        "median": statistics.median(lengths) if lengths else 0,
        "sd": statistics.pstdev(lengths) if lengths else 0
    }


# Warm up NLTK to avoid including initial model
# loading time in the first benchmark.
sent_tokenize("This is a warm-up sentence.")


print(f"Total books: {len(files)}")
print("=" * 125)

print(
    f"{'Filename':40}"
    f"{'Original':>10}"
    f"{'Corrected':>11}"
    f"{'Merged':>8}"
    f"{'Change %':>10}"
    f"{'Old(ms)':>12}"
    f"{'New(ms)':>12}"
    f"{'Words':>10}"
)

print("-" * 125)


for file in files:

    text = file.read_text(encoding="utf-8-sig")

    # Original NLTK
    start = time.perf_counter()

    original = sent_tokenize(text)

    original_time = (
        time.perf_counter() - start
    ) * 1000

    # Corrected NLTK
    start = time.perf_counter()

    corrected = corrected_sentence_tokenize(text)

    corrected_time = (
        time.perf_counter() - start
    ) * 1000

    # Calculate statistics
    original_stats = calculate_statistics(original)

    corrected_stats = calculate_statistics(corrected)

    # Number of removed sentence boundaries
    corrections = len(original) - len(corrected)

    percentage = (
        corrections / len(original) * 100
        if original else 0
    )

    # Check that word count remains unchanged
    words_preserved = (
        original_stats["total_words"]
        == corrected_stats["total_words"]
    )

    total_original_time += original_time
    total_corrected_time += corrected_time
    total_corrections += corrections

    print(
        f"{file.name:40}"
        f"{len(original):10}"
        f"{len(corrected):11}"
        f"{corrections:8}"
        f"{percentage:10.3f}"
        f"{original_time:12.3f}"
        f"{corrected_time:12.3f}"
        f"{'PASS' if words_preserved else 'FAIL':>10}"
    )

    report_lines.extend([
        "=" * 70,
        f"BOOK: {file.name}",
        f"Removed boundaries: {corrections}",
        f"Percentage change: {percentage:.4f}%",
        f"Word count preserved: {words_preserved}",
        "",
        "ORIGINAL STATISTICS",
        str(original_stats),
        "",
        "CORRECTED STATISTICS",
        str(corrected_stats),
        ""
    ])


print("=" * 125)

print(f"Total removed boundaries: {total_corrections}")

print(
    f"Original total time: "
    f"{total_original_time:.3f} ms"
)

print(
    f"Corrected total time: "
    f"{total_corrected_time:.3f} ms"
)

overhead = (
    total_corrected_time - total_original_time
)

overhead_percentage = (
    overhead / total_original_time * 100
    if total_original_time else 0
)

print(f"Additional processing time: {overhead:.3f} ms")

print(f"Measured overhead: {overhead_percentage:.2f}%")

report_lines.extend([
    "=" * 70,
    "BENCHMARK SUMMARY",
    f"Total removed boundaries: {total_corrections}",
    f"Original time: {total_original_time:.3f} ms",
    f"Corrected time: {total_corrected_time:.3f} ms",
    f"Measured overhead: {overhead_percentage:.2f}%"
])

output_file = output_dir / "tokenizer_comparison.txt"

output_file.write_text(
    "\n".join(report_lines),
    encoding="utf-8"
)

print(f"\nDetailed results saved to: {output_file}")