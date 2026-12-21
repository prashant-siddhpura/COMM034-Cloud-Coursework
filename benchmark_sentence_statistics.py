import time
import math
from pathlib import Path

from analysis.text_analysis import sentence_length_statistics

files = sorted(Path("sample_texts").glob("*.txt"))

passed = 0
failed = 0
total_time = 0

print(f"Total files found: {len(files)}")
print("-" * 130)

print(
    f"{'Filename':40} "
    f"{'Sentences':>10} "
    f"{'Words':>10} "
    f"{'Mean':>8} "
    f"{'Median':>8} "
    f"{'SD':>8} "
    f"{'Time(ms)':>10} "
    f"{'Status':>8}"
)

print("-" * 130)

for file in files:

    try:
        start_time = time.perf_counter()

        results = sentence_length_statistics(file)

        elapsed_ms = (
            time.perf_counter() - start_time
        ) * 1000

        total_time += elapsed_ms

        sentence_count = results["sentence_count"]
        total_words = results["total_words"]
        mean = results["mean"]
        median = results["median"]
        sd = results["standard_deviation"]

        # Validate the statistical results
        valid_sentence_count = sentence_count > 0

        valid_word_count = total_words >= sentence_count

        valid_mean = (
            valid_sentence_count
            and mean is not None
            and math.isclose(
                mean,
                total_words / sentence_count
            )
        )

        valid_median = (
            median is not None
            and math.isfinite(median)
            and median >= 1
        )

        valid_sd = (
            sd is not None
            and math.isfinite(sd)
            and sd >= 0
        )

        if all([
            valid_sentence_count,
            valid_word_count,
            valid_mean,
            valid_median,
            valid_sd
        ]):
            status = "PASS"
            passed += 1
        else:
            status = "FAIL"
            failed += 1

        mean_display = f"{mean:.2f}" if mean is not None else "N/A"
        median_display = f"{median:.2f}" if median is not None else "N/A"
        sd_display = f"{sd:.2f}" if sd is not None else "N/A"

        print(
            f"{file.name:40} "
            f"{sentence_count:10} "
            f"{total_words:10} "
            f"{mean_display:>8} "
            f"{median_display:>8} "
            f"{sd_display:>8} "
            f"{elapsed_ms:10.3f} "
            f"{status:>8}"
        )

    except Exception as error:
        failed += 1
        print(f"{file.name}: ERROR - {error}")

print("-" * 130)
print(f"Total files: {len(files)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Total processing time: {total_time:.3f} ms")

if passed + failed > 0:
    print(
        f"Average timed processing time: "
        f"{total_time / (passed + failed):.3f} ms"
    )