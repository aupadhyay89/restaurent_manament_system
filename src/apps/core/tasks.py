from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_kitchen_email(order_id, table_number, items_list, kitchen_emails):
    subject = f"New Order Placed: Order {order_id}"
    items = "\n".join(items_list)
    message = f"New order for Table {table_number}:\n\n{items}\n\nPlease prepare it."

    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, kitchen_emails)
