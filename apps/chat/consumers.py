import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        try:
            self.channel_id = self.scope['url_route']['kwargs'].get('channel_id')
            self.room_group_name = f'chat_{self.channel_id}'
            self.user = self.scope.get('user')

            print("WS CONNECT USER:", self.user, getattr(self.user, "is_authenticated", None))

            # 🔴 Handle anonymous safely (debug-friendly)
            if not self.user or not self.user.is_authenticated:
                await self.close()
                return

            # 🔴 Validate channel अस्तित्व
            is_valid = await self.channel_exists()
            if not is_valid:
                await self.close()
                return

            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )

            await self.accept()

            # ✅ Broadcast join
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_status',
                    'user_id': str(self.user.id),
                    'display_name': self.user.get_display_name(),
                    'action': 'joined',
                }
            )

        except Exception as e:
            print("CONNECT ERROR:", e)
            await self.close()

    async def disconnect(self, close_code):
        try:
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
        except Exception as e:
            print("DISCONNECT ERROR:", e)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            msg_type = data.get('type', 'message')

            if msg_type == 'message':
                content = data.get('content', '').strip()
                if not content:
                    return

                message = await self.save_message(content)
                if not message:
                    return

                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message_id': str(message.id),
                        'content': content,
                        'author_id': str(self.user.id),
                        'author_name': self.user.get_display_name(),
                        'author_initials': self.user.get_initials(),
                        'author_color': self.user.avatar_color,
                        'timestamp': message.created_at.strftime('%H:%M'),
                        'date': message.created_at.strftime('%b %d'),
                    }
                )

            elif msg_type == 'typing':
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'typing_indicator',
                        'user_id': str(self.user.id),
                        'display_name': self.user.get_display_name(),
                        'is_typing': data.get('is_typing', False),
                    }
                )

            elif msg_type == 'reaction':
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'message_reaction',
                        'message_id': data.get('message_id'),
                        'emoji': data.get('emoji'),
                        'user_name': self.user.get_display_name(),
                    }
                )

        except Exception as e:
            print("RECEIVE ERROR:", e)

    # ───────── EVENTS ─────────

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))

    async def typing_indicator(self, event):
        if event.get('user_id') != str(self.user.id):
            await self.send(text_data=json.dumps(event))

    async def user_status(self, event):
        await self.send(text_data=json.dumps(event))

    async def message_reaction(self, event):
        await self.send(text_data=json.dumps(event))

    # ───────── DATABASE ─────────

    @database_sync_to_async
    def save_message(self, content):
        try:
            from apps.chat.models import Message, Channel

            channel = Channel.objects.filter(id=self.channel_id).first()
            if not channel:
                return None

            return Message.objects.create(
                channel=channel,
                author=self.user,
                content=content
            )

        except Exception as e:
            print("DB SAVE ERROR:", e)
            return None

    @database_sync_to_async
    def channel_exists(self):
        from apps.chat.models import Channel
        return Channel.objects.filter(id=self.channel_id).exists()