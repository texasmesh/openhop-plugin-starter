"""scripts/check_site_docs.py: the docs/site.json rules in docs/SITE.md."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location("check_site_docs",
                                              ROOT / "scripts" / "check_site_docs.py")
site_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site_docs)


def make(tmp_path: Path, site, files: dict[str, str] | None = None) -> Path:
    docs = tmp_path / "docs"
    docs.mkdir()
    if site is not None:
        text = site if isinstance(site, str) else json.dumps(site)
        (docs / "site.json").write_text(text, encoding="utf-8")
    for name, body in (files or {}).items():
        (docs / name).write_text(body, encoding="utf-8")
    return tmp_path


def test_the_starters_own_docs_are_valid():
    errors, warnings = site_docs.check(ROOT)
    assert errors == []
    assert warnings == []


def test_no_site_json_publishes_nothing(tmp_path):
    assert site_docs.check(make(tmp_path, None)) == ([], [])


def test_valid_pages(tmp_path):
    root = make(tmp_path, {"pages": [
        {"file": "USING.md", "title": "Using it"},
        {"file": "WEATHER_ALERTS.md", "title": "Weather alerts"},
        {"file": "FAQ.md", "title": "Questions", "slug": "faq"},
    ]}, {"USING.md": "# Using\n", "WEATHER_ALERTS.md": "# Alerts\n", "FAQ.md": "# FAQ\n"})
    assert site_docs.check(root) == ([], [])


def test_not_json_or_not_a_manifest(tmp_path):
    errors, _ = site_docs.check(make(tmp_path, "{nope"))
    assert "not valid JSON" in errors[0]


def test_no_pages_array(tmp_path):
    errors, _ = site_docs.check(make(tmp_path, {"page": []}))
    assert '"pages" array' in errors[0]


def test_bad_file_names(tmp_path):
    root = make(tmp_path, {"pages": [
        {"file": "../README.md", "title": "x"},
        {"file": "sub/A.md", "title": "x"},
        {"file": "notes.txt", "title": "x"},
    ]})
    errors, _ = site_docs.check(root)
    assert len(errors) == 3
    assert all("directly in docs/" in e for e in errors)


def test_missing_file_and_bad_title(tmp_path):
    errors, _ = site_docs.check(make(tmp_path, {"pages": [{"file": "GONE.md", "title": ""}]}))
    assert any("title must be" in e for e in errors)
    assert any("does not exist" in e for e in errors)


def test_reserved_duplicate_and_bad_slugs(tmp_path):
    root = make(tmp_path, {"pages": [
        {"file": "INDEX.md", "title": "Index"},
        {"file": "A.md", "title": "A", "slug": "same"},
        {"file": "B.md", "title": "B", "slug": "same"},
        {"file": "C.md", "title": "C", "slug": "Not OK"},
    ]}, {n: "# x\n" for n in ("INDEX.md", "A.md", "B.md", "C.md")})
    errors, _ = site_docs.check(root)
    assert any("'index' is reserved" in e for e in errors)
    assert any("already used" in e for e in errors)
    assert any("'Not OK' must match" in e for e in errors)
    assert len(errors) == 3


def test_too_many_pages(tmp_path):
    names = [f"P{i}.md" for i in range(31)]
    root = make(tmp_path, {"pages": [{"file": n, "title": n} for n in names]},
                {n: "# x\n" for n in names})
    errors, _ = site_docs.check(root)
    assert errors == ["31 pages; at most 30 are published"]


def test_page_too_large(tmp_path):
    root = make(tmp_path, {"pages": [{"file": "BIG.md", "title": "Big"}]},
                {"BIG.md": "x" * (256 * 1024 + 1)})
    errors, _ = site_docs.check(root)
    assert "pages are read up to" in errors[0]


def test_raw_html_is_a_warning_outside_code(tmp_path):
    body = (
        "# Title\n"
        '<p align="center"><img src="logo.png"></p>\n'
        "Use `<b>` in a code span.\n"
        "```html\n<div>in a fence</div>\n```\n"
        "a < b and b > c\n"
    )
    root = make(tmp_path, {"pages": [{"file": "USING.md", "title": "Using"}]}, {"USING.md": body})
    errors, warnings = site_docs.check(root)
    assert errors == []
    assert len(warnings) == 1
    assert "USING.md:2" in warnings[0]
