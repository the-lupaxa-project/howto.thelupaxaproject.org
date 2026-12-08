from pathlib import Path

import pytest
from mkdocs.config.base import load_config
from mkdocs.structure.files import get_files

from howto_mkdocs.errors import HowtoError
from howto_mkdocs.plugin import HowtosPlugin

HEADER = """---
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


def test_plugin_injects_home_and_howto(tmp_path: Path) -> None:
    docs = tmp_path / "mkdocs"
    docs.mkdir()
    (docs / "index.md").write_text("# Home\n", encoding="utf-8")
    howtos = tmp_path / "howtos" / "site"
    howtos.mkdir(parents=True)
    (howtos / "add-a-howto.md").write_text(HEADER, encoding="utf-8")
    cfg_path = tmp_path / "mkdocs.yml"
    cfg_path.write_text("site_name: t\ndocs_dir: mkdocs\nnav:\n  - Home: index.md\nplugins: []\n", encoding="utf-8")
    config = load_config(str(cfg_path))
    plugin = HowtosPlugin()
    config = plugin.on_config(config)
    config.plugins._current_plugin = "howtos"
    files = plugin.on_files(get_files(config), config)
    uris = {item.src_uri for item in files}
    assert "howtos/site/add-a-howto.md" in uris
    assert "index.md" in uris
    assert "howtos.md" in uris
    home = files.get_file_from_path("index.md")
    assert home is not None
    assert "# Home" not in home.content_string
    assert "Latest Howtos" in home.content_string
    assert "catalogue-grid--latest" in home.content_string
    listing = files.get_file_from_path("howtos.md")
    assert listing is not None
    assert "catalogue-grid" in listing.content_string


def test_plugin_missing_howtos_directory_fails(tmp_path: Path) -> None:
    docs = tmp_path / "mkdocs"
    docs.mkdir()
    (docs / "index.md").write_text("# Home\n", encoding="utf-8")
    cfg_path = tmp_path / "mkdocs.yml"
    cfg_path.write_text("site_name: t\ndocs_dir: mkdocs\nnav:\n  - Home: index.md\nplugins: []\n", encoding="utf-8")
    config = load_config(str(cfg_path))
    plugin = HowtosPlugin()
    with pytest.raises(HowtoError, match="missing howtos directory"):
        plugin.on_config(config)
