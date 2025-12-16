from django.contrib import admin
from .models import IoTDevice, Telemetry

@admin.register(IoTDevice)
class IoTDeviceAdmin(admin.ModelAdmin):
    list_display = ('name', 'device_type', 'identifier', 'company', 'last_seen')
    search_fields = ('name', 'identifier')

@admin.register(Telemetry)
class TelemetryAdmin(admin.ModelAdmin):
    list_display = ('device', 'temperature', 'humidity', 'recorded_at')
    list_filter = ('device',)
