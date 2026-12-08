from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_mkdocs_yml_has_website_header_chrome() -> None:
    text = (REPO / "mkdocs.yml").read_text(encoding="utf-8")
    assert "repo_url:" not in text
    assert "repo_name:" not in text
    assert "Sponsor: sponsor.md" in text
    assert "Home: index.md" in text
    assert "Howtos: howtos.md" in text


def test_mkdocs_build_strict() -> None:
    import subprocess
    import sys

    result = subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict"], cwd=REPO, check=False, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr + result.stdout
    home = (REPO / "site" / "index.html").read_text(encoding="utf-8")
    listing = (REPO / "site" / "howtos" / "index.html").read_text(encoding="utf-8")
    assert "lupaxa-hero" in home
    assert "hero-logo.png" in home
    howto = (REPO / "site" / "howtos" / "security" / "enable-ssh-totp" / "index.html").read_text(encoding="utf-8")
    assert "data-snippet-filters" not in home
    assert "Latest Howtos" in home
    assert "Add SSH TOTP" in home
    assert "catalogue-grid--latest" in home
    assert "data-snippet-filters" in listing
    assert "Add SSH TOTP" in listing
    assert ">ssh<" in listing or ">ssh</button>" in listing
    assert "No howtos yet." not in listing
    assert "Add SSH TOTP" in howto
    assert "pam_google_authenticator.so" in howto
    assert "data-howto-pager" in howto
    assert "Getting Started" not in home
    assert "md-header__source" not in home
    assert 'data-md-color-scheme="slate"' in home
    assert ">Home<" in home or "Home</" in home
    assert "Howtos" in home
    assert "Sponsor" in home
