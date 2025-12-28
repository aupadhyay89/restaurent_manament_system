from django.utils import timezone

from apps.core.models import Bill, MenuItem, Order, Table


def calculate_dashboard_stats():
    today = timezone.now().date()

    return {
        "total_tables": Table.objects.count(),
        "available_tables": Table.objects.filter(
            status=Table.TableStatus.AVAILABLE
        ).count(),
        "occupied_tables": Table.objects.filter(
            status=Table.TableStatus.OCCUPIED
        ).count(),
        "total_orders": Order.objects.filter(created_at__date=today).count(),
        "in_progress_orders": Order.objects.filter(
            status__in=[
                Order.OrderStatus.PLACED,
                Order.OrderStatus.IN_KITCHEN,
                Order.OrderStatus.SERVED,
            ],
            created_at__date=today,
        ).count(),
        "completed_orders": Order.objects.filter(
            status=Order.OrderStatus.COMPLETED,
            created_at__date=today,
        ).count(),
        "pending_bills": Bill.objects.filter(status=Bill.BillStatus.PENDING).count(),
        "total_menu_items": MenuItem.objects.count(),
        "orders_not_seen": Order.objects.exclude(status=Order.OrderStatus.COMPLETED)
        .filter(
            is_new=True,
            created_at__date=today,
        )
        .count(),
        "orders_in_kitchen": Order.objects.filter(
            status=Order.OrderStatus.IN_KITCHEN,
            created_at__date=today,
        ).count(),
        "orders_served": Order.objects.filter(
            status=Order.OrderStatus.SERVED,
            created_at__date=today,
        ).count(),
    }
