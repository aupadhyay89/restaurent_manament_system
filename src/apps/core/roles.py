from rolepermissions.roles import AbstractUserRole


class Manager(AbstractUserRole):
    available_permissions = {
        "view_table": True,
        "change_table": True,
        "delete_table": True,
        "add_table": True,
        "view_menu": True,
        "add_menu": True,
        "change_menu": True,
        "delete_menu": True,
        "view_reports": True,
    }


class Cashier(AbstractUserRole):
    available_permissions = {
        "add_bill": True,
        "change_bill": True,
        "view_bill": True,
        "view_order": True,
    }


class Waiter(AbstractUserRole):
    available_permissions = {
        "view_table": True,
        "add_order": True,
        "view_order": True,
        "change_order": True,
        "add_orderitem": True,
        "delete_orderitem": True,
        "can_make_order_seen_for_kitchen": True,
        "view_kitchen_dashboard": True,
    }
