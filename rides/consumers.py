import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class RideConsumer(AsyncWebsocketConsumer):
    """Real-time ride status updates for a specific ride."""

    async def connect(self):
        self.ride_id   = self.scope['url_route']['kwargs']['ride_id']
        self.group_name = f'ride_{self.ride_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data or '{}')
        # Broadcast to group
        await self.channel_layer.group_send(self.group_name, {
            'type':    'ride_update',
            'payload': data,
        })

    async def ride_update(self, event):
        await self.send(text_data=json.dumps(event['payload']))


class DriverConsumer(AsyncWebsocketConsumer):
    """Driver location + availability broadcast."""

    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close()
            return
        self.user_id    = user.id
        self.group_name = f'driver_{user.id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        # Also join general drivers group
        await self.channel_layer.group_add('all_drivers', self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        await self.channel_layer.group_discard('all_drivers', self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data or '{}')
        event_type = data.get('type')

        if event_type == 'location_update':
            await self.save_location(data.get('lat'), data.get('lng'))
            await self.channel_layer.group_send('all_drivers', {
                'type':    'driver_location',
                'driver_id': self.user_id,
                'lat':     data.get('lat'),
                'lng':     data.get('lng'),
            })

        elif event_type == 'new_offer':
            # Notify all available drivers of a new ride offer
            await self.channel_layer.group_send('all_drivers', {
                'type':    'new_offer',
                'payload': data.get('offer', {}),
            })

    @database_sync_to_async
    def save_location(self, lat, lng):
        if lat is None or lng is None:
            return
        from accounts.models import DriverProfile
        DriverProfile.objects.filter(user_id=self.user_id).update(
            current_lat=lat, current_lng=lng
        )

    async def driver_location(self, event):
        await self.send(text_data=json.dumps({
            'type':      'location_update',
            'driver_id': event['driver_id'],
            'lat':       event['lat'],
            'lng':       event['lng'],
        }))

    async def new_offer(self, event):
        await self.send(text_data=json.dumps({
            'type':    'new_offer',
            'payload': event['payload'],
        }))
