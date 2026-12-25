"""
Integration test for the DWR reconciliation demo pipeline.

Run from any directory:
    python demo/test_pipeline.py
    pytest demo/test_pipeline.py
"""
import subprocess
import sys
import shutil
from pathlib import Path


DEMO_DIR = Path(__file__).parent
MARKDOWN_DIR = DEMO_DIR / "markdown_output"


def check(results: list[bool], label: str, ok: bool, detail: str = "") -> bool:
    results.append(ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"  ({detail})" if detail else ""))
    return ok


def run(script: str, timeout: int = 15) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(DEMO_DIR / script)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, cwd=str(DEMO_DIR.parent),
    )


def run_pipeline_checks(verbose: bool = True) -> list[bool]:
    results: list[bool] = []

    if verbose:
        print("=" * 50)
        print("DWR Pipeline Integration Test")
        print("=" * 50)
        print("\nDependencies")

    for pkg, install in [("pydantic", "pydantic"), ("fitz", "pymupdf")]:
        try:
            __import__(pkg)
            check(results, f"import {pkg}", True)
        except ImportError:
            check(results, f"import {pkg}", False, f"not installed — pip install {install}")

    if verbose:
        print("\nMock data generation")
    if MARKDOWN_DIR.exists():
        shutil.rmtree(MARKDOWN_DIR)
    result = run("generate_mock_dwr.py")
    md_files = list(MARKDOWN_DIR.glob("*.md")) if MARKDOWN_DIR.exists() else []
    check(
        results,
        "generate 6 markdown files",
        result.returncode == 0 and len(md_files) >= 6,
        f"{len(md_files)} files" if md_files else result.stderr[:120],
    )

    if verbose:
        print("\nReconciliation")
    result = run("reconcile.py", timeout=30)
    output = result.stdout
    check(results, "reconcile.py exits 0", result.returncode == 0,
          result.stderr[:120] if result.returncode != 0 else "")
    check(results, "output contains report header", "RECONCILIATION REPORT" in output)
    check(results, "output contains line items", any(k in output for k in ("MATCH", "FLAG", "NEW", "MISSING")))

    if verbose:
        print("\nExpected results")
    check(results, "CO-99 has FLAG items", "FLAG" in output)
    check(results, "CO-99 Foreman variance is +25%", "+25.0%" in output)
    check(results, "CO-99 Flagperson is NEW", "Flagperson" in output and "NEW" in output)
    check(results, "CO-21 pair in output", "CO-21" in output)
    check(results, "CO-56 pair in output", "CO-56" in output)
    check(results, "overall totals match fixture", "Total line items: 22" in output and "Matches: 17" in output)

    if verbose:
        total = len(results)
        passed = sum(results)
        print(f"\n{'=' * 50}")
        print(f"{'ALL PASS' if all(results) else 'FAILED'}  {passed}/{total} tests passed")
        print("=" * 50)
    return results


def test_demo_pipeline():
    results = run_pipeline_checks(verbose=False)
    assert all(results), f"{sum(results)}/{len(results)} checks passed"


if __name__ == "__main__":
    sys.exit(0 if all(run_pipeline_checks(verbose=True)) else 1)
