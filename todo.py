import json
import os
from datetime import date, datetime
from typing import Optional, Dict, Any, List

DATA_FILE = "todo_data.json"

# ------ BASIC UTILITIES ------ #
def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def today() -> date:
    return date.today()


def load_data() -> Dict[str, Any]:
    default = {
        "active": "Tasks",
        "lists": {
            "Tasks": {
                "next_id": 1,
                "tasks": []
            }
        }
    }

    if not os.path.exists(DATA_FILE):
        return default

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        data = default

    if "lists" not in data or not isinstance(data["lists"], dict) or len(data["lists"]) == 0:
        data["lists"] = default["lists"]

    if "active" not in data or data["active"] not in data["lists"]:
        data["active"] = next(iter(data["lists"].keys()))

    for name, lst in data["lists"].items():
        if not isinstance(lst, dict):
            data["lists"][name] = {"next_id": 1, "tasks": []}
            lst = data["lists"][name]

        if "tasks" not in lst or not isinstance(lst["tasks"], list):
            lst["tasks"] = []

        clean_tasks: List[Dict[str, Any]] = []
        seen_ids = set()

        for raw_t in lst["tasks"]:
            if not isinstance(raw_t, dict):
                continue

            title = str(raw_t.get("title", "")).strip()
            if not title:
                continue

            due = raw_t.get("due", None)
            done = bool(raw_t.get("done", False))

            tid: Optional[int] = None
            try:
                tid = int(raw_t.get("id"))
            except (TypeError, ValueError):
                tid = None

            if tid is None or tid <= 0 or tid in seen_ids:
                tid = 1
                while tid in seen_ids:
                    tid += 1

            seen_ids.add(tid)

            clean_tasks.append({
                "id": tid,
                "title": title,
                "due": due,
                "done": done
            })

        lst["tasks"] = clean_tasks
        lst["next_id"] = (max(seen_ids) + 1) if seen_ids else 1

    return data


def save_data(data: Dict[str, Any]) -> None:
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, DATA_FILE)


# ------ DATE UTILITIES ------ #
def parse_date_mixed(s: str) -> Optional[str]:
    s = s.strip()
    if not s:
        return None

    try:
        d = datetime.strptime(s, "%Y-%m-%d").date()
        return d.strftime("%Y-%m-%d")
    except ValueError:
        pass

    digits = "".join(c for c in s if c.isdigit())
    if len(digits) != 8:
        return None

    try:
        d = datetime.strptime(digits, "%Y%m%d").date()
        return d.strftime("%Y-%m-%d")
    except ValueError:
        return None


def confirm_past_date(due_yyyy_mm_dd: str) -> bool:
    d = datetime.strptime(due_yyyy_mm_dd, "%Y-%m-%d").date()
    if d < today():
        ans = input("That date already passed. Continue anyway? (y/n): ").strip().lower()
        return ans == "y"
    return True


def due_label(due: Optional[str]) -> str:
    if not due:
        return ""

    d = datetime.strptime(due, "%Y-%m-%d").date()
    delta = (d - today()).days

    if delta < 0:
        return f"OVERDUE: {due}"
    if delta == 0:
        return f"DUE TODAY: {due}"
    if delta == 1:
        return f"DUE SOON: {due}"
    return f"DUE: {due}"


# ------ RENDERING ------ #
def render(data: Dict[str, Any]) -> None:
    clear_screen()
    active = data["active"]
    lists = data["lists"]

    tabs = []
    for name in lists.keys():
        if name == active:
            tabs.append(f"[{name.upper()}]")
        else:
            tabs.append(f" {name} ")
    print(" ".join(tabs))
    print("-" * 60)

    tasks = lists[active]["tasks"]

    print("TODO")
    open_tasks = [t for t in tasks if not t["done"]]

    # Sort by urgency: overdue -> soonest due -> no due dates last (keeps their original order)
    def sort_key(t: Dict[str, Any]):
        due = t.get("due")
        if not due:
            return (1, date.max)
        d = datetime.strptime(due, "%Y-%m-%d").date()
        return (0, d)

    open_tasks.sort(key=sort_key)

    if not open_tasks:
        print("  (none)")
    else:
        for t in open_tasks:
            label = due_label(t.get("due"))
            if label:
                print(f"  [ ] {t['id']:>3}  {t['title']}   ({label})")
            else:
                print(f"  [ ] {t['id']:>3}  {t['title']}")

    print("\nDONE")
    done_tasks = [t for t in tasks if t["done"]]
    if not done_tasks:
        print("  (none)")
    else:
        for t in done_tasks:
            print(f"  [x] {t['id']:>3}  {t['title']}")

    print("\nType 'help' for commands. Type 'q' to quit.\n")


# ------ HELP ------ #
def show_help() -> None:
    clear_screen()
    print("""
COMMANDS
(ID = the number shown beside each task, like 1, 2, 3)

Add tasks:
  add
    -> guided mode (asks Title then Due)
  add <title>
    -> quick mode (uses everything after 'add' as the title)

Due date input:
  - Enter to skip
  - Accepts YYYY-MM-DD or YYYYMMDD

mark as done / undo / delete:
  done ID
  todo ID
  remove ID

Edit:
  edit ID title
    -> prompts for a new title
  edit ID due
    -> prompts for a new due date (Enter clears it)

Lists:
  Lists:
  addlist NAME
  switch NAME
  renamelist NAME
    -> prompts for the new name
  dellist NAME

Shortcut:
  If you type a list name by itself (ex: School), it switches to that list.

Press q to exit help.
""".strip())

    while True:
        if input("\n(help)> ").strip().lower() == "q":
            break


# ------ ACTIONS ------ #
def get_active_list(data: Dict[str, Any]) -> Dict[str, Any]:
    return data["lists"][data["active"]]


def find_task(tasks: List[Dict[str, Any]], tid: int) -> Optional[Dict[str, Any]]:
    for t in tasks:
        if t["id"] == tid:
            return t
    return None


def guided_add(data: Dict[str, Any], preset_title: Optional[str] = None) -> None:
    lst = get_active_list(data)

    title = input("Title: ").strip() if preset_title is None else preset_title.strip()
    if not title:
        return

    due: Optional[str] = None
    while True:
        raw = input("Due date (YYYY-MM-DD or YYYYMMDD, Enter to skip): ").strip()
        if raw == "":
            due = None
            break

        parsed = parse_date_mixed(raw)
        if not parsed:
            print("Invalid date. Try again.")
            continue

        if not confirm_past_date(parsed):
            continue

        due = parsed
        break

    task = {
        "id": lst["next_id"],
        "title": title,
        "due": due,
        "done": False
    }
    lst["next_id"] += 1
    lst["tasks"].append(task)
    save_data(data)


def edit_title(data: Dict[str, Any], tid: int) -> None:
    lst = get_active_list(data)
    t = find_task(lst["tasks"], tid)
    if not t:
        print("No task with that ID.")
        input("(press Enter)")
        return

    new_title = input("New title: ").strip()
    if new_title:
        t["title"] = new_title
        save_data(data)


def edit_due(data: Dict[str, Any], tid: int) -> None:
    lst = get_active_list(data)
    t = find_task(lst["tasks"], tid)
    if not t:
        print("No task with that ID.")
        input("(press Enter)")
        return

    while True:
        raw = input("New due date (YYYY-MM-DD or YYYYMMDD, Enter to clear): ").strip()

        if raw == "":
            t["due"] = None
            save_data(data)
            return

        parsed = parse_date_mixed(raw)
        if not parsed:
            print("Invalid date. Try again.")
            continue

        if not confirm_past_date(parsed):
            continue

        t["due"] = parsed
        save_data(data)
        return


def new_list(data: Dict[str, Any], name: str) -> None:
    name = name.strip()
    if not name:
        return

    for list_name in data["lists"]:
        if list_name.lower() == name.lower():
            print("A list with that name already exists.")
            input("(press Enter)")
            return

    data["lists"][name] = {"next_id": 1, "tasks": []}
    data["active"] = name
    save_data(data)


def switch_list(data: Dict[str, Any], name: str) -> None:
    name = name.strip()
    if name in data["lists"]:
        data["active"] = name
        save_data(data)


def rename_list(data: Dict[str, Any], old: str, new: str) -> None:
    old = old.strip()
    new = new.strip()
    if not old or not new:
        return
    if old not in data["lists"]:
        return
    if new in data["lists"]:
        return

    data["lists"][new] = data["lists"].pop(old)
    if data["active"] == old:
        data["active"] = new
    save_data(data)


def delete_list(data: Dict[str, Any], name: str) -> None:
    name = name.strip()
    if name not in data["lists"]:
        return
    if len(data["lists"]) <= 1:
        return

    data["lists"].pop(name)
    if data["active"] == name:
        data["active"] = next(iter(data["lists"].keys()))
    save_data(data)


# ------ MAIN LOOP ------ #
def main() -> None:
    data = load_data()

    while True:
        render(data)
        line = input("> ").rstrip("\n")
        raw = line.strip()
        cmd = raw.lower()

        if cmd == "":
            continue

        if cmd in ("q", "quit", "exit"):
            save_data(data)
            break

        if cmd == "help":
            show_help()
            continue

        list_found = False
        for list_name in data["lists"]:
            if list_name.lower() == cmd:
                switch_list(data, list_name)
                list_found = True
                break
        if list_found:
            continue

        parts = raw.split()
        head = parts[0].lower()

        if head == "add":
            if len(parts) == 1:
                guided_add(data)
            else:
                title = raw[len(parts[0]):].strip()
                guided_add(data, preset_title=title)
            continue

        if head == "addlist" and len(parts) >= 2:
            name = raw[len(parts[0]):].strip()
            new_list(data, name)
            continue

        if head == "switch" and len(parts) >= 2:
            name_input = raw[len(parts[0]):].strip()

            real_name = None
            for list_name in data["lists"]:
                if list_name.lower() == name_input.lower():
                    real_name = list_name
                    break

            if real_name is None:
                print("No list with that name.")
                input("(press Enter)")
                continue

            switch_list(data, real_name)
            continue

        if head == "renamelist" and len(parts) >= 2:
            old_input = raw[len(parts[0]):].strip()

            old_key = None
            for list_name in data["lists"]:
                if list_name.lower() == old_input.lower():
                    old_key = list_name
                    break

            if old_key is None:
                print("No list with that name.")
                input("(press Enter)")
                continue

            new = input("New list name: ").strip()
            if not new:
                continue

            new_lower = new.lower()
            old_lower = old_key.lower()

            # Allow rename if it's the same name ignoring case
            if new_lower == old_lower:
                rename_list(data, old_key, new)
                continue

            # Block rename if another list already matches (case-insensitive),
            # but ignore the current list being renamed.
            for list_name in data["lists"]:
                if list_name == old_key:
                    continue
                if list_name.lower() == new_lower:
                    print("A list with that name already exists.")
                    input("(press Enter)")
                    break
            else:
                rename_list(data, old_key, new)
            continue

        if head == "dellist" and len(parts) >= 2:
            name_input = raw[len(parts[0]):].strip()

            real_name = None
            for list_name in data["lists"]:
                if list_name.lower() == name_input.lower():
                    real_name = list_name
                    break

            if real_name is None:
                print("No list with that name.")
                input("(press Enter)")
                continue

            delete_list(data, real_name)
            continue

        active_list = get_active_list(data)
        tasks = active_list["tasks"]

        if head in ("done", "todo", "remove") and len(parts) == 2 and parts[1].isdigit():
            tid = int(parts[1])
            t = find_task(tasks, tid)
            if not t:
                print("No task with that ID.")
                input("(press Enter)")
                continue

            if head == "done":
                t["done"] = True
            elif head == "todo":
                t["done"] = False
            else:
                tasks.remove(t)

            save_data(data)
            continue

        if head == "edit" and len(parts) >= 3 and parts[1].isdigit():
            tid = int(parts[1])
            field = parts[2].lower()

            if field == "title":
                edit_title(data, tid)
            elif field == "due":
                edit_due(data, tid)
            continue

        # unknown command: ignore


if __name__ == "__main__":
    main()
