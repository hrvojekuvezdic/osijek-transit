import json
from channels.generic.websocket import WebsocketConsumer
from asgiref.sync import async_to_sync
from .models import Vehicle


class VehicleTrackingConsumer(WebsocketConsumer):
    def connect(self):
        self.room_group_name = 'vehicle_tracking'

        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name,
            self.channel_name
        )

        self.accept()
        self.send_initial_positions()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.room_group_name,
            self.channel_name
        )

    def send_initial_positions(self):
        vehicles = Vehicle.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False
        ).select_related('line')

        vehicles_data = []
        for vehicle in vehicles:
            vehicles_data.append({
                'vehicle_id': vehicle.vehicle_id,
                'line': vehicle.line.number,
                'line_name': vehicle.line.name,
                'latitude': float(vehicle.latitude),
                'longitude': float(vehicle.longitude),
                'speed': float(vehicle.speed),
                'direction': vehicle.current_direction,
                'status': vehicle.status,
                'line_color': vehicle.line.color,
                'driver': vehicle.driver.username if vehicle.driver else None,
            })

        self.send(text_data=json.dumps({
            'type': 'initial_positions',
            'vehicles': vehicles_data,
            'count': len(vehicles_data)
        }))

    def vehicle_update(self, event):
        print(f"Consumer received update for: {event['vehicle_id']}")
        self.send(text_data=json.dumps({
            'type': 'vehicle_update',
            'vehicle_id': event['vehicle_id'],
            'line': event['line'],
            'line_name': event['line_name'],
            'latitude': event['latitude'],
            'longitude': event['longitude'],
            'speed': event['speed'],
            'direction': event['direction'],
            'status': event['status'],
            'line_color': event['line_color'],
            'driver': event['driver'],
        }))
