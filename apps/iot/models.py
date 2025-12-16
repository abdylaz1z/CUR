from django.db import models
from apps.companies.models import Company

class IoTDevice(models.Model):
    DEVICE_TYPES = [
        ('gps', 'GPS'),
        ('temp', 'TemperatureSensor'),
        ('humid', 'HumiditySensor'),
    ]
    name = models.CharField(max_length=255)
    device_type = models.CharField(max_length=50, choices=DEVICE_TYPES)
    identifier = models.CharField(max_length=255, unique=True)
    company = models.ForeignKey(Company, null=True, blank=True, on_delete=models.SET_NULL, related_name='devices')
    last_seen = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.device_type})"

class Telemetry(models.Model):
    device = models.ForeignKey(IoTDevice, on_delete=models.CASCADE, related_name='telemetry')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    temperature = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)
    battery = models.FloatField(null=True, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f"Telemetry {self.device.identifier} @ {self.recorded_at}"
