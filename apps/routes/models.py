from django.db import models
from apps.companies.models import Company

class Route(models.Model):
    name = models.CharField(max_length=255)
    company = models.ForeignKey(Company, null=True, blank=True, on_delete=models.SET_NULL, related_name='routes')
    # For simplicity store route as JSON list of [lat,lon] points. In production use PostGIS.
    path = models.JSONField(default=list, blank=True)
    distance_m = models.FloatField(null=True, blank=True)
    estimated_time_min = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
