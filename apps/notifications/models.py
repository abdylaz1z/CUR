from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Notification(models.Model):
    LEVELS = [
        ('info','Info'),
        ('warning','Warning'),
        ('critical','Critical'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    level = models.CharField(max_length=20, choices=LEVELS, default='info')
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} -> {self.user.username}"


class PushSubscription(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='push_subscriptions')
    endpoint = models.TextField()
    p256dh = models.CharField(max_length=255)
    auth = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PushSub for {self.user.username}"


class BackgroundTask(models.Model):
    """Record for background Celery tasks launched from the app."""
    TASK_STATUSES = [
        ('PENDING','Pending'),
        ('STARTED','Started'),
        ('SUCCESS','Success'),
        ('FAILURE','Failure'),
    ]
    task_id = models.CharField(max_length=128, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='background_tasks')
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=32, choices=TASK_STATUSES, default='PENDING')
    meta = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"BackgroundTask {self.name} ({self.task_id}) -> {self.status}"
