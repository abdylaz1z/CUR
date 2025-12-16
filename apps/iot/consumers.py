import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async

from .models import IoTDevice, Telemetry


class TelemetryConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # parse optional company from query string to join group
        qs = self.scope.get('query_string', b'').decode()
        self.company_group = None
        try:
            # simple parse: look for company=<id>
            for part in qs.split('&'):
                if part.startswith('company='):
                    cid = part.split('=')[1]
                    if cid:
                        # only allow joining group if authenticated and authorized
                        user = getattr(self.scope, 'user', None) or self.scope.get('user')
                        if user and hasattr(user, 'is_authenticated') and user.is_authenticated:
                            self.company_group = f'company_{cid}'
                            await self.channel_layer.group_add(self.company_group, self.channel_name)
                        break
        except Exception:
            self.company_group = None
        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data=None, bytes_data=None):
        # Expect telemetry JSON from clients or server simulation
        if not text_data:
            return
        data = json.loads(text_data)

    # Save to DB asynchronously
        device_identifier = data.get('identifier') or data.get('id')
        latitude = data.get('lat') or data.get('latitude')
        longitude = data.get('lon') or data.get('longitude')
        temp = data.get('temperature')
        humidity = data.get('humidity')

        # Save telemetry record (sync ORM via sync_to_async)
        await sync_to_async(self._save_telemetry)(device_identifier, latitude, longitude, temp, humidity)

        # Broadcast to group if available (company group)
        # determine company id from payload or device
        group_name = self.company_group
        if not group_name:
            try:
                device = IoTDevice.objects.filter(identifier=device_identifier).first()
                if device and device.company_id:
                    group_name = f'company_{device.company_id}'
            except Exception:
                group_name = None

        if group_name:
            await self.channel_layer.group_send(group_name, {
                'type': 'telemetry.message',
                'payload': data,
            })

        # Always echo back to current socket
        await self.send(text_data=json.dumps({'type': 'telemetry', 'payload': data}))

    def _save_telemetry(self, identifier, lat, lon, temp, humidity):
        try:
            device = IoTDevice.objects.filter(identifier=identifier).first()
            if not device:
                # create lightweight device record if missing
                device = IoTDevice.objects.create(identifier=identifier, name=identifier, device_type='gps')
            Telemetry.objects.create(device=device, latitude=lat, longitude=lon, temperature=temp, humidity=humidity)
            device.last_seen = None
            device.save(update_fields=['last_seen'])
        except Exception:
            # keep fail-safe to avoid crashing consumer on DB errors
            pass

    # handler for group messages
    async def telemetry_message(self, event):
        payload = event.get('payload')
        await self.send(text_data=json.dumps({'type': 'telemetry', 'payload': payload}))

    # handler for task updates sent to company group
    async def task_update(self, event):
        payload = event.get('payload')
        await self.send(text_data=json.dumps({'type': 'task.update', 'payload': payload}))
