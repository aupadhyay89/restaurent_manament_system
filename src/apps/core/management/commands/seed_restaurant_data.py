from datetime import date, timedelta
from decimal import Decimal
from random import randint

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from rolepermissions.roles import assign_role

from apps.core.models import (
    Bill,
    MenuItem,
    Order,
    OrderItem,
    Table,
)
from apps.core.views import _update_order_total

User = get_user_model()


class Command(BaseCommand):
    help = "Seed restaurant data: users, roles, tables, menu items, orders, and bills"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Seeding restaurant data..."))

        self.create_users()
        tables = self.create_tables()
        menu_items = self.create_menu_items()

        # Create orders for the last 7 days (completed for past days)
        for table in tables:
            self.create_orders_for_seven_days(table, menu_items)

        self.stdout.write(self.style.SUCCESS("Seeding completed successfully ✅"))

    # -----------------------------
    # USERS & ROLES
    # -----------------------------
    def create_users(self):
        users_data = [
            {
                "username": "manager",
                "email": "manager@example.com",
                "password": "manager123",
                "role": "manager",
                "is_staff": True,
            },
            {
                "username": "cashier",
                "email": "cashier@example.com",
                "password": "cashier123",
                "role": "cashier",
                "is_staff": True,
            },
            {
                "username": "waiter",
                "email": "waiter@example.com",
                "password": "waiter123",
                "role": "waiter",
                "is_staff": False,
            },
        ]

        for data in users_data:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={
                    "email": data["email"],
                    "is_staff": data["is_staff"],
                },
            )

            if created:
                user.set_password(data["password"])
                user.save()
                assign_role(user, data["role"])
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Created user '{data['username']}' with role '{data['role']}'"
                    )
                )
            else:
                self.stdout.write(f"User '{data['username']}' already exists")

    # -----------------------------
    # TABLES
    # -----------------------------
    def create_tables(self):
        tables = []
        for i in range(1, 15):
            table, _ = Table.objects.get_or_create(
                table_number=i,
                defaults={
                    "seating_capacity": randint(2, 10),
                    "status": Table.TableStatus.AVAILABLE,
                },
            )
            tables.append(table)

        self.stdout.write(self.style.SUCCESS("Tables created"))
        return tables

    # -----------------------------
    # MENU ITEMS
    # -----------------------------
    def create_menu_items(self):
        menu_data = [
            ("Spring Rolls", "starter", Decimal("120.00")),
            ("Paneer Butter Masala", "main_course", Decimal("250.00")),
            ("Butter Naan", "main_course", Decimal("40.00")),
            ("Cold Drink", "drinks", Decimal("60.00")),
            ("Gulab Jamun", "dessert", Decimal("90.00")),
        ]

        items = []
        for name, category, price in menu_data:
            item, _ = MenuItem.objects.get_or_create(
                name=name,
                defaults={
                    "category": category,
                    "price": price,
                    "is_available": True,
                },
            )
            items.append(item)

        self.stdout.write(self.style.SUCCESS("Menu items created"))
        return items

    # -----------------------------
    # ORDERS, ITEMS & BILLS
    # -----------------------------
    def create_orders_for_seven_days(self, table, menu_items):
        # Loop for 7 days from today (including today)
        today = timezone.now().date()
        for day_offset in range(7):
            order_date = today - timedelta(days=day_offset)
            self.create_order_for_day(table, menu_items, order_date)

    def create_order_for_day(self, table, menu_items, order_date):

        now = timezone.now()
        is_today = order_date == now.date()

        # Create the order
        order = Order.objects.create(
            table=table,
            status=(
                Order.OrderStatus.PLACED
                if order_date == date.today()
                else Order.OrderStatus.COMPLETED
            ),
            is_new=True,
        )

        # Add items to the order
        for item in menu_items:
            OrderItem.objects.create(
                order=order,
                menu_item=item,
                quantity=randint(1, 5),
            )

        # Update the order total
        _update_order_total(order)

        # Update table status
        table.status = Table.TableStatus.OCCUPIED
        table.save()

        # Create bill
        bill = Bill.objects.create(order=order, table=table)

        # Finalize the bill if it's not for today
        if not is_today:
            bill.status = Bill.BillStatus.PAID  # Mark bill as paid for past orders
            bill.save()

        backdated_dt = timezone.make_aware(
            timezone.datetime.combine(order_date, now.time())
        )

        # Order.objects.filter(id=order.id).update(
        #     created_at=backdated_dt,
        #     updated_at=backdated_dt,
        # )

        order.created_at = backdated_dt
        order.updated_at = backdated_dt

        print("Order created at:", order.created_at)
        print("Order updated at:", order.updated_at)

        order.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Order {order.id} created for Table {table.table_number} on {order.created_at} with Bill {bill.id}, Status: {order.status}, Bill Status: {bill.status}"
            )
        )
