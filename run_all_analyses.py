import json
import time
from datetime import datetime
from pathlib import Path

from analysis.text_analysis import (
    word_frequency,
    sentence_start_frequency,
    sentence_length_statistics
)


# Discover all sample books
files = sorted(Path("sample_texts").glob("*.txt"))

# Generate a unique timestamp for each execution
run_timestamp = datetime.now().astimezone()
run_id = run_timestamp.strftime("%Y%m%d_%H%M%S_%f")

# Create a new results directory
output_dir = Path("results") / run_id
output_dir.mkdir(parents=True, exist_ok=False)


def execute_analysis(file, analysis_function, analysis_name):
    """Execute an analysis and return structured results."""

    timestamp = datetime.now().astimezone().isoformat()

    start_time = time.perf_counter()

    results = analysis_function(file)

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    # Handle frequency-based results
    if isinstance(results, list):

        formatted_results = [
            {
                "rank": rank,
                "word": word,
                "count": count
            }
            for rank, (word, count)
            in enumerate(results, start=1)
        ]

    # Handle statistical results
    elif isinstance(results, dict):

        formatted_results = results

    else:
        raise TypeError("Unsupported analysis result type")

    return {
        "filename": file.name,
        "analysis": analysis_name,
        "timestamp": timestamp,
        "file_size_bytes": file.stat().st_size,
        "execution_time_ms": round(elapsed_ms, 3),
        "total_results": len(formatted_results),
        "results": formatted_results
    }


def format_results(record):
    """Convert structured results into readable text."""

    lines = [
        f"File: {record['filename']}",
        f"Analysis: {record['analysis']}",
        f"Timestamp: {record['timestamp']}",
        f"Execution time: {record['execution_time_ms']} ms",
        f"Total results: {record['total_results']}",
        "-" * 45
    ]

    results = record["results"]

    # Display frequency results
    if isinstance(results, list):

        for item in results:
            lines.append(
                f"{item['rank']:2}. "
                f"{item['word']:<25} "
                f"{item['count']:>8}"
            )

    # Display statistical results
    elif isinstance(results, dict):

        for key, value in results.items():

            label = key.replace("_", " ").title()

            if value is None:
                display_value = "N/A"

            elif isinstance(value, float):
                display_value = f"{value:.4f}"

            else:
                display_value = str(value)

            lines.append(
                f"{label:<25}: {display_value}"
            )

    return "\n".join(lines)


# Configure all three analyses
analyses = [
    (
        word_frequency,
        "Word Frequency",
        "word_frequency.json"
    ),
    (
        sentence_start_frequency,
        "Sentence Start Frequency",
        "sentence_start.json"
    ),
    (
        sentence_length_statistics,
        "Sentence Length Statistics",
        "sentence_statistics.json"
    )
]


# Create storage for each analysis
analysis_records = {
    filename: []
    for _, _, filename in analyses
}

errors = []

report_lines = [
    "COMM034 TEXT ANALYSIS REPORT",
    f"Run timestamp: {run_timestamp.isoformat()}",
    f"Total files: {len(files)}",
    "=" * 60
]


# Process all books
for file in files:

    print(f"\nProcessing: {file.name}")

    for function, name, output_filename in analyses:

        try:
            record = execute_analysis(file, function, name)

            analysis_records[output_filename].append(record)

            formatted = format_results(record)

            # Display actual results
            print("\n" + formatted)

            # Add results to the report
            report_lines.append(formatted)
            report_lines.append("=" * 60)

        except Exception as error:

            message = f"ERROR: {file.name} - {name}: {error}"

            errors.append(message)

            print(message)
            report_lines.append(message)


# Save all JSON result files
for filename, records in analysis_records.items():

    with open(
        output_dir / filename,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            records,
            file,
            indent=4,
            ensure_ascii=False
        )


# Save execution summary
total_successful = sum(
    len(records)
    for records in analysis_records.values()
)

summary = [
    "EXECUTION SUMMARY",
    f"Total books: {len(files)}",
    f"Expected analyses: {len(files) * len(analyses)}",
    f"Successful analyses: {total_successful}",
    f"Failed analyses: {len(errors)}"
]

report_lines.extend(summary)


# Save human-readable report
(output_dir / "report.txt").write_text(
    "\n\n".join(report_lines),
    encoding="utf-8"
)


# Display final summary
print("\n" + "=" * 60)

for line in summary:
    print(line)

print(f"Results saved to: {output_dir.resolve()}")