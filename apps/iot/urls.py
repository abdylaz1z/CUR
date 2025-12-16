from rest_framework import routers
from .views import IoTDeviceViewSet, TelemetryViewSet

router = routers.DefaultRouter()
router.register(r'devices', IoTDeviceViewSet)
router.register(r'telemetry', TelemetryViewSet)

urlpatterns = router.urls
