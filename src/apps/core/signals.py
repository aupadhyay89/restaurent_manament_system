# core/signals.py
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Bill, Order, Table
from .tasks import send_kitchen_email


@receiver(post_save, sender=Order)
def notify_kitchen_new_order(sender, instance, created, **kwargs):
    if created:
        # Email content
        subject = f"New Order Placed: Order {instance.id}"
        items = "\n".join(
            [
                f"{item.menu_item.name} x{item.quantity}"
                for item in instance.order_items.all()
            ]
        )
        message = f"New order for Table {instance.table.table_number}:\n\n{items}\n\nPlease prepare it."

        # Replace with kitchen emails
        kitchen_emails = ["kitchen@example.com"]

        send_kitchen_email.delay(
            instance.id, instance.table.table_number, items, kitchen_emails
        )


def broadcast_dashboard_data():
    channel_layer = get_channel_layer()
    print("Channel layer: ", channel_layer)

    if channel_layer is None:
        print("❌ Channel layer is None")
        return

    from apps.core.services.dashboard_stats import calculate_dashboard_stats

    data = calculate_dashboard_stats()

    async_to_sync(channel_layer.group_send)(
        "dashboard",
        {
            "type": "dashboard.update",
            "data": data,
        },
    )


@receiver(post_save, sender=Order)
@receiver(post_save, sender=Table)
@receiver(post_save, sender=Bill)
def dashboard_changed(sender, instance, **kwargs):
    broadcast_dashboard_data()
