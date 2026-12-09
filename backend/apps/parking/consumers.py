import json

from channels.generic.websocket import AsyncWebsocketConsumer


class ParkingOccupancyConsumer(AsyncWebsocketConsumer):
    """Real-time WebSocket updates for facility slot occupancy."""

    async def connect(self):
        self.facility_id = self.scope["url_route"]["kwargs"]["facility_id"]
        self.group_name = f"facility_{self.facility_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def slot_status_changed(self, event):
        await self.send(text_data=json.dumps(event["payload"]))
