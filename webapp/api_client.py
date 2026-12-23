import os
import json
import time
import subprocess

import requests
from google.auth.transport.requests import Request
from google.oauth2 import id_token


API_URL = os.getenv(
    "API_URL",
    "https://text-analysis-api-vtkqffenwq-nw.a.run.app"
).rstrip("/")


def get_identity_token():
    """Authenticate locally or from a deployed Cloud Run service."""

    if os.getenv("K_SERVICE"):
        return id_token.fetch_id_token(Request(), API_URL)

    command = "gcloud.cmd" if os.name == "nt" else "gcloud"

    return subprocess.check_output(
        [command, "auth", "print-identity-token"],
        text=True
    ).strip()


def analyze_file(filename, file_content, analyses, token):
    """Send one file to the cloud analysis function."""

    start_time = time.perf_counter()

    try:
        response = requests.post(
            f"{API_URL}/analyze",
            headers={
                "Authorization": f"Bearer {token}"
            },
            files={
                "file": (
                    filename,
                    file_content,
                    "text/plain"
                )
            },
            data={
                "analyses": json.dumps(analyses)
            },
            timeout=90
        )

        response.raise_for_status()

        result = response.json()

        result["client_response_time_ms"] = round(
            (time.perf_counter() - start_time) * 1000,
            3
        )

        return result

    except requests.RequestException as error:
        return {
            "filename": filename,
            "status": "error",
            "error": str(error)
        }