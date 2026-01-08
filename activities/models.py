from django.db import models
from django.conf import settings

class SafetyActivity(models.Model):
    ACTIVITY_TYPES = (
        ('SOT', 'Safety Observation Tour'),
        ('TBM', 'Toolbox Meeting'),
        ('HR', 'Hazard Report'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateTimeField()
    location = models.CharField(max_length=200, default='General Site')
    activity_type = models.CharField(max_length=10, choices=ACTIVITY_TYPES)
    attachment = models.FileField(upload_to='attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_activity_type_display()} by {self.user} on {self.date}"

class SafetyObservationTour(SafetyActivity):
    STATUS_CHOICES = (
        ('Open', 'Open'),
        ('Closed', 'Closed'),
    )
    SAFE_UNSAFE_CHOICES = (
        ('Safe', 'Safe'),
        ('Unsafe', 'Unsafe'),
    )

    activity_observed = models.TextField()
    safe_or_unsafe = models.CharField(max_length=10, choices=SAFE_UNSAFE_CHOICES)
    hazard_identified = models.TextField(blank=True)
    action_taken = models.TextField(blank=True)
    further_action_needed = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Open')

class ToolboxMeeting(SafetyActivity):
    title = models.CharField(max_length=200)
    total_participants = models.IntegerField()
    lesson_learned = models.TextField()

class HazardReport(SafetyActivity):
    STATUS_CHOICES = (
        ('Open', 'Open'),
        ('Closed', 'Closed'),
    )
    
    hazard_identified = models.TextField()
    action_taken = models.TextField()
    further_action_needed = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Open')
