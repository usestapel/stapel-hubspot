"""Response DTO of the record lookup."""
from dataclasses import dataclass


@dataclass
class HubSpotRecordDTO:
    """The CRM record a pasted link points to."""

    object_type: str
    record_id: str
    name: str
