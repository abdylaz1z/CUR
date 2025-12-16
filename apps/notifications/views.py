from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification
from .serializers import NotificationSerializer
from .filters import NotificationFilter
from apps.users.permissions import IsNotificationOwnerOrAdmin


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all().order_by('-created_at')
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated, IsNotificationOwnerOrAdmin]
    filter_backends = [ 'django_filters.rest_framework.DjangoFilterBackend', filters.OrderingFilter ]
    filterset_class = NotificationFilter
    filterset_fields = ['level', 'read', 'user']
    ordering_fields = ['created_at']
    
    @action(detail=False, methods=['post'], url_path='mark-read')
    def mark_read(self, request):
        """Bulk mark notifications as read.

        Accepts JSON: { ids: [1,2,3] } to mark specific notifications, or
        will mark notifications matching current filter/queryset if no ids provided.
        Also supports preview mode: { preview: true, filters: {...} } returns count without modifying.
        """
        ids = request.data.get('ids', None)
        mark_all = request.data.get('all', False)
        filters = request.data.get('filters', None) or {}
        preview = request.data.get('preview', False)

        # restrict queryset to user's own notifications unless admin
        user = request.user
        if getattr(user, 'role', None) == 'admin':
            base_qs = self.get_queryset()
        else:
            base_qs = self.get_queryset().filter(user=user)

        if ids:
            qs = base_qs.filter(id__in=ids)
        elif mark_all:
            # apply provided filters (if any) to base_qs
            qs = base_qs
            # allowed filters: level, read, created_after, created_before
            lvl = filters.get('level')
            if lvl:
                qs = qs.filter(level=lvl)
            if 'read' in filters:
                read_val = filters.get('read')
                if isinstance(read_val, bool):
                    qs = qs.filter(read=read_val)
                elif isinstance(read_val, str):
                    qs = qs.filter(read=(read_val.lower() in ['1','true','yes']))
            ca = filters.get('created_after')
            cb = filters.get('created_before')
            if ca:
                qs = qs.filter(created_at__gte=ca)
            if cb:
                qs = qs.filter(created_at__lte=cb)
        else:
            qs = self.filter_queryset(base_qs)

        # preview response
        if preview:
            count = qs.count()
            return Response({'preview_count': count})

        # determine if async
        async_req = request.data.get('async', False)
        ASYNC_THRESHOLD = 200
        total = qs.count()
        if async_req or total > ASYNC_THRESHOLD:
            # schedule Celery task
            from .tasks import bulk_mark_read_task
            # pass ids only if provided
            task = bulk_mark_read_task.delay(filters, user.id if user is not None else None, ids)
            # create BackgroundTask record
            try:
                BackgroundTask.objects.create(task_id=task.id, user=user, name='bulk_mark_read', status='PENDING', meta={'estimated': total})
            except Exception:
                pass
            return Response({'task_id': task.id, 'status': 'started', 'estimated': total})

        updated = qs.update(read=True)
        return Response({'marked': updated})


from .serializers import PushSubscriptionSerializer
from .models import PushSubscription

from .serializers import BackgroundTaskSerializer
from .models import BackgroundTask

class PushSubscriptionViewSet(viewsets.ModelViewSet):
    queryset = PushSubscription.objects.all()
    serializer_class = PushSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PushSubscription.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='unsubscribe')
    def unsubscribe(self, request):
        """Unsubscribe: remove PushSubscription records matching provided endpoint for current user."""
        endpoint = request.data.get('endpoint')
        if not endpoint:
            return Response({'detail': 'endpoint required'}, status=400)
        user = request.user
        qs = PushSubscription.objects.filter(user=user, endpoint=endpoint)
        deleted = 0
        try:
            deleted, _ = qs.delete()
        except Exception:
            pass
        return Response({'deleted': deleted})


class BackgroundTaskViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BackgroundTask.objects.all().order_by('-created_at')
    serializer_class = BackgroundTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'role', None) == 'admin':
            return BackgroundTask.objects.all().order_by('-created_at')
        return BackgroundTask.objects.filter(user=user).order_by('-created_at')

from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings

@api_view(['GET'])
def vapid_public_key(request):
    return Response({'vapidPublicKey': settings.WEBPUSH_VAPID_PUBLIC})
