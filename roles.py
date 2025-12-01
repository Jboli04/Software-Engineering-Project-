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

def _disp(s: str) -> str:
    return s.replace("T", " ")

def _pick_id(rows: List[Dict], prompt: str) -> Optional[int]:
    if not rows:
        print("None.")
        return None
    for a in rows:
        print(
            f"#{a['id']:>3} {_disp(a['start'])}–{_disp(a['end'])} | "
            f"stylist:{a.get('stylist','')} | client:{a.get('client','') or '-'} "
            f"| svc:{a.get('service','') or '-'} | {a.get('status','')}"
        )
    raw = input(prompt).strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        print("Invalid ID.")
        return None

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

def _client_view_slots(appointments: List[Dict]) -> None:
    # list OPEN slots, optional filters
    filt = input("Filter by stylist/day? (y/N): ").strip().lower() == "y"
    stylist = ""
    day     = ""
    if filt:
        stylist = input("Stylist (or blank): ").strip()
        day     = input("Day (YYYY-MM-DD or blank): ").strip()

    rows = [a for a in appointments if a.get("status") == "OPEN"]
    if stylist:
        rows = [a for a in rows if a.get("stylist") == stylist]
    if day:
        try:
            want = datetime.strptime(day, "%Y-%m-%d").date()
            rows = [a for a in rows if datetime.strptime(a["start"], ISO).date() == want]
        except ValueError:
            print("Invalid day; ignoring filter.")

    _pick_id(rows, "Open slots listed above (press Enter to continue): ")  # just display

def _client_book_slot(username: str, appointments: List[Dict]) -> None:
    # choose from OPEN slots by ID → become REQUESTED (stylist can accept/decline)
    rows = [a for a in appointments if a.get("status") == "OPEN"]
    sel  = _pick_id(rows, "Pick OPEN slot ID to request: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("status") == "OPEN":
            a["client"] = username
            a["service"] = "General"
            a["status"] = "REQUESTED"
            save_appointments(appointments)
            print(f"Requested #{sel} at {_disp(a['start'])}. Await stylist decision.")
            return
    print("Not found or not OPEN.")

def _client_cancel(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a.get("client") == username and a.get("status") in {"CONFIRMED","REQUESTED"}]
    sel  = _pick_id(mine, "ID to cancel: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("client") == username and a.get("status") in {"CONFIRMED","REQUESTED"}:
            a["status"] = "CANCELLED"
            save_appointments(appointments)
            print(f"Cancelled #{sel}.")
            return
    print("Not found.")

def _client_view(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a.get("client") == username]
    if not mine:
        print("No appointments.")
        return
    mine.sort(key=lambda x: x["start"])
    for a in mine:
        print(f"#{a['id']:>3} {_disp(a['start'])}–{_disp(a['end'])} | stylist:{a['stylist']} | {a.get('service','-')} | {a['status']}")

def _stylist_view(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a.get("stylist") == username and a.get("status") in {"OPEN","REQUESTED","CONFIRMED"}]
    if not mine:
        print("No upcoming.")
        return
    mine.sort(key=lambda x: (x["start"], x.get("status","")))
    for a in mine:
        print(f"#{a['id']:>3} {_disp(a['start'])}–{_disp(a['end'])} | "
              f"client:{a.get('client') or '-'} | {a.get('service','-')} | {a['status']}")

def _stylist_add(username: str, appointments: List[Dict]) -> None:
    day = input("Day (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(day, "%Y-%m-%d")
    except ValueError:
        print("Invalid day.")
        return

    print("1) Publish whole day (every 30m)  2) Publish one 30m slot")
    mode = input("> ").strip()
    created = 0

    if mode == "1":
        for s in _available_slots_for(username, day, appointments):
            slot_end = _iso(datetime.strptime(s, ISO) + timedelta(minutes=SLOT_MIN))
            new_id = _next_id(appointments)
            appointments.append({
                "id": new_id, "client": None, "stylist": username,
                "service": None, "start": s, "end": slot_end, "status": "OPEN"
            })
            created += 1
    elif mode == "2":
        hm = input("Start time (HH:MM): ").strip()
        try:
            start = _iso(_dt(day, hm))
        except ValueError:
            print("Bad time.")
            return
        end = _iso(datetime.strptime(start, ISO) + timedelta(minutes=SLOT_MIN))
        for a in appointments:
            if a.get("stylist") == username and a.get("status") not in {"CANCELLED","NO_SHOW"}:
                if _overlaps(a["start"], a["end"], start, end):
                    print("Overlaps existing item.")
                    return
        new_id = _next_id(appointments)
        appointments.append({
            "id": new_id, "client": None, "stylist": username,
            "service": None, "start": start, "end": end, "status": "OPEN"
        })
        created = 1
    else:
        print("Cancelled.")
        return

    save_appointments(appointments)
    print(f"Published {created} OPEN slot(s) for {day}.")

def _stylist_remove(username: str, appointments: List[Dict]) -> None:
    mine = [a for a in appointments if a.get("stylist") == username and a.get("status") == "CONFIRMED"]
    sel  = _pick_id(mine, "ID to remove: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("stylist") == username and a.get("status") == "CONFIRMED":
            a["status"] = "CANCELLED"
            save_appointments(appointments)
            print(f"Removed #{sel}.")
            return
    print("Not found.")

def _stylist_mark(username: str, appointments: List[Dict], to_status: str, label: str) -> None:
    mine = [a for a in appointments if a.get("stylist") == username and a.get("status") == "CONFIRMED"]
    sel  = _pick_id(mine, f"ID to mark {label}: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("stylist") == username and a.get("status") == "CONFIRMED":
            a["status"] = to_status
            save_appointments(appointments)
            print(f"{label} #{sel}.")
            return
    print("Not found.")

def _stylist_accept(username: str, appointments: List[Dict]) -> None:
    rows = [a for a in appointments if a.get("stylist")==username and a.get("status")=="REQUESTED"]
    sel = _pick_id(rows, "ID to ACCEPT: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("stylist")==username and a.get("status")=="REQUESTED":
            a["status"] = "CONFIRMED"
            save_appointments(appointments)
            print(f"Accepted #{sel}.")
            return
    print("Not found.")

def _stylist_decline(username: str, appointments: List[Dict]) -> None:
    rows = [a for a in appointments if a.get("stylist")==username and a.get("status")=="REQUESTED"]
    sel = _pick_id(rows, "ID to DECLINE: ")
    if sel is None:
        return
    for a in appointments:
        if a["id"] == sel and a.get("stylist")==username and a.get("status")=="REQUESTED":
            a["status"] = "CANCELLED"
            a["client"] = None
            save_appointments(appointments)
            print(f"Declined #{sel}. Slot released.")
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
    rows.sort(key=lambda a: (a.get("stylist",""), a["start"]))
    print("\nStylist       |  ID | Start            | End              | Client     | Service     | Status")
    print("-"*90)
    for a in rows:
        print(f"{a.get('stylist',''):<13}| {a['id']:>3} | {_disp(a['start']):<16} | {_disp(a['end']):<16} | "
              f"{(a.get('client') or '-'): <10} | {(a.get('service') or '-'): <11} | {a.get('status','')}")

def client_menu(username: str, appointments: List[Dict], bookings: List[Dict]) -> None:
    while True:
        print("\nCustomer Menu")
        print("1) View available (OPEN) slots")
        print("2) Request an OPEN slot")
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
        print("2) Publish OPEN slots")
        print("3) Accept a REQUEST")
        print("4) Decline a REQUEST")
        print("5) Remove CONFIRMED appointment")
        print("6) Mark COMPLETE")
        print("7) Mark NO-SHOW")
        print("8) Back")
        choice = input("> ").strip()
        if choice == "1":
            _stylist_view(username, appointments)
        elif choice == "2":
            _stylist_add(username, appointments)
        elif choice == "3":
            _stylist_accept(username, appointments)
        elif choice == "4":
            _stylist_decline(username, appointments)
        elif choice == "5":
            _stylist_remove(username, appointments)
        elif choice == "6":
            _stylist_mark(username, appointments, "COMPLETED", "Complete")
        elif choice == "7":
            _stylist_mark(username, appointments, "NO_SHOW", "No-show")
        elif choice == "8":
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
