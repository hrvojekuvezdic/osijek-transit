import json
from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync
from .models import Complaint, ComplaintMessage


class ComplaintChatConsumer(WebsocketConsumer):
    def connect(self):
        self.user = self.scope['user']
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'complaint_{self.room_name}'

        if self.user.is_anonymous:
            self.close()
            return

        try:
            complaint = Complaint.objects.get(room_name=self.room_name)
        except Complaint.DoesNotExist:
            self.close()
            return

        is_owner = complaint.passenger == self.user
        is_admin = self.user.role == 'ADMIN' and complaint.assigned_admin == self.user

        if not (is_owner or is_admin):
            self.close()
            return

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
        data = json.loads(text_data)
        message = data.get('message', '').strip()

        if not message:
            return

        try:
            complaint = Complaint.objects.get(room_name=self.room_name)
        except Complaint.DoesNotExist:
            return

        if complaint.status == 'RESOLVED':
            self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Žalba je zatvorena.'
            }))
            return

        msg = ComplaintMessage.objects.create(
            complaint=complaint,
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
                'timestamp': msg.timestamp.isoformat(),
            }
        )

    def send_message_history(self):
        complaint = Complaint.objects.get(room_name=self.room_name)
        messages = complaint.messages.select_related('user').all()

        for msg in messages:
            self.send(text_data=json.dumps({
                'type': 'chat',
                'message': msg.message,
                'username': msg.user.username,
                'role': msg.user.role,
                'user_id': msg.user.id,
                'timestamp': msg.timestamp.isoformat(),
                'is_history': True,
            }))

    def chat_message(self, event):
        self.send(text_data=json.dumps({
            'type': 'chat',
            'message': event['message'],
            'username': event['username'],
            'role': event['role'],
            'user_id': event['user_id'],
            'timestamp': event['timestamp'],
            'is_history': False,
        }))
