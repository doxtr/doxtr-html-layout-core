"""Shared navigation resolution and Sphinx toctree extraction for Doxtr HTML layouts."""

from __future__ import annotations

import re
from collections import deque
from typing import Any

from docutils import nodes
from sphinx import addnodes
from sphinx.environment.adapters.toctree import TocTree

_EXTERNAL_URI_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")
_SPECIAL_DOCS = frozenset({"genindex", "modindex", "py-modindex"})

VALID_NAVIGATION_EXPAND_MODES = frozenset({"current", "current_subtree", "all"})
_NAVIGATION_EXPAND_ALIASES = {
    "current": "current",
    "active": "current",
    "compact": "current",
    "collapsed": "current",
    "current_subtree": "current_subtree",
    "current-subtree": "current_subtree",
    "subtree": "current_subtree",
    "branch": "current_subtree",
    "children": "current_subtree",
    "all": "all",
    "full": "all",
    "expanded": "all",
    "always": "all",
}

VALID_NAVIGATION_LAYOUT_MODES = frozenset({"tree", "split"})
_NAVIGATION_LAYOUT_ALIASES = {
    "tree": "tree",
    "default": "tree",
    "standard": "tree",
    "unified": "tree",
    "combined": "tree",
    "left": "tree",
    "nested": "tree",
    "false": "tree",
    "0": "tree",
    "no": "tree",
    "off": "tree",
    "split": "split",
    "chapters": "split",
    "parts": "split",
    "top_level": "split",
    "top-level": "split",
    "toplevel": "split",
    "dual": "split",
    "lcars": "split",
    "true": "split",
    "1": "split",
    "yes": "split",
    "on": "split",
}


def normalize_navigation_expand(raw: Any, *, warn: Any = None) -> str:
    """Normalize ``navigation_expand`` / ``doxtr_navigation_expand`` to a canonical mode."""
    if raw is None or raw == "":
        return "current"
    if isinstance(raw, bool):
        return "all" if raw else "current"
    key = str(raw).strip().lower().replace(" ", "_")
    normalized = _NAVIGATION_EXPAND_ALIASES.get(key)
    if normalized in VALID_NAVIGATION_EXPAND_MODES:
        return normalized
    if callable(warn):
        warn(raw)
    return "current"


def normalize_navigation_layout(raw: Any, *, warn: Any = None) -> str:
    """Normalize ``navigation_layout`` / ``doxtr_navigation_layout`` to ``'tree'`` or ``'split'``."""
    if raw is None or raw == "":
        return "tree"
    if isinstance(raw, bool):
        return "split" if raw else "tree"
    key = str(raw).strip().lower().replace(" ", "_")
    normalized = _NAVIGATION_LAYOUT_ALIASES.get(key)
    if normalized in VALID_NAVIGATION_LAYOUT_MODES:
        return normalized
    if callable(warn):
        warn(raw)
    return "tree"


def _resolve_option_with_precedence(
    config: Any,
    context: dict[str, Any] | None,
    *,
    theme_key: str,
    top_attr: str,
    default: str,
    normalizer: Any,
    user_option_keys: set[str] | frozenset[str] | None = None,
    warn: Any = None,
) -> str:
    """Resolve option with order: user theme option > top-level flag > brand theme option > theme.conf."""
    theme_options = getattr(config, "html_theme_options", None) or {}
    has_opt = (
        isinstance(theme_options, dict)
        and theme_key in theme_options
        and theme_options.get(theme_key) not in (None, "")
    )
    if has_opt and (user_option_keys is None or theme_key in user_option_keys):
        return str(normalizer(theme_options.get(theme_key), warn=warn))

    top_flag = getattr(config, top_attr, None)
    if top_flag is not None and top_flag != "":
        return str(normalizer(top_flag, warn=warn))

    if has_opt:
        return str(normalizer(theme_options.get(theme_key), warn=warn))

    ctx_val = (context or {}).get(f"theme_{theme_key}", default)
    return str(normalizer(ctx_val, warn=warn))


def resolve_navigation_expand(
    config: Any,
    context: dict[str, Any] | None = None,
    *,
    user_option_keys: set[str] | frozenset[str] | None = None,
    warn: Any = None,
) -> str:
    """Resolve active sidebar expansion mode with user-explicit > top-level > brand > theme.conf precedence."""
    return _resolve_option_with_precedence(
        config,
        context,
        theme_key="navigation_expand",
        top_attr="doxtr_navigation_expand",
        default="current",
        normalizer=normalize_navigation_expand,
        user_option_keys=user_option_keys,
        warn=warn,
    )


def resolve_navigation_layout(
    config: Any,
    context: dict[str, Any] | None = None,
    *,
    user_option_keys: set[str] | frozenset[str] | None = None,
    warn: Any = None,
) -> str:
    """Resolve sidebar layout mode (``'tree'`` or ``'split'``) with consistent option precedence."""
    return _resolve_option_with_precedence(
        config,
        context,
        theme_key="navigation_layout",
        top_attr="doxtr_navigation_layout",
        default="tree",
        normalizer=normalize_navigation_layout,
        user_option_keys=user_option_keys,
        warn=warn,
    )


def get_top_nav_kind(config: Any) -> str:
    """Return ``'part'`` when ``latex_toplevel_sectioning == 'part'``, else ``'chapter'``."""
    sectioning = str(getattr(config, "latex_toplevel_sectioning", "") or "").strip().lower()
    return "part" if sectioning == "part" else "chapter"


def _clean_title(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _format_docname(docname: str) -> str:
    leaf = docname.rsplit("/", 1)[-1]
    if leaf in {"index", "guide", "basics", "extensions"} and "/" in docname:
        leaf = docname.split("/")[-2]
    return leaf.replace("-", " ").replace("_", " ").strip().title() or docname


def _get_doc_descendants(app: Any, env: Any) -> dict[str, set[str]]:
    """Return cached mapping of docname -> set of descendant docnames via ``toctree_includes``."""
    includes: dict[str, list[str]] = getattr(env, "toctree_includes", None) or {}
    cache_key = (id(env), len(includes))
    cached = getattr(app, "_doxtr_nav_descendant_cache", None)
    if cached is not None and cached[0] == cache_key:
        return cached[1]

    descendants: dict[str, set[str]] = {}

    def _compute(start: str) -> set[str]:
        if start in descendants:
            return descendants[start]
        seen: set[str] = set()
        queue: deque[str] = deque(includes.get(start, ()))
        while queue:
            child = queue.popleft()
            if child in seen or child == start:
                continue
            seen.add(child)
            for grand in includes.get(child, ()):
                if grand not in seen:
                    queue.append(grand)
        descendants[start] = seen
        return seen

    for root_child in list(includes):
        _compute(root_child)

    app._doxtr_nav_descendant_cache = (cache_key, descendants)
    return descendants


def _resolve_doc_href(pathto: Any, target: str) -> str:
    if callable(pathto):
        return str(pathto(target))
    if target.endswith(".html"):
        return target
    return f"{target}.html"


def _extract_single_page_sections(
    root_toc: nodes.Node,
    root_doc: str,
    pathto: Any,
) -> list[dict[str, Any]]:
    """Fallback for single-page sites with no ``toctree`` directive on ``root_doc``."""
    outer_list = root_toc.next_node(nodes.bullet_list)
    if outer_list is None:
        return []

    list_items = [child for child in outer_list.children if isinstance(child, nodes.list_item)]
    candidate_items = list_items
    if len(list_items) == 1:
        nested = list_items[0].next_node(nodes.bullet_list)
        if nested is not None:
            candidate_items = [
                child for child in nested.children if isinstance(child, nodes.list_item)
            ]

    root_href = _resolve_doc_href(pathto, root_doc)
    items: list[dict[str, Any]] = []
    seen_hrefs: set[str] = set()
    for li in candidate_items:
        ref_node = li.next_node(nodes.reference)
        if ref_node is None:
            continue
        anchor = str(ref_node.get("anchorname") or "").strip()
        title = _clean_title(ref_node.astext())
        if not anchor or not title:
            continue
        href = anchor if root_href in {"", "#"} else f"{root_href}{anchor}"
        if href in seen_hrefs:
            continue
        seen_hrefs.add(href)
        items.append(
            {
                "title": title,
                "href": href,
                "docname": f"{root_doc}{anchor}",
                "active": False,
                "current": False,
                "external": False,
            }
        )
    return items


def extract_top_nav_items(
    app: Any,
    pagename: str,
    context: dict[str, Any],
) -> list[dict[str, Any]]:
    """Extract ordered top-level Parts or Chapters from ``root_doc`` for the header nav."""
    config = getattr(app, "config", None)
    env = getattr(getattr(app, "builder", None), "env", None) or getattr(app, "env", None)
    if config is None or env is None:
        return []

    root_doc = (
        str(getattr(config, "root_doc", None) or getattr(config, "master_doc", None) or "index")
    )
    root_toc = getattr(env, "tocs", {}).get(root_doc)
    if root_toc is None:
        return []

    pathto = context.get("pathto")
    found_docs: set[str] = set(getattr(env, "found_docs", ()) or ())
    titles: dict[str, nodes.Node] = getattr(env, "titles", None) or {}
    descendants = _get_doc_descendants(app, env)

    items: list[dict[str, Any]] = []
    seen_refs: set[str] = set()
    has_toctree_entries = False

    for toctree_node in root_toc.findall(addnodes.toctree):
        for explicit_title, ref in toctree_node.get("entries", ()) or ():
            if not ref or ref in {"self", "search", root_doc}:
                continue
            has_toctree_entries = True
            if ref in seen_refs:
                continue
            seen_refs.add(ref)

            if _EXTERNAL_URI_RE.match(ref):
                items.append(
                    {
                        "title": _clean_title(explicit_title) or ref,
                        "href": ref,
                        "docname": ref,
                        "active": False,
                        "current": False,
                        "external": True,
                    }
                )
                continue

            base_doc, has_hash, anchor = ref.partition("#")
            if found_docs and base_doc not in found_docs and base_doc not in _SPECIAL_DOCS:
                continue

            if explicit_title:
                title = _clean_title(explicit_title)
            elif base_doc in titles and titles[base_doc] is not None:
                title = _clean_title(titles[base_doc].astext())
            else:
                title = _format_docname(base_doc)

            href = _resolve_doc_href(pathto, base_doc)
            if has_hash and anchor:
                href = f"#{anchor}" if href in {"", "#"} else f"{href}#{anchor}"

            is_current = pagename == base_doc and not has_hash
            is_descendant = pagename in descendants.get(base_doc, ())
            items.append(
                {
                    "title": title,
                    "href": href,
                    "docname": ref,
                    "active": is_current or is_descendant,
                    "current": is_current,
                    "external": False,
                }
            )

    if items or has_toctree_entries:
        return items

    return _extract_single_page_sections(root_toc, root_doc, pathto)


def extract_active_chapter_toc(
    app: Any,
    pagename: str,
    context: dict[str, Any],
    *,
    maxdepth: int = 4,
) -> dict[str, Any]:
    """Extract the active top-level Part/Chapter's child tree for split right-sidebar mode."""
    empty: dict[str, Any] = {
        "html": "",
        "title": "",
        "href": "",
        "is_root_current": False,
        "has_items": False,
    }
    builder = getattr(app, "builder", None)
    env = getattr(builder, "env", None) or getattr(app, "env", None)
    if builder is None or env is None:
        return empty
    builder_name = str(getattr(builder, "name", "") or "").lower()
    if builder_name == "singlehtml":
        return empty

    try:
        resolved_depth = int(maxdepth)
    except (TypeError, ValueError):
        resolved_depth = 4
    effective_depth = 0 if resolved_depth <= 0 else max(2, resolved_depth)

    try:
        tt = TocTree(env).get_toctree_for(
            pagename,
            builder,
            collapse=False,
            includehidden=True,
            maxdepth=effective_depth,
            titles_only=False,
        )
    except Exception:
        return empty
    if tt is None:
        return empty

    active_li: nodes.list_item | None = None
    for child in getattr(tt, "children", ()):
        if isinstance(child, nodes.bullet_list):
            for li in getattr(child, "children", ()):
                if isinstance(li, nodes.list_item) and "current" in (li.get("classes") or ()):
                    active_li = li
                    break
        if active_li is not None:
            break

    if active_li is None:
        return empty

    lead_ref: nodes.reference | None = None
    for child in getattr(active_li, "children", ()):
        if isinstance(child, (addnodes.compact_paragraph, nodes.paragraph)):
            lead_ref = child.next_node(nodes.reference)
            break
        if isinstance(child, nodes.reference):
            lead_ref = child
            break

    title = _clean_title(lead_ref.astext()) if lead_ref is not None else ""
    refuri = str(lead_ref.get("refuri") or "").strip() if lead_ref is not None else ""
    ref_classes = set(lead_ref.get("classes") or ()) if lead_ref is not None else set()
    is_root_current = "current" in ref_classes
    href = refuri or ("#" if is_root_current else "")

    wrapper = nodes.compound()
    for child in getattr(active_li, "children", ()):
        if isinstance(child, (nodes.bullet_list, nodes.title)):
            wrapper += child.deepcopy()

    has_items = wrapper.next_node(nodes.list_item) is not None
    if not has_items:
        return {
            "html": "",
            "title": title,
            "href": href,
            "is_root_current": is_root_current,
            "has_items": False,
        }

    try:
        rendered = builder.render_partial(wrapper)
        fragment = str(rendered.get("fragment") or "")
    except Exception:
        return empty

    return {
        "html": fragment if fragment.strip() else "",
        "title": title,
        "href": href,
        "is_root_current": is_root_current,
        "has_items": bool(fragment.strip()),
    }
