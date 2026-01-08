from django.contrib import admin
from .models import SafetyObservationTour, ToolboxMeeting, HazardReport

@admin.register(SafetyObservationTour)
class SafetyObservationTourAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'safe_or_unsafe', 'status')
    list_filter = ('safe_or_unsafe', 'status', 'date')

@admin.register(ToolboxMeeting)
class ToolboxMeetingAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'title', 'total_participants')
    list_filter = ('date',)

@admin.register(HazardReport)
class HazardReportAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'status')
    list_filter = ('status', 'date')
