"""MkDocs plugin: generate catalogue pages from howtos/."""

from __future__ import annotations

from pathlib import Path

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.plugins import BasePlugin
from mkdocs.structure.files import File, Files

from howto_mkdocs.models import Howto
from howto_mkdocs.render import render_catalogue, render_home, render_howto_page
from howto_mkdocs.scan import scan_howtos


class HowtosPlugin(BasePlugin):  # type: ignore[type-arg,no-untyped-call]
    """Inject virtual home and howto pages."""

    def __init__(self) -> None:
        super().__init__()
        self._howtos: list[Howto] = []

    def on_config(self, config: MkDocsConfig) -> MkDocsConfig:
        root = Path(config.config_file_path).resolve().parent / "howtos"
        self._howtos = scan_howtos(root)
        return config

    def on_files(self, files: Files, config: MkDocsConfig) -> Files:
        generated: list[tuple[str, str]] = [(f"howtos/{item.category}/{item.slug}.md", render_howto_page(item, self._howtos)) for item in self._howtos]
        generated.append(("index.md", render_home(self._howtos)))
        generated.append(("howtos.md", render_catalogue(self._howtos)))
        kept = [item for item in files if item.src_uri not in {"index.md", "howtos.md"}]
        files = Files(kept)
        for src_uri, content in generated:
            files.append(File.generated(config, src_uri, content=content))
        return files
