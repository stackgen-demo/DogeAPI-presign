import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Dict

ROOT: Path = Path(__file__).resolve().parent.parent


def _env() -> Dict[str, str]:
    env = dict(os.environ)
    env.update(
        AWS_DEFAULT_REGION="us-east-1",
        AWS_ACCESS_KEY_ID="dummy",
        AWS_SECRET_ACCESS_KEY="dummy",
        PYTHONUNBUFFERED="1",
    )
    return env


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def test_server_starts_and_serves_openapi() -> None:
    port = _free_port()
    env = _env()
    env["FLASK_APP"] = "main.py"
    proc = subprocess.Popen(
        [sys.executable, "-m", "flask", "run", "--host", "127.0.0.1", "--port", str(port)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}/docs/openapi.yaml"
    try:
        body = b""
        status = 0
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(url, timeout=2) as resp:
                    status = resp.status
                    body = resp.read()
                break
            except OSError:
                time.sleep(0.3)
        assert status == 200
        assert body == (ROOT / "docs" / "openapi.yaml").read_bytes()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def test_debug_mode_is_off() -> None:
    proc = subprocess.Popen(
        [sys.executable, "main.py"],
        cwd=ROOT,
        env=_env(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        banner = ""
        assert proc.stdout is not None
        deadline = time.time() + 30
        while time.time() < deadline:
            line = proc.stdout.readline()
            if not line:
                break
            banner += line
            if "Debug mode" in line:
                break
        assert "Debug mode: off" in banner, banner
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
