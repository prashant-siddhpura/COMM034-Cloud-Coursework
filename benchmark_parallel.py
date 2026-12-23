
import json
import time
import statistics

from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

from webapp.api_client import analyze_file, get_identity_token


ANALYSES = [
    "word_frequency",
    "sentence_start_frequency",
    "sentence_length_statistics"
]

REPETITIONS = 3
MAX_WORKERS = 5

all_files = sorted(Path("sample_texts").glob("*.txt"))

small_dataset = [
    Path("sample_texts") / name
    for name in [
        "Dubliners.txt",
        "Emma.txt",
        "PrideAndPrejudice.txt"
    ]
]

datasets = {
    "3_files": small_dataset,
    "14_files": all_files
}

token = get_identity_token()
records = []


def benchmark(files, mode):

    prepared = [
        (file.name, file.read_bytes())
        for file in files
    ]

    def process(item):
        return analyze_file(
            item[0], item[1], ANALYSES, token
        )

    start = time.perf_counter()

    if mode == "parallel":
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            results = list(executor.map(process, prepared))
    else:
        results = [process(item) for item in prepared]

    elapsed = time.perf_counter() - start

    successful = sum(
        result.get("status") == "success"
        for result in results
    )

    return {
        "mode": mode,
        "files": len(files),
        "successful": successful,
        "failed": len(files) - successful,
        "time_seconds": round(elapsed, 3)
    }


for dataset, files in datasets.items():

    print(f"\nDATASET: {dataset}")
    print("=" * 60)

    for repetition in range(1, REPETITIONS + 1):

        modes = (
            ["sequential", "parallel"]
            if repetition % 2
            else ["parallel", "sequential"]
        )

        for mode in modes:

            result = benchmark(files, mode)
            result["dataset"] = dataset
            result["repetition"] = repetition

            records.append(result)

            print(
                f"Run {repetition} | {mode:12} | "
                f"{result['time_seconds']:.3f} s | "
                f"{result['successful']}/{len(files)} successful",
                flush=True
            )


summaries = {}

print("\nFINAL PERFORMANCE SUMMARY")
print("=" * 60)

for dataset in datasets:

    summary = {}

    for mode in ["sequential", "parallel"]:

        times = [
            record["time_seconds"]
            for record in records
            if record["dataset"] == dataset
            and record["mode"] == mode
            and record["failed"] == 0
        ]

        if len(times) != REPETITIONS:
            raise RuntimeError(
                f"Incomplete successful runs: {dataset}, {mode}"
            )

        summary[mode] = {
            "mean_seconds": round(statistics.mean(times), 3),
            "median_seconds": round(statistics.median(times), 3),
            "std_seconds": round(statistics.stdev(times), 3)
        }

    sequential = summary["sequential"]["mean_seconds"]
    parallel = summary["parallel"]["mean_seconds"]

    summary["speedup"] = round(sequential / parallel, 3)

    summary["time_reduction_percent"] = round(
        (1 - parallel / sequential) * 100, 2
    )

    summaries[dataset] = summary

    print(f"\n{dataset}")
    print(json.dumps(summary, indent=2))


output_dir = (
    Path("results/parallel_benchmark")
    / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
)

output_dir.mkdir(parents=True, exist_ok=True)

(output_dir / "summary.json").write_text(
    json.dumps({
        "repetitions": REPETITIONS,
        "max_workers": MAX_WORKERS,
        "runs": records,
        "summary": summaries
    }, indent=4),
    encoding="utf-8"
)

print(f"\nResults saved to: {output_dir}")
