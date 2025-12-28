from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)
from rolepermissions.decorators import has_permission_decorator
from rolepermissions.mixins import HasPermissionsMixin

from .forms import MenuItemForm, OrderForm, OrderItemForm, TableForm, UserLoginForm
from .models import Bill, MenuItem, Order, OrderItem, Table


@login_required
def home(request):
    return render(request, "core/home.html")


@login_required
@has_permission_decorator("view_kitchen_dashboard")
def kitchen_dashboard(request):
    new_orders = (
        Order.objects.exclude(status=Order.OrderStatus.SERVED)
        .exclude(status=Order.OrderStatus.COMPLETED)
        .select_related("table")
        .prefetch_related("order_items__menu_item")
    )
    return render(request, "core/kitchen_dashboard.html", {"new_orders": new_orders})


@require_POST
@login_required
def mark_order_served(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Only allow if order is in kitchen
    if order.status in [Order.OrderStatus.PLACED, Order.OrderStatus.IN_KITCHEN]:
        order.status = Order.OrderStatus.SERVED
        order.is_new = False
        order.save()

    return redirect("core:kitchen_dashboard")


@require_POST
@login_required
@has_permission_decorator("can_make_order_seen_for_kitchen")
def mark_order_seen(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.is_new = False
    order.status = Order.OrderStatus.IN_KITCHEN
    order.save()
    return redirect("core:kitchen_dashboard")


@login_required
@has_permission_decorator("view_reports")
def dashboard(request):
    # Summary counts
    total_tables = Table.objects.count()
    available_tables = Table.objects.filter(status=Table.TableStatus.AVAILABLE).count()
    occupied_tables = Table.objects.filter(status=Table.TableStatus.OCCUPIED).count()

    total_orders = Order.objects.filter(
        # created_at__date=timezone.now().date(),
    ).count()
    in_progress_orders = Order.objects.filter(
        status__in=[
            Order.OrderStatus.PLACED,
            Order.OrderStatus.IN_KITCHEN,
            Order.OrderStatus.SERVED,
        ],
        # created_at__date=timezone.now().date(),
    ).count()
    completed_orders = Order.objects.filter(
        status=Order.OrderStatus.COMPLETED,
        # created_at__date=timezone.now().date(),
    ).count()

    pending_bills = Bill.objects.filter(status=Bill.BillStatus.PENDING).count()
    total_menu_items = MenuItem.objects.count()

    # 🔥 Kitchen Status (ORDER LEVEL)
    orders_not_seen = (
        Order.objects.exclude(status=Order.OrderStatus.COMPLETED)
        .filter(
            is_new=True,
            # created_at__date=timezone.now().date(),
        )
        .count()
    )

    orders_in_kitchen = Order.objects.filter(
        status=Order.OrderStatus.IN_KITCHEN,
        # created_at__date=timezone.now().date(),
    ).count()

    orders_served = Order.objects.filter(
        status__in=[
            Order.OrderStatus.SERVED,
        ],
        # created_at__date=timezone.now().date(),
    ).count()

    # Recent orders (last 5)
    recent_orders = (
        Order.objects.select_related("table")
        .prefetch_related("order_items__menu_item")
        .order_by("-created_at")[:5]
    )

    # Calculate total price for each recent order
    for order in recent_orders:
        total = Decimal("0.00")
        for item in order.order_items.all():  # type: ignore
            total += item.menu_item.price * item.quantity
        order.total_value = total.quantize(Decimal("0.01"))  # type: ignore

    context = {
        "total_tables": total_tables,
        "available_tables": available_tables,
        "occupied_tables": occupied_tables,
        "total_orders": total_orders,
        "in_progress_orders": in_progress_orders,
        "completed_orders": completed_orders,
        "pending_bills": pending_bills,
        "total_menu_items": total_menu_items,
        "recent_orders": recent_orders,
        "orders_not_seen": orders_not_seen,
        "orders_in_kitchen": orders_in_kitchen,
        "orders_served": orders_served,
    }

    return render(request, "core/dashboard.html", context)


def user_login(request):
    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect("core:home")
        messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, "You have successfully logged out.")
    return redirect("core:login")


def _update_order_total(order: Order):
    total = Decimal("0.00")
    for item in order.order_items.select_related("menu_item").all():  # type: ignore
        total += item.menu_item.price * item.quantity
    order.total_price = total
    order.save()


# Table views
class TableListView(LoginRequiredMixin, HasPermissionsMixin, ListView):
    model = Table
    template_name = "core/table_list.html"
    context_object_name = "tables"
    required_permission = "view_table"


class TableCreateView(LoginRequiredMixin, HasPermissionsMixin, CreateView):
    model = Table
    form_class = TableForm
    template_name = "core/table_form.html"
    success_url = reverse_lazy("core:table-list")
    required_permission = "add_table"


class TableUpdateView(LoginRequiredMixin, HasPermissionsMixin, UpdateView):
    model = Table
    form_class = TableForm
    template_name = "core/table_form.html"
    success_url = reverse_lazy("core:table-list")
    required_permission = "change_table"


class TableDeleteView(LoginRequiredMixin, HasPermissionsMixin, DeleteView):
    model = Table
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("core:table-list")
    required_permission = "delete_table"


# MenuItem views
class MenuItemListView(LoginRequiredMixin, HasPermissionsMixin, ListView):
    model = MenuItem
    template_name = "core/menuitem_list.html"
    context_object_name = "menu_items"
    required_permission = "view_menu"


class MenuItemCreateView(LoginRequiredMixin, HasPermissionsMixin, CreateView):
    model = MenuItem
    form_class = MenuItemForm
    template_name = "core/menuitem_form.html"
    success_url = reverse_lazy("core:menu-list")
    required_permission = "add_menu"


class MenuItemUpdateView(LoginRequiredMixin, HasPermissionsMixin, UpdateView):
    model = MenuItem
    form_class = MenuItemForm
    template_name = "core/menuitem_form.html"
    success_url = reverse_lazy("core:menu-list")
    required_permission = "change_menu"


class MenuItemDeleteView(LoginRequiredMixin, HasPermissionsMixin, DeleteView):
    model = MenuItem
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("core:menu-list")
    required_permission = "delete_menu"


# Order views
class OrderListView(LoginRequiredMixin, HasPermissionsMixin, ListView):
    model = Order
    queryset = Order.objects.exclude(status=Order.OrderStatus.COMPLETED)
    template_name = "core/order_list.html"
    context_object_name = "orders"
    required_permission = "view_order"


class OrderCreateView(LoginRequiredMixin, HasPermissionsMixin, CreateView):
    model = Order
    form_class = OrderForm
    template_name = "core/order_form.html"
    required_permission = "add_order"

    def post(self, request, *args, **kwargs):
        super().post(request, *args, **kwargs)
        if self.object:  # type: ignore
            table = self.object.table  # type: ignore
            table.status = Table.TableStatus.OCCUPIED
            table.save()
        return redirect(self.get_success_url())

    def get_success_url(self):
        return reverse("core:order-detail", args=[self.object.pk])  # type: ignore


class OrderUpdateView(LoginRequiredMixin, HasPermissionsMixin, UpdateView):
    model = Order
    form_class = OrderForm
    template_name = "core/order_form.html"
    required_permission = "change_order"

    def get_form_kwargs(self):
        """Return the keyword arguments for instantiating the form."""
        kwargs = super().get_form_kwargs()
        kwargs["update"] = True
        return kwargs

    def get_success_url(self):
        return reverse("core:order-detail", args=[self.object.pk])  # type: ignore


class OrderDeleteView(LoginRequiredMixin, HasPermissionsMixin, DeleteView):
    model = Order
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("core:order-list")
    required_permission = "delete_order"


class OrderDetailView(DetailView):
    model = Order
    template_name = "core/order_detail.html"
    context_object_name = "order"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["has_bill"] = hasattr(self.object, "bill")  # type: ignore
        if ctx["has_bill"]:
            ctx["bill"] = self.object.bill  # type: ignore
        return ctx


# OrderItem (add/delete) views
class OrderItemCreateView(LoginRequiredMixin, HasPermissionsMixin, CreateView):
    model = OrderItem
    form_class = OrderItemForm
    template_name = "core/orderitem_form.html"
    required_permission = "add_orderitem"

    def dispatch(self, request, *args, **kwargs):
        self.order = get_object_or_404(Order, pk=kwargs.get("order_pk"))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.order = self.order
        response = super().form_valid(form)
        _update_order_total(self.order)

        # Change order status to IN_KITCHEN if not already
        if self.order.status != Order.OrderStatus.IN_KITCHEN:
            self.order.status = Order.OrderStatus.IN_KITCHEN
            self.order.save()

        # Notify kitchen about updated items
        self.notify_kitchen()

        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["order_pk"] = self.order.pk
        ctx["order"] = self.order
        return ctx

    def get_success_url(self):
        return reverse("core:order-detail", args=[self.order.pk])

    def notify_kitchen(self):
        """
        Notify kitchen about the updated order item.
        """
        subject = f"Order {self.order.id} Updated"
        items = "\n".join(
            [
                f"{item.menu_item.name} x{item.quantity}"
                for item in self.order.order_items.all()  # type: ignore
            ]
        )
        message = f"Order {self.order.id} for Table {self.order.table.table_number} has been updated:\n\n{items}\n\nPlease update accordingly."

        # For development: print email to console
        send_mail(
            subject, message, settings.DEFAULT_FROM_EMAIL, ["kitchen@example.com"]
        )


class OrderItemUpdateView(LoginRequiredMixin, HasPermissionsMixin, UpdateView):
    model = OrderItem
    form_class = OrderItemForm
    template_name = "core/orderitem_form.html"
    required_permission = "change_orderitem"

    def dispatch(self, request, *args, **kwargs):
        print("Reached OrderItemUpdateView")
        self.orderitem = get_object_or_404(OrderItem, pk=kwargs.get("pk"))
        self.order = self.orderitem.order
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        print("POST received")  # debug
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)

        # Update the parent order total
        _update_order_total(self.order)

        self.order = self.orderitem.order

        print("Updating order: ", self.order)

        # Change order status to IN_KITCHEN if not already
        if self.order.status != Order.OrderStatus.IN_KITCHEN:
            self.order.status = Order.OrderStatus.IN_KITCHEN
            self.order.save()

        # Notify kitchen about updated items
        self.notify_kitchen()

        return response

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["order_pk"] = self.order.pk
        ctx["order"] = self.order
        return ctx

    def get_success_url(self):
        return reverse("core:order-detail", args=[self.order.pk])

    def notify_kitchen(self):
        """
        Notify kitchen about the updated order item.
        """
        subject = f"Order {self.order.id} Updated"
        items = "\n".join(
            [
                f"{item.menu_item.name} x{item.quantity}"
                for item in self.order.order_items.all()
            ]
        )
        message = f"Order {self.order.id} for Table {self.order.table.table_number} has been updated:\n\n{items}\n\nPlease update accordingly."

        # For development: print email to console
        send_mail(
            subject, message, settings.DEFAULT_FROM_EMAIL, ["kitchen@example.com"]
        )


class OrderItemDeleteView(LoginRequiredMixin, HasPermissionsMixin, DeleteView):
    model = OrderItem
    template_name = "core/confirm_delete.html"
    required_permission = "delete_orderitem"

    def get_success_url(self):
        order = self.object.order  # type: ignore
        # store pk first, because after delete self.object will be gone
        url = reverse("core:order-detail", args=[order.pk])
        return url

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        order = self.object.order  # type: ignore
        response = super().delete(request, *args, **kwargs)
        _update_order_total(order)
        return response


# Bill views
@has_permission_decorator("add_bill")
def generate_bill(request, order_pk):
    order = get_object_or_404(Order, pk=order_pk)
    # If a bill already exists, redirect to it
    if hasattr(order, "bill"):
        return redirect("core:bill-detail", pk=order.bill.pk)  # type: ignore

    bill = Bill(order=order, table=order.table)
    bill.save()
    bill.order.status = Order.OrderStatus.SERVED
    bill.order.save()
    table = bill.order.table
    table.status = Table.TableStatus.BILL_REQUESTED
    table.save()
    messages.success(request, "Bill generated")
    return redirect("core:bill-detail", pk=bill.pk)


class BillListView(LoginRequiredMixin, HasPermissionsMixin, ListView):
    model = Bill
    template_name = "core/bill_list.html"
    context_object_name = "bills"
    required_permission = "view_bill"


class BillDetailView(LoginRequiredMixin, HasPermissionsMixin, DetailView):
    model = Bill
    template_name = "core/bill_detail.html"
    context_object_name = "bill"
    required_permission = "view_bill"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["items"] = self.object.order.order_items.select_related("menu_item").all()  # type: ignore
        return ctx


@has_permission_decorator("change_bill")
def pay_bill(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    if request.method == "POST":
        bill.mark_paid()
        messages.success(request, "Bill paid — table is now available")
        return redirect("core:bill-detail", pk=bill.pk)
    return render(request, "core/bill_confirm_pay.html", {"bill": bill})
