"""
WebSocket consumers for HR System real-time features
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from django.utils import timezone
from .models import JobApplication, Interview, Offer, EmployerProfile, RecruiterProfile, CandidateProfile


class EmployerConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for employer dashboard real-time updates"""

    async def connect(self):
        self.employer_id = self.scope['url_route']['kwargs']['employer_id']
        self.room_group_name = f'employer_{self.employer_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"Employer {self.employer_id} connected to WebSocket")

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"Employer {self.employer_id} disconnected from WebSocket")

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type', 'notification')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong',
                'timestamp': str(timezone.now())
            }))

    # Send notification to employer
    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event['data']))


class RecruiterConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for recruiter dashboard real-time updates"""

    async def connect(self):
        self.recruiter_id = self.scope['url_route']['kwargs']['recruiter_id']
        self.room_group_name = f'recruiter_{self.recruiter_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"Recruiter {self.recruiter_id} connected to WebSocket")

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"Recruiter {self.recruiter_id} disconnected from WebSocket")

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type', 'notification')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong',
                'timestamp': str(timezone.now())
            }))

    # Send notification to recruiter
    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event['data']))


class CandidateConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for candidate dashboard real-time updates"""

    async def connect(self):
        self.candidate_id = self.scope['url_route']['kwargs']['candidate_id']
        self.room_group_name = f'candidate_{self.candidate_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"Candidate {self.candidate_id} connected to WebSocket")

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"Candidate {self.candidate_id} disconnected from WebSocket")

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type', 'notification')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong',
                'timestamp': str(timezone.now())
            }))

    # Send notification to candidate
    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event['data']))


class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for general system notifications"""

    async def connect(self):
        self.room_group_name = 'system_notifications'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print("System notifications WebSocket connected")

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print("System notifications WebSocket disconnected")

    # Receive message from WebSocket
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type', 'notification')

        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong',
                'timestamp': str(timezone.now())
            }))

    # Send system notification
    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event['data']))


# Utility functions for sending notifications
async def send_employer_notification(employer_id, notification_data):
    """Send notification to specific employer"""
    from channels.layers import get_channel_layer
    channel_layer = get_channel_layer()

    await channel_layer.group_send(
        f'employer_{employer_id}',
        {
            'type': 'send_notification',
            'data': notification_data
        }
    )


async def send_recruiter_notification(recruiter_id, notification_data):
    """Send notification to specific recruiter"""
    from channels.layers import get_channel_layer
    channel_layer = get_channel_layer()

    await channel_layer.group_send(
        f'recruiter_{recruiter_id}',
        {
            'type': 'send_notification',
            'data': notification_data
        }
    )


async def send_candidate_notification(candidate_id, notification_data):
    """Send notification to specific candidate"""
    from channels.layers import get_channel_layer
    channel_layer = get_channel_layer()

    await channel_layer.group_send(
        f'candidate_{candidate_id}',
        {
            'type': 'send_notification',
            'data': notification_data
        }
    )


async def send_system_notification(notification_data):
    """Send system-wide notification"""
    from channels.layers import get_channel_layer
    channel_layer = get_channel_layer()

    await channel_layer.group_send(
        'system_notifications',
        {
            'type': 'send_notification',
            'data': notification_data
        }
    )
