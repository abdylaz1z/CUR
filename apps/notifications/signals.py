from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Notification
from django.template.loader import render_to_string
from django.conf import settings
from .tasks import send_notification_email_task


@receiver(post_save, sender=Notification)
def send_notification_email(sender, instance, created, **kwargs):
    if not created:
        return
    user = instance.user
    if not user or not getattr(user, 'email', None):
        return
    subject = instance.title
    message = render_to_string('emails/notification.txt', {'notification': instance})
    try:
        send_notification_email_task.delay(instance.pk, user.email, subject, message)
        # schedule webpush as well
        from .tasks import send_webpush_task
        send_webpush_task.delay(instance.pk, subject, message, user.id)
    except Exception:
        pass
