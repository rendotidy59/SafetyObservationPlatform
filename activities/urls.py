from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SafetyObservationTourViewSet, ToolboxMeetingViewSet,
    HazardReportViewSet, SafetyActivityViewSet, export_data_view
)

router = DefaultRouter()
router.register(r'sot', SafetyObservationTourViewSet, basename='sot')
router.register(r'tbm', ToolboxMeetingViewSet, basename='tbm')
router.register(r'hr', HazardReportViewSet, basename='hr')
router.register(r'all', SafetyActivityViewSet, basename='all-activities')

urlpatterns = [
    path('export/', export_data_view, name='export-data'),
    path('', include(router.urls)),
]
