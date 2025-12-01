# roles.py

from datetime import datetime, timedelta
from typing import List, Dict, Optional
from data import save_appointments 

ISO = "%Y-%m-%dT%H:%M"
SLOT_MIN = 30
WORK_START = "09:00"
WORK_END   = "17:00"

def _next_id(appointments: List[Dict]) -> int:
    return (max((a["id"] for a in appointments), default=0) + 1)

def _overlaps(a_start: str, a_end: str, b_start: str, b_end: str) -> bool:
    try:
        s1, e1 = datetime.strptime(a_start, ISO), datetime.strptime(a_end, ISO)
        s2, e2 = datetime.strptime(b_start, ISO), datetime.strptime(b_end, ISO)
    except ValueError:
        return False
    return s1 < e2 and s2 < e1

def _dt(day_str: str, hm: str) -> datetime:
    return datetime.strptime(f"{day_str}T{hm}", "%Y-%m-%dT%H:%M")

def _iso(dtobj: datetime) -> str:
    return dtobj.strftime(ISO)

def _available_slots_for(stylist: str, day_str: str, appointments: List[Dict]) -> List[str]:
    start = _dt(day_str, WORK_START)
    end   = _dt(day_str, WORK_END)
    slots: List[str] = []
    cur = start
    while cur + timedelta(minutes=SLOT_MIN) <= end:
        slot_start = _iso(cur)
        slot_end   = _iso(cur + timedelta(minutes=SLOT_MIN))
        clash = False
        for a in appointments:
            if a.get("stylist") == stylist and a.get("status") not in {"CANCELLED", "NO_SHOW"}:
                if _overlaps(a["start"], a["end"], slot_start, slot_end):
                    clash = True
                    break
        if not clash:
            slots.append(slot_start)
        cur += timedelta(minutes=SLOT_MIN)
    return slots

def _pick_id(rows: List[Dict], prompt: str) -> Optional[int]:
    if not rows:
        print("None.")
        return None
    for a in rows:
        print(f"#{a['id']:>3} {a['start']}–{a['end']} | stylist:{a.get('stylist','')} "
              f"| client:{a.get('client','')} | svc:{a.get('service','')} | {a['status']}")
    try:
        return int(input(prompt).strip())
    except ValueError:
        print("Invalid ID.")
        return None

def _client_view_slots(appointments: List[Dict]) -> None:
    stylist = input("Stylist: ").strip()
    day     = input("Day (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        print("Invalid day.")
        return
    slots = _available_slots_for(stylist, day, appointments)
    if not slots:
        print("No available slots.")
        return
    for s in slots:
        e = _iso(datetime.strptime(s, ISO) + timedelta(minutes=SLOT_MIN))
        print(f"{s} – {e}")

def _client_book_slot(username: str, appointments: List[Dict]) -> None:
    stylist = input("Stylist: ").strip()
    day     = input("Day (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        print("Invalid day.")
        return

    slots = _available_slots_for(stylist, day, appointments)
    if not slots:
        print("No available slots.")
        return

    print("Available slots:")
    for i, s in enumerate(slots, 1):
        e = _iso(datetime.strptime(s, ISO) + timedelta(minutes=SLOT_MIN))
        print(f"{i}) {s} – {e}")

    pick = input("Pick a slot #: ").strip()
    if not pick.isdigit() or not (1 <= int(pick) <= len(slots)):
        print("Invalid choice.")
        return

    start = slots[int(pick) - 1]
    end   = _iso(datetime.strptime(start, ISO) + timedelta(minutes=SLOT_MIN))
    new_id = _next_id(appointments)
    appointments.append({
        "id": new_id,
        "client": username,
        "stylist": stylist,
        "service": "General",
        "start": start,
        "end": end,
        "status": "CONFIRMED",
    })
    save_appointments(appointments)
    print(f"Booked #{new_id} with {stylist} at {start}.")

def _client_cancel(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a["client"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, "ID to cancel: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["client"] == username and a["status"] == "CONFIRMED":
            a["status"] = "CANCELLED"
            save_appointments(appointments)
            print(f"Cancelled #{sel}.")
            return
    print("Not found.")

def _client_view(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a["client"] == username]
    if not mine:
        print("No appointments.")
        return
    mine.sort(key=lambda x: x["start"])
    for a in mine:
        print(f"#{a['id']:>3} {a['start']}–{a['end']} | stylist:{a['stylist']} | {a['service']} | {a['status']}")

def _stylist_view(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] in {"CONFIRMED", "REQUESTED"}]
    if not mine:
        print("No upcoming.")
        return
    mine.sort(key=lambda x: x["start"])
    for a in mine:
        print(f"#{a['id']:>3} {a['start']}–{a['end']} | client:{a['client']} | {a['service']} | {a['status']}")

def _stylist_add(username: str, appointments: List[Dict]) -> None:
    client = input("Client: ").strip()
    day    = input("Day (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        print("Invalid day.")
        return

    slots = _available_slots_for(username, day, appointments)
    if not slots:
        print("No available slots.")
        return

    print("Available slots:")
    for i, s in enumerate(slots, 1):
        e = _iso(datetime.strptime(s, ISO) + timedelta(minutes=SLOT_MIN))
        print(f"{i}) {s} – {e}")

    pick = input("Pick a slot #: ").strip()
    if not pick.isdigit() or not (1 <= int(pick) <= len(slots)):
        print("Invalid choice.")
        return

    start = slots[int(pick) - 1]
    end   = _iso(datetime.strptime(start, ISO) + timedelta(minutes=SLOT_MIN))
    new_id = _next_id(appointments)
    appointments.append({
        "id": new_id,
        "client": client,
        "stylist": username,
        "service": "General",
        "start": start,
        "end": end,
        "status": "CONFIRMED",
    })
    save_appointments(appointments)
    print(f"Added #{new_id} for {client} at {start}.")

def _stylist_remove(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, "ID to remove: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["stylist"] == username and a["status"] == "CONFIRMED":
            a["status"] = "CANCELLED"
            save_appointments(appointments)
            print(f"Removed #{sel}.")
            return
    print("Not found.")

def _stylist_mark(username: str, appointments: List[Dict], to_status: str, label: str) -> None:
    mine = [a for a in appointments if a["stylist"] == username and a["status"] == "CONFIRMED"]
    sel  = _pick_id(mine, f"ID to mark {label}: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a["stylist"] == username and a["status"] == "CONFIRMED":
            a["status"] = to_status
            save_appointments(appointments)
            print(f"{label} #{sel}.")
            return
    print("Not found.")

def _admin_view_daily(appointments: List[Dict]) -> None:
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
    print("\nStylist       |  ID | Start            | End              | Client     | Service     | Status")
    print("-"*90)
    for a in rows:
        print(f"{a['stylist']:<13}| {a['id']:>3} | {a['start']:<16} | {a['end']:<16} | "
              f"{a['client']:<10} | {a['service']:<11} | {a['status']}")

def client_menu(username: str, appointments: List[Dict], bookings: List[Dict]) -> None:
    while True:
        print("\nCustomer Menu")
        print("1) View available slots")
        print("2) Book appointment (pick a slot)")
        print("3) Cancel my appointment")
        print("4) View my appointments")
        print("5) Back")
        choice = input("> ").strip()
        if choice == "1":
            _client_view_slots(appointments)
        elif choice == "2":
            _client_book_slot(username, appointments)
        elif choice == "3":
            _client_cancel(username, appointments)
        elif choice == "4":
            _client_view(username, appointments)
        elif choice == "5":
            break

def stylist_menu(username: str, appointments: List[Dict], bookings: List[Dict]) -> None:
    while True:
        print("\nStylist Menu")
        print("1) View my schedule")
        print("2) Add appointment (pick a slot)")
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

def manager_menu(username: str, appointments: List[Dict], bookings: List[Dict]) -> None:
    while True:
        print("\nAdmin Menu")
        print("1) View daily schedule")
        print("2) Back")
        choice = input("> ").strip()
        if choice == "1":
            _admin_view_daily(appointments)
        elif choice == "2":
            break
