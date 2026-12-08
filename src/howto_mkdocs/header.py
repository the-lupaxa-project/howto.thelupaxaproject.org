"""Parse YAML front matter from howto Markdown files."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from typing import Any

import yaml

from howto_mkdocs.errors import HowtoError
from howto_mkdocs.models import HeaderMeta

_ALLOWED_KEYS = frozenset({"title", "card_title", "summary", "tags", "added"})
_TAG_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_front_matter(text: str, *, path: str | None = None) -> tuple[HeaderMeta, str]:
    """Parse opening/closing ``---`` fences and return metadata plus body."""
    if not text.startswith("---"):
        raise HowtoError("missing YAML front matter", path=path)

    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        raise HowtoError("missing YAML front matter", path=path)

    closing = -1
    for index in range(1, len(lines)):
        if lines[index].rstrip("\r\n") == "---":
            closing = index
            break
    if closing < 0:
        raise HowtoError("missing closing front matter fence", path=path)

    yaml_block = "".join(lines[1:closing])
    body_lines = lines[closing + 1 :]
    body = "".join(body_lines)
    if body.startswith("\n"):
        body = body[1:]
    elif body.startswith("\r\n"):
        body = body[2:]

    try:
        raw = yaml.safe_load(yaml_block)
    except yaml.YAMLError as exc:
        raise HowtoError(f"invalid YAML in front matter: {exc}", path=path) from exc

    if not isinstance(raw, dict):
        raise HowtoError("front matter must be a YAML mapping", path=path)

    unknown = set(raw.keys()) - _ALLOWED_KEYS
    if unknown:
        raise HowtoError(f"unknown front matter key(s): {', '.join(sorted(unknown))}", path=path)

    title = _require_non_empty_str(raw.get("title"), "title", path)
    card_title = _require_non_empty_str(raw.get("card_title"), "card_title", path)
    if len(card_title) > 28:
        raise HowtoError("card_title must be at most 28 characters", path=path, field="card_title")
    summary = _require_non_empty_str(raw.get("summary"), "summary", path)
    tags = _parse_tags(raw.get("tags"), path)
    added = _parse_added(raw.get("added"), path)

    meta = HeaderMeta(title=title, card_title=card_title, summary=summary, tags=tags, added=added)
    return meta, body


def _require_non_empty_str(value: Any, field: str, path: str | None) -> str:
    if not isinstance(value, str) or not value.strip():
        raise HowtoError(f"{field} must be a non-empty string", path=path, field=field)
    return value


def _parse_tags(value: Any, path: str | None) -> tuple[str, ...]:
    if not isinstance(value, list) or not value:
        raise HowtoError("tags must be a non-empty list", path=path, field="tags")
    tags: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise HowtoError("tags must contain only strings", path=path, field="tags")
        if not _TAG_PATTERN.match(item):
            raise HowtoError(
                "each tag must match ^[a-z0-9]+(-[a-z0-9]+)*$",
                path=path,
                field="tags",
            )
        tags.append(item)
    return tuple(tags)


def _parse_added(value: Any, path: str | None) -> datetime:
    if value is None:
        raise HowtoError("added is required", path=path, field="added")
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
        except ValueError as exc:
            raise HowtoError("added must be ISO-8601 date or datetime", path=path, field="added") from exc
    else:
        raise HowtoError("added must be ISO-8601 date or datetime", path=path, field="added")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed
