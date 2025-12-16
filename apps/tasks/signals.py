from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Task
from apps.notifications.models import Notification
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


@receiver(pre_save, sender=Task)
def task_status_change(sender, instance, **kwargs):
    if not instance.pk:
        # new task — ignore
        return
    try:
        old = Task.objects.get(pk=instance.pk)
    except Task.DoesNotExist:
        return
    if old.status != instance.status:
        # create notification(s)
        if instance.company:
            # find company users via OrganizationUserProfile
            from apps.companies.models import OrganizationUserProfile
            profiles = OrganizationUserProfile.objects.filter(company=instance.company)
            for prof in profiles:
                try:
                    Notification.objects.create(user=prof.user, title=f'Task {instance.title} status', message=f'Status changed to {instance.status}')
                except Exception:
                    # skip if user invalid
                    continue
        # broadcast via channels to company group
        try:
            channel_layer = get_channel_layer()
            group = f'company_{instance.company_id}' if instance.company_id else None
            if group:
                async_to_sync(channel_layer.group_send)(group, {'type': 'task.update', 'payload': {'task_id': instance.pk, 'status': instance.status}})
        except Exception:
            pass
