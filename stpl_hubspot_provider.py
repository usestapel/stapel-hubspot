"""The ``hubspot`` provider: one connection is one HubSpot account."""
from __future__ import annotations

from stapel_integrations_core.stpl_integrations_net import IntegrationError
from stapel_integrations_core.stpl_integrations_providers import (
    CheckResult,
    Field,
    IntegrationProvider,
    InvalidField,
)

from .stpl_hubspot_crm import HubSpotClient, StapelHubSpotIntegration

SLUG = "hubspot"


class HubSpotProvider(IntegrationProvider):
    slug = SLUG
    title = "HubSpot"
    fields = (
        Field("access_token", "secret", required=True, label="Access token",
              help="A private app token with read access to contacts, companies and deals "
                   "and write access to contacts.", max_length=512),
        Field("portal_id", read_only=True, label="Account ID"),
        Field("ui_domain", read_only=True, label="Account domain"),
    )

    def clean(self, config: dict, secrets: dict) -> tuple:
        try:
            HubSpotClient(secrets.get("access_token", ""))
        except IntegrationError as exc:
            raise InvalidField("access_token", exc.detail) from exc
        return config, secrets

    def client(self, secrets: dict) -> HubSpotClient:
        return HubSpotClient(secrets["access_token"])

    def build(self, config: dict, secrets: dict) -> StapelHubSpotIntegration:
        return StapelHubSpotIntegration(self.client(secrets))

    def check(self, config: dict, secrets: dict) -> CheckResult:
        account = self.build(config, secrets).account()
        return CheckResult(
            ok=bool(account.portal_id), errors={"hubspot": ""},
            config={"portal_id": account.portal_id, "ui_domain": account.ui_domain},
        )


__all__ = ["HubSpotProvider", "SLUG"]
