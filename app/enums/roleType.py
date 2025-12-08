from .base import OurBaseEnum


class RoleType(OurBaseEnum):
    Superuser = "Superuser"
    Admin = "Admin"
    Vendor = "Vendor"
    InventoryManager = "InventoryManager"
