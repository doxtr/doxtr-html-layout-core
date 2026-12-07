"""Social & project link normalization and crisp inline monochrome SVG icons."""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urlparse

_ALLOWED_SCHEMES = frozenset({"http", "https", "mailto"})

SOCIAL_ICONS: dict[str, str] = {
    "github": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.57.11.78-.25.78-.55 '
        "0-.27-.01-1.17-.02-2.13-3.2.7-3.88-1.36-3.88-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 "
        "1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 "
        "0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.1 11.1 0 0 1 5.78 0c2.2-1.49 "
        "3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.42-2.69 5.39-5.26 5.68.42.36.79 "
        '1.07.79 2.15 0 1.56-.01 2.81-.01 3.19 0 .3.21.66.79.55A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/>'
        "</svg>"
    ),
    "gitlab": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="m22.65 14.39-1.18-3.63-2.34-7.21a.6.6 0 0 0-1.14 0L15.65 10.76H8.35L6.01 3.55a.6.6 0 0 0-1.14 '
        '0L2.53 10.76 1.35 14.39a.9.9 0 0 0 .33 1.01L12 22.9l10.32-7.5a.9.9 0 0 0 .33-1.01Z"/>'
        "</svg>"
    ),
    "codeberg": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm.3 5.2 6.1 10.3h-2.5l-3.6-6.2-1.9 6.2H8.2l4.1-10.3Z"/>'
        "</svg>"
    ),
    "bitbucket": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M2.65 3A.9.9 0 0 0 1.76 4l2.7 16.2a1.1 1.1 0 0 0 1.08.9h13.06a.9.9 0 0 0 '
        '.89-.75L22.24 4a.9.9 0 0 0-.89-1H2.65Zm11.77 12H9.6l-1.1-5.8h7.02L14.42 15Z"/>'
        "</svg>"
    ),
    "x": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M18.24 2.25h3.31l-7.23 8.26L22.8 21.75h-6.65l-5.21-6.82-5.96 6.82H1.67l7.73-8.84L1.2 2.25h6.82l4.71 '
        '6.23 5.51-6.23Zm-1.16 17.52h1.83L7.08 4.13H5.11l11.97 15.64Z"/>'
        "</svg>"
    ),
    "mastodon": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M21.3 13.7c-.3 1.5-2.6 3.1-5.3 3.4-1.4.2-2.7.3-4.2.2-2.4-.1-4.3-.6-4.3-.6v.8c.3 2.1 2.2 2.3 4 '
        "2.4 1.8.1 3.4-.4 3.4-.4l.1 1.6s-1.2.7-3.4.8c-1.2.1-2.7 0-4.4-.5-3.8-1-4.4-5-4.5-9.1V9c0-4.7 3.1-6.1 "
        '3.1-6.1C7.4 2.2 9.9 2 12.1 2h.1c2.2 0 4.7.2 6.3.9 0 0 3.1 1.4 3.1 6.1 0 0 0 3.2-.3 4.7ZM17.6 14V8.9c0-1.2-.5-2-1.8-2-1.2 '
        '0-1.9.9-1.9 2.2V12h-1.8V9.1c0-1.3-.7-2.2-1.9-2.2-1.3 0-1.8.8-1.8 2V14H6.5V8.6c0-1.8 1.1-3.3 3.1-3.3 1.5 0 '
        '2.5.7 3 1.9.5-1.2 1.5-1.9 3-1.9 2 0 3.1 1.5 3.1 3.3V14h-1.1Z"/>'
        "</svg>"
    ),
    "bluesky": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M12 10.8c-1.6-3.1-5.6-7.4-8.4-9.1C1.9.7 1 1.4 1 3c0 1.4.4 6.6.8 8.3.9 3.6 3.9 4.5 6.8 4-3.7.7-4.8 '
        "2.7-2.8 4.8 3.6 3.7 5.5-.9 6.2-2.7.7 1.8 2.6 6.4 6.2 2.7 2-2.1.9-4.1-2.8-4.8 2.9.5 5.9-.4 6.8-4 .4-1.7.8-6.9 "
        '.8-8.3 0-1.6-.9-2.3-2.6-1.3-2.8 1.7-6.8 6-8.4 9.1Z"/>'
        "</svg>"
    ),
    "linkedin": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M4.98 3.5a2.48 2.48 0 1 1 0 4.96 2.48 2.48 0 0 1 0-4.96ZM2.75 9.75h4.46V21.5H2.75V9.75Zm7.24 '
        '0h4.28v1.6h.06c.6-1.13 2.05-2.32 4.22-2.32 4.51 0 5.35 2.97 5.35 6.83V21.5h-4.46v-5c0-1.19-.02-2.72-1.66-2.72-1.66 '
        '0-1.91 1.3-1.91 2.64v5.08H9.99V9.75Z"/>'
        "</svg>"
    ),
    "youtube": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M23.1 7.1a3 3 0 0 0-2.1-2.1C19.1 4.5 12 4.5 12 4.5s-7.1 0-9 .5A3 3 0 0 0 .9 7.1C.4 9 .4 12 '
        '.4 12s0 3 .5 4.9a3 3 0 0 0 2.1 2.1c1.9.5 9 .5 9 .5s7.1 0 9-.5a3 3 0 0 0 2.1-2.1c.5-1.9.5-4.9.5-4.9s0-3-.5-4.9ZM9.8 '
        '15.2V8.8l5.8 3.2-5.8 3.2Z"/>'
        "</svg>"
    ),
    "discord": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M19.8 5.3A16 16 0 0 0 15.8 4l-.2.4a14 14 0 0 1 3.4 1.7c-2-.9-4.2-1.5-7-1.5s-5 .6-7 1.5A14 14 0 0 1 '
        "8.4 4.4L8.2 4a16 16 0 0 0-4 1.3C1.8 9 1.1 12.6 1.5 16.1a16.3 16.3 0 0 0 4.9 2.5l1-1.6a10 10 0 0 1-1.6-.8l.4-.3 "
        "c3.1 1.5 6.5 1.5 9.6 0l.4.3c-.5.3-1 .6-1.6.8l1 1.6a16.3 16.3 0 0 0 4.9-2.5c.4-4.1-.7-7.7-2.7-10.8ZM8.9 "
        '14c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Zm6.2 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Z"/>'
        "</svg>"
    ),
    "slack": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M5.5 15a2 2 0 1 1-2-2h2v2Zm1 0a2 2 0 1 1 4 0v5a2 2 0 1 1-4 0v-5ZM9 5.5a2 2 0 1 1 2-2v2H9Zm0 1a2 '
        "2 0 1 1 0 4H4a2 2 0 1 1 0-4h5Zm9.5 2.5a2 2 0 1 1 2 2h-2V9Zm-1 0a2 2 0 1 1-4 0V4a2 2 0 1 1 4 0v5Zm-2.5 "
        '9.5a2 2 0 1 1-2 2v-2h2Zm0-1a2 2 0 1 1 0-4h5a2 2 0 1 1 0 4h-5Z"/>'
        "</svg>"
    ),
    "matrix": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
        '<path d="M6 3H4v18h2M18 3h2v18h-2M9 16V9a2 2 0 0 1 3-1.7A2 2 0 0 1 15 9v7M12 8.5V16"/>'
        "</svg>"
    ),
    "reddit": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm5.8 11.4a1.6 1.6 0 0 1-1.1 2.7c-.9 1.6-2.7 2.4-4.7 2.4s-3.8-.8-4.7-2.4a1.6 '
        '1.6 0 1 1-1.1-2.7 6.7 6.7 0 0 1 4.9-2.2l1-4.1 2.9.6a1.1 1.1 0 1 1-.3.8l-2-.4-.8 3.1a6.7 6.7 0 0 1 5.9 2.2Z"/>'
        "</svg>"
    ),
    "pypi": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M12 2.5 20.5 7v10L12 21.5 3.5 17V7L12 2.5Z"/>'
        '<path d="M12 12v9.5M3.5 7 12 12l8.5-5"/>'
        "</svg>"
    ),
    "docker": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true">'
        '<rect x="3" y="10" width="3" height="3"/><rect x="7" y="10" width="3" height="3"/>'
        '<rect x="11" y="10" width="3" height="3"/><rect x="7" y="6" width="3" height="3"/>'
        '<path d="M2 14h15.5c1.5 0 3-.8 3.8-2.2-1.5-.3-2.5-.2-3.3.3C17.2 17 14 19 9.5 19 5.5 19 2.5 17 2 14Z"/>'
        "</svg>"
    ),
    "email": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<rect x="3" y="5" width="18" height="14" rx="2"/>'
        '<path d="m3 7 9 6 9-6"/>'
        "</svg>"
    ),
    "rss": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
        '<path d="M4 11a9 9 0 0 1 9 9"/><path d="M4 4a16 16 0 0 1 16 16"/>'
        '<circle cx="5" cy="19" r="1.5" fill="currentColor" stroke="none"/>'
        "</svg>"
    ),
    "docs": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5Z"/>'
        '<path d="M4 19.5V5.5M8 7h8M8 11h6"/>'
        "</svg>"
    ),
    "code": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="m8 16-4-4 4-4M16 8l4 4-4 4M13.5 5.5l-3 13"/>'
        "</svg>"
    ),
    "globe": (
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
        '<circle cx="12" cy="12" r="9"/>'
        '<ellipse cx="12" cy="12" rx="3.8" ry="9"/>'
        '<path d="M3.5 9.5h17M3.5 14.5h17"/>'
        "</svg>"
    ),
}

SOCIAL_ICON_ALIASES: dict[str, str] = {
    "twitter": "x",
    "website": "globe",
    "web": "globe",
    "home": "globe",
    "homepage": "globe",
    "mail": "email",
    "feed": "rss",
    "repo": "code",
    "repository": "code",
    "link": "globe",
    "documentation": "docs",
}


def get_social_icon_svg(icon_name: str | None) -> str:
    """Return a crisp 16x16 inline SVG icon for *icon_name* (fallback ``globe``)."""
    key = (icon_name or "globe").strip().lower()
    key = SOCIAL_ICON_ALIASES.get(key, key)
    return SOCIAL_ICONS.get(key, SOCIAL_ICONS["globe"])


def infer_social_icon_and_label(url: str) -> tuple[str, str]:
    """Infer ``(icon_key, display_label)`` from a URL hostname or scheme."""
    parsed = urlparse(url.strip())
    if parsed.scheme.lower() == "mailto":
        return "email", "Email"
    host = parsed.netloc.lower()
    if "github.com" in host or host.endswith(".github.io"):
        return "github", "GitHub"
    if "gitlab" in host:
        return "gitlab", "GitLab"
    if "codeberg.org" in host:
        return "codeberg", "Codeberg"
    if "bitbucket.org" in host:
        return "bitbucket", "Bitbucket"
    if host in {"x.com", "www.x.com", "twitter.com", "www.twitter.com"}:
        return "x", "X"
    if "mastodon" in host or "fosstodon" in host or "hachyderm" in host:
        return "mastodon", "Mastodon"
    if "bsky.app" in host:
        return "bluesky", "Bluesky"
    if "linkedin.com" in host:
        return "linkedin", "LinkedIn"
    if "youtube.com" in host or "youtu.be" in host:
        return "youtube", "YouTube"
    if "discord.gg" in host or "discord.com" in host:
        return "discord", "Discord"
    if "slack.com" in host:
        return "slack", "Slack"
    if "matrix.to" in host or host.startswith("matrix."):
        return "matrix", "Matrix"
    if "reddit.com" in host:
        return "reddit", "Reddit"
    if "pypi.org" in host:
        return "pypi", "PyPI"
    if "hub.docker.com" in host or "docker.com" in host:
        return "docker", "Docker"
    clean_host = host.removeprefix("www.")
    return "globe", clean_host or "Website"


def _is_safe_url(url: str) -> bool:
    stripped = url.strip()
    if not stripped:
        return False
    parsed = urlparse(stripped)
    if not parsed.scheme:
        return not stripped.lower().startswith("javascript:")
    return parsed.scheme.lower() in _ALLOWED_SCHEMES


def resolve_social_links(
    raw_social_links: Any,
    repo_url: str | None = None,
) -> list[dict[str, str]]:
    """Normalize ``social_links`` theme option, falling back to ``repo_url``.

    Supports:
    - ``False`` → explicitly disabled (returns ``[]``)
    - List/tuple of dicts ``{"name": ..., "url": ..., "icon": ...}`` or plain URLs
    - JSON string representing a list (for ``-D html_theme_options.social_links=...``)
    - Empty/unset with ``repo_url`` → 1-item entry inferred from ``repo_url``
    """
    if raw_social_links is False:
        return []

    items_in = raw_social_links
    if isinstance(items_in, str):
        stripped = items_in.strip()
        if not stripped:
            items_in = []
        elif stripped.startswith("["):
            try:
                items_in = json.loads(stripped)
            except Exception:
                items_in = []
        else:
            items_in = [stripped]

    normalized: list[dict[str, str]] = []
    if isinstance(items_in, (list, tuple)):
        for entry in items_in:
            if isinstance(entry, str):
                url = entry.strip()
                if not _is_safe_url(url):
                    continue
                icon, label = infer_social_icon_and_label(url)
                normalized.append(
                    {
                        "name": label,
                        "url": url,
                        "icon": icon,
                        "icon_svg": get_social_icon_svg(icon),
                        "title": label,
                    }
                )
            elif isinstance(entry, dict):
                url = str(entry.get("url") or entry.get("href") or "").strip()
                if not _is_safe_url(url):
                    continue
                inferred_icon, inferred_label = infer_social_icon_and_label(url)
                raw_icon = str(entry.get("icon") or inferred_icon).strip().lower()
                icon = SOCIAL_ICON_ALIASES.get(raw_icon, raw_icon)
                name = str(entry.get("name") or entry.get("label") or inferred_label).strip()
                title = str(entry.get("title") or name).strip()
                normalized.append(
                    {
                        "name": name,
                        "url": url,
                        "icon": icon,
                        "icon_svg": get_social_icon_svg(icon),
                        "title": title,
                    }
                )

    if normalized:
        return normalized

    if repo_url and isinstance(repo_url, str) and _is_safe_url(repo_url):
        clean_repo = repo_url.strip()
        icon, label = infer_social_icon_and_label(clean_repo)
        return [
            {
                "name": label,
                "url": clean_repo,
                "icon": icon,
                "icon_svg": get_social_icon_svg(icon),
                "title": f"{label} ({clean_repo})",
            }
        ]

    return []


__all__ = [
    "SOCIAL_ICONS",
    "SOCIAL_ICON_ALIASES",
    "get_social_icon_svg",
    "infer_social_icon_and_label",
    "resolve_social_links",
]
