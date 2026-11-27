from rest_framework import serializers
from stapel_core.django.api.serializers import StapelDataclassSerializer

from .dto import HubSpotRecordDTO


class HubSpotRecordSerializer(StapelDataclassSerializer):
    class Meta:
        dataclass = HubSpotRecordDTO


class RecordLinkSerializer(serializers.Serializer):
    link = serializers.CharField(max_length=2048)
