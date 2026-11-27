import pytest

from stapel_hubspot import HubSpotClient, RecordRef, StapelHubSpotIntegration, new_marker, parse_record_link
from stapel_hubspot.stpl_hubspot_html import markdown_to_note_html
from stapel_integrations_core.stpl_integrations_net import (
    AuthError, RejectedError, TransportFailure, UnknownOutcome,
)
from stapel_integrations_core.stpl_integrations_testing import FakeTransport

TOKEN = "pat-eu1-SECRET-000000000000"
NOTES = "/crm/v3/objects/notes"


@pytest.fixture
def transport():
    return FakeTransport()


@pytest.fixture
def hubspot(transport):
    return StapelHubSpotIntegration(HubSpotClient(TOKEN, transport=transport, sleep=lambda _s: None))


@pytest.mark.parametrize("link,kind", [
    ("https://app.hubspot.com/contacts/123/contact/55?x=1", "contact"),
    ("https://app-eu1.hubspot.com/contacts/123/record/0-2/55/", "company"),
    ("https://app.hubspot.com/contacts/123/record/0-3/55", "deal"),
])
def test_record_links(link, kind):
    assert parse_record_link(link, portal_id="123") == RecordRef(kind, "55", "123")


@pytest.mark.parametrize("link", [
    "http://app.hubspot.com/contacts/1/contact/2", "https://evil.example/contacts/1/contact/2",
    "https://app.hubspot.com.evil.example/contacts/1/contact/2",
    "https://u@app.hubspot.com/contacts/1/contact/2",
    "https://app.hubspot.com/contacts/1/record/0-5/2", "https://app.hubspot.com/contacts/1/contact/",
    "https://app.hubspot.com/contacts/999/contact/2",
])
def test_bad_record_links(link):
    with pytest.raises(RejectedError):
        parse_record_link(link, portal_id="1")


def test_note_is_one_request_with_association_and_marker(hubspot, transport):
    transport.on("POST", NOTES, (201, {"id": "9"}))
    marker = new_marker("export:1")
    assert hubspot.create_note(RecordRef("deal", "55"), "**ok** <script>", marker=marker, timestamp_ms=5) == "9"
    sent = transport.calls[0]["json"]
    assert sent["properties"] == {
        "hs_timestamp": "5",
        "hs_note_body": f"<p><strong>ok</strong> &lt;script&gt;</p><p>Ref {marker}</p>"}
    assert sent["associations"][0]["types"][0]["associationTypeId"] == 214
    assert transport.calls[0]["host"] == "api.hubapi.com" and len(transport.calls) == 1


@pytest.mark.parametrize("answer", [(500, {}), (202, {}), TransportFailure("x", sent=True)])
def test_unconfirmed_note_is_unknown_and_not_retried(hubspot, transport, answer):
    transport.on("POST", NOTES, answer)
    with pytest.raises(UnknownOutcome):
        hubspot.create_note(RecordRef("contact", "1"), "x")
    assert len(transport.calls) == 1


def test_find_notes_trusts_only_the_marker(hubspot, transport):
    marker = new_marker("export:2")
    transport.on("POST", NOTES + "/search", (503, {}), {"results": [
        {"id": "1", "properties": {"hs_note_body": f"<p>Ref {marker}</p>"}},
        {"id": "2", "properties": {"hs_note_body": "unrelated"}}]})
    assert hubspot.find_notes(marker) == ["1"] and len(transport.calls) == 2


def test_token_never_leaks(hubspot, transport):
    transport.on("GET", "/account-info/v3/details", (401, {"message": f"bad {TOKEN}"}))
    with pytest.raises(AuthError) as caught:
        hubspot.account()
    assert "SECRET" not in caught.value.detail + repr(hubspot.client)


def test_oversized_note_is_refused_before_sending(hubspot, transport):
    with pytest.raises(RejectedError):
        hubspot.create_note(RecordRef("contact", "1"), "&" * 20000)
    assert transport.calls == []


def test_dangerous_link_in_note():
    assert "<a " not in markdown_to_note_html("[x](javascript:alert(1))")
