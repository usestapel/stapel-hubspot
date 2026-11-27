"""Settings namespace ``STAPEL_HUBSPOT`` (nothing to tune yet)."""
from stapel_core.conf import AppSettings

DEFAULTS: dict = {}

hubspot_settings = AppSettings("STAPEL_HUBSPOT", defaults=DEFAULTS)

__all__ = ["DEFAULTS", "hubspot_settings"]
