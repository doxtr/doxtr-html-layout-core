"""Tests for social media dropdown, theme toggle keyboard shortcut, and author guidance."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from bs4 import BeautifulSoup
from sphinx.application import Sphinx

from doxtr_html_layout_core import get_html_theme_author_guidance
from doxtr_html_layout_core.social import infer_social_icon_and_label, resolve_social_links


def test_resolve_social_links_inference_and_fallback() -> None:
    assert infer_social_icon_and_label("https://github.com/doxtr/dox") == ("github", "GitHub")
    assert infer_social_icon_and_label("https://gitlab.example.org/org/repo") == ("gitlab", "GitLab")
    assert infer_social_icon_and_label("https://fosstodon.org/@doxtr") == ("mastodon", "Mastodon")
    assert infer_social_icon_and_label("mailto:docs@example.com") == ("email", "Email")

    # repo_url fallback builds single GitHub entry
    fallback = resolve_social_links(None, repo_url="https://github.com/doxtr/dox")
    assert len(fallback) == 1
    assert fallback[0]["name"] == "GitHub"
    assert fallback[0]["icon"] == "github"
    assert "<svg" in fallback[0]["icon_svg"]

    # Explicit list overrides repo_url and blocks unsafe schemes
    custom = resolve_social_links(
        [
            {"name": "GitHub", "url": "https://github.com/doxtr/dox", "icon": "github"},
            {"name": "Mastodon", "url": "https://fosstodon.org/@doxtr"},
            {"name": "Bad", "url": "javascript:alert(1)"},
        ],
        repo_url="https://github.com/ignored/ignored",
    )
    assert [item["name"] for item in custom] == ["GitHub", "Mastodon"]
    assert custom[1]["icon"] == "mastodon"

    # Explicit False suppresses dropdown completely even with repo_url
    assert resolve_social_links(False, repo_url="https://github.com/doxtr/dox") == []


def test_header_renders_social_dropdown_and_theme_shortcut(tmp_path: Path) -> None:
    src = tmp_path / "src"
    out = tmp_path / "out"
    dt = tmp_path / "dt"
    src.mkdir()
    (src / "conf.py").write_text(
        "\n".join(
            [
                'project = "CoreSocialDemo"',
                'extensions = ["doxtr_html_layout_core"]',
                'html_theme = "doxtr_core"',
                "html_theme_options = {",
                '    "color_scheme_shortcut": "d",',
                '    "social_links": [',
                '        {"name": "GitHub", "url": "https://github.com/doxtr/dox", "icon": "github"},',
                '        {"name": "Website", "url": "https://doxtr.org", "icon": "globe"},',
                "    ],",
                "}",
            ]
        ),
        encoding="utf-8",
    )
    (src / "index.rst").write_text("Demo\n====\n\nHello.\n", encoding="utf-8")

    Sphinx(str(src), str(src), str(out), str(dt), buildername="html").build()
    html = (out / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    menu = soup.select_one("[data-doxtr-social-menu]")
    assert menu is not None
    # Old wide 'Repository' text link is replaced by compact icon dropdown
    assert soup.select_one("a.doxtr-header-link") is None
    items = menu.select(".doxtr-social-item")
    assert [el.select_one(".doxtr-social-item-label").get_text(strip=True) for el in items] == [
        "GitHub",
        "Website",
    ]
    assert all(el.select_one(".doxtr-social-item-icon svg") is not None for el in items)

    toggle = soup.select_one("[data-doxtr-theme-toggle]")
    assert toggle is not None
    assert toggle["data-doxtr-theme-shortcut"] == "d"
    assert toggle["aria-keyshortcuts"] == "d"


def test_theme_author_guidance_covers_xlink_social_and_shortcut() -> None:
    guidance = get_html_theme_author_guidance()
    assert "doxtr_xlink_global_search" in guidance
    assert "Cmd+/" in guidance
    assert "doxtr_social_links" in guidance
    assert "color_scheme_shortcut" in guidance


def test_core_js_node_suite() -> None:
    if not shutil.which("node"):
        return
    repo_root = Path(__file__).resolve().parent.parent
    proc = subprocess.run(
        ["node", "--test", str(repo_root / "tests" / "test_core_js.mjs")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + "\n" + proc.stderr
