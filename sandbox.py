from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


@dataclass
class SandboxResult:
    status: str          # "PASS", "PARTIAL", "FAIL", or "TIMEOUT"
    reward: float        # 0.0 to 1.0
    passed: int
    failed: int
    errors: int
    duration_sec: float
    stdout: str
    stderr: str


def _parse_pytest_counts(output: str) -> tuple[int, int, int]:
    """Extract (passed, failed, errors) from pytest's final summary line."""
    passed = int(m.group(1)) if (m := re.search(r"(\d+)\s+passed\b", output)) else 0
    failed = int(m.group(1)) if (m := re.search(r"(\d+)\s+failed\b", output)) else 0
    errors = int(m.group(1)) if (m := re.search(r"(\d+)\s+error(?:s)?\b", output)) else 0
    return passed, failed, errors


def run_in_sandbox(
    solution_code: str,
    test_code: str,
    timeout_sec: float = 5.0,
) -> SandboxResult:
    """Run candidate Python code against a pytest suite in an isolated temp directory."""
    start_time = time.perf_counter()

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        (tmp_path / "solution.py").write_text(solution_code, encoding="utf-8")
        (tmp_path / "test_solution.py").write_text(test_code, encoding="utf-8")

        cmd = [sys.executable, "-m", "pytest", "test_solution.py", "-q", "--tb=short"]

        try:
            proc = subprocess.run(
                cmd,
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            duration = round(time.perf_counter() - start_time, 4)
            combined = f"{proc.stdout}\n{proc.stderr}"
            passed, failed, errors = _parse_pytest_counts(combined)
            total = passed + failed + errors

            if total > 0:
                reward = round(passed / total, 4)
            else:
                reward = 1.0 if proc.returncode == 0 else 0.0

            if proc.returncode == 0 and total > 0:
                status = "PASS"
            elif passed > 0:
                status = "PARTIAL"
            else:
                status = "FAIL"

            return SandboxResult(
                status=status,
                reward=reward,
                passed=passed,
                failed=failed,
                errors=errors,
                duration_sec=duration,
                stdout=proc.stdout,
                stderr=proc.stderr,
            )

        except subprocess.TimeoutExpired as exc:
            duration = round(time.perf_counter() - start_time, 4)
            return SandboxResult(
                status="TIMEOUT",
                reward=0.0,
                passed=0,
                failed=0,
                errors=1,
                duration_sec=duration,
                stdout=exc.stdout or "",
                stderr=f"Execution exceeded {timeout_sec}s limit.",
            )


if __name__ == "__main__":
    sample_tests = (
        "from solution import add\n"
        "def test_positive(): assert add(2, 3) == 5\n"
        "def test_zero(): assert add(0, 0) == 0\n"
        "def test_negative(): assert add(-2, 5) == 3\n"
        "def test_floats(): assert add(1.5, 2.5) == 4.0\n"
    )

    cases = {
        "all_pass": "def add(a, b): return a + b\n",
        "partial":  "def add(a, b): return a + b if a >= 0 and b >= 0 else 0\n",
        "all_fail": "def add(a, b): return -999\n",
        "hang":     "def add(a, b):\n    while True: pass\n",
    }

    for name, code in cases.items():
        res = run_in_sandbox(code, sample_tests, timeout_sec=2.0)
        print(
            f"[{name}] status={res.status} reward={res.reward} "
            f"({res.passed}/{res.passed + res.failed + res.errors}) time={res.duration_sec}s"
        )