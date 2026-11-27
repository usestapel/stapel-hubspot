"""stapel-hubspot — HubSpot notes from the Stapel framework (lazy exports)."""

_LAZY_EXPORTS = {
    "StapelHubSpotIntegration": ".stpl_hubspot_crm",
    "HubSpotClient": ".stpl_hubspot_crm",
    "new_marker": ".stpl_hubspot_crm",
    "parse_record_link": ".stpl_hubspot_records",
    "RecordRef": ".stpl_hubspot_records",
}

__all__ = sorted(_LAZY_EXPORTS)


def __getattr__(name):
    if name in _LAZY_EXPORTS:
        from importlib import import_module

        value = getattr(import_module(_LAZY_EXPORTS[name], __name__), name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | set(__all__))
