"""A pasted HubSpot record link to ``(portal, object type, id)``.

The link is only parsed, never fetched.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from stapel_integrations_core.stpl_integrations_net import RejectedError

#: object type -> (REST plural, record-URL code, HubSpot-defined note association id)
OBJECTS = {
    "contact": ("contacts", "0-1", 202),
    "company": ("companies", "0-2", 190),
    "deal": ("deals", "0-3", 214),
}
_BY_CODE = {code: name for name, (_, code, _id) in OBJECTS.items()}
_HOST = re.compile(r"^app(-[a-z]{2,3}[0-9]{1,2})?\.hubspot\.com$")
_NAMED = re.compile(r"^/contacts/(\d{1,20})/(contact|company|deal)/(\d{1,20})(?:/|$)")
_CODED = re.compile(r"^/contacts/(\d{1,20})/record/(0-[123])/(\d{1,20})(?:/|$)")


@dataclass(frozen=True)
class RecordRef:
    object_type: str
    record_id: str
    portal_id: str = ""


def parse_record_link(link: str, *, portal_id: str = "") -> RecordRef:
    """A contact, company or deal link; with *portal_id*, only of that account."""
    try:
        parts = urlsplit((link or "").strip())
    except ValueError as exc:
        raise RejectedError("this is not a HubSpot record link") from exc
    if parts.scheme != "https" or not _HOST.match(parts.netloc.lower()):
        raise RejectedError("paste the address of a HubSpot record (app.hubspot.com)")
    named = _NAMED.match(parts.path)
    coded = _CODED.match(parts.path)
    if named:
        portal, object_type, record_id = named.groups()
    elif coded:
        portal, code, record_id = coded.groups()
        object_type = _BY_CODE[code]
    else:
        raise RejectedError("only contact, company and deal links are supported")
    if portal_id and portal != str(portal_id):
        raise RejectedError("this link belongs to another HubSpot account")
    return RecordRef(object_type, record_id, portal)


__all__ = ["OBJECTS", "RecordRef", "parse_record_link"]
