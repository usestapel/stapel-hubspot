"""Markdown to the small HTML a HubSpot note body accepts.

All text is escaped; the only tags are the ones written here, and the only
attribute is the ``href`` of a web or mail link.
"""
from __future__ import annotations

import re
from html import escape

from stapel_integrations_core import stpl_integrations_markdown as md

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _text(value: str) -> str:
    return escape(_CONTROL.sub(" ", value), quote=False)


def _inline(nodes: list) -> str:
    out = []
    for node in nodes:
        if node[0] == "break":
            out.append("<br>")
            continue
        _, value, marks = node
        html = _text(value)
        for mark in reversed(tuple(dict.fromkeys(marks))):
            if isinstance(mark, tuple):
                html = f'<a href="{escape(mark[1], quote=True)}">{html}</a>'
            else:
                tag = {"strong": "strong", "em": "em", "code": "code", "strike": "s"}[mark]
                html = f"<{tag}>{html}</{tag}>"
        out.append(html)
    return "".join(out)


def _list(kind: str, items: list) -> str:
    tag = "ol" if kind == "ordered" else "ul"
    body = "".join(
        "<li>"
        + (("[x] " if done else "[ ] ") if kind == "task" else "")
        + _inline(inline)
        + "".join(_list(c[1], c[2]) for c in children)
        + "</li>"
        for inline, done, children in items
    )
    return f"<{tag}>{body}</{tag}>"


def _block(block: tuple) -> str:
    kind = block[0]
    if kind == "heading":
        return f"<p><strong>{_inline(block[2])}</strong></p>"
    if kind == "paragraph":
        return f"<p>{_inline(block[1])}</p>"
    if kind == "list":
        return _list(block[1], block[2])
    if kind == "code":
        return f"<pre>{_text(block[2])}</pre>"
    if kind == "quote":
        return f"<blockquote>{''.join(_block(b) for b in block[1])}</blockquote>"
    if kind == "rule":
        return "<hr>"
    _, header, rows = block
    return "".join(f"<p>{' | '.join(_inline(c) for c in row)}</p>" for row in [header, *rows])


def markdown_to_note_html(markdown: str) -> str:
    return "".join(_block(b) for b in md.parse(markdown))


__all__ = ["markdown_to_note_html"]
