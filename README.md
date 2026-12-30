@'
# pyeval-sandbox

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Testing](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![Evaluation](https://img.shields.io/badge/Domain-Code%20Evaluation%20%26%20RL%20Rewards-2ea44f)](#architecture--workflow)
[![Repo](https://img.shields.io/badge/GitHub-SANJITH--X%2Fpyeval--sandbox-181717?logo=github)](https://github.com/SANJITH-X/pyeval-sandbox)

A lightweight, reproducible **Python code evaluation sandbox** built to execute candidate or model-generated solutions against deterministic test suites, compute structured reward scores, and output machine- and human-readable benchmark reports (`report.json` and `report.md`).

> **Why I built this:** Evaluating code-generating LLMs and agentic patches requires strict separation between *execution*, *grading*, and *reporting*. `pyeval-sandbox` models that core evaluation loop cleanly with zero heavy infrastructure overhead.

---

## Architecture & Workflow

```text
tasks/<task_name>/                 sandbox.py                    grader.py                 eval_report.py
├── buggy.py             ──►   Runs code safely        ──►   Executes pytest     ──►   Aggregates pass/fail
└── test_solution.py           & captures output             & assigns rewards         → report.json & report.md