from rest_framework import serializers

from .models import InsightsCache


class InsightsCacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsightsCache
        fields = "__all__"
        read_only_fields = ("user", "created_at")

