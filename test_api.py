import json
import time
import itertools
import os

from pathlib import Path
from datetime import datetime

import requests


BASE_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8080"
)

session = requests.Session()

if os.getenv("API_TOKEN"):
    session.headers.update({
        "Authorization": f"Bearer {os.environ['API_TOKEN']}"
    })

TEST_FILE = Path(
    "sample_texts/PrideAndPrejudice.txt"
)

ANALYSES = [
    "word_frequency",
    "sentence_start_frequency",
    "sentence_length_statistics"
]


# Generate all seven non-empty combinations
combinations = [
    list(combination)
    for size in range(1, len(ANALYSES) + 1)
    for combination in itertools.combinations(
        ANALYSES, size
    )
]


# Create timestamped output directory
run_id = datetime.now().strftime(
    "%Y%m%d_%H%M%S_%f"
)

output_dir = (
    Path("results") / "api_tests" / run_id
)

output_dir.mkdir(parents=True, exist_ok=True)


test_results = []

passed = 0
failed = 0


print("=" * 80)
print("API COMBINATION TESTING")
print(f"Target URL: {BASE_URL}")
print("=" * 80)

print(f"Test file: {TEST_FILE.name}")
print(f"Total combinations: {len(combinations)}")
print()


for test_number, selected in enumerate(
    combinations, start=1
):

    print(f"Test {test_number}:")
    print(f"Requested analyses: {selected}")

    try:

        with TEST_FILE.open("rb") as file:

            start_time = time.perf_counter()

            response = session.post(
                f"{BASE_URL}/analyze",
                files={
                    "file": (
                        TEST_FILE.name,
                        file,
                        "text/plain"
                    )
                },
                data={
                    "analyses": json.dumps(selected)
                },
                timeout=60
            )

            response_time_ms = (
                time.perf_counter() - start_time
            ) * 1000

        data = response.json()

        returned_analyses = list(
            data.get("analyses", {}).keys()
        )

        checks = {
            "http_status": response.status_code == 200,

            "response_status":
                data.get("status") == "success",

            "correct_filename":
                data.get("filename") == TEST_FILE.name,

            "correct_file_size":
                data.get("file_size_bytes")
                == TEST_FILE.stat().st_size,

            "correct_analyses":
                set(returned_analyses) == set(selected),

            "correct_requested_analyses":
                data.get("analyses_requested") == selected
        }

        success = all(checks.values())

        record = {
            "test_number": test_number,
            "requested_analyses": selected,
            "http_status": response.status_code,
            "client_response_time_ms": round(
                response_time_ms, 3
            ),
            "checks": checks,
            "passed": success,
            "response": data
        }

        test_results.append(record)

        # Save the complete individual response
        response_file = (
            output_dir / f"test_{test_number}.json"
        )

        response_file.write_text(
            json.dumps(
                record,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        if success:
            passed += 1
            print("Status: PASS")
        else:
            failed += 1
            print("Status: FAIL")
            print(f"Checks: {checks}")

        print(
            f"Client response time: "
            f"{response_time_ms:.3f} ms"
        )

        print(
            f"Server handler time: "
            f"{data.get('total_execution_time_ms')} ms"
        )

    except Exception as error:

        failed += 1

        test_results.append({
            "test_number": test_number,
            "requested_analyses": selected,
            "passed": False,
            "error": str(error)
        })

        print(f"Status: FAIL")
        print(f"Error: {error}")

    print("-" * 80)


summary = {
    "timestamp": datetime.now().astimezone().isoformat(),
    "base_url": BASE_URL,
    "filename": TEST_FILE.name,
    "total_tests": len(combinations),
    "passed": passed,
    "failed": failed,
    "tests": test_results
}


(output_dir / "summary.json").write_text(
    json.dumps(
        summary,
        indent=4,
        ensure_ascii=False
    ),
    encoding="utf-8"
)


print()
print("=" * 80)
print("FINAL TEST SUMMARY")
print("=" * 80)

print(f"Total tests: {len(combinations)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Results saved to: {output_dir.resolve()}")

if failed:
    raise SystemExit(1)