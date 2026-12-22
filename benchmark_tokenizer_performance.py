import time
import json
import statistics

from pathlib import Path
from datetime import datetime

from nltk.tokenize import sent_tokenize

from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)


REPETITIONS = 5

files = sorted(Path("sample_texts").glob("*.txt"))

timestamp = datetime.now().astimezone()

run_id = timestamp.strftime("%Y%m%d_%H%M%S_%f")

output_dir = Path("results") / "benchmarks" / run_id

output_dir.mkdir(parents=True, exist_ok=False)

records = []


def measure_execution(function, text):

    start = time.perf_counter()

    function(text)

    return (time.perf_counter() - start) * 1000


# Warm up both tokenizers
warmup_text = '"How are you?" she asked.'

sent_tokenize(warmup_text)

corrected_sentence_tokenize(warmup_text)


print(f"Total books: {len(files)}")
print(f"Repetitions per tokenizer: {REPETITIONS}")

print("=" * 115)

print(
    f"{'Filename':40}"
    f"{'Old Mean':>12}"
    f"{'New Mean':>12}"
    f"{'Old SD':>12}"
    f"{'New SD':>12}"
    f"{'Overhead %':>15}"
)

print("-" * 115)


for file in files:

    text = file.read_text(encoding="utf-8-sig")

    original_times = []

    corrected_times = []

    for run in range(REPETITIONS):

        # Alternate execution order
        if run % 2 == 0:

            original_times.append(
                measure_execution(sent_tokenize, text)
            )

            corrected_times.append(
                measure_execution(
                    corrected_sentence_tokenize, text
                )
            )

        else:

            corrected_times.append(
                measure_execution(
                    corrected_sentence_tokenize, text
                )
            )

            original_times.append(
                measure_execution(sent_tokenize, text)
            )

    original_mean = statistics.mean(original_times)

    corrected_mean = statistics.mean(corrected_times)

    original_sd = statistics.stdev(original_times)

    corrected_sd = statistics.stdev(corrected_times)

    overhead = (
        (corrected_mean - original_mean)
        / original_mean * 100
    )

    record = {
        "filename": file.name,
        "file_size_bytes": file.stat().st_size,
        "repetitions": REPETITIONS,

        "original": {
            "execution_times_ms": original_times,
            "mean_ms": original_mean,
            "median_ms": statistics.median(original_times),
            "standard_deviation_ms": original_sd
        },

        "corrected": {
            "execution_times_ms": corrected_times,
            "mean_ms": corrected_mean,
            "median_ms": statistics.median(corrected_times),
            "standard_deviation_ms": corrected_sd
        },

        "overhead_percentage": overhead
    }

    records.append(record)

    print(
        f"{file.name:40}"
        f"{original_mean:12.3f}"
        f"{corrected_mean:12.3f}"
        f"{original_sd:12.3f}"
        f"{corrected_sd:12.3f}"
        f"{overhead:15.2f}"
    )


original_total = sum(
    record["original"]["mean_ms"]
    for record in records
)

corrected_total = sum(
    record["corrected"]["mean_ms"]
    for record in records
)

overall_overhead = (
    (corrected_total - original_total)
    / original_total * 100
)

summary = {
    "timestamp": timestamp.isoformat(),
    "total_books": len(files),
    "repetitions": REPETITIONS,
    "total_executions": len(files) * REPETITIONS * 2,
    "original_total_mean_ms": original_total,
    "corrected_total_mean_ms": corrected_total,
    "overall_overhead_percentage": overall_overhead
}


print("=" * 115)

print(f"Total executions: {summary['total_executions']}")

print(f"Original total mean: {original_total:.3f} ms")

print(f"Corrected total mean: {corrected_total:.3f} ms")

print(f"Overall overhead: {overall_overhead:.2f}%")


output_file = output_dir / "tokenizer_performance.json"

with output_file.open("w", encoding="utf-8") as file:

    json.dump(
        {
            "summary": summary,
            "books": records
        },
        file,
        indent=4
    )


print(f"\nBenchmark results saved to: {output_file}")