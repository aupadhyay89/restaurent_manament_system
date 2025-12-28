from django.urls import path

from . import views

app_name = "core"


urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    # Authentication
    path("accounts/login/", views.user_login, name="login"),
    path("accounts/logout/", views.user_logout, name="logout"),
    # Tables
    path("tables/", views.TableListView.as_view(), name="table-list"),
    path("tables/add/", views.TableCreateView.as_view(), name="table-add"),
    path("tables/<uuid:pk>/edit/", views.TableUpdateView.as_view(), name="table-edit"),
    path(
        "tables/<uuid:pk>/delete/",
        views.TableDeleteView.as_view(),
        name="table-delete",
    ),
    # Menu
    path("menu/", views.MenuItemListView.as_view(), name="menu-list"),
    path("menu/add/", views.MenuItemCreateView.as_view(), name="menu-add"),
    path("menu/<uuid:pk>/edit/", views.MenuItemUpdateView.as_view(), name="menu-edit"),
    path(
        "menu/<uuid:pk>/delete/",
        views.MenuItemDeleteView.as_view(),
        name="menu-delete",
    ),
    # Orders
    path("orders/", views.OrderListView.as_view(), name="order-list"),
    path("orders/add/", views.OrderCreateView.as_view(), name="order-add"),
    path("orders/<int:pk>/", views.OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:pk>/edit/", views.OrderUpdateView.as_view(), name="order-edit"),
    path(
        "orders/<int:pk>/delete/", views.OrderDeleteView.as_view(), name="order-delete"
    ),
    # Order items (attach to order)
    path(
        "orders/<int:order_pk>/items/add/",
        views.OrderItemCreateView.as_view(),
        name="orderitem-add",
    ),
    path(
        "orderitem/<int:pk>/update/",
        views.OrderItemUpdateView.as_view(),
        name="orderitem-update",
    ),
    path(
        "order-items/<uuid:pk>/delete/",
        views.OrderItemDeleteView.as_view(),
        name="orderitem-delete",
    ),
    # Bills
    path(
        "orders/<int:order_pk>/bill/generate/",
        views.generate_bill,
        name="bill-generate",
    ),
    path("bills/", views.BillListView.as_view(), name="bill-list"),
    path(
        "bills/<uuid:pk>/",
        views.BillDetailView.as_view(),
        name="bill-detail",
    ),
    path(
        "bills/<uuid:pk>/pay/",
        views.pay_bill,
        name="bill-pay",
    ),
    # Kitchen Dashboard
    path("kitchen/", views.kitchen_dashboard, name="kitchen_dashboard"),
    # Kitchen actions
    path(
        "kitchen/mark-served/<int:order_id>/",
        views.mark_order_served,
        name="mark_order_served",
    ),
    path(
        "kitchen/mark-seen/<int:order_id>/",
        views.mark_order_seen,
        name="mark_order_seen",
    ),
]
