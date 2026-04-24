from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
import json


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope['user']
        print("NOTIF USER:", self.user, self.user.is_authenticated)

        if not self.user.is_authenticated:
            await self.close()
            return

        self.group_name = f'notifications_{self.user.id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)

        if data.get('type') == 'mark_read':
            await self.mark_read()

    async def notify(self, event):
        await self.send(text_data=json.dumps(event))

    @database_sync_to_async
    def mark_read(self):
        from apps.notifications.models import Notification
        Notification.objects.filter(user=self.user, read=False).update(read=True)