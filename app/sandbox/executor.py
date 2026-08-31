from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ScriptExecutionResult:
    exit_code: int
    stdout: str
    stderr: str
    timed_out: bool


def run_script(
    script_path: Path,
    target_url: str,
    timeout_seconds: int = 15,
) -> ScriptExecutionResult:
    try:
        result = subprocess.run(
            [sys.executable, str(script_path), target_url],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )

        return ScriptExecutionResult(
            exit_code=result.returncode,
            stdout=result.stdout,
            stderr=result.stderr,
            timed_out=False,
        )

    except subprocess.TimeoutExpired as error:
        return ScriptExecutionResult(
            exit_code=-1,
            stdout=error.stdout or "",
            stderr=error.stderr or "Script timed out",
            timed_out=True,
        )