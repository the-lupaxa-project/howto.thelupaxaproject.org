"""Render virtual Markdown pages for the HowTo catalogue."""

from __future__ import annotations

import json
from html import escape

from howto_mkdocs.models import Howto
from howto_mkdocs.scan import category_display_name

_CHEVRON_LEFT = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="8 6 7.41 12" focusable="false"><path d="M15.41 16.58 10.83 12l4.58-4.59L14 6l-6 6 6 6z"/></svg>'
_CHEVRON_RIGHT = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="8.59 6 7.41 12" focusable="false"><path d="M8.59 16.58 13.17 12 8.59 7.41 10 6l6 6-6 6z"/></svg>'

_HERO_SUBTITLE = (
    "Practical how-to guides across tasks, tools, and technologies. Clear steps, useful tips, and real examples for learning something new, solving a problem, or improving a skill you already have."
)

_FILTER_EXPAND_ICONS = """\
<span class="filter-panel-expand__icon filter-panel-expand__icon--show" aria-hidden="true">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" focusable="false">
                <path d="M6 13h12v-2H6m-3-5v2h18V6M10 18h4v-2h-4v2Z"/>
            </svg>
        </span>
        <span class="filter-panel-expand__icon filter-panel-expand__icon--hide" aria-hidden="true">
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" focusable="false">
                <path d="M14.76 20.83 17.6 18l-2.84-2.83 1.41-1.41L19 16.57l2.83-2.81 1.41 1.41
L20.41 18l2.83 2.83-1.41 1.41L19 19.41l-2.83 2.83-1.41-1.41
M6 13h7.07c.14-.71.4-1.38.76-2H6m-3-5v2h18V6H3Z"/>
            </svg>
        </span>"""


def _day_ordinal_suffix(day: int) -> str:
    """English ordinal suffix for a calendar day (1st, 2nd, 3rd, 11th)."""
    if 10 <= day % 100 <= 20:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")


def _added_phrase(howto: Howto) -> str:
    """Spoken date, with the ordinal against the day (``1st January 2026``)."""
    added = howto.added
    suffix = _day_ordinal_suffix(added.day)
    return f"{added.day}{suffix} {added.strftime('%B %Y')}"


def _format_added(howto: Howto) -> str:
    """Date markup. The ordinal sits against the day as a superscript."""
    added = howto.added
    suffix = escape(_day_ordinal_suffix(added.day))
    month_year = escape(added.strftime("%B %Y"))
    return f'<span class="date-ordinal">{added.day}<sup>{suffix}</sup></span> {month_year}'


def _release_footer(howto: Howto) -> str:
    """Centred added-date band along the bottom of a catalogue card."""
    label = escape(f"Added on: {_added_phrase(howto)}", quote=True)
    return (
        f'<span class="catalogue-banner catalogue-banner--blue" aria-label="{label}">'
        f'<span class="catalogue-banner__band" aria-hidden="true">'
        f'<span class="catalogue-banner__text">'
        f'<span class="catalogue-banner__date">Added on: {_format_added(howto)}</span>'
        f"</span></span></span>"
    )


def _sorted_newest(howtos: list[Howto]) -> list[Howto]:
    """Newest first, then title / category / slug."""
    return sorted(howtos, key=lambda item: (-item.added.timestamp(), item.card_title.casefold(), item.category, item.slug))


def _render_home_hero() -> list[str]:
    """Lupaxa hero block used on the catalogue home page."""
    return [
        '<div class="lupaxa-hero">',
        "    <img",
        '        class="lupaxa-hero-logo"',
        '        src="assets/images/hero-logo.png"',
        '        alt="HowTo"/>',
        '    <h1 class="lupaxa-hero-title">',
        "        HowTo",
        "    </h1>",
        "",
        '    <p class="lupaxa-hero-subtitle">',
        f"        {_HERO_SUBTITLE}",
        "    </p>",
        "</div>",
        "",
    ]


def render_filter_panel() -> str:
    """Catalogue filter box: search, tag, A–Z/Newest, clear."""
    return f"""
<div class="filter-panel filter-panel--with-sort" data-snippet-filters>
    <div class="filter-panel-toolbar">
        <button
            type="button"
            class="md-button lupaxa-button filter-panel-expand"
            data-filter-expand
            aria-expanded="false"
        >
            {_FILTER_EXPAND_ICONS}
            <span class="filter-panel-expand__label">Show Filters</span>
        </button>
        <div
            class="filter-panel-summary"
            aria-live="polite"
            data-snippet-summary
        >
            Showing…
        </div>
    </div>
    <div class="filter-panel-search">
        <label for="howto-search">Search howtos</label>
        <input
            id="howto-search"
            type="search"
            placeholder="Search by title, description, or tag…"
            autocomplete="off"
            data-snippet-search
        />
    </div>
    <div class="filter-panel-select">
        <label for="howto-tag">Tag</label>
        <select id="howto-tag" data-snippet-tag>
            <option value="">All Tags</option>
        </select>
    </div>
    <div class="filter-panel-toggle" role="group" aria-labelledby="howto-sort-label">
        <label id="howto-sort-label">Sort</label>
        <div class="filter-panel-toggle__options">
            <button
                type="button"
                class="filter-panel-toggle__option"
                data-snippet-sort="alpha"
                aria-pressed="false"
            >
                A–Z
            </button>
            <button
                type="button"
                class="filter-panel-toggle__option"
                data-snippet-sort="newest"
                aria-pressed="true"
            >
                Newest
            </button>
        </div>
    </div>
    <div class="filter-panel-actions">
        <button
            type="button"
            class="md-button lupaxa-button filter-panel-clear"
            data-snippet-clear
        >
            Clear filters
        </button>
    </div>
</div>
""".strip()


def render_catalogue_empty() -> str:
    """Empty state shown when filters match no howto cards."""
    return """
<div class="catalogue-empty-state" data-snippet-empty hidden markdown>

**No matching howtos**

Try changing the search text or selecting different filters.

</div>
""".strip()


def render_catalogue_card(howto: Howto, *, root: bool = False) -> str:
    """One Material catalogue card for a howto."""
    summary = escape(howto.summary)
    category = escape(howto.category, quote=True)
    tag_pills = [f'    <button type="button" class="catalogue-category">{escape(tag)}</button>' for tag in howto.tags]
    pills = "\n".join(tag_pills)
    href = f"howtos/{howto.category}/{howto.slug}/" if root else f"{howto.category}/{howto.slug}/"
    logo_src = "assets/images/logo.png" if root else "../assets/images/logo.png"
    card_html = escape(howto.card_title)
    full_title = escape(howto.title, quote=True)
    logo = f"""<img
        class="catalogue-logo"
        src="{logo_src}"
        alt=""
        width="96"
        height="96"
        data-language="{category}"
        data-added="{escape(howto.added.isoformat(), quote=True)}"
    />"""
    return f"""
-   **<a href="{href}" data-snippet-card data-full-title="{full_title}">{card_html}</a>**

    ---

    <span>
        {logo}
    </span>

    {summary}

{pills}

    {_release_footer(howto)}
""".strip()


def _latest_howtos(howtos: list[Howto], *, limit: int = 3) -> list[Howto]:
    """Newest howtos for the home row."""
    return _sorted_newest(howtos)[:limit]


def render_home(howtos: list[Howto] | None = None) -> str:
    """Markdown for the home page: hero, then the three newest guides."""
    lines = _render_home_hero()
    latest = _latest_howtos(howtos or [])
    if not latest:
        return "\n".join(lines)
    cards = "\n\n".join(render_catalogue_card(item, root=True) for item in latest)
    lines.extend(
        [
            "## Latest Howtos",
            "",
            '<div class="grid cards catalogue-grid catalogue-grid--latest" markdown>',
            "",
            cards,
            "",
            "</div>",
            "",
        ]
    )
    return "\n".join(lines)


def render_catalogue(howtos: list[Howto]) -> str:
    """Markdown for the Howtos page: filters and the full card grid."""
    if not howtos:
        return "No howtos yet.\n"

    cards = "\n\n".join(render_catalogue_card(item) for item in _sorted_newest(howtos))
    return "\n".join(
        [
            render_filter_panel(),
            "",
            '<div class="grid cards catalogue-grid" data-snippet-catalogue markdown>',
            "",
            cards,
            "",
            "</div>",
            "",
            render_catalogue_empty(),
            "",
        ]
    )


def _catalogue_record(howto: Howto) -> dict[str, object]:
    """Fields the pager uses to repeat the catalogue filter and sort."""
    category_name = category_display_name(howto.category)
    search_parts = [howto.card_title, howto.title, howto.summary, category_name, *howto.tags, _added_phrase(howto)]
    tags = [category_name.casefold(), *(tag.casefold() for tag in howto.tags)]
    return {
        "category": howto.category,
        "slug": howto.slug,
        "title": howto.card_title,
        "added": howto.added.isoformat(),
        "tags": tags,
        "search": " ".join(search_parts).casefold(),
    }


def _howto_pager(howto: Howto, howtos: list[Howto]) -> str:
    """Previous and next links. Script fills them from the catalogue index."""
    payload = json.dumps([_catalogue_record(item) for item in howtos], separators=(",", ":"), ensure_ascii=True)
    payload = escape(payload.replace("<", "\\u003c"), quote=True)
    category = escape(howto.category, quote=True)
    slug = escape(howto.slug, quote=True)
    return "\n".join(
        [
            f'<nav class="howto-pager" data-howto-pager data-howto-category="{category}" data-howto-slug="{slug}" data-howto-index="{payload}" aria-label="More howtos" hidden>',
            '  <a class="howto-pager__link howto-pager__link--prev" data-howto-prev hidden>',
            '    <span class="howto-pager__icon" aria-hidden="true">',
            f"      {_CHEVRON_LEFT}",
            "    </span>",
            '    <span class="howto-pager__title" data-howto-prev-title></span>',
            "  </a>",
            '  <a class="howto-pager__link howto-pager__link--next" data-howto-next hidden>',
            '    <span class="howto-pager__title" data-howto-next-title></span>',
            '    <span class="howto-pager__icon" aria-hidden="true">',
            f"      {_CHEVRON_RIGHT}",
            "    </span>",
            "  </a>",
            "</nav>",
        ]
    )


def render_howto_page(howto: Howto, howtos: list[Howto] | None = None) -> str:
    """Markdown for `/howtos/<category>/<slug>/`."""
    catalogue = howtos if howtos is not None else [howto]
    return "\n".join(
        [
            '<div class="lupaxa-page-card" markdown>',
            "",
            f"# {howto.title}",
            "",
            f'<p class="howto-meta">Added on: {_format_added(howto)}</p>',
            "",
            howto.body.rstrip(),
            "",
            "</div>",
            "",
            _howto_pager(howto, catalogue),
            "",
        ]
    )
