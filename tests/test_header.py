from howto_mkdocs.errors import HowtoError
from howto_mkdocs.header import parse_front_matter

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


def test_parse_front_matter_and_body() -> None:
    meta, body = parse_front_matter(VALID, path="howtos/site/add-a-howto.md")
    assert meta.title == "How to Add a HowTo"
    assert meta.card_title == "Add a HowTo"
    assert meta.summary == "Drop a Markdown file under howtos."
    assert meta.tags == ("site", "howto")
    assert meta.added.isoformat() == "2026-12-08T12:00:00+00:00"
    assert body == "Body here.\n"


def test_missing_front_matter_raises() -> None:
    try:
        parse_front_matter("# No fence\n", path="x.md")
    except HowtoError as exc:
        assert "front matter" in str(exc)
    else:
        raise AssertionError("expected HowtoError")


def test_unknown_key_raises() -> None:
    text = VALID.replace("added:", "runnable: false\nadded:")
    try:
        parse_front_matter(text, path="x.md")
    except HowtoError as exc:
        assert "unknown" in str(exc).lower()
    else:
        raise AssertionError("expected HowtoError")


def test_card_title_max_28() -> None:
    text = VALID.replace("card_title: Add a HowTo", "card_title: " + ("A" * 29))
    try:
        parse_front_matter(text, path="x.md")
    except HowtoError as exc:
        assert "28" in str(exc)
        assert exc.field == "card_title"
    else:
        raise AssertionError("expected HowtoError")


def test_bad_tag_raises() -> None:
    text = VALID.replace("- site", "- Site")
    try:
        parse_front_matter(text, path="x.md")
    except HowtoError as exc:
        assert exc.field == "tags"
    else:
        raise AssertionError("expected HowtoError")
