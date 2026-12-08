"""Walk howtos/<category>/<slug>.md and load catalogue entries."""

from __future__ import annotations

import re
from pathlib import Path

from howto_mkdocs.errors import HowtoError
from howto_mkdocs.header import parse_front_matter
from howto_mkdocs.models import Howto

SKIP_NAMES = frozenset({"README", "README.md"})
RESERVED_CATEGORIES = frozenset({"tags"})
_TOKEN_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_LAYOUT = "files must live at howtos/<category>/<file>"


def category_display_name(category: str) -> str:
    """Turn a category token into a title-cased label."""
    return " ".join(part.capitalize() for part in category.split("-"))


def scan_howtos(root: Path) -> list[Howto]:
    """Load every non-skipped howto under ``root``.

    Raises:
        HowtoError: missing root, bad layout, reserved category, bad token, or duplicate slug.
    """
    if not root.is_dir():
        raise HowtoError(f"missing howtos directory: {root}", path=str(root))

    found: list[Howto] = []
    seen: set[tuple[str, str]] = set()

    for child in sorted(root.iterdir(), key=lambda path: path.name):
        if child.name.startswith(".") or child.name in SKIP_NAMES:
            continue
        if not child.is_dir():
            raise HowtoError(_LAYOUT, path=str(child))
        category = child.name.lower()
        if category in RESERVED_CATEGORIES:
            raise HowtoError("category folder name 'tags' is reserved", path=str(child))
        # Match the raw folder name. Lowercasing first would accept "Site".
        if _TOKEN_RE.fullmatch(child.name) is None:
            raise HowtoError(f"category must match {_TOKEN_RE.pattern}", path=str(child), field="category")
        for entry in sorted(child.iterdir(), key=lambda path: path.name):
            if entry.name.startswith(".") or entry.name in SKIP_NAMES:
                continue
            if entry.is_dir():
                raise HowtoError(_LAYOUT, path=str(entry))
            if entry.suffix != ".md":
                raise HowtoError(f"non-markdown file is a build error: {entry.name}", path=str(entry))
            slug = entry.stem
            if _TOKEN_RE.fullmatch(slug) is None:
                raise HowtoError(f"slug must match {_TOKEN_RE.pattern}", path=str(entry), field="slug")
            key = (category, slug)
            if key in seen:
                raise HowtoError(f"duplicate category + slug: {category}/{slug}", path=str(entry))
            seen.add(key)
            text = entry.read_text(encoding="utf-8")
            meta, body = parse_front_matter(text, path=str(entry))
            found.append(
                Howto(
                    category=category,
                    slug=slug,
                    path=entry,
                    title=meta.title,
                    card_title=meta.card_title,
                    summary=meta.summary,
                    tags=meta.tags,
                    added=meta.added,
                    body=body,
                )
            )
    return found
