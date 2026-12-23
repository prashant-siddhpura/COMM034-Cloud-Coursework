import json
from pathlib import Path
from datetime import datetime
import os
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
    
    


A1_RESULTS = Path("results/20261221_181239_287238")

ANALYSES = {
    "word_frequency": "word_frequency.json",
    "sentence_start_frequency": "sentence_start.json",
    "sentence_length_statistics": "sentence_statistics.json"
}

expected = {
    analysis: {
        record["filename"]: record["results"]
        for record in json.loads(
            (A1_RESULTS / filename).read_text(encoding="utf-8-sig")
        )
    }
    for analysis, filename in ANALYSES.items()
}

output_dir = (
    Path("results/api_validation")
    / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
)

output_dir.mkdir(parents=True, exist_ok=True)

records = []


def record_test(name, passed, details):
    records.append({
        "test": name,
        "passed": passed,
        "details": details
    })

    print(f"{'PASS' if passed else 'FAIL'} | {name}")


# Test all 14 novels against saved A1 results
for filepath in sorted(Path("sample_texts").glob("*.txt")):

    try:
        with filepath.open("rb") as file:
            response = session.post(
                f"{BASE_URL}/analyze",
                files={"file": (filepath.name, file, "text/plain")},
                data={"analyses": json.dumps(list(ANALYSES))},
                timeout=60
            )

        data = response.json()

        for analysis in ANALYSES:
            actual = (
                data.get("analyses", {})
                .get(analysis, {})
                .get("results")
            )

            target = expected[analysis][filepath.name]

            passed = (
                response.status_code == 200
                and actual == target
            )

            record_test(
                f"{filepath.name} - {analysis}",
                passed,
                {"actual": actual, "expected": target}
            )

        (output_dir / f"{filepath.stem}.json").write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

    except Exception as error:
        for analysis in ANALYSES:
            record_test(
                f"{filepath.name} - {analysis}",
                False,
                str(error)
            )


# Invalid request tests
valid_selection = json.dumps(["word_frequency"])

negative_tests = [
    (
        "Missing file", "POST", "/analyze",
        {"analyses": valid_selection}, None, 400
    ),
    (
        "Missing analyses", "POST", "/analyze",
        {}, {"file": ("test.txt", b"Hello world.")}, 400
    ),
    (
        "Empty selection", "POST", "/analyze",
        {"analyses": "[]"}, None, 400
    ),
    (
        "Invalid analysis", "POST", "/analyze",
        {"analyses": '["unknown"]'}, None, 400
    ),
    (
        "Malformed JSON", "POST", "/analyze",
        {"analyses": "["}, None, 400
    ),
    (
        "Invalid file extension", "POST", "/word-frequency",
        {}, {"file": ("test.pdf", b"Hello")}, 400
    ),
    (
        "Invalid UTF-8", "POST", "/word-frequency",
        {}, {"file": ("test.txt", b"\xff\xfe")}, 400
    ),
    (
        "Oversized file", "POST", "/word-frequency",
        {}, {"file": ("test.txt", b"a" * (5 * 1024 * 1024 + 1))}, 413
    ),
    (
        "Invalid HTTP method", "GET", "/analyze",
        None, None, 405
    ),
    (
        "Unknown endpoint", "GET", "/unknown",
        None, None, 404
    )
]

for name, method, endpoint, data, files, expected_status in negative_tests:

    try:
        response = session.request(
            method,
            BASE_URL + endpoint,
            data=data,
            files=files,
            timeout=60
        )

        record_test(
            name,
            response.status_code == expected_status,
            {
                "expected_status": expected_status,
                "actual_status": response.status_code,
                "response": response.text
            }
        )

    except Exception as error:
        record_test(name, False, str(error))


passed = sum(record["passed"] for record in records)
failed = len(records) - passed

summary = {
    "base_url": BASE_URL,
    "total": len(records),
    "passed": passed,
    "failed": failed,
    "tests": records
}

(output_dir / "summary.json").write_text(
    json.dumps(summary, indent=4),
    encoding="utf-8"
)

print("\n" + "=" * 60)
print(f"Total tests: {len(records)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Results saved to: {output_dir}")
print("=" * 60)

if failed:
    raise SystemExit(1)