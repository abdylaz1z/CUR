from django.db import models
from apps.companies.models import Company
from apps.routes.models import Route
from apps.teams.models import Team
from apps.users.models import User

class Task(models.Model):
    STATUS_CHOICES = [
        ('pending','Pending'),
        ('assigned','Assigned'),
        ('in_transit','In Transit'),
        ('delivered','Delivered'),
        ('cancelled','Cancelled'),
    ]
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='tasks')
    route = models.ForeignKey('routes.Route', null=True, blank=True, on_delete=models.SET_NULL)
    assigned_driver = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_tasks')
    assigned_team = models.ForeignKey(Team, null=True, blank=True, on_delete=models.SET_NULL, related_name='team_tasks')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    eta = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.status})"
