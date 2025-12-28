from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer


class DashboardConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.group_name = "dashboard"

        if self.scope["user"].is_anonymous:  # type: ignore
            print("❌ Anonymous user, rejecting connection")
            await self.close()
            return

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )

        await self.accept()

        from apps.core.services.dashboard_stats import calculate_dashboard_stats

        data = await database_sync_to_async(calculate_dashboard_stats)()
        await self.send_json(data)

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name,
        )

    async def dashboard_update(self, event):
        await self.send_json(event["data"])
