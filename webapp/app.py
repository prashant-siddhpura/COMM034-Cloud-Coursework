import os
import time
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, render_template, request
from api_client import analyze_file, get_identity_token


app = Flask(__name__)

MAX_WORKERS = 5
MAX_FILES = 14
MAX_FILE_SIZE = 5 * 1024 * 1024

app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

AVAILABLE_ANALYSES = {
    "word_frequency": "Word Frequency",
    "sentence_start_frequency": "Sentence Start Frequency",
    "sentence_length_statistics": "Sentence Length Statistics"
}


@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "GET":
        return render_template(
            "index.html",
            analyses=AVAILABLE_ANALYSES
        )

    selected = request.form.getlist("analyses")
    files = request.files.getlist("files")
    mode = request.form.get("mode", "parallel")

    def show_error(message):
        return render_template(
            "index.html",
            analyses=AVAILABLE_ANALYSES,
            error=message
        ), 400

    if not selected:
        return show_error("Select at least one analysis.")

    if any(a not in AVAILABLE_ANALYSES for a in selected):
        return show_error("Invalid analysis selection.")

    if mode not in {"parallel", "sequential"}:
        return show_error("Invalid processing mode.")

    files = [file for file in files if file.filename]

    if not files:
        return show_error("Upload at least one text file.")

    if len(files) > MAX_FILES:
        return show_error(
            f"A maximum of {MAX_FILES} files is allowed."
        )

    prepared_files = []

    for file in files:

        if not file.filename.lower().endswith(".txt"):
            return show_error(
                f"Invalid file type: {file.filename}"
            )

        content = file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            return show_error(
                f"{file.filename} exceeds the 5 MiB limit."
            )

        prepared_files.append(
            (file.filename, content)
        )

    try:
        token = get_identity_token()

    except Exception:
        app.logger.exception("Authentication failed")

        return render_template(
            "index.html",
            analyses=AVAILABLE_ANALYSES,
            error="Cloud authentication failed."
        ), 503

    start_time = time.perf_counter()

    def process_file(file_data):

        filename, content = file_data

        return analyze_file(
            filename,
            content,
            selected,
            token
        )

    if mode == "parallel":

        with ThreadPoolExecutor(
            max_workers=MAX_WORKERS
        ) as executor:

            results = list(
                executor.map(
                    process_file,
                    prepared_files
                )
            )

    else:

        results = [
            process_file(file_data)
            for file_data in prepared_files
        ]

    total_time_ms = round(
        (time.perf_counter() - start_time) * 1000,
        3
    )

    successful = sum(
        result.get("status") == "success"
        for result in results
    )

    summary = {
        "total_files": len(prepared_files),
        "successful": successful,
        "failed": len(prepared_files) - successful,
        "processing_mode": mode,
        "total_time_ms": total_time_ms,
        "workers": (
            min(MAX_WORKERS, len(prepared_files))
            if mode == "parallel"
            else 1
        )
    }

    return render_template(
        "index.html",
        analyses=AVAILABLE_ANALYSES,
        selected=selected,
        results=results,
        summary=summary
    )


@app.errorhandler(413)
def request_too_large(error):

    return render_template(
        "index.html",
        analyses=AVAILABLE_ANALYSES,
        error="Total upload size exceeds the allowed limit."
    ), 413


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )