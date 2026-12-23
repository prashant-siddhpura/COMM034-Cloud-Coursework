import json
import time
import tempfile
import logging

from pathlib import Path
from datetime import datetime, timezone

import functions_framework
from flask import jsonify

from analysis.text_analysis import (
    word_frequency,
    sentence_start_frequency,
    sentence_length_statistics
)


# Maximum accepted file size: 5 MiB
MAX_FILE_SIZE = 5 * 1024 * 1024


# Available analytical functions
ANALYSIS_FUNCTIONS = {
    "word_frequency": word_frequency,
    "sentence_start_frequency": sentence_start_frequency,
    "sentence_length_statistics": sentence_length_statistics
}


# Individual analysis endpoints
ENDPOINTS = {
    "/word-frequency": "word_frequency",
    "/sentence-start": "sentence_start_frequency",
    "/sentence-statistics": "sentence_length_statistics"
}


def error_response(message, status_code):

    return jsonify({
        "status": "error",
        "error": message
    }), status_code


@functions_framework.http
def analyze_text(request):

    request_start = time.perf_counter()

    # ---------------------------------
    # 1. Health check
    # ---------------------------------

    if request.path == "/health":

        if request.method != "GET":
            return error_response(
                "Method not allowed", 405
            )

        return jsonify({
            "status": "healthy",
            "service": "COMM034 Text Analysis API"
        }), 200

    # ---------------------------------
    # 2. Validate endpoint and method
    # ---------------------------------

    if (
        request.path != "/analyze"
        and request.path not in ENDPOINTS
    ):
        return error_response(
            "Endpoint not found", 404
        )

    if request.method != "POST":
        return error_response(
            "Method not allowed", 405
        )

    # ---------------------------------
    # 3. Determine selected analyses
    # ---------------------------------

    if request.path in ENDPOINTS:

        selected_analyses = [
            ENDPOINTS[request.path]
        ]

    else:

        raw_analyses = request.form.get("analyses")

        if not raw_analyses:
            return error_response(
                "Analyses parameter is required", 400
            )

        try:
            selected_analyses = json.loads(
                raw_analyses
            )

        except json.JSONDecodeError:
            return error_response(
                "Analyses must be a valid JSON array",
                400
            )

        if (
            not isinstance(selected_analyses, list)
            or not selected_analyses
        ):
            return error_response(
                "Select at least one analysis", 400
            )

        for analysis in selected_analyses:

            if (
                not isinstance(analysis, str)
                or analysis not in ANALYSIS_FUNCTIONS
            ):
                return error_response(
                    "Invalid analysis selection", 400
                )

        # Remove duplicate selections
        selected_analyses = list(
            dict.fromkeys(selected_analyses)
        )

    # ---------------------------------
    # 4. Validate uploaded file
    # ---------------------------------

    if "file" not in request.files:
        return error_response(
            "No file uploaded", 400
        )

    uploaded_file = request.files["file"]

    filename = uploaded_file.filename

    if not filename:
        return error_response(
            "Filename is missing", 400
        )

    if not filename.lower().endswith(".txt"):
        return error_response(
            "Only .txt files are supported", 400
        )

    file_content = uploaded_file.read(
        MAX_FILE_SIZE + 1
    )

    if len(file_content) > MAX_FILE_SIZE:
        return error_response(
            "File exceeds the 5 MiB limit", 413
        )

    try:
        file_content.decode("utf-8-sig")

    except UnicodeDecodeError:
        return error_response(
            "File must contain valid UTF-8 text",
            400
        )

    # ---------------------------------
    # 5. Execute analytical functions
    # ---------------------------------

    results = {}

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            filepath = Path(temp_dir) / "input.txt"

            filepath.write_bytes(file_content)

            for analysis in selected_analyses:

                function = ANALYSIS_FUNCTIONS[analysis]

                analysis_start = time.perf_counter()

                result = function(filepath)

                execution_time_ms = (
                    time.perf_counter() - analysis_start
                ) * 1000

                if isinstance(result, list):

                    result = [
                        {
                            "rank": rank,
                            "word": word,
                            "count": count
                        }
                        for rank, (word, count)
                        in enumerate(result, start=1)
                    ]

                results[analysis] = {
                    "execution_time_ms": round(
                        execution_time_ms, 3
                    ),
                    "results": result
                }

    except Exception:

        logging.exception("Text analysis failed")

        return error_response(
            "Internal analysis error", 500
        )

    # ---------------------------------
    # 6. Return JSON response
    # ---------------------------------

    total_execution_time_ms = (
        time.perf_counter() - request_start
    ) * 1000

    return jsonify({
        "status": "success",
        "filename": filename,
        "file_size_bytes": len(file_content),
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "analyses_requested": selected_analyses,
        "total_execution_time_ms": round(
            total_execution_time_ms, 3
        ),
        "analyses": results
    }), 200