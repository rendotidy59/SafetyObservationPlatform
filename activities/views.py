from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from .models import SafetyActivity, SafetyObservationTour, ToolboxMeeting, HazardReport
from .serializers import (
    SafetyActivitySerializer, SafetyObservationTourSerializer, 
    ToolboxMeetingSerializer, HazardReportSerializer
)

class IsAdminOrOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role in ['admin', 'superadmin']:
            return True
        return obj.user == request.user

class BaseActivityViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsAdminOrOwner]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'superadmin']:
            return self.model.objects.all().order_by('-date')
        return self.model.objects.filter(user=user).order_by('-date')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, activity_type=self.activity_type_code)

class SafetyObservationTourViewSet(BaseActivityViewSet):
    model = SafetyObservationTour
    queryset = SafetyObservationTour.objects.none() # Placeholder for swagger/schema, overridden by get_queryset
    serializer_class = SafetyObservationTourSerializer
    activity_type_code = 'SOT'

class ToolboxMeetingViewSet(BaseActivityViewSet):
    model = ToolboxMeeting
    queryset = ToolboxMeeting.objects.none()
    serializer_class = ToolboxMeetingSerializer
    activity_type_code = 'TBM'

class HazardReportViewSet(BaseActivityViewSet):
    model = HazardReport
    queryset = HazardReport.objects.none()
    serializer_class = HazardReportSerializer
    activity_type_code = 'HR'

class IsAdminOrSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['admin', 'superadmin']

class SafetyActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only viewset to list all activities (polymorphic)
    """
    serializer_class = SafetyActivitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'superadmin']:
            return SafetyActivity.objects.all().select_related('user').order_by('-date')
        return SafetyActivity.objects.filter(user=user).select_related('user').order_by('-date')

    @action(detail=True, methods=['get'])
    def export_excel(self, request, pk=None):
        import openpyxl
        from django.http import HttpResponse
        from .models import SafetyObservationTour, ToolboxMeeting, HazardReport

        activity = self.get_object()
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Activity {activity.id}"

        # Common Fields
        ws.append(['Field', 'Value'])
        ws.append(['ID', activity.id])
        ws.append(['User', activity.user.username])
        ws.append(['Date', activity.date])
        ws.append(['Time', activity.time])
        ws.append(['Location', activity.location])
        ws.append(['Type', activity.activity_type])
        ws.append(['Created At', activity.created_at.strftime("%Y-%m-%d %H:%M:%S")])

        # Specific Fields
        if activity.activity_type == 'SOT':
            try:
                sot = SafetyObservationTour.objects.get(id=activity.id)
                ws.append(['---', '---'])
                ws.append(['Activity Observed', sot.activity_observed])
                ws.append(['Safe Actions', sot.safe_actions])
                ws.append(['Unsafe Actions', sot.unsafe_actions])
                ws.append(['Immediate Actions', sot.immediate_actions])
                ws.append(['Comments', sot.comments])
            except SafetyObservationTour.DoesNotExist:
                pass
        
        elif activity.activity_type == 'TBM':
            try:
                tbm = ToolboxMeeting.objects.get(id=activity.id)
                ws.append(['---', '---'])
                ws.append(['Project', tbm.project_name])
                ws.append(['Title', tbm.title])
                ws.append(['Topic', tbm.topic])
                ws.append(['Participants', tbm.number_of_participants])
                ws.append(['Duration (mins)', tbm.duration_minutes])
                ws.append(['Photo', tbm.photo.url if tbm.photo else 'No'])
            except ToolboxMeeting.DoesNotExist:
                pass

        elif activity.activity_type == 'HR':
            try:
                hr = HazardReport.objects.get(id=activity.id)
                ws.append(['---', '---'])
                ws.append(['Hazard', hr.hazard_identified])
                ws.append(['Risk Level', hr.risk_level])
                ws.append(['Action Taken', hr.action_taken])
                ws.append(['Status', hr.status])
                ws.append(['Photo', hr.photo_evidence.url if hr.photo_evidence else 'No'])
            except HazardReport.DoesNotExist:
                pass

        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename=activity_{activity.id}_{activity.activity_type}.xlsx'
        wb.save(response)
        return response

    @action(detail=False, methods=['get'], url_path='export_data')
    def export_data(self, request):
        import openpyxl
        import csv
        from django.http import HttpResponse
        from django.utils.dateparse import parse_date
        
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        export_format = request.query_params.get('format', 'csv')
        
        queryset = self.get_queryset()
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
            
        if export_format == 'xlsx':
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Activity Export"
            
            headers = ['ID', 'Date', 'Time', 'Location', 'Type', 'User', 'Details', 'Attachment']
            ws.append(headers)
            
            for activity in queryset:
                details = ''
                if activity.activity_type == 'SOT':
                    try: details = activity.safetyobservationtour.activity_observed
                    except: pass
                elif activity.activity_type == 'TBM':
                    try: details = activity.toolboxmeeting.title
                    except: pass
                elif activity.activity_type == 'HR':
                    try: details = activity.hazardreport.hazard_identified
                    except: pass
                
                row = [
                    activity.id,
                    str(activity.date),
                    str(activity.time),
                    activity.location,
                    activity.activity_type,
                    activity.user.username,
                    details,
                    activity.attachment if activity.attachment else 'No'
                ]
                ws.append(row)
            
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename=export_{start_date or "all"}_to_{end_date or "now"}.xlsx'
            wb.save(response)
            return response
            
        else: # CSV
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename=export_{start_date or "all"}_to_{end_date or "now"}.csv'
            
            writer = csv.writer(response)
            writer.writerow(['ID', 'Date', 'Time', 'Location', 'Type', 'User', 'Details', 'Attachment'])
            
            for activity in queryset:
                details = ''
                if activity.activity_type == 'SOT':
                    try: details = activity.safetyobservationtour.activity_observed
                    except: pass
                elif activity.activity_type == 'TBM':
                    try: details = activity.toolboxmeeting.title
                    except: pass
                elif activity.activity_type == 'HR':
                    try: details = activity.hazardreport.hazard_identified
                    except: pass
                    
                writer.writerow([
                    activity.id,
                    activity.date,
                    activity.time,
                    activity.location,
                    activity.activity_type,
                    activity.user.username,
                    details,
                    activity.attachment if activity.attachment else 'No'
                ])
            
            return response

# Function-based view for export_data (workaround for router issues)
from rest_framework.decorators import api_view, permission_classes
from django.http import HttpResponse
import openpyxl
import csv

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def export_data_view(request):
    # Check if user is admin or superadmin
    if request.user.role not in ['admin', 'superadmin']:
        from rest_framework.response import Response
        from rest_framework import status
        return Response({'detail': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
    
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    export_format = request.query_params.get('format', 'csv')
    
    # Get queryset based on user role
    if request.user.role in ['admin', 'superadmin']:
        queryset = SafetyActivity.objects.all().select_related('user').order_by('-date')
    else:
        queryset = SafetyActivity.objects.filter(user=request.user).select_related('user').order_by('-date')
    
    if start_date:
        queryset = queryset.filter(date__gte=start_date)
    if end_date:
        queryset = queryset.filter(date__lte=end_date)
        
    if export_format == 'xlsx':
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Activity Export"
        
        headers = ['ID', 'Date', 'Time', 'Location', 'Type', 'User', 'Details', 'Attachment']
        ws.append(headers)
        
        for activity in queryset:
            details = ''
            if activity.activity_type == 'SOT':
                try: details = activity.safetyobservationtour.activity_observed
                except: pass
            elif activity.activity_type == 'TBM':
                try: details = activity.toolboxmeeting.title
                except: pass
            elif activity.activity_type == 'HR':
                try: details = activity.hazardreport.hazard_identified
                except: pass
            
            row = [
                activity.id,
                str(activity.date),
                str(activity.time),
                activity.location,
                activity.activity_type,
                activity.user.username,
                details,
                activity.attachment if activity.attachment else 'No'
            ]
            ws.append(row)
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename=export_{start_date or "all"}_to_{end_date or "now"}.xlsx'
        wb.save(response)
        return response
        
    else: # CSV
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename=export_{start_date or "all"}_to_{end_date or "now"}.csv'
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Date', 'Time', 'Location', 'Type', 'User', 'Details', 'Attachment'])
        
        for activity in queryset:
            details = ''
            if activity.activity_type == 'SOT':
                try: details = activity.safetyobservationtour.activity_observed
                except: pass
            elif activity.activity_type == 'TBM':
                try: details = activity.toolboxmeeting.title
                except: pass
            elif activity.activity_type == 'HR':
                try: details = activity.hazardreport.hazard_identified
                except: pass
                
            writer.writerow([
                activity.id,
                activity.date,
                activity.time,
                activity.location,
                activity.activity_type,
                activity.user.username,
                details,
                activity.attachment if activity.attachment else 'No'
            ])
        
        return response
