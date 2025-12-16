from rest_framework import viewsets, permissions, filters
from .models import IoTDevice, Telemetry
from .serializers import IoTDeviceSerializer, TelemetrySerializer
from django_filters.rest_framework import DjangoFilterBackend
from apps.users.permissions import IsCompanyAdminOrReadOnly

class IoTDeviceViewSet(viewsets.ModelViewSet):
    queryset = IoTDevice.objects.all()
    serializer_class = IoTDeviceSerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['device_type', 'company']
    search_fields = ['name', 'identifier']

class TelemetryViewSet(viewsets.ModelViewSet):
    queryset = Telemetry.objects.all()
    serializer_class = TelemetrySerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['device__identifier']
