from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from pywebpush import webpush, WebPushException
from .models import PushSubscription


@shared_task
def send_notification_email_task(notification_id, user_email, title, message):
    try:
        body = render_to_string('emails/notification.txt', {'notification': {'title': title, 'message': message, 'created_at': ''}})
        send_mail(title, body, settings.DEFAULT_FROM_EMAIL, [user_email])
    except Exception:
        pass


@shared_task
def send_webpush_task(notification_id, title, message, user_id=None):
    # send push to all subscriptions of the user
    try:
        subs = PushSubscription.objects.filter(user_id=user_id)
        for s in subs:
            try:
                webpush(
                    subscription_info={
                        'endpoint': s.endpoint,
                        'keys': {'p256dh': s.p256dh, 'auth': s.auth}
                    },
                    data=message,
                    vapid_private_key=settings.WEBPUSH_VAPID_PRIVATE,
                    vapid_claims={"sub": "mailto:" + settings.DEFAULT_FROM_EMAIL}
                )
            except WebPushException:
                continue
    except Exception:
        pass


@shared_task(bind=True)
def bulk_mark_read_task(self, filters, user_id=None, ids=None):
    """Background task to mark notifications as read.

    - filters: dict with optional keys level, read, created_after, created_before
    - user_id: restrict to this user unless admin behavior desired (we pass user id)
    - ids: optional list of ids to mark
    Returns number of marked rows.
    """
    from .models import Notification
    # mark BackgroundTask as STARTED if present
    try:
        from .models import BackgroundTask
        BackgroundTask.objects.filter(task_id=self.request.id).update(status='STARTED')
    except Exception:
        pass
    qs = Notification.objects.all()
    if user_id:
        qs = qs.filter(user_id=user_id)
    if ids:
        qs = qs.filter(id__in=ids)
    else:
        if filters:
            lvl = filters.get('level')
            if lvl:
                qs = qs.filter(level=lvl)
            if 'read' in filters:
                rv = filters.get('read')
                if isinstance(rv, bool):
                    qs = qs.filter(read=rv)
                elif isinstance(rv, str):
                    qs = qs.filter(read=(rv.lower() in ['1','true','yes']))
            ca = filters.get('created_after')
            cb = filters.get('created_before')
            if ca:
                qs = qs.filter(created_at__gte=ca)
            if cb:
                qs = qs.filter(created_at__lte=cb)
    try:
        marked = qs.update(read=True)
        # update BackgroundTask record if exists
        try:
            from .models import BackgroundTask
            BackgroundTask.objects.filter(task_id=self.request.id).update(status='SUCCESS', meta={'marked': marked})
        except Exception:
            pass
        # create a summary notification for the user and send email/webpush
        try:
            from django.contrib.auth import get_user_model
            from .models import Notification
            User = get_user_model()
            if user_id:
                try:
                    user = User.objects.get(pk=user_id)
                except User.DoesNotExist:
                    user = None
            else:
                user = None
            title = 'Массовая операция: уведомления помечены как прочитанные'
            message = f'Операция выполнена — отмечено {marked} уведомлений.'
            if user:
                notif = Notification.objects.create(user=user, title=title, message=message, level='info')
                # schedule email and webpush
                try:
                    send_notification_email_task.delay(notif.id, user.email, title, message)
                except Exception:
                    pass
                try:
                    send_webpush_task.delay(notif.id, title, message, user.id)
                except Exception:
                    pass
        except Exception:
            pass
        return marked
    except Exception as e:
        try:
            from .models import BackgroundTask
            BackgroundTask.objects.filter(task_id=self.request.id).update(status='FAILURE', meta={'error': str(e)})
        except Exception:
            pass
        # notify user about failure
        try:
            from django.contrib.auth import get_user_model
            from .models import Notification
            User = get_user_model()
            if user_id:
                try:
                    user = User.objects.get(pk=user_id)
                except User.DoesNotExist:
                    user = None
            else:
                user = None
            title = 'Массовая операция: ошибка'
            message = f'Во время массовой операции произошла ошибка: {str(e)}'
            if user:
                notif = Notification.objects.create(user=user, title=title, message=message, level='critical')
                try:
                    send_notification_email_task.delay(notif.id, user.email, title, message)
                except Exception:
                    pass
                try:
                    send_webpush_task.delay(notif.id, title, message, user.id)
                except Exception:
                    pass
        except Exception:
            pass
        raise
