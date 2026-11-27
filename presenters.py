from .dto import HubSpotRecordDTO


def present_record(record) -> HubSpotRecordDTO:
    return HubSpotRecordDTO(record.ref.object_type, record.ref.record_id, record.name)
