# meetings/serializers.py
from rest_framework import serializers
from django.utils import timezone
from .models import Meeting

class MeetingCreateSerializer(serializers.ModelSerializer):
    distance_km = serializers.DecimalField(max_digits=6, decimal_places=2, min_value=0)
    expenses = serializers.DecimalField(max_digits=8, decimal_places=2, min_value=0)
    user = serializers.StringRelatedField(read_only=True)
    location = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=True)  # ensure email is required

    class Meta:
        model = Meeting
        exclude = (
            # "user",
            "approved_by",
            "approval_status",
            "created_at",
            "updated_at",
            "duration_minutes",
        )
    def validate_meeting_date(self, value):
        # no back-date allowed except today or future
        if value < timezone.localdate():
            raise serializers.ValidationError("Backdated meetings are not allowed.")
        return value

    def validate(self, data):
        # start_time < end_time check
        if "start_time" in data and "end_time" in data:
            if data["start_time"] >= data["end_time"]:
                raise serializers.ValidationError("start_time must be earlier than end_time.")
        return data

    def create(self, validated_data):
        # duration will be auto-calculated in model.save()
        return super().create(validated_data)


class MeetingDetailSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    approved_by = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Meeting
        fields = "__all__"


class ApprovalSerializer(serializers.Serializer):
    approval = serializers.ChoiceField(choices=[("APPROVED", "Approved"), ("REJECTED", "Rejected")])
    remarks = serializers.CharField(required=False, allow_blank=True)
# meetings/models.py