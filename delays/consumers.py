import json
from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync
from .models import ChatMessage

class ChatConsumer(WebsocketConsumer):
    def connect(self):
        self.room_group_name = 'delays_chat'
        self.user = self.scope['user']

        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name,
            self.channel_name
        )

        self.accept()

        self.send_message_history()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.room_group_name,
            self.channel_name
        )

    def receive(self, text_data):
        if self.user.is_anonymous:
            self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Morate biti prijavljeni da biste slali poruke.'
            }))
            return

        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        chat_message = ChatMessage.objects.create(
            user=self.user,
            message=message
        )

        async_to_sync(self.channel_layer.group_send)(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': self.user.username,
                'role': self.user.role,
                'user_id': self.user.id,
                'timestamp': chat_message.timestamp.isoformat()
            }
        )

    def send_message_history(self):
        messages = ChatMessage.get_recent_messages(hours=1)

        for msg in messages:
            self.send(text_data=json.dumps({
                'type': 'chat',
                'message': msg.message,
                'username': msg.user.username,
                'role': msg.user.role,
                'user_id': msg.user.id,
                'timestamp': msg.timestamp.isoformat(),
                'is_history': True
            }))

    def chat_message(self, event):
        self.send(text_data=json.dumps({
            'type': 'chat',
            'message': event['message'],
            'username': event['username'],
            'role': event['role'],
            'user_id': event['user_id'],
            'timestamp': event.get('timestamp', ''),
            'is_history': False
        }))

    def user_join(self, event):
        self.send(text_data=json.dumps({
            'type': 'user_join',
            'username': event['username'],
            'role': event['role']
        }))

    def user_leave(self, event):
        self.send(text_data=json.dumps({
            'type': 'user_leave',
            'username': event['username']
        }))
