"""
roles.py
"""

from __future__ import annotations
from datetime import datetime, timedelta

ISO = "%Y-%m-%dT%H:%M"

def _next_id(appointments: list[dict]) -> int:
    return (max((a["id"] for a in appointments), default=0) + 1)

def _overlaps(a_start: str, a_end: str, b_start: str, b_end: str) -> bool:
    s1, e1 = datetime.strptime(a_start, ISO), datetime.strptime(a_end, ISO)
    s2, e2 = datetime.strptime(b_start, ISO), datetime.strptime(b_end, ISO)
    return s1 < e2 and s2 < e1

def _pick_id(rows: list[dict], prompt: str) -> int | None:
    if not rows:
        print("None.")
        return None
    for a in rows:
        print(f"#{a['id']:>3} {a['start']}–{a['end']}  | "
              f"stylist:{a.get('stylist','')}  client:{a.get('client','')}  "
              f"svc:{a.get('service','')}  {a['status']}")
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("Invalid ID.")
        return None

def _dur_from_service(service: str) -> int:
    """
    Super simple mapping just so the demo works without a services table.
    Adjust as you like, or pull real durations from bookings/services later.
    """
    svc = service.strip().lower()
    if "color" in svc:
        return 60
    if "trim" in svc:
        return 15
    return 30  # default "haircut" style

# Customer

def client_menu(username: str, appointments: list[dict], bookings: list[dict]) -> None:
    while True:
        print("\nCustomer Menu")
        print("1) Book appointment")
        print("2) Cancel my appointment")
        print("3) View my appointments")
        print("4) Back")
        choice = input("> ").strip()

        if choice == "1":
            _client_book(username, appointments)
        elif choice == "2":
            _client_cancel(username, appointments)
        elif choice == "3":
            _client_view(username, appointments)
        elif choice == "4":
            break

def _client_book(username: str, appointments: list[dict]) -> None:
    stylist = input("Stylist: ").strip()
    service = input("Service: ").strip()
    start   = input(f"Start ({ISO}): ").strip()

    try:
        datetime.strptime(start, ISO)
    except ValueError:
        print("Invalid start format.")
        return

    dur  = _dur_from_service(service)
    end  = (datetime.strptime(start, ISO) + timedelta(minutes=dur)).strftime(ISO)

    # stylist availability check
    for a in appointments:
        if a["stylist"] == stylist and a["status"] not in {"CANCELLED", "NO_SHOW"}:
            if _overlaps(a["start"], a["end"], start, end):
                print("Stylist not available at that time.")
                return

    new_id = _next_id(appointments)
    appointments.append({
        "id": new_id,
        "client": username,
        "stylist": stylist,
        "service": service,
        "start": start,
        "end": end,
        "status": "CONFIRMED",
    })
    print(f"Booked #{new_id} with {stylist} at {start} for {dur} min.")

def _client_cancel(username: str, appointments: list[dict]) -> None:
    mine = [a for a in appointments if a["client"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, "ID to cancel: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["client"] == username and a["status"] == "CONFIRMED":
            a["status"] = "CANCELLED"
            print(f"Cancelled #{sel}.")
            return
    print("Not found.")

def _client_view(username: str, appointments: list[dict]) -> None:
    mine = [a for a in appointments if a["client"] == username]
    if not mine:
        print("No appointments.")
        return
    mine.sort(key=lambda x: x["start"])
    for a in mine:
        print(f"#{a['id']:>3} {a['start']}–{a['end']}  stylist:{a['stylist']}  "
              f"svc:{a['service']}  {a['status']}")

# Stylist

def stylist_menu(username: str, appointments: list[dict], bookings: list[dict]) -> None:
    while True:
        print("\nStylist Menu")
        print("1) View my schedule")
        print("2) Add appointment")
        print("3) Remove appointment")
        print("4) Mark COMPLETE")
        print("5) Mark NO-SHOW")
        print("6) Back")
        choice = input("> ").strip()

        if choice == "1":
            _stylist_view(username, appointments)
        elif choice == "2":
            _stylist_add(username, appointments)
        elif choice == "3":
            _stylist_remove(username, appointments)
        elif choice == "4":
            _stylist_mark(username, appointments, "COMPLETED", "Complete")
        elif choice == "5":
            _stylist_mark(username, appointments, "NO_SHOW", "No-show")
        elif choice == "6":
            break

def _stylist_view(username: str, appointments: list[dict]) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] in {"CONFIRMED", "REQUESTED"}]
    if not mine:
        print("No upcoming.")
        return
    mine.sort(key=lambda x: x["start"])
    for a in mine:
        print(f"#{a['id']:>3} {a['start']}–{a['end']}  client:{a['client']}  "
              f"svc:{a['service']}  {a['status']}")

def _stylist_add(username: str, appointments: list[dict]) -> None:
    client  = input("Client: ").strip()
    service = input("Service: ").strip()
    start   = input(f"Start ({ISO}): ").strip()

    try:
        datetime.strptime(start, ISO)
    except ValueError:
        print("Invalid start format.")
        return

    dur = _dur_from_service(service)
    end = (datetime.strptime(start, ISO) + timedelta(minutes=dur)).strftime(ISO)

    for a in appointments:
        if a["stylist"] == username and a["status"] not in {"CANCELLED", "NO_SHOW"}:
            if _overlaps(a["start"], a["end"], start, end):
                print("You already have an appointment at that time.")
                return

    new_id = _next_id(appointments)
    appointments.append({
        "id": new_id,
        "client": client,
        "stylist": username,
        "service": service,
        "start": start,
        "end": end,
        "status": "CONFIRMED",
    })
    print(f"Added #{new_id} for {client} at {start}.")

def _stylist_remove(username: str, appointments: list[dict]) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, "ID to remove: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["stylist"] == username and a["status"] == "CONFIRMED":
            a["status"] = "CANCELLED"
            print(f"Removed #{sel}.")
            return
    print("Not found.")

def _stylist_mark(username: str, appointments: list[dict], to_status: str, label: str) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, f"ID to mark {label}: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["stylist"] == username and a["status"] == "CONFIRMED":
            a["status"] = to_status
            print(f"{label} #{sel}.")
            return
    print("Not found.")

# Admin

def manager_menu(username: str, appointments: list[dict], bookings: list[dict]) -> None:
    while True:
        print("\nAdmin Menu")
        print("1) View daily schedule")
        print("2) Back")
        choice = input("> ").strip()

        if choice == "1":
            _admin_view_daily(appointments)
        elif choice == "2":
            break

def _admin_view_daily(appointments: list[dict]) -> None:
    d = input("Date (YYYY-MM-DD): ").strip()
    try:
        day = datetime.strptime(d, "%Y-%m-%d").date()
    except ValueError:
        print("Invalid date.")
        return

    rows = [a for a in appointments if datetime.strptime(a["start"], ISO).date() == day]
    if not rows:
        print("No appointments for that day.")
        return

    rows.sort(key=lambda a: (a["stylist"], a["start"]))
    print("\nStylist       |  ID | Start            | End              | Client     | Service       | Status")
    print("-"*90)
    for a in rows:
        print(f"{a['stylist']:<13}| {a['id']:>3} | {a['start']:<16} | {a['end']:<16} | "
              f"{a['client']:<10} | {a['service']:<12} | {a['status']}")
