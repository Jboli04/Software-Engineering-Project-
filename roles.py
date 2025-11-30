"""
roles.py
- Role constants, helpers, validation
- Menus for CLIENT / STYLIST / ADMIN
- In memory services & appointments
"""

from typing import Final, Callable
from datetime import datetime, timedelta

# roles
ADMIN: Final[str] = "ADMIN"
STYLIST: Final[str] = "STYLIST"
CLIENT: Final[str] = "CLIENT"
ALL_ROLES = {ADMIN, STYLIST, CLIENT}
def is_admin(r:str)->bool: return r==ADMIN
def is_stylist(r:str)->bool: return r==STYLIST
def is_client(r:str)->bool: return r==CLIENT
def ensure_valid_role(r:str)->str:
    if r not in ALL_ROLES: raise ValueError(f"Unknown role: {r!r}. Expected {sorted(ALL_ROLES)}")
    return r

ISO = "%Y-%m-%dT%H:%M"
SERVICES = [{"name":"Haircut","duration_min":30},{"name":"Hair Color","duration_min":60},{"name":"Trim","duration_min":15}]
APPTS: list[dict] = []  # {id, client, stylist, service, start, end, status}
notify = lambda e,p=None: print(f"[notify] {e} {p or ''}")

# helpers
def _svc_dur(name:str)->int|None:
    for s in SERVICES:
        if s["name"].lower()==name.lower(): return s["duration_min"]
    return None
def _next_id()->int: return (max((a["id"] for a in APPTS), default=0)+1)
def _overlaps(a_start:str,a_end:str,b_start:str,b_end:str)->bool:
    s1,e1 = datetime.strptime(a_start,ISO), datetime.strptime(a_end,ISO)
    s2,e2 = datetime.strptime(b_start,ISO), datetime.strptime(b_end,ISO)
    return s1<e2 and s2<e1
def _pick_id(rows:list[dict], prompt:str)->int|None:
    if not rows: print("None."); return None
    for a in rows: print(f"#{a['id']} {a['start']} {a.get('client','')} {a.get('stylist','')} {a.get('service','')} {a['status']}")
    try: return int(input(prompt).strip())
    except ValueError: print("Invalid ID."); return None

# client actions 
def list_services()->None:
    print("Services:"); [print(f" - {s['name']} ({s['duration_min']}m)") for s in SERVICES]
def search_slots()->None:
    day = input("Day (YYYY-MM-DD): ").strip()
    print(f"Search demo for {day}")
def book_flow(user:str)->None:
    client=user
    stylist=input("Stylist: ").strip()
    service=input("Service: ").strip()
    start=input(f"Start ({ISO}): ").strip()
    dur=_svc_dur(service)
    if dur is None:
        try: dur=int(input("Duration min: ").strip())
        except ValueError: print("Invalid duration."); return
    try: end=(datetime.strptime(start,ISO)+timedelta(minutes=dur)).strftime(ISO)
    except ValueError: print("Invalid start."); return
    for a in APPTS:
        if a["stylist"]==stylist and a["status"] not in {"CANCELLED","NO_SHOW"} and _overlaps(a["start"],a["end"],start,end):
            print("Slot unavailable."); return
    new_id=_next_id()
    APPTS.append({"id":new_id,"client":client,"stylist":stylist,"service":service,"start":start,"end":end,"status":"REQUESTED"})
    print(f"Requested #{new_id} {client}→{stylist} {start}-{end}"); notify("REQUESTED",{"id":new_id})

def cancel_flow(user:str)->None:
    mine=[a for a in APPTS if a["client"]==user and a["status"] in {"REQUESTED","CONFIRMED"}]
    sel=_pick_id(mine,"ID to cancel: "); 
    if sel is None: return
    for a in APPTS:
        if a["id"]==sel and a["client"]==user and a["status"] in {"REQUESTED","CONFIRMED"}:
            a["status"]="CANCELLED"; print(f"Cancelled #{sel}"); notify("CANCELLED",{"id":sel}); return
    print("Not found.")
def view_my_appts(user:str)->None:
    mine=[a for a in APPTS if a["client"]==user]; 
    if not mine: print("No appointments."); return
    mine.sort(key=lambda x:x["start"])
    for a in mine: print(f"#{a['id']} {a['start']}-{a['end']} | {a['stylist']} | {a['service']} | {a['status']}")

# stylist actions 
def stylist_view_schedule(user:str)->None:
    mine=[a for a in APPTS if a["stylist"]==user and a["status"] in {"REQUESTED","CONFIRMED"}]
    if not mine: print("No upcoming."); return
    mine.sort(key=lambda x:x["start"])
    for a in mine: print(f"#{a['id']} {a['start']}-{a['end']} | {a['client']} | {a['service']} | {a['status']}")
def stylist_add_appt(user:str)->None:
    client=input("Client: ").strip(); service=input("Service: ").strip(); start=input(f"Start ({ISO}): ").strip()
    dur=_svc_dur(service) or int(input("Duration min: ").strip())
    end=(datetime.strptime(start,ISO)+timedelta(minutes=dur)).strftime(ISO)
    for a in APPTS:
        if a["stylist"]==user and a["status"] not in {"CANCELLED","NO_SHOW"} and _overlaps(a["start"],a["end"],start,end):
            print("Slot unavailable."); return
    new_id=_next_id(); APPTS.append({"id":new_id,"client":client,"stylist":user,"service":service,"start":start,"end":end,"status":"CONFIRMED"})
    print(f"Added #{new_id} for {client} @ {start}-{end}")
def stylist_remove_appt(user:str)->None:
    mine=[a for a in APPTS if a["stylist"]==user and a["status"] in {"CONFIRMED","REQUESTED"}]
    sel=_pick_id(mine,"ID to remove: "); 
    if sel is None: return
    for a in APPTS:
        if a["id"]==sel and a["stylist"]==user and a["status"] in {"CONFIRMED","REQUESTED"}:
            a["status"]="CANCELLED"; print(f"Removed #{sel}"); notify("REMOVED",{"id":sel}); return
    print("Not found.")

def stylist_accept_reservation(user:str)->None:
    pending=[a for a in APPTS if a["stylist"]==user and a["status"]=="REQUESTED"]
    sel=_pick_id(pending,"ID to accept: ")
    if sel is None: return
    for a in APPTS:
        if a["id"]==sel and a["stylist"]==user and a["status"]=="REQUESTED":
            a["status"]="CONFIRMED"; print(f"Accepted #{sel}"); notify("CONFIRMED",{"id":sel}); return
    print("Not found.")

def stylist_decline_reservation(user:str)->None:
    pending=[a for a in APPTS if a["stylist"]==user and a["status"]=="REQUESTED"]
    sel=_pick_id(pending,"ID to decline: ")
    if sel is None: return
    for a in APPTS:
        if a["id"]==sel and a["stylist"]==user and a["status"]=="REQUESTED":
            a["status"]="CANCELLED"; print(f"Declined #{sel}"); notify("DECLINED",{"id":sel}); return
    print("Not found.")

def _stylist_mark(user:str,status:str,label:str)->None:
    mine=[a for a in APPTS if a["stylist"]==user and a["status"]=="CONFIRMED"]
    sel=_pick_id(mine,f"ID to mark {label}: "); 
    if sel is None: return
    for a in APPTS:
        if a["id"]==sel and a["stylist"]==user and a["status"]=="CONFIRMED":
            a["status"]=status; print(f"{label} #{sel}"); notify(status,{"id":sel}); return
    print("Not found.")
def stylist_mark_complete(user:str)->None: _stylist_mark(user,"COMPLETED","Completed")
def stylist_mark_no_show(user:str)->None: _stylist_mark(user,"NO_SHOW","No-show")

# admin actions
def admin_view_daily_schedule()->None:
    d=input("Date (YYYY-MM-DD): ").strip()
    try: day=datetime.strptime(d,"%Y-%m-%d").date()
    except ValueError: print("Invalid date."); return
    rows=[a for a in APPTS if datetime.strptime(a["start"],ISO).date()==day]
    if not rows: print("No appointments."); return
    rows.sort(key=lambda a:(a["stylist"],a["start"]))
    for a in rows: print(f"{a['stylist']:>10} | #{a['id']:>3} | {a['start']}-{a['end']} | {a['client']:<10} | {a['service']:<12} | {a['status']}")
def admin_print_schedule()->None: print("Print/Export (demo)"); notify("SCHEDULE_PRINTED")
def manage_users_menu()->None: print("Manage users (demo)")
def manage_services_menu()->None: print("Manage services (demo)")
def run_reports()->None: print("Reports (demo)")

# generic menu loop
def _menu_loop(title: str, items: list[tuple[str, Callable | None]]):
    while True:
        print(f"\n{title}")
        for i,(label,_) in enumerate(items,1): print(f"{i}) {label}")
        c=input("> ").strip()
        if not c.isdigit() or not (1<=int(c)<=len(items)): continue
        fn=items[int(c)-1][1]
        if fn is None: break
        fn()

# three menus
def client_menu(username:str)->None:
    _menu_loop("Client Menu",[
        ("List services",          lambda: list_services()),
        ("Search available slots", lambda: search_slots()),
        ("Request appointment",    lambda: book_flow(username)),
        ("Cancel my appointment",  lambda: cancel_flow(username)),
        ("View my appointments",   lambda: view_my_appts(username)),
        ("Logout",                 None),
    ])

def stylist_menu(username:str)->None:
    _menu_loop("Stylist Menu",[
        ("View my schedule",   lambda: stylist_view_schedule(username)),
        ("Add appointment",    lambda: stylist_add_appt(username)),
        ("Remove appointment", lambda: stylist_remove_appt(username)),
        ("Accept request",     lambda: stylist_accept_reservation(username)),
        ("Decline request",    lambda: stylist_decline_reservation(username)),
        ("Mark COMPLETE",      lambda: stylist_mark_complete(username)),
        ("Mark NO-SHOW",       lambda: stylist_mark_no_show(username)),
        ("Logout",             None),
    ])

def admin_menu()->None:
    _menu_loop("Admin Menu",[
        ("View daily schedule",  lambda: admin_view_daily_schedule()),
        ("Print/Export schedule",lambda: admin_print_schedule()),
        ("Manage users",         lambda: manage_users_menu()),
        ("Manage services",      lambda: manage_services_menu()),
        ("Run reports",          lambda: run_reports()),
        ("Logout",               None),
    ])

if __name__ == "__main__":
    print("Salon Scheduler (roles.py demo)")
    role = input("Role (CLIENT/STYLIST/ADMIN): ").strip().upper()
    ensure_valid_role(role)
    username = input("Username: ").strip() or role.lower()
    if is_client(role):  client_menu(username)
    elif is_stylist(role): stylist_menu(username)
    elif is_admin(role):   admin_menu()
