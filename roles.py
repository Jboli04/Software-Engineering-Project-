"""
roles.py

Roles:
- ADMIN : full access, can manage staff, schedules, reports
- STYLIST : can view own schedule, accept/decline, mark complete/no show
- CLIENT : can browse services, request/cancel/reschedule

"""

from typing import Final, Iterable

# Roles
ADMIN: Final[str] = "ADMIN"
STYLIST: Final[str] = "STYLIST"
CLIENT: Final[str] = "CLIENT"

ALL_ROLES: Final[set[str]] = {ADMIN, STYLIST, CLIENT}

def is_admin(role: str) -> bool:
    return role == ADMIN

def is_stylist(role: str) -> bool:
    return role == STYLIST

def is_client(role: str) -> bool:
    return role == CLIENT

def ensure_valid_role(role: str) -> str:
    """
    Return role if valid, raise ValueError if not.
    """
    if role not in ALL_ROLES:
        raise ValueError(f"Unknown role: {role!r}. Expected one of {sorted(ALL_ROLES)}")
    return role

ROLE_MENU_TITLES: Final[dict[str, str]] = {
    ADMIN:   "Admin Menu",
    STYLIST: "Stylist Menu",
    CLIENT:  "Customer Menu",
}
