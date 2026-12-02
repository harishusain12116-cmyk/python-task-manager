import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Database connection
conn = sqlite3.connect("tasks.db")
cursor = conn.cursor()

# Create tasks table
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    priority TEXT NOT NULL,
    completed INTEGER DEFAULT 0
)
""")
conn.commit()


# Add a new task
def add_task():
    title = task_entry.get().strip()
    priority = priority_box.get()

    if not title:
        messagebox.showwarning("Warning", "Please enter a task.")
        return

    cursor.execute(
        "INSERT INTO tasks (title, priority) VALUES (?, ?)",
        (title, priority)
    )
    conn.commit()

    task_entry.delete(0, tk.END)
    load_tasks()


# Display tasks
def load_tasks():
    for item in task_table.get_children():
        task_table.delete(item)

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")

    for task in cursor.fetchall():
        status = "Completed" if task[3] else "Pending"

        task_table.insert(
            "",
            tk.END,
            values=(task[0], task[1], task[2], status)
        )


# Mark selected task as completed
def complete_task():
    selected = task_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a task first.")
        return

    task_id = task_table.item(selected[0])["values"][0]

    cursor.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )
    conn.commit()

    load_tasks()


# Delete selected task
def delete_task():
    selected = task_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select a task first.")
        return

    task_id = task_table.item(selected[0])["values"][0]

    confirm = messagebox.askyesno(
        "Confirm",
        "Do you want to delete this task?"
    )

    if confirm:
        cursor.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )
        conn.commit()
        load_tasks()


# Search tasks
def search_tasks():
    keyword = search_entry.get().strip()

    for item in task_table.get_children():
        task_table.delete(item)

    cursor.execute(
        "SELECT * FROM tasks WHERE title LIKE ? ORDER BY id DESC",
        ("%" + keyword + "%",)
    )

    for task in cursor.fetchall():
        status = "Completed" if task[3] else "Pending"

        task_table.insert(
            "",
            tk.END,
            values=(task[0], task[1], task[2], status)
        )


# Main window
root = tk.Tk()
root.title("Python Task Manager")
root.geometry("750x520")
root.configure(bg="#f0f4f8")

# Heading
heading = tk.Label(
    root,
    text="MY TASK MANAGER",
    font=("Arial", 22, "bold"),
    bg="#f0f4f8",
    fg="#164e63"
)
heading.pack(pady=15)

# Task input
input_frame = tk.Frame(root, bg="#f0f4f8")
input_frame.pack(pady=5)

tk.Label(
    input_frame,
    text="Task:",
    font=("Arial", 11),
    bg="#f0f4f8"
).grid(row=0, column=0, padx=5)

task_entry = tk.Entry(input_frame, width=28, font=("Arial", 11))
task_entry.grid(row=0, column=1, padx=5)

priority_box = ttk.Combobox(
    input_frame,
    values=["Low", "Medium", "High"],
    state="readonly",
    width=10
)
priority_box.set("Medium")
priority_box.grid(row=0, column=2, padx=5)

tk.Button(
    input_frame,
    text="Add Task",
    command=add_task,
    bg="#0f766e",
    fg="white",
    width=12
).grid(row=0, column=3, padx=5)

# Search
search_frame = tk.Frame(root, bg="#f0f4f8")
search_frame.pack(pady=10)

search_entry = tk.Entry(search_frame, width=30, font=("Arial", 11))
search_entry.pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="Search",
    command=search_tasks,
    width=12
).pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="Show All",
    command=load_tasks,
    width=12
).pack(side=tk.LEFT, padx=5)

# Task table
columns = ("ID", "Task", "Priority", "Status")

task_table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=12
)

for column in columns:
    task_table.heading(column, text=column)

task_table.column("ID", width=50, anchor="center")
task_table.column("Task", width=350)
task_table.column("Priority", width=100, anchor="center")
task_table.column("Status", width=120, anchor="center")

task_table.pack(padx=20, pady=10, fill="both", expand=True)

# Action buttons
button_frame = tk.Frame(root, bg="#f0f4f8")
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Mark Completed",
    command=complete_task,
    bg="#2563eb",
    fg="white",
    width=18
).pack(side=tk.LEFT, padx=10)

tk.Button(
    button_frame,
    text="Delete Task",
    command=delete_task,
    bg="#dc2626",
    fg="white",
    width=15
).pack(side=tk.LEFT, padx=10)

# Load existing tasks
load_tasks()

# Close database safely
def close_app():
    conn.close()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", close_app)

root.mainloop()
