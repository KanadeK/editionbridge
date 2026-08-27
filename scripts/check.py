"""Run EditionBridge's complete local, CI, and release acceptance gate."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from collections.abc import Sequence
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
DIST = ROOT / "dist"
VERSION = "0.1.0"


def run(
    command: Sequence[str | Path],
    *,
    environment: dict[str, str],
    expected: int = 0,
) -> subprocess.CompletedProcess[str]:
    printable = " ".join(str(part) for part in command)
    print(f"+ {printable}", flush=True)
    result = subprocess.run(
        [str(part) for part in command],
        cwd=ROOT,
        env=environment,
        text=True,
        check=False,
    )
    if result.returncode != expected:
        raise SystemExit(
            f"CHECK FAILED: expected exit {expected}, got {result.returncode}: {printable}"
        )
    return result


def check_markdown_links() -> None:
    link_pattern = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)")
    failures: list[str] = []
    for document in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in document.relative_to(ROOT).parts):
            continue
        for target in link_pattern.findall(document.read_text(encoding="utf-8")):
            clean_target = target.split("#", maxsplit=1)[0]
            if not clean_target or "://" in clean_target or clean_target.startswith("mailto:"):
                continue
            resolved = (document.parent / clean_target).resolve()
            if not resolved.exists():
                failures.append(f"{document.relative_to(ROOT)} -> {target}")
    if failures:
        raise SystemExit("CHECK FAILED: broken local Markdown links:\n" + "\n".join(failures))
    print("PASS: local Markdown links", flush=True)


def check_examples(python: Path, temporary: Path, environment: dict[str, str]) -> None:
    run(
        [python, "-m", "editionbridge", "--help"],
        environment=environment,
    )
    for name in ("three-editions", "boundary"):
        run(
            [python, "-m", "editionbridge", "validate", EXAMPLES / f"{name}.json"],
            environment=environment,
        )

    normal_output = temporary / "three-editions"
    boundary_output = temporary / "boundary"
    run(
        [
            python,
            "-m",
            "editionbridge",
            "compile",
            EXAMPLES / "three-editions.json",
            "--out",
            normal_output,
        ],
        environment=environment,
    )
    run(
        [
            python,
            "-m",
            "editionbridge",
            "compile",
            EXAMPLES / "boundary.json",
            "--out",
            boundary_output,
        ],
        environment=environment,
    )
    invalid_output = temporary / "invalid"
    run(
        [
            python,
            "-m",
            "editionbridge",
            "compile",
            EXAMPLES / "invalid-order.json",
            "--out",
            invalid_output,
        ],
        environment=environment,
        expected=2,
    )
    if invalid_output.exists():
        raise SystemExit("CHECK FAILED: invalid input created an output directory")

    expected_files = {
        "reading-plan.md",
        "reading-plan.csv",
        "reading-plan.json",
        "reading-plan.html",
    }
    for output in (normal_output, boundary_output):
        actual_files = {path.name for path in output.iterdir()}
        if actual_files != expected_files:
            raise SystemExit(f"CHECK FAILED: unexpected artifact contract in {output}")

    normal = json.loads((normal_output / "reading-plan.json").read_text(encoding="utf-8"))
    statuses = {
        page_range["status"]
        for assignment in normal["assignments"]
        for page_range in assignment["editions"]
    }
    if statuses != {"exact", "interpolated"}:
        raise SystemExit("CHECK FAILED: success example lost exact/interpolated evidence")

    boundary = json.loads((boundary_output / "reading-plan.json").read_text(encoding="utf-8"))
    whole_target = boundary["assignments"][0]["editions"][1]["pages"]
    single_target = boundary["assignments"][1]["editions"][1]["pages"]
    if whole_target != {"start": 100, "end": 105}:
        raise SystemExit("CHECK FAILED: boundary example lost the declared content bounds")
    if single_target != {"start": 101, "end": 101}:
        raise SystemExit("CHECK FAILED: compressed range did not preserve its target page")
    print("PASS: README commands and committed success/boundary/failure examples", flush=True)


def check_archives(wheel: Path, source: Path) -> None:
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        required_suffixes = {
            "editionbridge/__init__.py",
            "editionbridge/__main__.py",
            "editionbridge/cli.py",
            "editionbridge/mapping.py",
            "editionbridge/model.py",
            "editionbridge/render.py",
        }
        if not required_suffixes <= names:
            raise SystemExit(f"CHECK FAILED: wheel is missing {sorted(required_suffixes - names)}")
        if any(name.startswith("tests/") for name in names):
            raise SystemExit("CHECK FAILED: wheel unexpectedly contains tests")
        metadata_name = next(name for name in names if name.endswith(".dist-info/METADATA"))
        entry_name = next(name for name in names if name.endswith(".dist-info/entry_points.txt"))
        metadata = archive.read(metadata_name).decode("utf-8")
        entries = archive.read(entry_name).decode("utf-8")
        if f"Version: {VERSION}" not in metadata or "Content-Type: text/markdown" not in metadata:
            raise SystemExit("CHECK FAILED: wheel metadata version/readme contract is missing")
        if "Requires-Dist:" in metadata:
            raise SystemExit("CHECK FAILED: wheel unexpectedly has a runtime dependency")
        if "editionbridge = editionbridge.cli:main" not in entries:
            raise SystemExit("CHECK FAILED: wheel console entry point is missing")
        if not any(name.endswith(".dist-info/licenses/LICENSE") for name in names):
            raise SystemExit("CHECK FAILED: wheel license is missing")

    with tarfile.open(source, "r:gz") as archive:
        names = set(archive.getnames())
        prefix = f"editionbridge-{VERSION}/"
        required = {
            f"{prefix}README.md",
            f"{prefix}CHANGELOG.md",
            f"{prefix}LICENSE",
            f"{prefix}pyproject.toml",
            f"{prefix}examples/three-editions.json",
            f"{prefix}scripts/check.py",
            f"{prefix}src/editionbridge/mapping.py",
        }
        if not required <= names:
            raise SystemExit(f"CHECK FAILED: sdist is missing {sorted(required - names)}")
    print("PASS: wheel and sdist contents", flush=True)


def venv_python(virtual_environment: Path) -> Path:
    if os.name == "nt":
        return virtual_environment / "Scripts" / "python.exe"
    return virtual_environment / "bin" / "python"


def console_script(virtual_environment: Path) -> Path:
    if os.name == "nt":
        return virtual_environment / "Scripts" / "editionbridge.exe"
    return virtual_environment / "bin" / "editionbridge"


def check_installed_wheel(
    uv: str,
    wheel: Path,
    temporary: Path,
    environment: dict[str, str],
) -> None:
    virtual_environment = temporary / "installed"
    run([uv, "venv", "--python", sys.executable, virtual_environment], environment=environment)
    python = venv_python(virtual_environment)
    command = console_script(virtual_environment)
    run(
        [uv, "pip", "install", "--python", python, "--no-deps", wheel],
        environment=environment,
    )
    run([command, "--version"], environment=environment)
    run(
        [command, "validate", EXAMPLES / "three-editions.json"],
        environment=environment,
    )
    output = temporary / "installed-output"
    run(
        [command, "compile", EXAMPLES / "three-editions.json", "--out", output],
        environment=environment,
    )
    document = json.loads((output / "reading-plan.json").read_text(encoding="utf-8"))
    if document["generated_by"] != "EditionBridge 0.1.0":
        raise SystemExit("CHECK FAILED: installed CLI produced the wrong version contract")
    invalid_output = temporary / "installed-invalid"
    run(
        [command, "compile", EXAMPLES / "invalid-order.json", "--out", invalid_output],
        environment=environment,
        expected=2,
    )
    if invalid_output.exists():
        raise SystemExit("CHECK FAILED: installed CLI created output for invalid input")
    print("PASS: clean wheel install and installed console entry point", flush=True)


def main() -> None:
    uv = shutil.which("uv")
    if uv is None:
        raise SystemExit("CHECK FAILED: uv is not installed")

    environment = os.environ.copy()
    environment.setdefault("UV_CACHE_DIR", str(ROOT / ".uv-cache"))
    environment.setdefault("PYTHONUTF8", "1")

    run([uv, "lock", "--check"], environment=environment)
    run([uv, "audit", "--locked"], environment=environment)
    run([sys.executable, "-m", "ruff", "format", "--check", "."], environment=environment)
    run([sys.executable, "-m", "ruff", "check", "."], environment=environment)
    run([sys.executable, "-m", "mypy", "src"], environment=environment)
    with tempfile.TemporaryDirectory(prefix=".editionbridge-check-", dir=ROOT) as temporary_name:
        temporary = Path(temporary_name)
        run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "--cov=editionbridge",
                "--cov-branch",
                "--cov-report=term-missing",
                "--basetemp",
                temporary / "pytest",
            ],
            environment=environment,
        )
        check_markdown_links()
        check_examples(Path(sys.executable), temporary, environment)
        run(
            [
                sys.executable,
                "-m",
                "build",
                "--no-isolation",
                "--outdir",
                DIST,
                ".",
            ],
            environment=environment,
        )
        expected_names = {
            f"editionbridge-{VERSION}-py3-none-any.whl",
            f"editionbridge-{VERSION}.tar.gz",
        }
        actual_names = {path.name for path in DIST.iterdir()}
        if actual_names != expected_names:
            raise SystemExit(f"CHECK FAILED: unexpected dist artifacts {sorted(actual_names)}")
        wheel = DIST / f"editionbridge-{VERSION}-py3-none-any.whl"
        source = DIST / f"editionbridge-{VERSION}.tar.gz"
        check_archives(wheel, source)
        check_installed_wheel(uv, wheel, temporary, environment)

    print("CHECK: PASS", flush=True)


if __name__ == "__main__":
    main()
