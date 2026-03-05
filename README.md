# Todo CLI

Command-line todo manager written in Python.  
Supports multiple lists, due dates, and automatic task sorting by urgency.

---

## Features

- Create and manage multiple task lists
- Add tasks with optional due dates
- Automatic urgency sorting:
  - Overdue tasks first
  - Soonest upcoming tasks next
  - Tasks without due dates last
- Mark tasks as done or undo them
- Edit task titles or due dates
- Simple terminal interface
- JSON-based task storage

---

## Example

<img width="444" height="277" alt="image" src="https://github.com/user-attachments/assets/b4702ff3-82e1-497f-beec-e6f58bb48344" />

---

## Adding Tasks

<img width="441" height="120" alt="image" src="https://github.com/user-attachments/assets/2ab043a5-1b1f-48e1-8bae-44e3e760faf0" />

---

## Multiple Lists

<img width="454" height="233" alt="image" src="https://github.com/user-attachments/assets/126d4b47-d2b2-4540-808b-e33c28bc9045" />

---

## Commands

### Add tasks

```
add
add <title>
```

### Mark tasks

```
done <id>
todo <id>
remove <id>
```

### Edit tasks

```
edit <id> title
edit <id> due
```

### Lists

```
addlist <name>
switch <name>
renamelist <name>
dellist <name>
```

You can also switch lists by typing the list name directly.

---

## Due Date Format

Accepted formats:

```
YYYY-MM-DD
YYYYMMDD
```

Example:

```
2026-03-10
20260310
```

---

## Running the Program

Clone the repository:

```
git clone https://github.com/Fahrenheit194/to-do_cli.git
```

Run the program:

```
python todo_cli.py
```

A `todo_data.json` file will automatically be created to store tasks.

---

## Requirements

Python 3.8+  
No external libraries required.
