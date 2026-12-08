from template_whitespace import normalize_document_indent


def test_superscript_stays_against_the_day() -> None:
    html = '<p>Added on: <span class="date-ordinal">2<sup>nd</sup></span> November 2026</p>\n'
    formatted = normalize_document_indent(html)
    assert "2<sup>nd</sup>" in formatted
