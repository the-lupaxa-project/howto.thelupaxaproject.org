from collections.abc import Iterator
from pathlib import Path
from typing import cast

import pytest

from howto_mkdocs.errors import HowtoError
from howto_mkdocs.scan import _TOKEN_RE, RESERVED_CATEGORIES, SKIP_NAMES, category_display_name, scan_howtos

VALID = """---
title: How to Add a HowTo
card_title: Add a HowTo
summary: Drop a Markdown file under howtos.
tags:
  - site
  - howto
added: "2026-12-08T12:00:00+00:00"
---

Body here.
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_scan_constants() -> None:
    assert frozenset({"README", "README.md"}) == SKIP_NAMES
    assert frozenset({"tags"}) == RESERVED_CATEGORIES
    assert _TOKEN_RE.pattern == r"^[a-z0-9]+(-[a-z0-9]+)*$"


def test_scan_one_level_skips_readme_and_dotfiles(tmp_path: Path) -> None:
    site = tmp_path / "site"
    _write(site / "add-a-howto.md", VALID)
    _write(site / "README.md", "ignore")
    _write(site / "README", "ignore")
    _write(site / ".gitkeep", "")
    _write(tmp_path / "README.md", "ignore")
    _write(tmp_path / ".gitkeep", "")
    howtos = scan_howtos(tmp_path)
    assert len(howtos) == 1
    item = howtos[0]
    assert item.category == "site"
    assert item.slug == "add-a-howto"
    assert item.path == site / "add-a-howto.md"
    assert item.title == "How to Add a HowTo"
    assert item.card_title == "Add a HowTo"
    assert item.summary == "Drop a Markdown file under howtos."
    assert item.tags == ("site", "howto")
    assert item.added.isoformat() == "2026-12-08T12:00:00+00:00"
    assert item.body == "Body here.\n"


def test_same_slug_different_categories_allowed(tmp_path: Path) -> None:
    _write(tmp_path / "site" / "add.md", VALID)
    _write(tmp_path / "git" / "add.md", VALID)
    found = sorted((item.category, item.slug) for item in scan_howtos(tmp_path))
    assert found == [("git", "add"), ("site", "add")]


def test_file_directly_under_root_fails(tmp_path: Path) -> None:
    _write(tmp_path / "add.md", VALID)
    with pytest.raises(HowtoError, match=r"howtos/<category>/<file>"):
        scan_howtos(tmp_path)


def test_nested_path_fails(tmp_path: Path) -> None:
    _write(tmp_path / "site" / "nested" / "x.md", VALID)
    with pytest.raises(HowtoError, match=r"howtos/<category>/<file>"):
        scan_howtos(tmp_path)


def test_non_md_file_fails(tmp_path: Path) -> None:
    _write(tmp_path / "site" / "notes.txt", "notes")
    with pytest.raises(HowtoError, match=r"build error: notes\.txt"):
        scan_howtos(tmp_path)


def test_reserved_category_tags_fails(tmp_path: Path) -> None:
    _write(tmp_path / "tags" / "add.md", VALID)
    with pytest.raises(HowtoError, match="reserved"):
        scan_howtos(tmp_path)


def test_category_token_fails(tmp_path: Path) -> None:
    _write(tmp_path / "Site" / "add.md", VALID)
    with pytest.raises(HowtoError, match="category must match") as caught:
        scan_howtos(tmp_path)
    assert caught.value.field == "category"


def test_slug_token_fails(tmp_path: Path) -> None:
    _write(tmp_path / "site" / "Add-A-Howto.md", VALID)
    with pytest.raises(HowtoError, match="slug must match") as caught:
        scan_howtos(tmp_path)
    assert caught.value.field == "slug"


def test_duplicate_category_and_slug_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two `.md` files cannot share a stem on disk; force the duplicate key."""
    site = tmp_path / "site"
    site.mkdir()

    class _Entry:
        def __init__(self, name: str) -> None:
            self.name = name
            self.stem = "add"
            self.suffix = ".md"

        def is_dir(self) -> bool:
            return False

        def read_text(self, encoding: str = "utf-8") -> str:
            assert encoding == "utf-8"
            return VALID

        def __str__(self) -> str:
            return str(site / self.name)

    original_iterdir = Path.iterdir

    def fake_iterdir(self: Path) -> Iterator[Path]:
        if self == site:
            yield cast(Path, _Entry("add-copy.md"))
            yield cast(Path, _Entry("add.md"))
            return
        yield from original_iterdir(self)

    monkeypatch.setattr(Path, "iterdir", fake_iterdir)
    with pytest.raises(HowtoError, match="duplicate category \\+ slug: site/add"):
        scan_howtos(tmp_path)


def test_missing_howtos_directory_fails(tmp_path: Path) -> None:
    missing = tmp_path / "howtos"
    with pytest.raises(HowtoError, match="missing howtos directory") as caught:
        scan_howtos(missing)
    assert caught.value.path == str(missing)
    assert str(caught.value).startswith(f"missing howtos directory: {missing}")


def test_empty_category_directory_ignored(tmp_path: Path) -> None:
    (tmp_path / "site").mkdir()
    (tmp_path / "git").mkdir()
    _write(tmp_path / "git" / "README.md", "ignore")
    _write(tmp_path / "git" / ".gitkeep", "")
    assert scan_howtos(tmp_path) == []


def test_category_display_name() -> None:
    assert category_display_name("git-hooks") == "Git Hooks"
    assert category_display_name("site") == "Site"
