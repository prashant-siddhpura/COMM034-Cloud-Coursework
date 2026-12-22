import json
import math
from pathlib import Path


results_dir = Path("results")

required_files = [
    "word_frequency.json",
    "sentence_start.json",
    "sentence_statistics.json"
]

# Find completed analytical runs only
runs = sorted(
    folder
    for folder in results_dir.iterdir()
    if folder.is_dir()
    and all(
        (folder / filename).is_file()
        for filename in required_files
    )
)

if len(runs) < 2:
    raise ValueError(
        "At least two completed analysis runs are required."
    )


print("AVAILABLE ANALYSIS RUNS")
print("=" * 60)

for index, folder in enumerate(runs, start=1):
    print(f"{index}. {folder.name}")


old_index = int(input("\nSelect original run number: ")) - 1
new_index = int(input("Select corrected run number: ")) - 1

if not (
    0 <= old_index < len(runs)
    and 0 <= new_index < len(runs)
    and old_index < new_index
):
    raise ValueError("Select two different runs in chronological order.")

old_run = runs[old_index]
new_run = runs[new_index]


def load_results(folder, filename):

    with (folder / filename).open(
        encoding="utf-8"
    ) as file:

        records = json.load(file)

    return {
        record["filename"]: record["results"]
        for record in records
    }


old_words = load_results(
    old_run, "word_frequency.json"
)

new_words = load_results(
    new_run, "word_frequency.json"
)

old_starts = load_results(
    old_run, "sentence_start.json"
)

new_starts = load_results(
    new_run, "sentence_start.json"
)

old_stats = load_results(
    old_run, "sentence_statistics.json"
)

new_stats = load_results(
    new_run, "sentence_statistics.json"
)


datasets = [
    old_words, new_words,
    old_starts, new_starts,
    old_stats, new_stats
]

if len(old_stats) != 14 or any(
    set(dataset) != set(old_stats)
    for dataset in datasets
):
    raise ValueError(
        "Runs do not contain the same 14 books."
    )


print("\nCOMPARISON RESULTS")
print("=" * 120)

print(f"Original run:  {old_run.name}")
print(f"Corrected run: {new_run.name}")

print("-" * 120)

print(
    f"{'Filename':40}"
    f"{'Old Count':>10}"
    f"{'New Count':>10}"
    f"{'Removed':>9}"
    f"{'Old Mean':>10}"
    f"{'New Mean':>10}"
    f"{'Words':>8}"
    f"{'WF':>8}"
    f"{'SF':>10}"
)

print("-" * 120)


total_removed = 0
word_frequency_passed = 0
word_count_passed = 0
statistics_passed = 0
sentence_start_changed = 0


for filename in sorted(old_stats):

    old = old_stats[filename]
    new = new_stats[filename]

    removed = (
        old["sentence_count"]
        - new["sentence_count"]
    )

    total_removed += removed

    same_word_frequency = (
        old_words[filename] == new_words[filename]
    )

    same_word_count = (
        old["total_words"] == new["total_words"]
    )

    changed_sentence_start = (
        old_starts[filename] != new_starts[filename]
    )

    valid_statistics = (
        new["sentence_count"] > 0
        and removed >= 0
        and math.isclose(
            new["mean"],
            new["total_words"] / new["sentence_count"]
        )
        and new["mean"] >= old["mean"]
        and math.isfinite(new["median"])
        and new["median"] >= 1
        and math.isfinite(new["standard_deviation"])
        and new["standard_deviation"] >= 0
    )

    word_frequency_passed += same_word_frequency
    word_count_passed += same_word_count
    statistics_passed += valid_statistics
    sentence_start_changed += changed_sentence_start

    print(
        f"{filename:40}"
        f"{old['sentence_count']:10}"
        f"{new['sentence_count']:10}"
        f"{removed:9}"
        f"{old['mean']:10.2f}"
        f"{new['mean']:10.2f}"
        f"{'PASS' if same_word_count else 'FAIL':>8}"
        f"{'PASS' if same_word_frequency else 'FAIL':>8}"
        f"{'CHANGED' if changed_sentence_start else 'SAME':>10}"
    )


total_books = len(old_stats)

print("=" * 120)

print(f"Total books compared: {total_books}")

print(f"Total removed sentences: {total_removed}")

print(
    f"Word frequency unchanged: "
    f"{word_frequency_passed}/{total_books}"
)

print(
    f"Total word count preserved: "
    f"{word_count_passed}/{total_books}"
)

print(
    f"Statistics consistency checks passed: "
    f"{statistics_passed}/{total_books}"
)

print(
    f"Sentence-start results changed: "
    f"{sentence_start_changed}/{total_books}"
)

validation_passed = (
    word_frequency_passed == total_books
    and word_count_passed == total_books
    and statistics_passed == total_books
    and total_removed == 508
)

print(
    "\nFINAL VALIDATION:",
    "PASS" if validation_passed else "INVESTIGATE"
)