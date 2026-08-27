from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "editionbridge", *arguments],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_three_editions_example_compiles_with_exact_and_interpolated_results(
    tmp_path: Path,
) -> None:
    output = tmp_path / "three-editions"

    result = run_cli("compile", str(EXAMPLES / "three-editions.json"), "--out", str(output))

    assert result.returncode == 0, result.stderr
    document = json.loads((output / "reading-plan.json").read_text(encoding="utf-8"))
    statuses = {
        page_range["status"]
        for assignment in document["assignments"]
        for page_range in assignment["editions"]
    }
    assert statuses == {"exact", "interpolated"}
    assert len(document["assignments"]) == 5


def test_boundary_example_covers_content_ends_and_compression(tmp_path: Path) -> None:
    output = tmp_path / "boundary"

    result = run_cli("compile", str(EXAMPLES / "boundary.json"), "--out", str(output))

    assert result.returncode == 0, result.stderr
    document = json.loads((output / "reading-plan.json").read_text(encoding="utf-8"))
    whole_target = document["assignments"][0]["editions"][1]
    single_target = document["assignments"][1]["editions"][1]
    assert whole_target["pages"] == {"start": 100, "end": 105}
    assert single_target["pages"] == {"start": 101, "end": 101}


def test_invalid_order_example_fails_with_repair_and_no_output(tmp_path: Path) -> None:
    output = tmp_path / "invalid"

    result = run_cli("compile", str(EXAMPLES / "invalid-order.json"), "--out", str(output))

    assert result.returncode == 2
    assert "not strictly increasing" in result.stderr
    assert "Fix:" in result.stderr
    assert not output.exists()
