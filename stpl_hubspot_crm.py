"""``StapelHubSpotIntegration`` — notes on HubSpot contacts, companies and deals.

HubSpot has no idempotency key. Every note therefore carries a *marker*; after
an :class:`UnknownOutcome` search for it before sending again::

    marker = new_marker("export:42")
    record = parse_record_link(pasted_url)
    try:
        note_id = hubspot.create_note(record, "## Summary\\n…", marker=marker)
    except UnknownOutcome:
        found = hubspot.find_notes(marker)   # search lags about a minute
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass
from typing import Optional

from stapel_integrations_core.stpl_integrations_net import (
    ApiClient,
    RejectedError,
    UnknownOutcome,
    path_segment,
)

from .stpl_hubspot_html import markdown_to_note_html
from .stpl_hubspot_records import OBJECTS, RecordRef

API_HOST = "api.hubapi.com"
#: HubSpot's limit on a note body.
NOTE_LIMIT = 65536
_MARKER = re.compile(r"^stplref[0-9a-f]{20}$")
_NAME_PROPERTIES = {"contact": "firstname,lastname", "company": "name,domain", "deal": "dealname"}


class HubSpotClient(ApiClient):
    """The API host is fixed: a token is never sent anywhere else."""

    user_agent = "stapel-hubspot"

    def __init__(self, access_token: str, **kwargs) -> None:
        token = (access_token or "").strip()
        if not token or any(ord(c) <= 0x20 or ord(c) >= 0x7F for c in token):
            raise RejectedError("the access token is empty or malformed")
        super().__init__(
            API_HOST, headers={"Authorization": f"Bearer {token}"}, secrets=(token,), **kwargs)

    def error_detail(self, body: bytes) -> str:
        text = body.decode("utf-8", "replace").strip()
        try:
            return str(json.loads(text).get("message") or text)
        except (ValueError, AttributeError):
            return text


@dataclass(frozen=True)
class Account:
    portal_id: str
    ui_domain: str


@dataclass(frozen=True)
class Record:
    ref: RecordRef
    name: str


def new_marker(seed: str) -> str:
    """One searchable word; the same *seed* gives the same marker."""
    return "stplref" + hashlib.sha256(seed.encode()).hexdigest()[:20]


def note_body(markdown: str, marker: str = "") -> str:
    html = markdown_to_note_html(markdown)
    if marker:
        if not _MARKER.match(marker):
            raise RejectedError("use new_marker() to make a marker")
        html += f"<p>Ref {marker}</p>"
    if len(html) > NOTE_LIMIT:
        raise RejectedError(f"the note is longer than HubSpot's {NOTE_LIMIT} characters")
    return html


class StapelHubSpotIntegration:
    def __init__(self, client: HubSpotClient) -> None:
        self.client = client

    def account(self) -> Account:
        """The account behind the token — the harmless credential check."""
        data = self.client.get("/account-info/v3/details") or {}
        return Account(str(data.get("portalId", "")), data.get("uiDomain", "app.hubspot.com"))

    def get_record(self, ref: RecordRef) -> Record:
        """Show the user what they are about to write to."""
        plural = OBJECTS[ref.object_type][0]
        data = self.client.get(
            f"/crm/v3/objects/{plural}/{path_segment(ref.record_id)}",
            {"properties": _NAME_PROPERTIES[ref.object_type]},
        ) or {}
        values = data.get("properties") or {}
        if ref.object_type == "contact":
            name = " ".join(filter(None, [values.get("firstname"), values.get("lastname")]))
        else:
            name = values.get("name" if ref.object_type == "company" else "dealname") or ""
        return Record(ref, name or f"{ref.object_type.title()} {ref.record_id}")

    def create_note(self, ref: RecordRef, markdown: str, *, marker: str = "",
                    timestamp_ms: Optional[int] = None) -> str:
        """Create a note attached to a record, in one request. Returns its id."""
        data = self.client.post("/crm/v3/objects/notes", {
            "properties": {
                "hs_timestamp": str(timestamp_ms or int(time.time() * 1000)),
                "hs_note_body": note_body(markdown, marker),
            },
            "associations": [{
                "to": {"id": ref.record_id},
                "types": [{
                    "associationCategory": "HUBSPOT_DEFINED",
                    "associationTypeId": OBJECTS[ref.object_type][2],
                }],
            }],
        })
        note_id = (data or {}).get("id")
        if not note_id:
            raise UnknownOutcome("HubSpot accepted the note but returned no id")
        return str(note_id)

    def update_note(self, note_id: str, markdown: str, *, marker: str = "") -> None:
        """Replace the body; the note keeps its date. Safe to repeat."""
        self.client.patch(
            f"/crm/v3/objects/notes/{path_segment(note_id)}",
            {"properties": {"hs_note_body": note_body(markdown, marker)}},
        )

    def find_notes(self, marker: str) -> list:
        """Ids of the notes that carry *marker*. New notes take a minute to appear."""
        if not _MARKER.match(marker):
            raise RejectedError("use new_marker() to make a marker")
        data = self.client.post(
            "/crm/v3/objects/notes/search",
            {"query": marker, "limit": 10, "properties": ["hs_note_body"]},
            read_only=True,
        ) or {}
        return [
            str(hit["id"]) for hit in data.get("results") or []
            if marker in ((hit.get("properties") or {}).get("hs_note_body") or "")
        ]


__all__ = [
    "API_HOST", "Account", "HubSpotClient", "NOTE_LIMIT", "Record",
    "StapelHubSpotIntegration", "new_marker", "note_body",
]
