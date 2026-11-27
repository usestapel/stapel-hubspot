from django.apps import AppConfig


class HubSpotAppConfig(AppConfig):
    name = "stapel_hubspot"
    label = "hubspot"
    verbose_name = "HubSpot"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        from stapel_integrations_core.stpl_integrations_providers import register_provider

        from .stpl_hubspot_provider import HubSpotProvider

        register_provider(HubSpotProvider())
