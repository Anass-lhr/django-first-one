import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Room, Message, PrivateRoom
from django.contrib.auth import get_user_model

User = get_user_model()
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        
        # Check if this is a private room
        if self.room_name.startswith('private_'):
            self.room_group_name = f'chat_{self.room_name}'
            self.is_private = True
        else:
            self.room_group_name = f'chat_{self.room_name}'
            self.is_private = False
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    # Update the receive method to handle private messages
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        username = text_data_json['username']
        private_room_id = text_data_json.get('private_room_id', None)
        
        user = await self.get_user(username)
        
        if self.is_private and private_room_id:
            # Handle private message
            private_room = await self.get_private_room(private_room_id)
            await self.save_private_message(private_room, user, message)
        else:
            # Handle regular room message
            room = await self.get_or_create_room(self.room_name)
            await self.save_message(room, user, message)
        
        # Send message to room group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': username,
                'user_image': user.imageProfile.url if user.imageProfile else '/media/image/default.png',
            }
        )
    
    @database_sync_to_async
    def get_private_room(self, private_room_id):
        return PrivateRoom.objects.get(id=private_room_id)
    
    @database_sync_to_async
    def save_private_message(self, private_room, user, message):
        Message.objects.create(
            room=None,  # No regular room
            private_room=private_room,
            user=user,
            content=message
        )