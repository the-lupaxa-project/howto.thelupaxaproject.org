from datetime import UTC, datetime, timedelta
from pathlib import Path

from howto_mkdocs.models import Howto
from howto_mkdocs.render import render_catalogue, render_home, render_howto_page

_HERO_SUBTITLE = (
    "Practical how-to guides across tasks, tools, and technologies. Clear steps, useful tips, and real examples for learning something new, solving a problem, or improving a skill you already have."
)


def _howto(category: str = "site", slug: str = "add-a-howto", **kwargs: object) -> Howto:
    added = kwargs.get("added")
    if not isinstance(added, datetime):
        added = datetime(2026, 12, 8, 12, tzinfo=UTC)
    tags = kwargs.get("tags")
    if not isinstance(tags, tuple):
        tags = ("site", "howto")
    title = kwargs.get("title")
    card_title = kwargs.get("card_title")
    summary = kwargs.get("summary")
    body = kwargs.get("body")
    return Howto(
        category=category,
        slug=slug,
        path=Path(f"howtos/{category}/{slug}.md"),
        title=title if isinstance(title, str) else "How to Add a HowTo",
        card_title=card_title if isinstance(card_title, str) else "Add a HowTo",
        summary=summary if isinstance(summary, str) else "Drop a Markdown file under howtos.",
        tags=tags,
        added=added,
        body=body if isinstance(body, str) else "Body here.\n",
    )


def test_home_is_hero_only() -> None:
    md = render_home()
    assert 'class="lupaxa-hero"' in md
    assert 'class="lupaxa-hero-title"' in md
    assert "HowTo" in md
    assert 'src="assets/images/hero-logo.png"' in md
    assert _HERO_SUBTITLE in md
    assert "lupaxa-hero-actions" not in md
    assert "Become a Sponsor" not in md
    assert "data-snippet-filters" not in md
    assert "catalogue-grid" not in md
    assert "lupaxa-page-card" not in md


def test_home_shows_the_three_newest_howtos() -> None:
    oldest = _howto(slug="oldest", card_title="Oldest", added=datetime(2026, 1, 1, tzinfo=UTC))
    older = _howto(slug="older", card_title="Older", added=datetime(2026, 2, 1, tzinfo=UTC))
    newer = _howto(slug="newer", card_title="Newer", added=datetime(2026, 3, 1, tzinfo=UTC))
    newest = _howto(slug="newest", card_title="Newest", added=datetime(2026, 4, 1, tzinfo=UTC))
    md = render_home([oldest, older, newer, newest])
    assert "## Latest Howtos" in md
    assert "catalogue-grid--latest" in md
    assert "data-snippet-filters" not in md
    assert "Newest" in md
    assert "Newer" in md
    assert "Older" in md
    assert "Oldest" not in md
    assert 'href="howtos/site/newest/"' in md
    assert 'src="assets/images/logo.png"' in md


def test_catalogue_has_filters_and_cards() -> None:
    md = render_catalogue([_howto()])
    assert "data-snippet-filters" in md
    assert ">Category</label>" not in md
    assert "data-snippet-language" not in md
    assert 'for="howto-tag"' in md
    assert 'id="howto-sort-label"' in md
    assert "data-snippet-catalogue" in md
    assert 'class="grid cards catalogue-grid"' in md
    assert 'data-full-title="How to Add a HowTo"' in md
    assert ">Add a HowTo</a>" in md
    assert 'href="site/add-a-howto/"' in md
    assert 'src="../assets/images/logo.png"' in md
    assert 'data-language="site"' in md
    assert 'data-added="2026-12-08T12:00:00+00:00"' in md
    assert "lupaxa-page-card" not in md
    assert ">Site</button>" not in md
    assert ">site</button>" in md
    assert ">howto</button>" in md


def test_catalogue_sorts_newest_first() -> None:
    older = _howto(slug="older", card_title="Older", added=datetime(2026, 1, 1, tzinfo=UTC))
    newer = _howto(slug="newer", card_title="Newer", added=datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=10))
    md = render_catalogue([older, newer])
    assert md.index("Newer") < md.index("Older")
    assert 'data-snippet-sort="newest"' in md
    assert 'aria-pressed="true"' in md.split('data-snippet-sort="newest"')[1].split("</button>")[0]


def test_howto_pager_index_lists_the_catalogue() -> None:
    current = _howto()
    other = _howto(category="debugging", slug="bisect-a-regression", card_title="Bisect a Regression", title="How to Bisect a Regression")
    md = render_howto_page(current, [other, current])
    assert "data-howto-index=" in md
    assert "&quot;slug&quot;:&quot;bisect-a-regression&quot;" in md
    assert "&quot;slug&quot;:&quot;add-a-howto&quot;" in md
    assert 'data-howto-category="site"' in md
    assert 'data-howto-slug="add-a-howto"' in md
    assert "howto-pager__icon" in md
    assert "howto-pager__kicker" not in md
    assert "M15.41 16.58 10.83 12l4.58-4.59L14 6l-6 6 6 6z" in md
    assert "M8.59 16.58 13.17 12 8.59 7.41 10 6l6 6-6 6z" in md


def test_howto_page_is_one_full_page_card() -> None:
    md = render_howto_page(_howto())
    assert md.startswith('<div class="lupaxa-page-card" markdown>')
    assert md.index("# How to Add a HowTo") > md.index("lupaxa-page-card")
    added = 'Added on: <span class="date-ordinal">8<sup>th</sup></span> December 2026'
    assert md.index(added) > md.index("# How to Add a HowTo")
    assert md.index("Body here.") > md.index(added)
    card, _, after = md.partition("</div>")
    assert "# How to Add a HowTo" in card
    assert "data-howto-pager" in after
    assert "Category:" not in md
    assert "Tags:" not in md
    assert 'Added on: <span class="date-ordinal">8<sup>th</sup></span> December 2026' in md
    assert "Next Steps" not in md
    assert md.index("</div>") < md.index("data-howto-pager")
    assert "data-howto-index=" in md
    assert "<script" not in md
