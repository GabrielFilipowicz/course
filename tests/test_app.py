import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_app_starts_when_run_directly():
    process = subprocess.Popen(
        [sys.executable, "src/app.py"],
        cwd=REPO_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    try:
        deadline = time.time() + 10
        last_output = ""
        while time.time() < deadline:
            if process.poll() is not None:
                last_output = process.stdout.read() if process.stdout else ""
                break

            try:
                response = httpx.get("http://127.0.0.1:8000/activities", timeout=1.0)
                if response.status_code == 200:
                    break
            except httpx.HTTPError:
                pass

            time.sleep(0.25)
        else:
            last_output = process.stdout.read() if process.stdout else ""

        response = httpx.get("http://127.0.0.1:8000/activities", timeout=2.0)
        assert response.status_code == 200
    finally:
        if process.poll() is None:
            process.send_signal(signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

        if process.stdout:
            process.stdout.close()
