from rest_framework import serializers
from .models import IoTDevice, Telemetry

class TelemetrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Telemetry
        fields = '__all__'

class IoTDeviceSerializer(serializers.ModelSerializer):
    telemetry = TelemetrySerializer(many=True, read_only=True)
    class Meta:
        model = IoTDevice
        fields = '__all__'
