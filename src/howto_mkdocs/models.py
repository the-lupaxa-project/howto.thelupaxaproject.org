"""Dataclasses for parsed howtos."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class HeaderMeta:
    """Metadata from YAML front matter."""

    title: str
    card_title: str
    summary: str
    tags: tuple[str, ...]
    added: datetime


@dataclass(frozen=True)
class Howto:
    """A catalogue entry loaded from howtos/<category>/<slug>.md."""

    category: str
    slug: str
    path: Path
    title: str
    card_title: str
    summary: str
    tags: tuple[str, ...]
    added: datetime
    body: str
