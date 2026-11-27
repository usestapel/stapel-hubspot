"""Check a pasted record link and show which record it is."""
from __future__ import annotations

from drf_spectacular.utils import extend_schema
from stapel_integrations_core import services
from stapel_integrations_core.stpl_integrations_net import RejectedError
from stapel_integrations_core.views import IntegrationAPIView, maps_errors

from .presenters import present_record
from .serializers import HubSpotRecordSerializer, RecordLinkSerializer
from .stpl_hubspot_provider import SLUG
from .stpl_hubspot_records import parse_record_link


@extend_schema(tags=["HubSpot"])
class RecordLookupView(IntegrationAPIView):
    provider_slug = SLUG
    throttle_reads = True
    request_serializer_class = RecordLinkSerializer
    response_serializer_class = HubSpotRecordSerializer

    @extend_schema(request=RecordLinkSerializer, responses={200: HubSpotRecordSerializer})
    @maps_errors
    def post(self, request, connection_id):  # noqa: R007 — settings CRUD and pickers, no user flow of their own
        row = services.get_connection(request.user, connection_id, services.USE, provider=SLUG)
        body = self.get_request_serializer_class()(data=request.data)
        body.is_valid(raise_exception=True)
        portal_id = row.config.get("portal_id", "")
        if not portal_id:
            # Without the account id a link of another account would resolve
            # to whatever record has the same number in this one.
            raise RejectedError("run the connection check first")
        ref = parse_record_link(body.validated_data["link"], portal_id=portal_id)
        record = services.open_integration(row).get_record(ref)
        return self.serialized_response(present_record(record))
