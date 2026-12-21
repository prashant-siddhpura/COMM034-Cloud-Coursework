import time
from pathlib import Path

from analysis.text_analysis import sentence_start_frequency

files = sorted(Path("sample_texts").glob("*.txt"))

passed = 0
failed = 0
total_time = 0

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

        results = sentence_start_frequency(file)

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        total_time += elapsed_ms

        words = [word for word, count in results]
        counts = [count for word, count in results]

        # Validate results
        correct_length = len(results) == 30

        correct_order = counts == sorted(counts, reverse=True)

        unique_words = len(words) == len(set(words))

        valid_counts = all(count > 0 for count in counts)

        lowercase_words = all(word == word.lower() for word in words)

        if all([
            correct_length,
            correct_order,
            unique_words,
            valid_counts,
            lowercase_words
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
print(f"Total processing time: {total_time:.3f} ms")