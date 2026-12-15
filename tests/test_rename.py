"""scripts/rename.py against a throwaway copy of the repo."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location("rename_script", ROOT / "scripts" / "rename.py")
rename = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rename)

PLACEHOLDERS = [rename.PH_ID, rename.PH_PACKAGE, rename.PH_DIST, rename.PH_WHEEL,
                rename.PH_SCRIPT, rename.PH_NAME, rename.PH_REPO]
# Files that keep the placeholders on purpose (see rename.py's docstring).
KEEP = {"scripts/rename.py", "docs/CONTRACT.md", "tests/test_rename.py"}
IGNORE = shutil.ignore_patterns(".git", ".venv", "build", "dist", "*.egg-info", "__pycache__",
                                ".pytest_cache", ".ruff_cache")
ARGS = ["--id", "acme.weather", "--name", "Acme Weather", "--repo", "acme/openhop-weather-plugin"]


@pytest.fixture
def copy(tmp_path: Path) -> Path:
    dest = tmp_path / "repo"
    shutil.copytree(ROOT, dest, ignore=IGNORE)
    return dest


def run(repo: Path, *args: str, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(repo / "scripts" / "rename.py"), *args],
                          capture_output=True, text=True, **kw)


def snapshot(repo: Path) -> dict[str, bytes]:
    return {p.relative_to(repo).as_posix(): p.read_bytes() for p in repo.rglob("*") if p.is_file()}


def leftovers(repo: Path) -> list[str]:
    found = []
    for rel, data in snapshot(repo).items():
        if rel in KEEP or rel.startswith("ui/fonts/"):
            continue
        text = data.decode("utf-8", errors="ignore")
        found += [f"{rel}: {ph}" for ph in PLACEHOLDERS if ph in text]
    return found


def test_rename_replaces_everything(copy: Path):
    result = run(copy, *ARGS)
    assert result.returncode == 0, result.stderr
    assert leftovers(copy) == []
    assert not (copy / "starter_example").exists()
    assert (copy / "acme_weather").is_dir()
    manifest = (copy / "openhop-plugin.json").read_text()
    assert '"id": "acme.weather"' in manifest
    assert '"entrypoint": "openhop-acme-weather"' in manifest
    pyproject = (copy / "pyproject.toml").read_text()
    assert 'name = "openhop-acme-weather-plugin"' in pyproject
    assert 'openhop-acme-weather = "acme_weather.main:main"' in pyproject
    assert 'repository = "acme/openhop-weather-plugin"' in pyproject
    assert "share/openhop/plugins/acme.weather" in pyproject


def test_custom_names_and_wheel_name_follow_dist(copy: Path):
    result = run(copy, *ARGS, "--package", "weather", "--dist", "acme-weather", "--script", "aw")
    assert result.returncode == 0, result.stderr
    assert (copy / "weather").is_dir()
    assert leftovers(copy) == []
    assert "openhop_acme_weather_plugin" not in "".join(
        p.read_text(errors="ignore") for p in copy.rglob("*.toml"))


def test_dry_run_changes_nothing(copy: Path):
    before = snapshot(copy)
    result = run(copy, *ARGS, "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "Would change" in result.stdout
    assert "Would rename" in result.stdout
    assert snapshot(copy) == before
    assert (copy / "starter_example").is_dir()


def test_second_run_refuses(copy: Path):
    assert run(copy, *ARGS).returncode == 0
    after_first = snapshot(copy)
    second = run(copy, "--id", "other.thing", "--name", "Other", "--repo", "a/b")
    assert second.returncode != 0
    assert "No placeholders found" in second.stderr
    assert snapshot(copy) == after_first


@pytest.mark.parametrize("bad", [
    ["--id", "Acme.Weather"],            # uppercase
    ["--id", ".weather"],                # leading dot
    ["--id", "acme weather"],            # space
    ["--id", "1acme"],                   # derived package starts with a digit
    ["--name", "x" * 41],                # too long
    ["--name", 'Say "hi"'],              # would break JSON
    ["--repo", "no-slash"],
    ["--repo", "a/b/c"],
    ["--package", "Bad-Package"],
    ["--package", "class"],
    ["--script", "has_underscore"],
    ["--dist", "-leading-dash"],
])
def test_bad_values_rejected(copy: Path, bad: list[str]):
    before = snapshot(copy)
    result = run(copy, *ARGS, *bad)
    assert result.returncode == 2, result.stdout
    assert "error:" in result.stderr
    assert snapshot(copy) == before


def test_derived_names():
    assert rename.derive("acme.weather") == {
        "package": "acme_weather", "dist": "openhop-acme-weather-plugin",
        "script": "openhop-acme-weather"}


def test_renamed_copy_tests_and_builds(copy: Path):
    needed = ["starter_example/main.py", "starter_example/service.py", "ui/index.html",
              "ui/js/app.js", "tests/openhop_fake.py"]
    missing = [n for n in needed if not (ROOT / n).exists()]
    if missing:
        pytest.skip(f"the rest of the template is not written yet: missing {missing}")
    assert run(copy, *ARGS).returncode == 0
    pytest_run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                 "--ignore=tests/test_rename.py"],
                                cwd=copy, capture_output=True, text=True)
    assert pytest_run.returncode == 0, pytest_run.stdout + pytest_run.stderr
    build = subprocess.run([sys.executable, "-m", "build", "--wheel"],
                           cwd=copy, capture_output=True, text=True)
    assert build.returncode == 0, build.stdout + build.stderr
    wheels = list((copy / "dist").glob("openhop_acme_weather_plugin-*.whl"))
    assert len(wheels) == 1
    check = subprocess.run([sys.executable, "scripts/check_wheel_ui.py", str(wheels[0])],
                           cwd=copy, capture_output=True, text=True)
    assert check.returncode == 0, check.stdout + check.stderr
