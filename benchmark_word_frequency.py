import time
from pathlib import Path

from analysis.text_analysis import word_frequency
from analysis.stop_words import STOP_WORDS

files = sorted(Path("sample_texts").glob("*.txt"))

passed = 0
failed = 0

print(f"Total files found: {len(files)}")
print("-" * 100)

print(
    f"{'Filename':40} {'Size (KB)':>10} "
    f"{'Results':>8} {'Time (ms)':>12} {'Status':>10}"
)

print("-" * 100)

for file in files:
    try:
        start_time = time.perf_counter()

        results = word_frequency(file)

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        words = [word for word, count in results]
        counts = [count for word, count in results]

        # Validate the results
        correct_length = len(results) == 50

        no_stop_words = all(
            word not in STOP_WORDS for word in words
        )

        correct_order = counts == sorted(counts, reverse=True)

        unique_words = len(words) == len(set(words))

        valid_counts = all(count > 0 for count in counts)

        if all([
            correct_length,
            no_stop_words,
            correct_order,
            unique_words,
            valid_counts
        ]):
            status = "PASS"
            passed += 1
        else:
            status = "FAIL"
            failed += 1

        size_kb = file.stat().st_size / 1024

        print(
            f"{file.name:40} {size_kb:10.2f} "
            f"{len(results):8} {elapsed_ms:12.3f} {status:>10}"
        )

    except Exception as error:
        failed += 1
        print(f"{file.name}: ERROR - {error}")

print("-" * 100)
print(f"Total files: {len(files)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")