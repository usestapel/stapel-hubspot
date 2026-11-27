from django.urls import include, path

urlpatterns = [path("hubspot/", include("stapel_hubspot.urls"))]
