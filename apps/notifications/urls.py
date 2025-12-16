from rest_framework import routers
from django.urls import path
from .views import NotificationViewSet
from .views import PushSubscriptionViewSet, vapid_public_key
from .views import BackgroundTaskViewSet

router = routers.DefaultRouter()
router.register(r'notifications', NotificationViewSet)
router.register(r'push-subscriptions', PushSubscriptionViewSet, basename='pushsubscription')
router.register(r'background-tasks', BackgroundTaskViewSet, basename='backgroundtask')

urlpatterns = router.urls
urlpatterns += [
    path('notifications/vapid-public-key/', vapid_public_key, name='vapid-public-key'),
]

