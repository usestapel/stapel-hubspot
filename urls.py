"""Mount under ``hubspot/``: ``/hubspot/api/v1/...``."""
from django.urls import include, path

urlpatterns = [path("api/v1/", include("stapel_hubspot.urls_v1"))]
