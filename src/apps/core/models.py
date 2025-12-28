from decimal import Decimal

from django.db import models

from .base import BaseModel


class Table(BaseModel):

    class TableStatus(models.TextChoices):
        AVAILABLE = "available", "Available"
        OCCUPIED = "occupied", "Occupied"
        BILL_REQUESTED = "bill_requested", "Bill Requested"
        CLOSED = "closed", "Closed"

    table_number = models.IntegerField(unique=True, auto_created=True)
    seating_capacity = models.IntegerField()
    status = models.CharField(
        max_length=20, choices=TableStatus.choices, default=TableStatus.AVAILABLE
    )

    def __str__(self):
        return str(self.table_number)


class MenuItem(BaseModel):

    class Category(models.TextChoices):
        STARTER = "starter", "Starter"
        MAIN_COURSE = "main_course", "Main Course"
        DRINKS = "drinks", "Drinks"
        DESSERT = "dessert", "Dessert"

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=Category.choices)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class OrderItem(BaseModel):
    order = models.ForeignKey(
        "Order", on_delete=models.CASCADE, related_name="order_items"
    )
    menu_item = models.ForeignKey(
        MenuItem, on_delete=models.CASCADE, related_name="menu_item_orders"
    )
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.menu_item.name} for Order {self.order.id}"


class Order(BaseModel):

    class OrderStatus(models.TextChoices):
        PLACED = "placed", "Placed"
        IN_KITCHEN = "in_kitchen", "In Kitchen"
        SERVED = "served", "Served"
        COMPLETED = "completed", "Completed"

    id = models.AutoField(primary_key=True)

    table = models.ForeignKey(
        Table, on_delete=models.CASCADE, related_name="table_orders"
    )
    items = models.ManyToManyField(MenuItem, through="OrderItem")
    status = models.CharField(
        max_length=20, choices=OrderStatus.choices, default=OrderStatus.PLACED
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    is_new = models.BooleanField(default=True)

    def __str__(self):
        return f"Order {self.id} for Table {self.table.table_number}"


class Bill(BaseModel):

    class BillStatus(models.TextChoices):
        PENDING = "pending", "Pending Payment"
        PAID = "paid", "Paid"

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="bill")
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="bills")

    subtotal = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    tax_percentage = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("10.00")
    )
    tax_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )
    total = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00")
    )

    status = models.CharField(
        max_length=20, choices=BillStatus.choices, default=BillStatus.PENDING
    )

    def calculate_totals(self):
        subtotal = Decimal("0.00")
        for item in self.order.order_items.select_related("menu_item").all():  # type: ignore
            subtotal += item.menu_item.price * item.quantity
        self.subtotal = subtotal
        self.tax_amount = (
            self.subtotal * (self.tax_percentage / Decimal("100"))
        ).quantize(Decimal("0.01"))
        self.total = (self.subtotal + self.tax_amount).quantize(Decimal("0.01"))

    def save(self, *args, **kwargs):
        if not self.table_id:  # type: ignore
            self.table = self.order.table
        self.calculate_totals()
        super().save(*args, **kwargs)

    def mark_paid(self):
        self.status = self.BillStatus.PAID
        self.save()
        # Free the table when paid
        table = self.order.table
        table.status = Table.TableStatus.AVAILABLE
        table.save()
        # mark order completed
        self.order.status = Order.OrderStatus.COMPLETED
        self.order.save()
