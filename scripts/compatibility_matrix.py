"""Plan installed-wheel tests for supported Python and pandas combinations."""

import json
import os
from pathlib import Path

PYTHON_MINORS = range(10, 15)

# Each entry uses the CPython wheel range for that pandas release.
# Older pandas wheels require NumPy 1.x to avoid a binary ABI mismatch.
PANDAS_RELEASES = (
    ("1.5.3", range(10, 12), "==1.26.4"),
    ("2.0.3", range(10, 12), "==1.26.4"),
    ("2.1.4", range(10, 13), "==1.26.4"),
    ("2.2.3", range(10, 14), ">=2,<3"),
    ("2.3.3", range(10, 15), ">=2,<3"),
    ("3.1.2", range(11, 15), ">=2,<3"),
)


def main() -> None:
    # Keep a core-dependency-only install for every supported Python version.
    jobs = [
        {"python": f"3.{minor}", "pandas": "", "numpy": "", "pyarrow": "", "label": "core"}
        for minor in PYTHON_MINORS
    ]
    summary = [
        "### Python and pandas compatibility",
        "",
        "| pandas | Python with PyArrow | Excluded Python versions |",
        "| --- | --- | --- |",
    ]
    for pandas_version, supported, numpy_constraint in PANDAS_RELEASES:
        for minor in supported:
            # PyArrow 26 requires NumPy 2 and does not ship Python 3.10 wheels.
            pyarrow_version = "25.0.1" if minor == 10 or numpy_constraint.startswith("==1.") else "26.0.1"
            jobs.append({
                "python": f"3.{minor}",
                "pandas": pandas_version,
                "numpy": numpy_constraint,
                "pyarrow": pyarrow_version,
                "label": f"pandas {pandas_version}, PyArrow {pyarrow_version}",
            })
        tested = ", ".join(f"3.{minor}" for minor in supported)
        excluded = ", ".join(f"3.{minor}" for minor in PYTHON_MINORS if minor not in supported)
        summary.append(f"| {pandas_version} | {tested} | {excluded or 'None'} |")
    summary.extend(["", "Excluded versions lack a supported pandas wheel for that release."])

    matrix = json.dumps({"include": jobs}, separators=(",", ":"))
    print(matrix)
    if output := os.getenv("GITHUB_OUTPUT"):
        with Path(output).open("a", encoding="utf-8") as stream:
            print(f"matrix={matrix}", file=stream)
    if report := os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(report).open("a", encoding="utf-8") as stream:
            print("\n".join(summary), file=stream)


if __name__ == "__main__":
    main()
