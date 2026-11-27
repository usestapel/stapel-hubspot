"""v1 URL set, relative to the ``api/v1/`` mount of ``urls.py``."""
from django.urls import path

from .views import RecordLookupView

urlpatterns = [
    path("connections/<uuid:connection_id>/record", RecordLookupView.as_view(), name="hubspot-record"),
]
