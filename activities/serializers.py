from rest_framework import serializers
from .models import SafetyActivity, SafetyObservationTour, ToolboxMeeting, HazardReport

class SafetyObservationTourSerializer(serializers.ModelSerializer):
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    user_company = serializers.CharField(source='user.company', read_only=True)
    user_department = serializers.CharField(source='user.department', read_only=True)
    user_job_role = serializers.CharField(source='user.job_role', read_only=True)
    
    class Meta:
        model = SafetyObservationTour
        fields = '__all__'
        read_only_fields = ['user', 'activity_type', 'created_at', 'updated_at']

class ToolboxMeetingSerializer(serializers.ModelSerializer):
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    user_company = serializers.CharField(source='user.company', read_only=True)
    user_department = serializers.CharField(source='user.department', read_only=True)
    user_job_role = serializers.CharField(source='user.job_role', read_only=True)

    class Meta:
        model = ToolboxMeeting
        fields = '__all__'
        read_only_fields = ['user', 'activity_type', 'created_at', 'updated_at']

class HazardReportSerializer(serializers.ModelSerializer):
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    user_company = serializers.CharField(source='user.company', read_only=True)
    user_department = serializers.CharField(source='user.department', read_only=True)
    user_job_role = serializers.CharField(source='user.job_role', read_only=True)
    
    class Meta:
        model = HazardReport
        fields = '__all__'
        read_only_fields = ['user', 'activity_type', 'created_at', 'updated_at']

class SafetyActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = SafetyActivity
        fields = '__all__'

    def to_representation(self, instance):
        if hasattr(instance, 'safetyobservationtour'):
            return SafetyObservationTourSerializer(instance.safetyobservationtour).data
        elif hasattr(instance, 'toolboxmeeting'):
            return ToolboxMeetingSerializer(instance.toolboxmeeting).data
        elif hasattr(instance, 'hazardreport'):
            return HazardReportSerializer(instance.hazardreport).data
        return super().to_representation(instance)
