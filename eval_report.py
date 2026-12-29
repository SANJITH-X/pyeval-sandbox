from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from grader import grade_code_ast
except ImportError:
    from Marks import grade_code_ast

from sandbox import run_in_sandbox


@dataclass
class TaskEvalResult:
    task: str
    candidate: str
    status: str
    pytest_reward: float
    ast_penalty: float
    final_reward: float
    passed: int
    failed: int
    errors: int
    duration_sec: float
    notes: list[str]


FIXED_SOLUTIONS: dict[str, str] = {
    "task_01_clamp": (
        "def clamp(value: int, low: int, high: int) -> int:\n"
        "    return max(low, min(high, value))\n"
    ),
    "task_02_chunking": (
        "def chunk_list(items: list, size: int) -> list[list]:\n"
        "    if size <= 0:\n"
        "        raise ValueError(\"size must be positive\")\n"
        "    return [items[i : i + size] for i in range(0, len(items), size)]\n"
    ),
}


def evaluate_task(
    task_dir: Path,
    candidate_label: str,
    candidate_code: str,
    timeout_sec: float = 5.0,
) -> TaskEvalResult:
    test_code = (task_dir / "test_solution.py").read_text(encoding="utf-8")

    sandbox_res = run_in_sandbox(candidate_code, test_code, timeout_sec=timeout_sec)
    ast_res = grade_code_ast(candidate_code)

    final_reward = round(max(0.0, sandbox_res.reward - ast_res.penalty), 4)
    notes = list(ast_res.notes)
    if sandbox_res.status == "TIMEOUT":
        notes.append(sandbox_res.stderr.strip())

    return TaskEvalResult(
        task=task_dir.name,
        candidate=candidate_label,
        status=sandbox_res.status,
        pytest_reward=sandbox_res.reward,
        ast_penalty=ast_res.penalty,
        final_reward=final_reward,
        passed=sandbox_res.passed,
        failed=sandbox_res.failed,
        errors=sandbox_res.errors,
        duration_sec=sandbox_res.duration_sec,
        notes=notes,
    )


def main() -> None:
    task_dirs = sorted((ROOT / "tasks").glob("task_*"))
    results: list[TaskEvalResult] = []

    for task_dir in task_dirs:
        buggy_path = task_dir / "buggy.py"
        if buggy_path.exists():
            results.append(
                evaluate_task(
                    task_dir,
                    "buggy.py",
                    buggy_path.read_text(encoding="utf-8"),
                )
            )

        fixed_code = FIXED_SOLUTIONS.get(task_dir.name)
        if fixed_code is not None:
            results.append(evaluate_task(task_dir, "fixed_solution", fixed_code))

    (ROOT / "report.json").write_text(
        json.dumps([asdict(r) for r in results], indent=2),
        encoding="utf-8",
    )

    lines = [
        "# PyEval-Sandbox Benchmark Report",
        "",
        "| Task | Candidate | Status | Pytest | AST Penalty | Final Reward | Time (s) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results:
        lines.append(
            f"| {r.task} | {r.candidate} | {r.status} | {r.pytest_reward} | "
            f"-{r.ast_penalty} | **{r.final_reward}** | {r.duration_sec} |"
        )

    report_md = ROOT / "report.md"
    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(report_md.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
